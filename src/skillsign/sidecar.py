"""Sidecar reader and writer per Sections 6.1-6.2 of the SkillSign spec.

Writer: Assembles sidecar dict into YAML and writes atomically.
Reader: Parses .skillsign files with strict YAML restrictions and field validation.

The bytes of a sidecar are not signed, so the reader accepts only the exact
layout that the writer produces.
"""

import base64
import contextlib
import datetime
import errno
import json
import os
import re
import stat
import tempfile
from collections.abc import Sequence
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from cryptography import x509
from cryptography.hazmat.primitives.serialization import Encoding
from strictyaml import Int, Map, Seq, Str, load
from strictyaml import Optional as StrictOptional

from skillsign.digest import (
    FileEntry,
    escape_path,
    is_valid_path,
    validate_skill_id,
    validate_skill_version,
)
from skillsign.errors import (
    MalformedSidecarError,
    SidecarNotRegularError,
    SidecarTooLargeError,
    SkillSignError,
)

# --- Constants ---

_SIDECAR_VERSION = 2
_MAX_SIDECAR_SIZE = 512 * 1024
_MAX_SIGNER_URL_LENGTH = 2048
_MAX_FILES = 1_000
_MAX_PEM_LINES = 200
_HEX64_PATTERN = re.compile(r"[0-9a-f]{64}")
_DIGEST_PATTERN = re.compile(r"sha256:[0-9a-f]{64}")
_TIMESTAMP_PATTERN = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?Z")
_OPEN_FLAGS = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK

# What the layout check accepts, one line at a time
_VERSION_LINE = re.compile(rb"^version: ([0-9]+)\r*$", re.MULTILINE)
_SCALAR_KEYS = frozenset(
    {
        "version",
        "skill_id",
        "skill_version",
        "signer",
        "timestamp",
        "digest",
        "rekor_log_id",
        "rekor_log_index",
        "rekor_timestamp",
        "rekor_set",
        "signature",
    }
)
_PEM_KEYS = frozenset({"certificate", "certificate_chain"})
# A writer's scalar never starts a flow collection, which is costly to parse
_SCALAR_LINE = re.compile(r"([a-z_]+): [^\[{ ].*")
_PATH_PREFIX = "  - path: "
# The three lines of one entry of files, in order. The path is one JSON string.
_FILE_LINES = (
    re.compile(r'  - path: "(?:[^"\\]|\\(?:["\\bfnrt]|u[0-9a-f]{4}))*+"'),
    re.compile(r"    sha256: [0-9a-f]{64}"),
    re.compile(r"    executable: (?:true|false)"),
)
# Characters the writer never puts in a sidecar as they are. YAML ends a line at
# some of them, which would hide lines from the layout check.
_UNWRITTEN_CHARACTER = re.compile(
    "[\x00-\x09\x0b-\x1f\x7f-\x9f\u2028\u2029\ufeff\ufffe\uffff]"
)
# Characters that JSON leaves raw and YAML does not keep in a quoted scalar
_YAML_ESCAPES = str.maketrans(
    {c: f"\\u{ord(c):04x}" for c in "\u2028\u2029\ufeff\ufffe\uffff"}
)

_SIDECAR_SCHEMA = Map(
    {
        "version": Int(),
        "skill_id": Str(),
        "skill_version": Str(),
        "signer": Str(),
        "timestamp": Str(),
        "digest": Str(),
        "rekor_log_id": Str(),
        "rekor_log_index": Int(),
        "rekor_timestamp": Str(),
        "rekor_set": Str(),
        "certificate": Str(),
        StrictOptional("certificate_chain"): Str(),
        "signature": Str(),
        "files": Seq(Map({"path": Str(), "sha256": Str(), "executable": Str()})),
    }
)


# --- Writer ---


def require_writable_skill_version(skill_version: str) -> None:
    """Require a skill_version that reads back from a sidecar as it was written.

    The sidecar holds it as a plain scalar, which YAML reads differently for
    some values. Signing checks this before anything is logged.

    Raises:
        SkillSignError: The value would not read back.
    """
    line = f"skill_version: {skill_version}"
    read_back = None
    if _SCALAR_LINE.fullmatch(line):
        with contextlib.suppress(Exception):
            schema = Map({"skill_version": Str()})
            read_back = load(f"{line}\n", schema).data["skill_version"]
    if read_back != skill_version:
        raise SkillSignError(
            f"skill_version cannot be written to a sidecar: {skill_version!r}",
            exit_code=10,
        )


