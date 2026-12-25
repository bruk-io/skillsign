"""Signed input digest computation per Section 5.2 of the SkillSign spec."""

import hashlib
import re
import unicodedata
from collections.abc import Iterable
from dataclasses import dataclass

import rfc8785

from skillsign.errors import SkillSignError

DOMAIN_SEPARATOR = b"skillsign:v1"
SKILL_DOMAIN_SEPARATOR = b"skillsign:v2"
NULL_SEP = b"\x00"
_SEGMENT_PATTERN = re.compile(r"^[a-zA-Z0-9._-]+$")
_MAX_SKILL_ID_LENGTH = 255
_MAX_SKILL_VERSION_LENGTH = 255
# Control, format, line and paragraph separators, and lone surrogates
_ESCAPED_CATEGORIES = frozenset({"Cc", "Cf", "Zl", "Zp", "Cs"})


@dataclass(frozen=True)
class FileEntry:
    """One covered file of a skill.

    ``path`` is relative to the skill directory and uses ``/``. ``sha256`` is
    the file's hash as 64 lowercase hex characters.
    """

    path: str
    sha256: str
    executable: bool


@dataclass(frozen=True)
class EntryDifferences:
    """The paths by which one list of files differs from another, each sorted."""

    changed: tuple[str, ...] = ()
    added: tuple[str, ...] = ()
    removed: tuple[str, ...] = ()


def validate_skill_id(skill_id: str) -> str:
    """Validate and trim skill_id per Section 5.2.

    Returns the trimmed skill_id or raises SkillSignError with exit_code=10.

    Raises:
        SkillSignError: The skill_id is malformed.
    """
    # Trim leading/trailing ASCII whitespace (space and tab only)
    trimmed = skill_id.strip(" \t")

    # Reject null bytes
    if "\x00" in trimmed:
        raise SkillSignError("skill_id contains null bytes", exit_code=10)

    # ASCII only (U+0001–U+007F)
    for ch in trimmed:
        if ord(ch) > 0x7F or ord(ch) < 0x01:
            raise SkillSignError(
                f"skill_id contains non-ASCII character: {ch!r}", exit_code=10
            )

    # Length check
    if len(trimmed) > _MAX_SKILL_ID_LENGTH:
        raise SkillSignError(
            f"skill_id exceeds {_MAX_SKILL_ID_LENGTH} characters", exit_code=10
        )

    # Format: {host}/{owner}/{name} — exactly 3 segments
    segments = trimmed.split("/")
    if len(segments) != 3:
        raise SkillSignError(
            "skill_id must have format {host}/{owner}/{name}", exit_code=10
        )

    host, owner, name = segments

    # Each segment matches [a-zA-Z0-9._-]+
    for i, segment in enumerate(segments):
        if not _SEGMENT_PATTERN.match(segment):
            raise SkillSignError(
                f"skill_id segment {i + 1} contains invalid characters: {segment!r}",
                exit_code=10,
            )

    # No .. or . segments
    for segment in segments:
        if segment in (".", ".."):
            raise SkillSignError(
                f"skill_id segment must not be {segment!r}", exit_code=10
            )

    # Host must contain at least one dot
    if "." not in host:
        raise SkillSignError(
            "skill_id host must contain at least one '.'", exit_code=10
        )

    return trimmed


def validate_skill_version(skill_version: str) -> str:
    """Validate and trim skill_version per Section 6.4.

    Returns the trimmed skill_version or raises SkillSignError.

    Raises:
        SkillSignError: The skill_version is malformed.
    """
    trimmed = skill_version.strip(" \t")

    if not trimmed:
        raise SkillSignError("skill_version must not be empty", exit_code=10)

    # Reject null bytes (mirrors validate_skill_id guard)
    if "\x00" in trimmed:
        raise SkillSignError("skill_version contains null bytes", exit_code=10)

    if len(trimmed) > _MAX_SKILL_VERSION_LENGTH:
        raise SkillSignError(
            f"skill_version exceeds {_MAX_SKILL_VERSION_LENGTH} characters",
            exit_code=10,
        )

    # Printable ASCII only (U+0020–U+007E)
    for ch in trimmed:
        code = ord(ch)
        if code < 0x20 or code > 0x7E:
            raise SkillSignError(
                f"skill_version contains invalid character: {ch!r}",
                exit_code=10,
            )

    return trimmed


