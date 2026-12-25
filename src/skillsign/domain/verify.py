"""Verification checks per Section 8.2 of the SkillSign spec.

Success needs all of: an unchanged file, a valid signature, a signed entry
timestamp (SET) from Rekor over that signature, a Fulcio certificate chain that
is valid at the time the SET authenticates, and the trust that the caller
states: an expected signer and issuer, a policy, or both. No time that the
sidecar merely asserts is trusted.

What the trust root holds, and what Rekor answers in strict mode, are passed in.
"""

import base64
import datetime
import re
from collections.abc import Callable, Sequence
from dataclasses import dataclass, replace
from enum import Enum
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
)

from skillsign.domain.digest import (
    FileEntry,
    compare_entries,
    compute_skill_digest,
    escape_path,
)
from skillsign.domain.errors import SkillSignError
from skillsign.domain.exit_codes import EXIT_CLI_ERROR
from skillsign.domain.identity import ExpectedSigner
from skillsign.domain.log_entry import LogEntry, log_entry_from_sidecar, set_payload
from skillsign.domain.policy import Policy, decide
from skillsign.domain.sidecar import Sidecar
from skillsign.domain.skill_tree import RefusedEntry, SkillTree

_PEM_CERT_BEGIN = "-----BEGIN CERTIFICATE-----"
_PEM_CERT_END = "-----END CERTIFICATE-----"

# Fulcio certificate extensions that carry the OIDC issuer. The first is a DER
# UTF8String; the older second one holds the bare string.
_ISSUER_V2_OID = x509.ObjectIdentifier("1.3.6.1.4.1.57264.1.8")
_ISSUER_V1_OID = x509.ObjectIdentifier("1.3.6.1.4.1.57264.1.1")
_DER_UTF8_STRING = 0x0C

# Fulcio certificate extensions that say which repository and ref the signing
# run had, each a DER UTF8String. They are the caller's, where the SAN of a
# reusable workflow names the workflow's repository.
_SOURCE_REPOSITORY_URI_OID = x509.ObjectIdentifier("1.3.6.1.4.1.57264.1.12")
_SOURCE_REPOSITORY_REF_OID = x509.ObjectIdentifier("1.3.6.1.4.1.57264.1.14")
_GITHUB_REPOSITORY_URI = re.compile(
    r"https://github\.com/([A-Za-z0-9-]+/(?!\.\.?\Z)[A-Za-z0-9._-]+)"
)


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


def exit_code_for(result: VerificationResult, *, under_policy: bool = False) -> int:
    """Return the CLI exit code for a given VerificationResult.

    Under a policy an unsigned skill is one that the policy does not allow.
    """
    if under_policy and result is VerificationResult.UNSIGNED:
        return _EXIT_CODES[VerificationResult.POLICY_FAIL]
    return _EXIT_CODES[result]


@dataclass(frozen=True)
class Trust:
    """Whom the caller trusts: an expected signer, a policy, or both."""

    signer: ExpectedSigner | None
    policy: Policy | None

    def __post_init__(self) -> None:
        """Refuse to verify against no stated trust.

        Raises:
            SkillSignError: Neither is given.
        """
        if self.signer is None and self.policy is None:
            raise SkillSignError(
                "Cannot verify without stated trust: give an expected signer "
                "or a policy",
                exit_code=EXIT_CLI_ERROR,
            )


@dataclass(frozen=True)
class TrustRoot:
    """What verification takes from the trust root.

    ``fulcio_certs(signed_at)`` gives the certificates of the authorities valid
    at that time. ``check_set(log_id, payload, signature, signed_at)`` raises
    SkillSignError unless the Rekor key that the log ID names was valid then and
    verifies the signed entry timestamp. ``check_sct(cert, issuers)`` raises
    SkillSignError unless a CT log key of the root verifies the certificate's SCT.
    """

    fulcio_certs: Callable[[datetime.datetime], Sequence[x509.Certificate]]
    check_set: Callable[[str, bytes, bytes, datetime.datetime], None]
    check_sct: Callable[[x509.Certificate, list[x509.Certificate]], None]


@dataclass(frozen=True)
class Details:
    """What a result says about the skill it judged, as far as it is known.

    ``error_lines`` holds the lines of an error that is more than one line, and
    ``warnings`` what the caller should know whatever the result.
    """

    signer: str | None = None
    issuer: str | None = None
    skill_id: str | None = None
    skill_version: str | None = None
    error: str | None = None
    error_lines: tuple[str, ...] | None = None
    warnings: tuple[str, ...] | None = None


