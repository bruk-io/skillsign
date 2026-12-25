"""Shared test fixtures for SkillSign test suite.

Consolidates duplicated helpers: certificate creation and skill directory
setup.
"""

import base64
import hashlib
import json
from collections.abc import Sequence
from datetime import UTC, datetime, timedelta
from pathlib import Path

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.ec import ECDSA
from cryptography.hazmat.primitives.asymmetric.utils import Prehashed
from cryptography.hazmat.primitives.hashes import SHA256
from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID
from sigstore.models import TrustedRoot

from skillsign.domain.digest import FileEntry, compute_skill_digest
from skillsign.domain.log_entry import set_payload
from tests.adapters import log_entry_from_sidecar
from tests.sigstore_material import log_id, public_der, trusted_root, with_sct

SIGNER_URL = "https://github.com/test-org/repo"
SIGNER_EMAIL = "testuser@gmail.com"
ISSUER = "https://github.com/login/oauth"
SKILL_ID = "github.com/test-org/my-skill"
SKILL_VERSION = "1.0.0"

ISSUER_V2_OID = x509.ObjectIdentifier("1.3.6.1.4.1.57264.1.8")
ISSUER_V1_OID = x509.ObjectIdentifier("1.3.6.1.4.1.57264.1.1")
SOURCE_REPOSITORY_URI_OID = x509.ObjectIdentifier("1.3.6.1.4.1.57264.1.12")
SOURCE_REPOSITORY_REF_OID = x509.ObjectIdentifier("1.3.6.1.4.1.57264.1.14")


def now_timestamp(offset: timedelta = timedelta()) -> str:
    """Return the current UTC time, shifted, in the sidecar's format."""
    return (datetime.now(UTC) + offset).strftime("%Y-%m-%dT%H:%M:%SZ")


# ---------------------------------------------------------------------------
# Test trust root: a certificate authority, a Rekor key and a CT key
# ---------------------------------------------------------------------------


def make_ca() -> tuple[x509.Certificate, ec.EllipticCurvePrivateKey]:
    """Create a self-signed CA that stands in for Fulcio."""
    key = ec.generate_private_key(ec.SECP256R1())
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "Test Fulcio CA")])
    cert = (
        x509.CertificateBuilder()
        .subject_name(name)
        .issuer_name(name)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(datetime.now(UTC) - timedelta(days=3650))
        .not_valid_after(datetime.now(UTC) + timedelta(days=3650))
        .add_extension(x509.BasicConstraints(ca=True, path_length=None), critical=True)
        .add_extension(
            x509.KeyUsage(
                digital_signature=False,
                content_commitment=False,
                key_encipherment=False,
                data_encipherment=False,
                key_agreement=False,
                key_cert_sign=True,
                crl_sign=True,
                encipher_only=False,
                decipher_only=False,
            ),
            critical=True,
        )
        .sign(key, hashes.SHA256())
    )
    return cert, key


TEST_CA_CERT, TEST_CA_KEY = make_ca()
TEST_REKOR_KEY = ec.generate_private_key(ec.SECP256R1())
TEST_CT_KEY = ec.generate_private_key(ec.SECP256R1())
_REKOR_DER = public_der(TEST_REKOR_KEY.public_key())
TEST_LOG_ID = log_id(_REKOR_DER).hex()

_SINCE_ALWAYS = {"start": "2000-01-01T00:00:00Z"}


def make_trust_root(ca_cert: x509.Certificate = TEST_CA_CERT) -> TrustedRoot:
    """Return a trust root of one CA, the test Rekor key and the test CT key."""
    return trusted_root(
        authorities=[([ca_cert], _SINCE_ALWAYS)],
        rekor_keys=[(_REKOR_DER, _SINCE_ALWAYS)],
        ct_keys=[(public_der(TEST_CT_KEY.public_key()), _SINCE_ALWAYS)],
    )


def sign_set(sidecar: dict) -> str:
    """Sign the sidecar's log entry with the test Rekor key, as Rekor would."""
    payload = set_payload(log_entry_from_sidecar(sidecar))
    signature = TEST_REKOR_KEY.sign(payload, ECDSA(SHA256()))
    return base64.b64encode(signature).decode()


