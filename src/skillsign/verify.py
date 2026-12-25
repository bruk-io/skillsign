"""Verification engine per Section 8.2 of the SkillSign spec.

Success needs all of: an unchanged file, a valid signature, a signed entry
timestamp (SET) from Rekor over that signature, a Fulcio certificate chain that
is valid at the time the SET authenticates, and the signer and issuer that the
caller expects. No time that the sidecar merely asserts is trusted.

The trust root comes from the Sigstore TUF repository. Verification fails when
it cannot be refreshed; cached data is read only when offline is requested.

Strict mode also fetches the log entry from Rekor and requires it to be the
entry for this signature.
"""

import base64
import datetime
import logging
import os
import re
from collections.abc import Sequence
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlparse

from cryptography import x509
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ec import (
    ECDSA,
    SECP256R1,
    EllipticCurvePublicKey,
)
from cryptography.hazmat.primitives.asymmetric.utils import Prehashed
from cryptography.hazmat.primitives.hashes import SHA256
from cryptography.x509.oid import ExtendedKeyUsageOID
from OpenSSL.crypto import (
    X509,
    X509Store,
    X509StoreContext,
    X509StoreContextError,
)

from skillsign.digest import (
    FileEntry,
    compare_entries,
    compute_skill_digest,
    escape_path,
)
from skillsign.errors import (
    SidecarNotRegularError,
    SidecarTooLargeError,
    SkillSignError,
)
from skillsign.exit_codes import EXIT_CLI_ERROR
from skillsign.infra.rekor import query_rekor_entry, verify_set
from skillsign.infra.tuf import get_trusted_root as _get_trusted_root
from skillsign.log_entry import (
    LogEntry,
    log_entry_from_sidecar,
    mismatched_fields,
    set_payload,
)
from skillsign.sidecar import read_sidecar
from skillsign.skill_tree import (
    RefusedEntry,
    SkillTree,
    find_sidecar,
    read_skill_tree,
    sidecar_exists,
)

_logger = logging.getLogger(__name__)

_PEM_CERT_BEGIN = "-----BEGIN CERTIFICATE-----"
_PEM_CERT_END = "-----END CERTIFICATE-----"

_GITHUB_PREFIX = "https://github.com/"
# "_" is in the logins of GitHub Enterprise Managed Users, as in "octocat_corp"
_GITHUB_OWNER = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]*")

# A local part of dot-separated atoms, without the "/" that would let a URL
# pass, then a domain of two or more labels that ends in a top-level domain
_ATOM = r"[A-Za-z0-9!#$%&'*+=?^_`{|}~-]+"
_LABEL = r"[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?"
_EMAIL = re.compile(
    rf"{_ATOM}(?:\.{_ATOM})*@(?:{_LABEL}\.)+(?:[A-Za-z]{{2,}}|[Xx][Nn]--[A-Za-z0-9-]+)"
)

# Fulcio certificate extensions that carry the OIDC issuer. The first is a DER
# UTF8String; the older second one holds the bare string.
_ISSUER_V2_OID = x509.ObjectIdentifier("1.3.6.1.4.1.57264.1.8")
_ISSUER_V1_OID = x509.ObjectIdentifier("1.3.6.1.4.1.57264.1.1")
_DER_UTF8_STRING = 0x0C


@dataclass(frozen=True)
class ExpectedSigner:
    """The identity and OIDC issuer that the caller of verify trusts."""

    identity: str
    issuer: str

    def __post_init__(self) -> None:
        """Reject anything but a GitHub URL or an email address, and no issuer.

        Raises:
            SkillSignError: The identity or the issuer cannot be used.
        """
        if not (
            _is_github_identity(self.identity) or _is_email_identity(self.identity)
        ):
            raise SkillSignError(
                f"--signer must be a {_GITHUB_PREFIX}... URL or an email address, "
                f"got {self.identity!r}",
                exit_code=EXIT_CLI_ERROR,
            )
        if not self.issuer:
            raise SkillSignError(
                "--signer-issuer must not be empty", exit_code=EXIT_CLI_ERROR
            )


def _is_github_identity(identity: str) -> bool:
    """Return True for a GitHub URL with a path, and no query or fragment."""
    path = identity.removeprefix(_GITHUB_PREFIX)
    if path == identity or not (identity.isascii() and identity.isprintable()):
        return False
    if any(c in " ?#" for c in path):
        return False
    owner, *rest = path.split("/")
    return bool(_GITHUB_OWNER.fullmatch(owner)) and all(
        segment not in ("", ".", "..") for segment in rest
    )