@dataclass(frozen=True)
class Outcome:
    """The result of verifying one skill, and what it says about it."""

    result: VerificationResult
    details: Details = Details()


@dataclass(frozen=True)
class CertificateSource:
    """The repository (``owner/name``) and ref that a certificate records.

    Each is None where the certificate records nothing that can be used.
    """

    repository: str | None = None
    ref: str | None = None


@dataclass(frozen=True)
class _Authenticated:
    """The log entry, issuer and source of a signature that passed."""

    entry: LogEntry
    issuer: str | None
    source: CertificateSource


@dataclass(frozen=True)
class Judgement:
    """How far the checks of one skill got.

    ``entry`` is the authenticated log entry when every check so far passed, and
    None when the outcome is a failure. ``warnings`` are what the caller logs, as
    a format string and its arguments. ``source`` is what the certificate records
    of the run that signed, once every check has passed.
    """

    outcome: Outcome
    entry: LogEntry | None = None
    warnings: tuple[tuple[str, object], ...] = ()
    source: CertificateSource = CertificateSource()


def _verify_cert_chain(
    cert: x509.Certificate,
    details: Details,
    sidecar: Sidecar,
    *,
    root: TrustRoot,
    signed_at: datetime.datetime,
) -> tuple[Outcome | None, list[tuple[str, object]]]:
    """Verify the leaf certificate chains to the Sigstore Fulcio root (step 8).

    Validates the certificate, and its chain to the Fulcio CA certificates of
    the trust root, at signed_at. The caller must pass a time that the signed
    entry timestamp has authenticated. The certificate's SCT must verify, with
    its issuer taken from the chain that was validated.

    Returns the failure, an INVALID_CERT tuple on any chain validation error or
    None if the chain is valid, and the warnings to log.
    """
    warnings: list[tuple[str, object]] = []
    not_before = cert.not_valid_before_utc
    not_after = cert.not_valid_after_utc
    if not _is_timestamp_in_window(signed_at, not_before, not_after):
        failure = Outcome(
            VerificationResult.INVALID_CERT,
            replace(
                details,
                error=(
                    f"Rekor timestamp {signed_at.isoformat()} is outside "
                    f"certificate validity window "
                    f"[{not_before.isoformat()}, {not_after.isoformat()}]"
                ),
            ),
        )
        return failure, warnings

    try:
        fulcio_certs = root.fulcio_certs(signed_at)
    except Exception as e:
        failure = Outcome(
            VerificationResult.INVALID_CERT,
            replace(details, error=f"Cannot retrieve Fulcio certs from TUF root: {e}"),
        )
        return failure, warnings

    try:
        # Build OpenSSL store with Fulcio CA certs
        store = X509Store()
        for fulcio_cert in fulcio_certs:
            store.add_cert(X509.from_cryptography(fulcio_cert))

        store.set_time(signed_at)

        # Build intermediate cert list from sidecar certificate_chain (B7 fix)
        extra_certs: list[X509] = []
        if chain_pem := sidecar.certificate_chain:
            try:
                for pem_block in _split_pem_certs(chain_pem):
                    intermediate = x509.load_pem_x509_certificate(pem_block.encode())
                    extra_certs.append(X509.from_cryptography(intermediate))
            except Exception as e:
                warnings.append(("Cannot parse certificate_chain from sidecar: %s", e))

        cert_ossl = X509.from_cryptography(cert)
        store_ctx = X509StoreContext(store, cert_ossl, extra_certs or None)
        chain = store_ctx.get_verified_chain()
    except Exception as e:
        failure = Outcome(
            VerificationResult.INVALID_CERT,
            replace(
                details,
                error=(
                    f"Certificate chain validation failed against Sigstore "
                    f"Fulcio root: {e}"
                ),
            ),
        )
        return failure, warnings

    try:
        root.check_sct(cert, [issuer.to_cryptography() for issuer in chain[1:]])
    except Exception as e:
        failure = Outcome(
            VerificationResult.INVALID_CERT, replace(details, error=str(e))
        )
        return failure, warnings

    return None, warnings


def _is_timestamp_in_window(
    ts: datetime.datetime,
    not_before: datetime.datetime,
    not_after: datetime.datetime,
) -> bool:
    """Return True if timestamp falls within [not_before, not_after]."""
    return not_before <= ts <= not_after


def _moment(entry: LogEntry) -> datetime.datetime:
    """Return the integrated time of a log entry."""
    return datetime.datetime.fromtimestamp(entry.integrated_time, tz=datetime.UTC)