def write_sidecar(sidecar_data: dict[str, Any], output_path: Path) -> None:
    """Write sidecar data to a .skillsign YAML file atomically.

    Writes fields in the canonical order defined by Section 6.1:
    version, skill_id, skill_version, signer, timestamp, digest,
    rekor_log_id, rekor_timestamp, rekor_set, certificate,
    certificate_chain (if present), signature, files.

    PEM fields (certificate, certificate_chain) use YAML literal block
    scalar style, and each file path is a double-quoted scalar. All other
    fields are plain scalars on a single line.

    Raises:
        SkillSignError: The sidecar cannot be written.
    """
    yaml_content = _build_yaml(sidecar_data)
    size = len(yaml_content.encode("utf-8"))
    if size > _MAX_SIDECAR_SIZE:
        raise SkillSignError(
            f"Sidecar would be {size} bytes, over the 512 KiB limit", exit_code=10
        )

    tmp_path: Path | None = None
    try:
        dir_path = output_path.parent
        fd, tmp_str = tempfile.mkstemp(dir=dir_path, suffix=".skillsign.tmp")
        tmp_path = Path(tmp_str)
        try:
            with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
                f.write(yaml_content)
        except BaseException:
            # fdopen takes ownership of fd; if it fails, fd may still be open
            with contextlib.suppress(OSError):
                os.close(fd)
            raise
        tmp_path.rename(output_path)
        tmp_path = None
    except SkillSignError:
        raise
    except OSError as e:
        raise SkillSignError(f"Failed to write sidecar: {e}", exit_code=10) from e
    finally:
        if tmp_path is not None:
            with contextlib.suppress(OSError):
                tmp_path.unlink()


def _build_yaml(data: dict[str, Any]) -> str:
    """Construct the YAML string for the sidecar in canonical field order."""
    lines: list[str] = []

    # Fields in canonical order per Section 6.1
    _append_scalar(lines, "version", data["version"])
    _append_scalar(lines, "skill_id", data["skill_id"])
    _append_scalar(lines, "skill_version", data["skill_version"])
    _append_scalar(lines, "signer", data["signer"])
    _append_scalar(lines, "timestamp", data["timestamp"])
    _append_scalar(lines, "digest", data["digest"])
    _append_scalar(lines, "rekor_log_id", data["rekor_log_id"])
    _append_scalar(lines, "rekor_log_index", data["rekor_log_index"])
    _append_scalar(lines, "rekor_timestamp", data["rekor_timestamp"])
    _append_scalar(lines, "rekor_set", data["rekor_set"])
    _append_literal_block(lines, "certificate", data["certificate"])

    if "certificate_chain" in data and data["certificate_chain"]:
        _append_literal_block(lines, "certificate_chain", data["certificate_chain"])

    _append_scalar(lines, "signature", data["signature"])
    _append_files(lines, data["files"])

    return "\n".join(lines) + "\n"


def _append_scalar(lines: list[str], key: str, value: Any) -> None:
    """Append a plain scalar YAML field (single-line value).

    Rejects values containing newlines or control characters to prevent
    YAML injection via crafted sidecar data.

    Raises:
        SkillSignError: The value cannot be written as a plain scalar.
    """
    str_value = str(value)
    if "\n" in str_value or "\r" in str_value:
        raise SkillSignError(
            f"Sidecar field {key!r} contains newlines — cannot write as scalar",
            exit_code=10,
        )
    if any(ord(c) < 0x20 and c != "\t" for c in str_value):
        raise SkillSignError(
            f"Sidecar field {key!r} contains control characters",
            exit_code=10,
        )
    lines.append(f"{key}: {str_value}")


def _append_literal_block(lines: list[str], key: str, pem: str) -> None:
    """Append a YAML literal block scalar field for PEM content.

    Uses the '|' block style so embedded newlines are preserved
    without escaping. Each PEM line is indented by two spaces.
    """
    lines.append(f"{key}: |")
    for pem_line in pem.splitlines():
        lines.append(f"  {pem_line}")