def _is_email_identity(identity: str) -> bool:
    """Return True for a single address with a plausible local part and domain."""
    return bool(_EMAIL.fullmatch(identity))


def _split_pem_certs(pem_chain: str) -> list[str]:
    """Split a PEM chain string into individual PEM certificate blocks."""
    certs: list[str] = []
    current: list[str] = []
    in_cert = False
    for line in pem_chain.splitlines():
        if line.strip() == _PEM_CERT_BEGIN:
            in_cert = True
            current = [line]
        elif line.strip() == _PEM_CERT_END and in_cert:
            current.append(line)
            certs.append("\n".join(current) + "\n")
            in_cert = False
            current = []
        elif in_cert:
            current.append(line)
    return certs


class VerificationResult(Enum):
    """Verification result codes per Section 8.3 of the spec."""

    VERIFIED = "VERIFIED"
    TAMPERED = "TAMPERED"
    INVALID_CERT = "INVALID_CERT"
    IDENTITY_MISMATCH = "IDENTITY_MISMATCH"
    UNSIGNED = "UNSIGNED"
    POLICY_FAIL = "POLICY_FAIL"
    SKILL_ID_MISMATCH = "SKILL_ID_MISMATCH"
    MALFORMED_SIDECAR = "MALFORMED_SIDECAR"


_EXIT_CODES: dict[VerificationResult, int] = {
    VerificationResult.VERIFIED: 0,
    VerificationResult.TAMPERED: 1,
    VerificationResult.INVALID_CERT: 1,
    VerificationResult.IDENTITY_MISMATCH: 1,
    VerificationResult.UNSIGNED: 2,
    VerificationResult.POLICY_FAIL: 3,
    VerificationResult.SKILL_ID_MISMATCH: 1,
    VerificationResult.MALFORMED_SIDECAR: 1,
}


def exit_code_for(result: VerificationResult) -> int:
    """Return the CLI exit code for a given VerificationResult."""
    return _EXIT_CODES[result]


def _verify_cert_chain(
    cert: x509.Certificate,
    meta: dict[str, Any],
    sidecar: dict[str, Any],
    *,
    trusted_root: Any,
    signed_at: datetime.datetime,
) -> tuple[VerificationResult, dict[str, Any]] | None:
    """Verify the leaf certificate chains to the Sigstore Fulcio root (step 8).

    Validates the certificate, and its chain to the Fulcio CA certificates of
    the trust root, at signed_at. The caller must pass a time that the signed
    entry timestamp has authenticated.

    Returns None if the chain is valid. Returns an INVALID_CERT failure tuple
    on any chain validation error.
    """
    not_before = cert.not_valid_before_utc
    not_after = cert.not_valid_after_utc
    if not _is_timestamp_in_window(signed_at, not_before, not_after):
        return (
            VerificationResult.INVALID_CERT,
            {
                **meta,
                "error": (
                    f"Rekor timestamp {signed_at.isoformat()} is outside "
                    f"certificate validity window "
                    f"[{not_before.isoformat()}, {not_after.isoformat()}]"
                ),
            },
        )

    try:
        fulcio_certs = trusted_root.get_fulcio_certs()
    except Exception as e:
        return (
            VerificationResult.INVALID_CERT,
            {
                **meta,
                "error": f"Cannot retrieve Fulcio certs from TUF root: {e}",
            },
        )

    # Build OpenSSL store with Fulcio CA certs
    store = X509Store()
    for fulcio_cert in fulcio_certs:
        store.add_cert(X509.from_cryptography(fulcio_cert))

    store.set_time(signed_at)

    # Build intermediate cert list from sidecar certificate_chain (B7 fix)
    extra_certs: list[X509] = []
    if chain_pem := sidecar.get("certificate_chain"):
        try:
            for pem_block in _split_pem_certs(chain_pem):
                intermediate = x509.load_pem_x509_certificate(pem_block.encode())
                extra_certs.append(X509.from_cryptography(intermediate))
        except Exception as e:
            _logger.warning("Cannot parse certificate_chain from sidecar: %s", e)

    cert_ossl = X509.from_cryptography(cert)
    store_ctx = X509StoreContext(store, cert_ossl, extra_certs or None)

    try:
        store_ctx.get_verified_chain()
    except X509StoreContextError as e:
        return (
            VerificationResult.INVALID_CERT,
            {
                **meta,
                "error": (
                    f"Certificate chain validation failed against Sigstore "
                    f"Fulcio root: {e}"
                ),
            },
        )

    return None