def compute_digest(canonical_bytes: bytes, skill_id: str, skill_version: str) -> bytes:
    """Compute SHA-256 digest over domain-separated input per Section 5.2.

    Returns the 32-byte digest.

    Raises:
        SkillSignError: An input fails validation.
    """
    # Defensive: reject null bytes in canonical input
    if b"\x00" in canonical_bytes:
        raise SkillSignError("canonical bytes contain null bytes", exit_code=10)

    # Validate and trim skill_id
    skill_id_trimmed = validate_skill_id(skill_id)

    # Validate and trim skill_version
    skill_version_trimmed = validate_skill_version(skill_version)

    # Encode fields
    skill_id_bytes = skill_id_trimmed.encode("utf-8")
    skill_version_bytes = skill_version_trimmed.encode("utf-8")

    # Assemble: domain + \x00 + canonical + \x00 + id + \x00 + version
    signed_input = (
        DOMAIN_SEPARATOR
        + NULL_SEP
        + canonical_bytes
        + NULL_SEP
        + skill_id_bytes
        + NULL_SEP
        + skill_version_bytes
    )

    return hashlib.sha256(signed_input).digest()


def manifest_bytes(entries: Iterable[FileEntry]) -> bytes:
    """Return the RFC 8785 JSON of a file list, sorted by path in code points."""
    return rfc8785.dumps(
        [
            {
                "path": entry.path,
                "sha256": entry.sha256,
                "executable": entry.executable,
            }
            for entry in sorted(entries, key=lambda entry: entry.path)
        ]
    )


def compute_skill_digest(
    entries: Iterable[FileEntry], skill_id: str, skill_version: str
) -> bytes:
    """Return the SHA-256 digest over a skill's file list, id and version.

    A malformed skill_id or skill_version is a SkillSignError with exit code 10.
    """
    signed_input = NULL_SEP.join(
        (
            SKILL_DOMAIN_SEPARATOR,
            manifest_bytes(entries),
            validate_skill_id(skill_id).encode("utf-8"),
            validate_skill_version(skill_version).encode("utf-8"),
        )
    )
    return hashlib.sha256(signed_input).digest()


def compare_entries(
    signed: Iterable[FileEntry], found: Iterable[FileEntry]
) -> EntryDifferences:
    """Return the paths that are changed, added and removed since signing.

    A file is changed when its content or its executable bit differs.
    """
    before = {entry.path: entry for entry in signed}
    after = {entry.path: entry for entry in found}
    return EntryDifferences(
        changed=tuple(
            sorted(p for p in before.keys() & after.keys() if before[p] != after[p])
        ),
        added=tuple(sorted(after.keys() - before.keys())),
        removed=tuple(sorted(before.keys() - after.keys())),
    )


def is_valid_path(path: str) -> bool:
    """Return True for a relative ``/`` path that a manifest may hold.

    It must encode as strict UTF-8, hold no control character, and have no
    empty, ``.`` or ``..`` segment.
    """
    try:
        path.encode("utf-8")
    except UnicodeEncodeError:
        return False
    if any(unicodedata.category(c) == "Cc" for c in path):
        return False
    return all(segment not in ("", ".", "..") for segment in path.split("/"))


def escape_path(text: str) -> str:
    """Return text with every character that can disguise output escaped."""
    return "".join(
        c.encode("unicode_escape").decode("ascii")
        if unicodedata.category(c) in _ESCAPED_CATEGORIES
        else c
        for c in text
    )