def _verify_signed_timestamp(
    sidecar: Sidecar,
    root: TrustRoot | None,
    details: Details,
) -> LogEntry | Outcome:
    """Authenticate the sidecar's log entry with its SET (step 7).

    Returns the authenticated log entry, or an INVALID_CERT failure tuple.
    """
    if root is None:
        return Outcome(
            VerificationResult.INVALID_CERT,
            replace(details, error="Cannot verify: Sigstore trust root unavailable"),
        )
    try:
        entry = log_entry_from_sidecar(sidecar)
        root.check_set(
            entry.log_id,
            set_payload(entry),
            base64.b64decode(sidecar.rekor_set),
            _moment(entry),
        )
    except Exception as e:
        return Outcome(VerificationResult.INVALID_CERT, replace(details, error=str(e)))
    return entry


def _warned(details: Details, warning: str) -> Details:
    """Return the details with one more warning."""
    return replace(details, warnings=(*(details.warnings or ()), warning))


def warn_offline(outcome: Outcome) -> Outcome:
    """Return the outcome of an offline run, saying what it did not check."""
    warning = "offline: the cached trust data was not checked"
    return replace(outcome, details=_warned(outcome.details, warning))


def judge_rekor_entry(different: Sequence[str], details: Details) -> Outcome | None:
    """Require Rekor's entry to match the one rebuilt (spec step 10).

    ``different`` names the fields of the fetched entry that do not match.

    Returns None on success. Returns a failure tuple on any mismatch.
    """
    if different:
        return Outcome(
            VerificationResult.INVALID_CERT,
            replace(
                details,
                error=(
                    "Rekor entry does not match this signature: "
                    f"{', '.join(different)} differs"
                ),
            ),
        )
    return None


def rekor_unavailable(error: Exception, details: Details) -> Outcome:
    """Return the failure for a Rekor entry that could not be fetched or read."""
    return Outcome(
        VerificationResult.INVALID_CERT,
        replace(details, error=f"Rekor strict verification failed: {error}"),
    )


def _authenticate(
    signed: Sequence[FileEntry],
    sidecar: Sidecar,
    cert: x509.Certificate | None,
    root: TrustRoot | None,
    trust: Trust,
    details: Details,
) -> tuple[_Authenticated | Outcome, list[tuple[str, object]]]:
    """Require the signer to have signed this file list (steps 4-9).

    The list must produce the sidecar's digest, and the signature, signed entry
    timestamp, certificate chain and signer checks must pass over that digest.

    Returns the authenticated log entry with the certificate's issuer and source,
    or a failure tuple, and the warnings.
    """
    # Step 4: Compute digest
    digest_bytes = compute_skill_digest(signed, sidecar.skill_id, sidecar.skill_version)

    # Step 5: Compare the digest against the sidecar
    expected_digest = f"sha256:{digest_bytes.hex()}"
    if expected_digest != sidecar.digest:
        return Outcome(
            VerificationResult.TAMPERED,
            replace(
                details,
                error=(
                    f"Digest mismatch: computed {expected_digest!r}, "
                    f"sidecar has {sidecar.digest!r}"
                ),
            ),
        ), []

    # Step 6: Verify ECDSA signature against the certificate's public key.
    if cert is None:
        try:
            cert = x509.load_pem_x509_certificate(sidecar.certificate.encode())
        except Exception as e:
            return Outcome(
                VerificationResult.INVALID_CERT,
                replace(details, error=f"Cannot parse certificate PEM: {e}"),
            ), []

    public_key = cert.public_key()

    if not isinstance(public_key, EllipticCurvePublicKey):
        return Outcome(
            VerificationResult.INVALID_CERT,
            replace(details, error="Certificate key is not ECDSA"),
        ), []
    if not isinstance(public_key.curve, SECP256R1):
        return Outcome(
            VerificationResult.INVALID_CERT,
            replace(
                details,
                error=(f"Certificate key uses {public_key.curve.name}, expected P-256"),
            ),
        ), []

    sig_bytes = base64.b64decode(sidecar.signature)

    try:
        public_key.verify(sig_bytes, digest_bytes, ECDSA(Prehashed(SHA256())))
    except InvalidSignature:
        return Outcome(
            VerificationResult.TAMPERED,
            replace(details, error="ECDSA signature verification failed"),
        ), []
    except Exception as e:
        return Outcome(
            VerificationResult.INVALID_CERT,
            replace(details, error=f"Signature verification error: {e}"),
        ), []

    # Step 7: Authenticate the signing time before anything relies on it.
    entry = _verify_signed_timestamp(sidecar, root, details)
    if not isinstance(entry, LogEntry):
        return entry, []
    assert root is not None  # a log entry is only authenticated against one
    signed_at = _moment(entry)

    # Step 8: Verify certificate chain at that time.
    chain_result, warnings = _verify_cert_chain(
        cert, details, sidecar, root=root, signed_at=signed_at
    )
    if chain_result is not None:
        return chain_result, warnings

    # Step 9: Verify SAN, issuer and EKU
    san_result = _verify_san_and_eku(cert, sidecar.signer, trust.signer, details)
    if san_result is not None:
        return san_result, warnings

    authenticated = _Authenticated(
        entry, certificate_issuer(cert), certificate_source(cert)
    )
    return authenticated, warnings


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