def _append_files(lines: list[str], entries: Sequence[FileEntry]) -> None:
    """Append the file list in block style."""
    lines.append("files:")
    for entry in entries:
        path = json.dumps(entry.path, ensure_ascii=False).translate(_YAML_ESCAPES)
        lines.append(f"{_PATH_PREFIX}{path}")
        lines.append(f"    sha256: {entry.sha256}")
        lines.append(f"    executable: {'true' if entry.executable else 'false'}")


# --- Reader ---


def _validate_signer(signer: str) -> None:
    """Validate the signer field per Section 6.2.

    The signer is the exact SAN value from the Fulcio certificate:
    - For URI SANs (GitHub Actions OIDC): must be a https://github.com/... URL
      with no query params, fragments, userinfo, or port.
    - For email SANs (personal OAuth via Dex): must be a valid email address.

    Must not exceed 2048 characters.

    Raises:
        MalformedSidecarError: The value is invalid.
    """
    if len(signer) > _MAX_SIGNER_URL_LENGTH:
        raise MalformedSidecarError(
            f"signer exceeds {_MAX_SIGNER_URL_LENGTH} characters"
        )

    # Email SAN: contains @ and no URL scheme
    if "@" in signer and "://" not in signer:
        _validate_signer_email(signer)
        return

    # URI SAN: URL validation
    _validate_signer_url(signer)


def _validate_signer_email(email: str) -> None:
    """Validate an email SAN signer value.

    Raises:
        MalformedSidecarError: The value is invalid.
    """
    if not email or email.count("@") != 1:
        raise MalformedSidecarError(f"signer email is invalid: {email!r}")
    local, domain = email.split("@")
    if not local or not domain or "." not in domain:
        raise MalformedSidecarError(f"signer email is invalid: {email!r}")


def _validate_signer_url(signer: str) -> None:
    """Validate a URI SAN signer value (https://github.com/... URL).

    Raises:
        MalformedSidecarError: The value is invalid.
    """
    try:
        parsed = urlparse(signer)
    except ValueError as e:
        raise MalformedSidecarError(f"signer URL is invalid: {e}") from e

    if parsed.scheme != "https":
        raise MalformedSidecarError("signer must be a https://github.com/... URL")

    if parsed.username or parsed.password:
        raise MalformedSidecarError("signer URL must not contain userinfo")

    try:
        port = parsed.port
    except ValueError as e:
        raise MalformedSidecarError(f"signer URL is invalid: {e}") from e

    if port is not None:
        raise MalformedSidecarError("signer URL must not contain a port")

    if parsed.hostname != "github.com":
        raise MalformedSidecarError("signer must be a https://github.com/... URL")

    if parsed.query:
        raise MalformedSidecarError("signer URL must not contain query parameters")

    if parsed.fragment:
        raise MalformedSidecarError("signer URL must not contain a fragment")


def _validate_timestamp(ts: str) -> None:
    """Validate ISO 8601 UTC timestamp with mandatory Z suffix.

    Accepts YYYY-MM-DDTHH:MM:SSZ or YYYY-MM-DDTHH:MM:SS.fractionalZ.
    Rejects syntactically valid patterns with impossible date/time values.

    Raises:
        MalformedSidecarError: The value is invalid.
    """
    if not _TIMESTAMP_PATTERN.fullmatch(ts):
        raise MalformedSidecarError(
            f"timestamp must be ISO 8601 UTC with Z suffix (got {ts!r})"
        )
    try:
        datetime.datetime.fromisoformat(ts.replace("Z", "+00:00"))
    except ValueError as e:
        raise MalformedSidecarError(
            f"timestamp has invalid date/time values (got {ts!r})"
        ) from e


def _validate_digest(digest: str) -> None:
    """Validate sha256: followed by exactly 64 lowercase hex characters.

    Raises:
        MalformedSidecarError: The value is invalid.
    """
    if not _DIGEST_PATTERN.fullmatch(digest):
        raise MalformedSidecarError(
            "digest must be 'sha256:' followed by 64 lowercase hex characters"
        )


def _validate_rekor_log_id(log_id: str) -> None:
    """Validate rekor_log_id: exactly 64 lowercase hex characters.

    Raises:
        MalformedSidecarError: The value is invalid.
    """
    if not _HEX64_PATTERN.fullmatch(log_id):
        raise MalformedSidecarError(
            "rekor_log_id must be exactly 64 lowercase hex characters"
        )