def _is_timestamp_in_window(
    ts: datetime.datetime,
    not_before: datetime.datetime,
    not_after: datetime.datetime,
) -> bool:
    """Return True if timestamp falls within [not_before, not_after]."""
    return not_before <= ts <= not_after


def _verify_signed_timestamp(
    sidecar: dict[str, Any],
    trusted_root: Any,
    meta: dict[str, Any],
) -> LogEntry | tuple[VerificationResult, dict[str, Any]]:
    """Authenticate the sidecar's log entry with its SET (step 7).

    Returns the authenticated log entry, or an INVALID_CERT failure tuple.
    """
    if trusted_root is None:
        return (
            VerificationResult.INVALID_CERT,
            {**meta, "error": "Cannot verify: Sigstore trust root unavailable"},
        )
    try:
        entry = log_entry_from_sidecar(sidecar)
        verify_set(
            trusted_root,
            entry.log_id,
            set_payload(entry),
            base64.b64decode(sidecar["rekor_set"]),
        )
    except (SkillSignError, ValueError) as e:
        return (VerificationResult.INVALID_CERT, {**meta, "error": str(e)})
    return entry


def _verify_strict_rekor(
    entry: LogEntry,
    meta: dict[str, Any],
) -> tuple[VerificationResult, dict[str, Any]] | None:
    """Require Rekor to hold the entry for this signature (spec step 10).

    Fetches the entry at the log index and compares its body, log index, log ID
    and integrated time with the entry rebuilt from the sidecar.

    Returns None on success. Returns a failure tuple on any mismatch.
    """
    try:
        fetched = query_rekor_entry(entry.log_index)
        different = mismatched_fields(entry, fetched)
    except Exception as e:
        return (
            VerificationResult.INVALID_CERT,
            {**meta, "error": f"Rekor strict verification failed: {e}"},
        )

    if different:
        return (
            VerificationResult.INVALID_CERT,
            {
                **meta,
                "error": (
                    "Rekor entry does not match this signature: "
                    f"{', '.join(different)} differs"
                ),
            },
        )

    return None


def _authenticate(
    signed: Sequence[FileEntry],
    sidecar: dict[str, Any],
    cert: x509.Certificate | None,
    trusted_root: Any,
    expected_signer: ExpectedSigner,
    meta: dict[str, Any],
) -> LogEntry | tuple[VerificationResult, dict[str, Any]]:
    """Require the expected signer to have signed this file list (steps 4-9).

    The list must produce the sidecar's digest, and the signature, signed entry
    timestamp, certificate chain and signer checks must pass over that digest.

    Returns the authenticated log entry, or a failure tuple.
    """
    # Step 4: Compute digest
    digest_bytes = compute_skill_digest(
        signed, sidecar["skill_id"], sidecar["skill_version"]
    )

    # Step 5: Compare the digest against the sidecar
    expected_digest = f"sha256:{digest_bytes.hex()}"
    if expected_digest != sidecar["digest"]:
        return (
            VerificationResult.TAMPERED,
            {
                **meta,
                "error": (
                    f"Digest mismatch: computed {expected_digest!r}, "
                    f"sidecar has {sidecar['digest']!r}"
                ),
            },
        )

    # Step 6: Verify ECDSA signature against the certificate's public key.
    if cert is None:
        try:
            cert = x509.load_pem_x509_certificate(sidecar["certificate"].encode())
        except Exception as e:
            return (
                VerificationResult.INVALID_CERT,
                {**meta, "error": f"Cannot parse certificate PEM: {e}"},
            )

    public_key = cert.public_key()

    if not isinstance(public_key, EllipticCurvePublicKey):
        return (
            VerificationResult.INVALID_CERT,
            {**meta, "error": "Certificate key is not ECDSA"},
        )
    if not isinstance(public_key.curve, SECP256R1):
        return (
            VerificationResult.INVALID_CERT,
            {
                **meta,
                "error": (
                    f"Certificate key uses {public_key.curve.name}, expected P-256"
                ),
            },
        )

    sig_bytes = base64.b64decode(sidecar["signature"])

    try:
        public_key.verify(sig_bytes, digest_bytes, ECDSA(Prehashed(SHA256())))
    except InvalidSignature:
        return (
            VerificationResult.TAMPERED,
            {**meta, "error": "ECDSA signature verification failed"},
        )
    except Exception as e:
        return (
            VerificationResult.INVALID_CERT,
            {**meta, "error": f"Signature verification error: {e}"},
        )

    # Step 7: Authenticate the signing time before anything relies on it.
    entry = _verify_signed_timestamp(sidecar, trusted_root, meta)
    if not isinstance(entry, LogEntry):
        return entry
    signed_at = datetime.datetime.fromtimestamp(entry.integrated_time, tz=datetime.UTC)

    # Step 8: Verify certificate chain at that time.
    chain_result = _verify_cert_chain(
        cert, meta, sidecar, trusted_root=trusted_root, signed_at=signed_at
    )
    if chain_result is not None:
        return chain_result

    # Step 9: Verify SAN, issuer and EKU
    san_result = _verify_san_and_eku(cert, sidecar["signer"], expected_signer, meta)
    if san_result is not None:
        return san_result

    return entry


