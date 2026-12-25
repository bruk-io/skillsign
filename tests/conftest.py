"""Shared test fixtures for SkillSign test suite.

Consolidates duplicated helpers: certificate creation, mock bundle
construction, and skill directory setup.
"""

import base64
from datetime import UTC, datetime, timedelta
from pathlib import Path
from unittest.mock import MagicMock

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.ec import ECDSA
from cryptography.hazmat.primitives.asymmetric.utils import Prehashed
from cryptography.hazmat.primitives.hashes import SHA256
from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID
from sigstore._internal.trust import Keyring, KeyringPurpose, RekorKeyring
from sigstore_models.common import v1 as common_v1

from skillsign.canonical import canonicalize
from skillsign.digest import compute_digest
from skillsign.log_entry import log_entry_from_sidecar, set_payload

SIGNER_URL = "https://github.com/test-org/repo"
SIGNER_EMAIL = "testuser@gmail.com"
ISSUER = "https://github.com/login/oauth"
SKILL_ID = "github.com/test-org/my-skill"
SKILL_VERSION = "1.0.0"

ISSUER_V2_OID = x509.ObjectIdentifier("1.3.6.1.4.1.57264.1.8")
ISSUER_V1_OID = x509.ObjectIdentifier("1.3.6.1.4.1.57264.1.1")


def now_timestamp(offset: timedelta = timedelta()) -> str:
    """Return the current UTC time, shifted, in the sidecar's format."""
    return (datetime.now(UTC) + offset).strftime("%Y-%m-%dT%H:%M:%SZ")


# ---------------------------------------------------------------------------
# Test trust root: a certificate authority and a Rekor key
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
        .sign(key, hashes.SHA256())
    )
    return cert, key


TEST_CA_CERT, TEST_CA_KEY = make_ca()
TEST_REKOR_KEY = ec.generate_private_key(ec.SECP256R1())
_REKOR_DER = TEST_REKOR_KEY.public_key().public_bytes(
    serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo
)
_digest = hashes.Hash(hashes.SHA256())
_digest.update(_REKOR_DER)
TEST_LOG_ID = _digest.finalize().hex()


class FakeTrustedRoot:
    """A trust root holding the test CA and the test Rekor key."""

    def __init__(self, ca_cert: x509.Certificate = TEST_CA_CERT) -> None:
        self.ca_cert = ca_cert

    def get_fulcio_certs(self) -> list[x509.Certificate]:
        return [self.ca_cert]

    def rekor_keyring(self, purpose: KeyringPurpose) -> RekorKeyring:
        public_key = common_v1.PublicKey(
            raw_bytes=base64.b64encode(_REKOR_DER),
            key_details=common_v1.PublicKeyDetails.PKIX_ECDSA_P256_SHA_256,
        )
        return RekorKeyring(Keyring([public_key]))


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
) -> tuple[x509.Certificate, ec.EllipticCurvePrivateKey]:
    """Create a P-256 test certificate issued by the test CA.

    Returns (cert, private_key). Supports both URI and email SANs, optional
    code signing EKU, an optional OIDC issuer extension and validity window.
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
    cert = builder.sign(TEST_CA_KEY, hashes.SHA256())
    return cert, key


def make_signed_sidecar(
    skill_content: bytes,
    *,
    skill_id: str = SKILL_ID,
    skill_version: str = SKILL_VERSION,
    signer: str = SIGNER_URL,
    override_signer_in_sidecar: str | None = None,
    corrupt_signature: bool = False,
    rekor_timestamp: str | None = None,
    **cert_kwargs: object,
) -> tuple[dict, ec.EllipticCurvePrivateKey, x509.Certificate]:
    """Build a sidecar dict whose SET the test Rekor key signed. No I/O."""
    is_email = "://" not in signer
    cert, key = make_test_cert(
        san_uri=None if is_email else signer,
        san_email=signer if is_email else None,
        **cert_kwargs,
    )
    digest_bytes = compute_digest(canonicalize(skill_content), skill_id, skill_version)
    if corrupt_signature:
        sig_bytes = b"\x00" * 64
    else:
        sig_bytes = key.sign(digest_bytes, ECDSA(Prehashed(SHA256())))

    sidecar = {
        "version": 1,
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
    }
    sidecar["rekor_set"] = sign_set(sidecar)
    return sidecar, key, cert


# ---------------------------------------------------------------------------
# Mock Sigstore bundle
# ---------------------------------------------------------------------------


def make_mock_bundle(
    cert: x509.Certificate,
    key: ec.EllipticCurvePrivateKey | None = None,
    digest_bytes: bytes | None = None,
) -> MagicMock:
    """Create a mock Sigstore Bundle with realistic fields.

    If key and digest_bytes are provided, a real ECDSA signature is created.
    Otherwise, a fake signature is used.
    """
    bundle = MagicMock()
    bundle.signing_certificate = cert

    if key is not None and digest_bytes is not None:
        bundle.signature = key.sign(digest_bytes, ECDSA(Prehashed(SHA256())))
    else:
        bundle.signature = (
            b"\x30\x44\x02\x20" + b"\xab" * 32 + b"\x02\x20" + b"\xcd" * 32
        )

    # Mock log entry
    log_entry = MagicMock()
    inner = MagicMock()
    inner.log_id.key_id = b"\xaa" * 32
    inner.integrated_time = int(datetime.now(UTC).timestamp())
    inner.inclusion_promise.signed_entry_timestamp = b"mock-set-data"
    log_entry._inner = inner
    bundle.log_entry = log_entry

    # Mock verification material (no chain)
    vm = MagicMock()
    vm.certificate.raw_bytes = cert.public_bytes(serialization.Encoding.DER)
    vm.x509_certificate_chain = None
    bundle._inner = MagicMock()
    bundle._inner.verification_material = vm

    return bundle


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
    lines.append(f"signature: {sidecar['signature']}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# Signing infra patches
# ---------------------------------------------------------------------------


def patch_signing_infra(mock_bundle: MagicMock) -> tuple:
    """Return patches for the signing infra (OIDC, Fulcio context, Rekor).

    Returns (patch_oidc, patch_fulcio, patch_rekor, mock_signer).
    """
    from unittest.mock import patch

    mock_signer = MagicMock()
    mock_ctx = MagicMock()
    mock_ctx.signer.return_value.__enter__ = MagicMock(return_value=mock_signer)
    mock_ctx.signer.return_value.__exit__ = MagicMock(return_value=False)

    return (
        patch("skillsign.signing.get_identity_token", return_value=MagicMock()),
        patch(
            "skillsign.signing.create_signing_context",
            return_value=(MagicMock(), mock_ctx),
        ),
        patch("skillsign.signing.sign_and_log", return_value=mock_bundle),
        mock_signer,
    )