def _validate_base64(value: str, field_name: str) -> None:
    """Validate that value is a non-empty RFC 4648 §4 Base64 string.

    Only the canonical encoding is accepted: the unused bits of the last
    character are zero, as sign writes them.

    Raises:
        MalformedSidecarError: The value is invalid.
    """
    if not value:
        raise MalformedSidecarError(f"{field_name} must not be empty")

    if "\n" in value or "\r" in value:
        raise MalformedSidecarError(f"{field_name} must not contain line breaks")

    try:
        decoded = base64.b64decode(value, validate=True)
    except Exception as e:
        raise MalformedSidecarError(f"{field_name} is not valid Base64: {e}") from e

    if len(decoded) == 0:
        raise MalformedSidecarError(f"{field_name} Base64 decodes to empty bytes")

    if base64.b64encode(decoded).decode("ascii") != value:
        raise MalformedSidecarError(f"{field_name} is not canonical Base64")


def _validate_pem(value: str, field_name: str) -> None:
    """Validate that value contains PEM header/footer markers.

    Raises:
        MalformedSidecarError: The value is invalid.
    """
    if not value:
        raise MalformedSidecarError(f"{field_name} must not be empty")

    if "-----BEGIN CERTIFICATE-----" not in value:
        raise MalformedSidecarError(f"{field_name} must contain PEM CERTIFICATE header")

    if "-----END CERTIFICATE-----" not in value:
        raise MalformedSidecarError(f"{field_name} must contain PEM CERTIFICATE footer")


def _read_regular_file(path: Path) -> bytes:
    """Return the first bytes of a regular file, one more than the size limit.

    Nothing is read from a link or a special file, and nothing blocks on one.

    Raises:
        SidecarNotRegularError: The path is not a regular file.
        SkillSignError: The file is missing or cannot be read.
    """
    refusal = f"sidecar is not a regular file: {escape_path(str(path))}"
    try:
        if not stat.S_ISREG(os.lstat(path).st_mode):
            raise SidecarNotRegularError(refusal)
        fd = os.open(path, _OPEN_FLAGS)
        try:
            if not stat.S_ISREG(os.fstat(fd).st_mode):
                raise SidecarNotRegularError(refusal)
            raw = bytearray()
            while chunk := os.read(fd, _MAX_SIDECAR_SIZE + 1 - len(raw)):
                raw += chunk
        finally:
            os.close(fd)
    except FileNotFoundError as e:
        raise SkillSignError(
            f"Sidecar not found: {escape_path(str(path))}", exit_code=10
        ) from e
    except OSError as e:
        # The file was replaced by a link since lstat
        if e.errno == errno.ELOOP:
            raise SidecarNotRegularError(refusal) from e
        raise SkillSignError(f"Cannot read sidecar: {e.strerror}", exit_code=10) from e
    return bytes(raw)


def _require_current_version(raw: bytes, sidecar_name: str) -> None:
    """Read the version before anything else about a sidecar is judged.

    Raises:
        MalformedSidecarError: It is not version 2.
    """
    versions = _VERSION_LINE.findall(raw)
    if len(versions) != 1:
        raise MalformedSidecarError("sidecar must have exactly one version line")
    if versions[0] == b"1":
        raise MalformedSidecarError(_version_1_message(sidecar_name))
    if versions[0] != str(_SIDECAR_VERSION).encode():
        raise MalformedSidecarError(f"unknown sidecar version: {versions[0].decode()}")


def _version_1_message(sidecar_name: str) -> str:
    """Return what to do about a version 1 sidecar of this name."""
    message = (
        "sidecar version 1 signs only SKILL.md and is no longer accepted, "
        "so nothing was verified. "
    )
    if sidecar_name.casefold() != "skill.md.skillsign":
        return message + (
            "Only a SKILL.md can be signed, and this sidecar is beside another "
            "file: remove it with 'skillsign unsign'"
        )
    return message + (
        "If you use this skill, get a newly signed copy from its author. If you "
        "are the author, review every file of the skill, then run "
        "'skillsign sign --force'"
    )