def _difference_lines(
    signed: Sequence[FileEntry],
    found: Sequence[FileEntry],
    refused: Sequence[RefusedEntry],
) -> tuple[str, ...]:
    """Return one line for every path that differs from the signed list.

    A refused entry is listed once, with its reason, as changed if the list has
    its path and as added if not.
    """
    differences = compare_entries(signed, found)
    signed_paths = {entry.path for entry in signed}
    reasons = {entry.path: entry.reason for entry in refused}
    changed = {*differences.changed, *(reasons.keys() & signed_paths)}
    added = {*differences.added, *(reasons.keys() - signed_paths)}
    removed = set(differences.removed) - reasons.keys()
    return tuple(
        f"{label}: {escape_path(path)}"
        + (f" ({reasons[path]})" if path in reasons else "")
        for label, paths in (
            ("changed", changed),
            ("added", added),
            ("removed", removed),
        )
        for path in sorted(paths)
    )


def _verify_parsed_inputs(
    tree: SkillTree,
    sidecar: dict[str, Any],
    cert: x509.Certificate | None,
    trusted_root: Any,
    expected_signer: ExpectedSigner,
    strict: bool = False,
) -> tuple[VerificationResult, dict[str, Any]]:
    """Pure verification given all pre-read inputs.

    Implements steps 4-11 of Section 8.2. In default mode, all inputs are
    pre-computed and no I/O occurs. In strict mode, step 10 performs a live
    Rekor query (the only network call in this function).

    tree: what the walk of the skill directory found (step 3 output)
    sidecar: validated sidecar dict from read_sidecar()
    cert: parsed leaf certificate, or None to parse from sidecar["certificate"]
    trusted_root: Sigstore TrustedRoot for chain validation, or None
    expected_signer: the identity and issuer the certificate must carry
    strict: when True, perform live Rekor verification (step 10)
    """
    meta = _sidecar_meta(sidecar)
    signed: tuple[FileEntry, ...] = sidecar["files"]
    differs = bool(tree.refused) or tree.entries != signed

    # The sidecar's list names files only once it is shown to be the signed one
    listed = signed if differs else tree.entries
    entry = _authenticate(listed, sidecar, cert, trusted_root, expected_signer, meta)
    if differs:
        if not isinstance(entry, LogEntry):
            return (
                VerificationResult.TAMPERED,
                {
                    **meta,
                    "error": (
                        "Mismatch: the skill differs from its sidecar. The signed "
                        "file list cannot be authenticated, so the changed files "
                        "cannot be named"
                    ),
                },
            )
        lines = (
            "Mismatch: the skill differs from the signed file list:",
            *(
                f"  {line}"
                for line in _difference_lines(signed, tree.entries, tree.refused)
            ),
        )
        return (
            VerificationResult.TAMPERED,
            {**meta, "error": "\n".join(lines), "error_lines": lines},
        )
    if not isinstance(entry, LogEntry):
        return entry
    meta = {**meta, "issuer": expected_signer.issuer}

    # Step 10 (strict mode): Require the live log entry to match.
    if strict:
        strict_result = _verify_strict_rekor(entry, meta)
        if strict_result is not None:
            return strict_result

    # Step 11: SKILL_ID_MISMATCH owner-path check.
    id_mismatch = _verify_skill_id_owner(sidecar["skill_id"], sidecar["signer"], meta)
    if id_mismatch is not None:
        return id_mismatch

    return (VerificationResult.VERIFIED, meta)