def judge(
    tree: SkillTree,
    sidecar: Sidecar,
    cert: x509.Certificate | None,
    root: TrustRoot | None,
    trust: Trust,
) -> Judgement:
    """Judge a skill up to the authenticated log entry (steps 4-9 of 8.2).

    tree: what the walk of the skill directory found (step 3 output)
    sidecar: validated sidecar dict from parse_sidecar()
    cert: parsed leaf certificate, or None to parse from sidecar.certificate
    root: what the trust root holds, or None if it is unavailable
    trust: whom the caller trusts
    """
    details = sidecar_details(sidecar)
    signed = sidecar.files
    differs = bool(tree.refused) or tree.entries != signed

    # The sidecar's list names files only once it is shown to be the signed one
    listed = signed if differs else tree.entries
    found_entry, found = _authenticate(listed, sidecar, cert, root, trust, details)
    warnings = tuple(found)
    if differs:
        if not isinstance(found_entry, _Authenticated):
            unnamed = Outcome(
                VerificationResult.TAMPERED,
                replace(
                    details,
                    error=(
                        "Mismatch: the skill differs from its sidecar. The signed "
                        "file list cannot be authenticated, so the changed files "
                        "cannot be named"
                    ),
                ),
            )
            return Judgement(unnamed, warnings=warnings)
        lines = (
            "Mismatch: the skill differs from the signed file list:",
            *(
                f"  {line}"
                for line in _difference_lines(signed, tree.entries, tree.refused)
            ),
        )
        named = replace(details, error="\n".join(lines), error_lines=lines)
        return Judgement(Outcome(VerificationResult.TAMPERED, named), warnings=warnings)
    if not isinstance(found_entry, _Authenticated):
        return Judgement(found_entry, warnings=warnings)
    details = replace(details, issuer=found_entry.issuer)
    verified = Outcome(VerificationResult.VERIFIED, details)
    return Judgement(verified, found_entry.entry, warnings, found_entry.source)


def judge_owner(
    sidecar: Sidecar, details: Details, *, require_match: bool = True
) -> Outcome:
    """Return the result of an authenticated skill (step 11 of 8.2).

    Without ``require_match`` an owner mismatch is a warning, not a failure.
    """
    # Step 11: SKILL_ID_MISMATCH owner-path check.
    id_mismatch = _verify_skill_id_owner(sidecar.skill_id, sidecar.signer, details)
    if id_mismatch is not None:
        if require_match:
            return id_mismatch
        warning = (
            f"{id_mismatch.details.error} (allowed by require_signer_id_match: false)"
        )
        details = _warned(details, warning)

    return Outcome(VerificationResult.VERIFIED, details)


def judge_policy(
    policy: Policy,
    sidecar: Sidecar,
    entry: LogEntry,
    details: Details,
    *,
    source: CertificateSource,
    now: datetime.datetime,
    check_age: bool,
) -> Outcome:
    """Apply the policy to a skill that passed every other check (step 12).

    ``entry`` is the authenticated log entry and ``details`` hold the issuer of
    the certificate, whose identity step 9 showed to be the sidecar's signer.
    ``source`` is what that certificate records of the signing run.
    """
    decision = decide(
        policy,
        signer=sidecar.signer,
        issuer=details.issuer or "",
        skill_id=sidecar.skill_id,
        signed_at=datetime.datetime.fromtimestamp(
            entry.integrated_time, tz=datetime.UTC
        ),
        now=now,
        check_age=check_age,
        source_repository=source.repository,
        source_ref=source.ref,
    )
    if decision.age_skipped:
        warning = f"the max_age_days of policy rule {decision.rule} was not checked"
        details = _warned(details, warning)
    if decision.allowed:
        return Outcome(VerificationResult.VERIFIED, details)
    reason = (
        "no rule matched this signature"
        if decision.rule is None
        else f"rule {decision.rule} denies this signature"
    )
    return Outcome(
        VerificationResult.POLICY_FAIL, replace(details, error=f"Policy: {reason}")
    )