def _require_writer_layout(text: str) -> None:
    """Check every line against what the writer produces, before any parsing.

    This bounds what a crafted sidecar can cost to parse.

    Raises:
        MalformedSidecarError: A line is one the writer does not produce.
        SidecarTooLargeError: It lists more files than a skill may have.
    """
    if found := _UNWRITTEN_CHARACTER.search(text):
        number = text.count("\n", 0, found.start()) + 1
        raise MalformedSidecarError(
            f"line {number} of the sidecar holds a character that sign does not "
            f"write: U+{ord(found[0]):04X}"
        )

    lines = text.removesuffix("\n").split("\n")
    seen: set[str] = set()
    block: str | None = None
    block_lines = 0
    files = 0
    file_lines = 0
    for number, line in enumerate(lines, start=1):
        refusal = f"line {number} of the sidecar is not as sign writes it"
        if not line.startswith(" "):
            key = line.partition(":")[0]
            if key in _PEM_KEYS and line == f"{key}: |" or line == "files:":
                block, block_lines = key, 0
            elif _SCALAR_LINE.fullmatch(line) and key in _SCALAR_KEYS:
                block = None
            else:
                raise MalformedSidecarError(refusal)
            if key in seen:
                raise MalformedSidecarError(f"sidecar repeats {key}")
            seen.add(key)
        elif block in _PEM_KEYS:
            block_lines += 1
            if not line.startswith("  ") or block_lines > _MAX_PEM_LINES:
                raise MalformedSidecarError(refusal)
        elif block == "files" and _FILE_LINES[file_lines % 3].fullmatch(line):
            file_lines += 1
            files += line.startswith(_PATH_PREFIX)
            if files > _MAX_FILES:
                raise SidecarTooLargeError(
                    f"sidecar lists more than {_MAX_FILES} files"
                )
        else:
            raise MalformedSidecarError(refusal)


def _parse_files(items: list[dict[str, str]]) -> tuple[FileEntry, ...]:
    """Return the file list of a parsed sidecar.

    Raises:
        MalformedSidecarError: A path or hash is bad, or the list is not one
            that sign writes: sorted by path, with no path twice.
    """
    entries: list[FileEntry] = []
    for item in items:
        path = item["path"]
        if not is_valid_path(path):
            raise MalformedSidecarError(f"invalid path in files: {escape_path(path)}")
        if entries and path <= entries[-1].path:
            raise MalformedSidecarError(
                f"files is repeated or out of order at: {escape_path(path)}"
            )
        if not _HEX64_PATTERN.fullmatch(item["sha256"]):
            raise MalformedSidecarError("sha256 must be 64 lowercase hex characters")
        if item["executable"] not in ("true", "false"):
            raise MalformedSidecarError("executable must be true or false")
        entries.append(FileEntry(path, item["sha256"], item["executable"] == "true"))
    return tuple(entries)


def _require_written_certificates(pem: str, field_name: str) -> list[x509.Certificate]:
    """Return the certificates of a field that holds them and nothing else.

    Every part of each can be read, and the field is their PEM serialisation,
    with no text before, between or after them.

    Raises:
        MalformedSidecarError: It cannot be parsed, or holds anything else.
    """
    try:
        certs = x509.load_pem_x509_certificates(pem.encode())
        for cert in certs:
            _ = cert.subject, cert.issuer, cert.extensions, cert.public_key()
        written = b"".join(cert.public_bytes(Encoding.PEM) for cert in certs)
    except Exception as e:
        raise MalformedSidecarError(f"{field_name} cannot be parsed: {e}") from e
    if written.decode("ascii") != pem:
        raise MalformedSidecarError(f"{field_name} is not as sign writes it")
    return certs