def _sidecar_meta(sidecar: dict[str, Any]) -> dict[str, Any]:
    """Return what a result says about the sidecar it judged."""
    return {
        "signer": sidecar["signer"],
        "skill_id": sidecar["skill_id"],
        "skill_version": sidecar["skill_version"],
    }


def verify_skill(
    skill_file: Path,
    *,
    expected_signer: ExpectedSigner,
    offline: bool = False,
    strict: bool = False,
) -> tuple[VerificationResult, dict[str, Any]]:
    """Verify a skill directory against the sidecar of its SKILL.md.

    Returns (result_code, metadata_dict). The metadata dict always contains
    whatever fields could be extracted before the failure, and an 'error' key
    if the result is not VERIFIED.

    Steps implemented:
      1. Locate sidecar: <filename>.skillsign, ignoring case
      2. Parse sidecar via read_sidecar()
      3. Read every file of the skill directory
      4-11. Delegate to _verify_parsed_inputs()

    The expected_signer is who the caller trusts to have signed the skill.
    With offline=True the cached trust root is used without refreshing it.
    The strict parameter enables live Rekor verification (step 10).

    Raises:
        SkillSignError: The flags conflict or a file cannot be read.
    """
    if offline and strict:
        raise SkillSignError(
            "--offline and --strict are mutually exclusive", exit_code=10
        )

    # Step 1: Locate sidecar
    location = find_sidecar(skill_file)
    if not sidecar_exists(location):
        return (VerificationResult.UNSIGNED, {})

    # Step 2: Parse sidecar
    try:
        sidecar = read_sidecar(location.path)
    except (SidecarNotRegularError, SidecarTooLargeError) as e:
        return (VerificationResult.TAMPERED, {"error": str(e)})
    except SkillSignError as e:
        if e.exit_code == 10:
            raise
        return (VerificationResult.MALFORMED_SIDECAR, {"error": str(e)})

    meta = _sidecar_meta(sidecar)
    if skill_file.name.casefold() != "skill.md":
        return (
            VerificationResult.MALFORMED_SIDECAR,
            {**meta, "error": "MALFORMED_SIDECAR: only a SKILL.md can be signed"},
        )

    # Step 3: Read every file of the skill
    if not os.path.lexists(skill_file):
        raise SkillSignError(
            f"Cannot read skill file: {escape_path(str(skill_file))}", exit_code=10
        )
    tree = read_skill_tree(skill_file)
    if tree.limit is not None:
        # The walk stopped there, so no file can be named
        return (
            VerificationResult.TAMPERED,
            {**meta, "error": f"The skill is too large to verify: {tree.limit}"},
        )

    # Steps 4-11: Verification (strict mode does one Rekor query in step 10).
    trusted_root = _get_trusted_root(offline=offline)

    return _verify_parsed_inputs(
        tree, sidecar, None, trusted_root, expected_signer, strict=strict
    )


def certificate_issuer(cert: x509.Certificate) -> str | None:
    """Return the OIDC issuer a Fulcio certificate records, or None."""
    for oid, is_der in ((_ISSUER_V2_OID, True), (_ISSUER_V1_OID, False)):
        try:
            extension = cert.extensions.get_extension_for_oid(oid)
        except x509.ExtensionNotFound:
            continue
        if not isinstance(extension.value, x509.UnrecognizedExtension):
            return None
        raw = extension.value.value
        content = _der_utf8_content(raw) if is_der else raw
        if content is None:
            return None
        try:
            return content.decode("utf-8")
        except UnicodeDecodeError:
            return None
    return None


def _der_utf8_content(der: bytes) -> bytes | None:
    """Return the content of a DER UTF8String, or None if it is not exactly one."""
    if len(der) < 2 or der[0] != _DER_UTF8_STRING:
        return None
    length, start = der[1], 2
    if length & 0x80:
        start = 2 + (length & 0x7F)
        length = int.from_bytes(der[2:start])
    content = der[start:]
    return content if len(content) == length else None