def sidecar_details(sidecar: Sidecar) -> Details:
    """Return what a result says about the sidecar it judged."""
    return Details(
        signer=sidecar.signer,
        skill_id=sidecar.skill_id,
        skill_version=sidecar.skill_version,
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


def certificate_source(cert: x509.Certificate) -> CertificateSource:
    """Return the source repository and ref a Fulcio certificate records.

    They come from their own extensions, never from the SAN. The repository
    counts only for a URI that is exactly ``https://github.com/<owner>/<name>``.
    """
    uri = _extension_text(cert, _SOURCE_REPOSITORY_URI_OID)
    found = None if uri is None else _GITHUB_REPOSITORY_URI.fullmatch(uri)
    return CertificateSource(
        repository=None if found is None else found[1],
        ref=_extension_text(cert, _SOURCE_REPOSITORY_REF_OID),
    )


def _extension_text(cert: x509.Certificate, oid: x509.ObjectIdentifier) -> str | None:
    """Return the text of a DER UTF8String extension, or None without one."""
    try:
        value = cert.extensions.get_extension_for_oid(oid).value
        if not isinstance(value, x509.UnrecognizedExtension):
            return None
        content = _der_utf8_content(value.value)
        return None if content is None else content.decode("utf-8")
    except x509.ExtensionNotFound, UnicodeDecodeError:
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
    expected: ExpectedSigner | None,
    details: Details,
) -> Outcome | None:
    """Verify the certificate SAN, issuer and EKU per Section 8.2 step 9.

    Extracts the SAN from the certificate, trying URI first, then email.
    It must equal the sidecar's signer. With an expected signer it must also equal
    that identity, and the certificate's issuer the expected issuer (all
    case-sensitive exact matches).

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
    if expected is not None and cert_san != expected.identity:
        error = (
            f"Signer mismatch: certificate has {cert_san!r}, "
            f"expected {expected.identity!r}"
        )
    elif cert_san != sidecar_signer:
        error = (
            f"SAN mismatch: certificate has {cert_san!r}, "
            f"sidecar signer is {sidecar_signer!r}"
        )
    elif expected is not None and issuer != expected.issuer:
        error = (
            f"Issuer mismatch: certificate has {issuer!r}, expected {expected.issuer!r}"
        )
    if error is not None:
        return Outcome(
            VerificationResult.IDENTITY_MISMATCH, replace(details, error=error)
        )

    # Verify EKU contains id-kp-codeSigning (OID 1.3.6.1.5.5.7.3.3)
    try:
        eku_ext = cert.extensions.get_extension_for_class(x509.ExtendedKeyUsage)
        if ExtendedKeyUsageOID.CODE_SIGNING not in eku_ext.value:
            return Outcome(
                VerificationResult.INVALID_CERT,
                replace(
                    details,
                    error=(
                        "Certificate EKU does not include id-kp-codeSigning "
                        "(OID 1.3.6.1.5.5.7.3.3)"
                    ),
                ),
            )
    except x509.ExtensionNotFound:
        _msg = "Certificate does not have an Extended Key Usage extension"
        return Outcome(VerificationResult.INVALID_CERT, replace(details, error=_msg))

    return None


def _is_email_signer(signer: str) -> bool:
    """Return True if the signer is an email address (not a URL)."""
    return "@" in signer and "://" not in signer


def _verify_skill_id_owner(
    skill_id: str,
    signer: str,
    details: Details,
) -> Outcome | None:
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
        return Outcome(
            VerificationResult.SKILL_ID_MISMATCH,
            replace(details, error=f"skill_id {skill_id!r} has fewer than 2 segments"),
        )
    id_host = id_parts[0].lower()
    id_owner = id_parts[1].lower()

    # Extract owner from signer URL: "https://{host}/{first-path-segment}/..."
    try:
        parsed = urlparse(signer)
    except ValueError:
        return Outcome(
            VerificationResult.SKILL_ID_MISMATCH,
            replace(details, error=f"Cannot parse signer URL: {signer!r}"),
        )

    signer_host = (parsed.hostname or "").lower()
    # Percent-decode path before splitting to prevent %2F bypass
    decoded_path = unquote(parsed.path).strip("/")
    path_segments = decoded_path.split("/") if decoded_path else []
    signer_owner = path_segments[0].lower() if path_segments else ""

    if id_host != signer_host or id_owner != signer_owner:
        return Outcome(
            VerificationResult.SKILL_ID_MISMATCH,
            replace(
                details,
                error=(
                    f"Owner mismatch: skill_id owner is {id_host}/{id_owner}, "
                    f"signer owner is {signer_host}/{signer_owner}"
                ),
            ),
        )

    return None