# ---------------------------------------------------------------------------
# Certificate creation
# ---------------------------------------------------------------------------


def make_test_cert(
    san_uri: str | None = "https://github.com/test-user",
    san_email: str | None = None,
    *,
    include_code_signing_eku: bool = True,
    key: ec.EllipticCurvePrivateKey | None = None,
    issuer: str | None = ISSUER,
    issuer_oid: x509.ObjectIdentifier = ISSUER_V2_OID,
    not_before: datetime | None = None,
    not_after: datetime | None = None,
    source_repository_uri: str | None = None,
    source_ref: str | None = None,
    ct_key: ec.EllipticCurvePrivateKey | None = TEST_CT_KEY,
) -> tuple[x509.Certificate, ec.EllipticCurvePrivateKey]:
    """Create a P-256 test certificate issued by the test CA.

    Returns (cert, private_key). Supports both URI and email SANs, optional
    code signing EKU, an optional OIDC issuer extension and validity window, and
    the extensions for the source repository and ref. It carries an SCT signed
    with ct_key, or none when that is None.
    """
    if key is None:
        key = ec.generate_private_key(ec.SECP256R1())

    subject = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "SkillSign Test")])
    san_names: list[x509.GeneralName] = []
    if san_uri:
        san_names.append(x509.UniformResourceIdentifier(san_uri))
    if san_email:
        san_names.append(x509.RFC822Name(san_email))

    builder = (
        x509.CertificateBuilder()
        .subject_name(subject)
        .issuer_name(TEST_CA_CERT.subject)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(not_before or datetime.now(UTC) - timedelta(hours=1))
        .not_valid_after(not_after or datetime.now(UTC) + timedelta(hours=1))
        .add_extension(
            x509.AuthorityKeyIdentifier.from_issuer_public_key(
                TEST_CA_KEY.public_key()
            ),
            critical=False,
        )
    )
    if san_names:
        builder = builder.add_extension(
            x509.SubjectAlternativeName(san_names),
            critical=False,
        )
    if include_code_signing_eku:
        builder = builder.add_extension(
            x509.ExtendedKeyUsage([ExtendedKeyUsageOID.CODE_SIGNING]),
            critical=False,
        )
    if issuer is not None:
        value = issuer.encode()
        if issuer_oid == ISSUER_V2_OID:
            value = bytes([0x0C, len(value)]) + value
        builder = builder.add_extension(
            x509.UnrecognizedExtension(issuer_oid, value), critical=False
        )
    for oid, text in (
        (SOURCE_REPOSITORY_URI_OID, source_repository_uri),
        (SOURCE_REPOSITORY_REF_OID, source_ref),
    ):
        if text is not None:
            value = bytes([0x0C, len(text.encode())]) + text.encode()
            builder = builder.add_extension(
                x509.UnrecognizedExtension(oid, value), critical=False
            )
    cert = builder.sign(TEST_CA_KEY, hashes.SHA256())
    if ct_key is not None:
        cert = with_sct(cert, TEST_CA_KEY, ct_key)
    return cert, key


def file_entry(path: str, content: bytes, *, executable: bool = False) -> FileEntry:
    """Return the manifest entry of a file with this content."""
    return FileEntry(path, hashlib.sha256(content).hexdigest(), executable)