def read_sidecar(sidecar_path: Path) -> dict[str, Any]:
    """Read and validate a .skillsign sidecar file per Section 6.2.

    Parse with YAML 1.2 semantics and Section 6.1 restrictions:
    no duplicate keys, no anchors/aliases, no tags, no multi-document streams,
    max 512 KiB file size. Validate all required fields, and require the bytes
    to be exactly what the writer makes of them.

    Returns a dict with all parsed and validated sidecar fields. A sidecar that
    is a link or a special file is a SidecarNotRegularError, and one that is
    missing or cannot be read is a SkillSignError with exit code 10.

    Raises:
        SidecarTooLargeError: It is past the size or file limit.
        MalformedSidecarError: Its content is invalid.
    """
    raw = _read_regular_file(sidecar_path)

    # Size check (Section 6.1)
    if len(raw) > _MAX_SIDECAR_SIZE:
        raise SidecarTooLargeError("sidecar exceeds the 512 KiB size limit")

    _require_current_version(raw, sidecar_path.name)

    # Decode as UTF-8
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as e:
        raise MalformedSidecarError(f"sidecar contains invalid UTF-8: {e}") from e

    _require_writer_layout(text)

    # Parse with strictyaml (enforces YAML 1.2, rejects duplicates,
    # anchors, aliases, tags, and multi-document streams). It can fail with
    # other errors than its own, such as on a raw U+FFFE.
    try:
        parsed = load(text, _SIDECAR_SCHEMA)
    except Exception as e:
        raise MalformedSidecarError(f"invalid sidecar YAML: {e}") from e

    data = parsed.data

    version = data["version"]
    if version != _SIDECAR_VERSION:
        raise MalformedSidecarError(f"unknown sidecar version: {version}")

    # skill_id: reuse validate_skill_id from digest.py
    # validate_skill_id raises SkillSignError(exit_code=10); re-raise as
    # MALFORMED_SIDECAR since this is a sidecar field validation failure
    try:
        skill_id = validate_skill_id(data["skill_id"])
    except SkillSignError as e:
        raise MalformedSidecarError(f"invalid skill_id: {e}") from e

    # skill_version: reuse validate_skill_version from digest.py
    try:
        skill_version = validate_skill_version(data["skill_version"])
    except SkillSignError as e:
        raise MalformedSidecarError(f"invalid skill_version: {e}") from e

    # signer
    _validate_signer(data["signer"])

    # timestamp
    _validate_timestamp(data["timestamp"])

    # digest: sha256: + 64 lowercase hex chars
    _validate_digest(data["digest"])

    # rekor_log_id: 64 lowercase hex chars
    _validate_rekor_log_id(data["rekor_log_id"])

    # rekor_log_index: non-negative integer
    rekor_log_index = data["rekor_log_index"]
    if rekor_log_index < 0:
        raise MalformedSidecarError("rekor_log_index must be a non-negative integer")

    # rekor_timestamp: same ISO 8601 format as timestamp
    _validate_timestamp(data["rekor_timestamp"])
    # Rekor signs whole seconds, so a fraction cannot be what it signed
    if "." in data["rekor_timestamp"]:
        raise MalformedSidecarError("rekor_timestamp must be in whole seconds")

    # rekor_set: non-empty Base64
    _validate_base64(data["rekor_set"], "rekor_set")

    # certificate: must contain PEM header/footer
    _validate_pem(data["certificate"], "certificate")
    if len(_require_written_certificates(data["certificate"], "certificate")) != 1:
        raise MalformedSidecarError("certificate must hold exactly one certificate")

    # certificate_chain: optional; if present, must contain PEM content
    cert_chain: str | None = data.get("certificate_chain")
    if cert_chain is not None:
        _validate_pem(cert_chain, "certificate_chain")
        _require_written_certificates(cert_chain, "certificate_chain")

    # signature: non-empty Base64
    _validate_base64(data["signature"], "signature")

    files = _parse_files(data["files"])

    # The values as parsed, so that nothing trimmed or reread can differ
    try:
        written = _build_yaml({**data, "files": files})
    except SkillSignError as e:
        raise MalformedSidecarError(str(e)) from e
    if written != text:
        raise MalformedSidecarError("sidecar is not exactly as sign writes it")

    result: dict[str, Any] = {
        "version": version,
        "skill_id": skill_id,
        "skill_version": skill_version,
        "signer": data["signer"],
        "timestamp": data["timestamp"],
        "digest": data["digest"],
        "rekor_log_id": data["rekor_log_id"],
        "rekor_log_index": rekor_log_index,
        "rekor_timestamp": data["rekor_timestamp"],
        "rekor_set": data["rekor_set"],
        "certificate": data["certificate"],
        "signature": data["signature"],
        "files": files,
    }
    if cert_chain is not None:
        result["certificate_chain"] = cert_chain

    return result