def _verify_san_and_eku(
    cert: x509.Certificate,
    sidecar_signer: str,
    expected_signer: ExpectedSigner,
    meta: dict[str, Any],
) -> tuple[VerificationResult, dict[str, Any]] | None:
    """Verify the certificate SAN, issuer and EKU per Section 8.2 step 9.

    Extracts the SAN from the certificate, trying URI first, then email.
    It must equal both the expected identity and the sidecar's signer, and the
    certificate's issuer must equal the expected issuer (all case-sensitive
    exact matches).

    Returns None if checks pass. Returns a failure tuple otherwise.
    """
    # Extract SAN: try URI first, then email (RFC822Name)
    cert_san: str | None = None
    try:
        san_ext = cert.extensions.get_extension_for_class(x509.SubjectAlternativeName)
        uris = san_ext.value.get_values_for_type(x509.UniformResourceIdentifier)
        if uris:
            cert_san = uris[0]
        else:
            emails = san_ext.value.get_values_for_type(x509.RFC822Name)
            if emails:
                cert_san = emails[0]
    except x509.ExtensionNotFound:
        pass

    # Case-sensitive exact match per spec Section 8.2 step 9
    issuer = certificate_issuer(cert)
    error: str | None = None
    if cert_san != expected_signer.identity:
        error = (
            f"Signer mismatch: certificate has {cert_san!r}, "
            f"expected {expected_signer.identity!r}"
        )
    elif cert_san != sidecar_signer:
        error = (
            f"SAN mismatch: certificate has {cert_san!r}, "
            f"sidecar signer is {sidecar_signer!r}"
        )
    elif issuer != expected_signer.issuer:
        error = (
            f"Issuer mismatch: certificate has {issuer!r}, "
            f"expected {expected_signer.issuer!r}"
        )
    if error is not None:
        return (VerificationResult.IDENTITY_MISMATCH, {**meta, "error": error})

    # Verify EKU contains id-kp-codeSigning (OID 1.3.6.1.5.5.7.3.3)
    try:
        eku_ext = cert.extensions.get_extension_for_class(x509.ExtendedKeyUsage)
        if ExtendedKeyUsageOID.CODE_SIGNING not in eku_ext.value:
            return (
                VerificationResult.INVALID_CERT,
                {
                    **meta,
                    "error": (
                        "Certificate EKU does not include id-kp-codeSigning "
                        "(OID 1.3.6.1.5.5.7.3.3)"
                    ),
                },
            )
    except x509.ExtensionNotFound:
        _msg = "Certificate does not have an Extended Key Usage extension"
        return (
            VerificationResult.INVALID_CERT,
            {**meta, "error": _msg},
        )

    return None


def _is_email_signer(signer: str) -> bool:
    """Return True if the signer is an email address (not a URL)."""
    return "@" in signer and "://" not in signer


def _verify_skill_id_owner(
    skill_id: str,
    signer: str,
    meta: dict[str, Any],
) -> tuple[VerificationResult, dict[str, Any]] | None:
    """Verify skill_id owner matches signer owner per Section 8.2 step 11.

    Extracts {host}/{owner} from skill_id and {host}/{first-path-segment}
    from signer URL. Compares case-insensitively after percent-decoding
    the signer path to prevent %2F bypass.

    Email signers skip this check — there is no URL to extract an owner
    path from. The policy engine's ``signer`` rule handles email matching.

    Returns None if check passes. Returns SKILL_ID_MISMATCH tuple otherwise.
    """
    # Email signers cannot be owner-path checked (Section 8.3)
    if _is_email_signer(signer):
        return None

    # Extract owner from skill_id: "{host}/{owner}/{name}"
    id_parts = skill_id.split("/")
    if len(id_parts) < 2:
        return (
            VerificationResult.SKILL_ID_MISMATCH,
            {**meta, "error": f"skill_id {skill_id!r} has fewer than 2 segments"},
        )
    id_host = id_parts[0].lower()
    id_owner = id_parts[1].lower()

    # Extract owner from signer URL: "https://{host}/{first-path-segment}/..."
    try:
        parsed = urlparse(signer)
    except ValueError:
        return (
            VerificationResult.SKILL_ID_MISMATCH,
            {**meta, "error": f"Cannot parse signer URL: {signer!r}"},
        )

    signer_host = (parsed.hostname or "").lower()
    # Percent-decode path before splitting to prevent %2F bypass
    decoded_path = unquote(parsed.path).strip("/")
    path_segments = decoded_path.split("/") if decoded_path else []
    signer_owner = path_segments[0].lower() if path_segments else ""

    if id_host != signer_host or id_owner != signer_owner:
        return (
            VerificationResult.SKILL_ID_MISMATCH,
            {
                **meta,
                "error": (
                    f"Owner mismatch: skill_id owner is {id_host}/{id_owner}, "
                    f"signer owner is {signer_host}/{signer_owner}"
                ),
            },
        )

    return None