def make_signed_sidecar(
    signed: bytes | Sequence[FileEntry],
    *,
    skill_id: str = SKILL_ID,
    skill_version: str = SKILL_VERSION,
    signer: str = SIGNER_URL,
    override_signer_in_sidecar: str | None = None,
    corrupt_signature: bool = False,
    rekor_timestamp: str | None = None,
    **cert_kwargs: object,
) -> tuple[dict, ec.EllipticCurvePrivateKey, x509.Certificate]:
    """Build a sidecar dict whose SET the test Rekor key signed. No I/O.

    ``signed`` is the list of files, or the content of a SKILL.md on its own.
    """
    entries = (
        (file_entry("SKILL.md", signed),)
        if isinstance(signed, bytes)
        else tuple(sorted(signed, key=lambda entry: entry.path))
    )
    is_email = "://" not in signer
    cert, key = make_test_cert(
        san_uri=None if is_email else signer,
        san_email=signer if is_email else None,
        **cert_kwargs,
    )
    digest_bytes = compute_skill_digest(entries, skill_id, skill_version)
    if corrupt_signature:
        sig_bytes = b"\x00" * 64
    else:
        sig_bytes = key.sign(digest_bytes, ECDSA(Prehashed(SHA256())))

    sidecar = {
        "version": 2,
        "skill_id": skill_id,
        "skill_version": skill_version,
        "signer": override_signer_in_sidecar or signer,
        "timestamp": "2026-01-01T00:00:00Z",
        "digest": f"sha256:{digest_bytes.hex()}",
        "rekor_log_id": TEST_LOG_ID,
        "rekor_log_index": 12345,
        "rekor_timestamp": rekor_timestamp or now_timestamp(),
        "certificate": cert.public_bytes(serialization.Encoding.PEM).decode(),
        "signature": base64.b64encode(sig_bytes).decode(),
        "files": entries,
    }
    sidecar["rekor_set"] = sign_set(sidecar)
    return sidecar, key, cert


# ---------------------------------------------------------------------------
# Skill directory setup
# ---------------------------------------------------------------------------

_DEFAULT_SKILL_CONTENT = "# Test Skill\n\nDo something useful.\n"
_DEFAULT_SKILL_ID = "github.com/test-org/test-skill"
_DEFAULT_SKILL_VERSION = "1.0.0"


def setup_skill_dir(
    tmp_path: Path,
    *,
    skill_content: str = _DEFAULT_SKILL_CONTENT,
    skill_id: str = _DEFAULT_SKILL_ID,
    skill_version: str = _DEFAULT_SKILL_VERSION,
    create_sidecar: bool = False,
) -> tuple[Path, str, str]:
    """Create a skill directory with manifest and SKILL.md.

    Returns (skill_file_path, skill_id, skill_version).
    """
    skill_file = tmp_path / "SKILL.md"
    skill_file.write_text(skill_content)

    manifest = tmp_path / "skillsign.yaml"
    manifest.write_text(f"skill_id: {skill_id}\nskill_version: {skill_version}\n")

    if create_sidecar:
        sidecar = tmp_path / "SKILL.md.skillsign"
        sidecar.write_text("version: 1\n")

    return skill_file, skill_id, skill_version


# ---------------------------------------------------------------------------
# Sidecar YAML writer (for test setup — writes raw dict to .skillsign file)
# ---------------------------------------------------------------------------


def write_sidecar_yaml(sidecar: dict, path: Path) -> None:
    """Write sidecar dict to a .skillsign YAML file in canonical order."""
    lines: list[str] = [
        f"version: {sidecar['version']}",
        f"skill_id: {sidecar['skill_id']}",
        f"skill_version: {sidecar['skill_version']}",
        f"signer: {sidecar['signer']}",
        f"timestamp: {sidecar['timestamp']}",
        f"digest: {sidecar['digest']}",
        f"rekor_log_id: {sidecar['rekor_log_id']}",
        f"rekor_log_index: {sidecar['rekor_log_index']}",
        f"rekor_timestamp: {sidecar['rekor_timestamp']}",
        f"rekor_set: {sidecar['rekor_set']}",
        "certificate: |",
    ]
    for cert_line in sidecar["certificate"].splitlines():
        lines.append(f"  {cert_line}")
    if chain := sidecar.get("certificate_chain"):
        lines.append("certificate_chain: |")
        lines.extend(f"  {line}" for line in chain.splitlines())
    lines.append(f"signature: {sidecar['signature']}")
    lines.append("files:")
    for entry in sidecar["files"]:
        lines.append(f"  - path: {json.dumps(entry.path, ensure_ascii=False)}")
        lines.append(f"    sha256: {entry.sha256}")
        lines.append(f"    executable: {str(entry.executable).lower()}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
