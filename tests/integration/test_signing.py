"""Integration tests for signing engine (Section 7.2.1)."""

import base64
import contextlib
import hashlib
import json
import os
import socket
from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from unittest.mock import MagicMock, patch

import pytest
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import NameOID
from sigstore.models import ClientTrustConfig

from skillsign.domain import skill_tree
from skillsign.domain.errors import SkillSignError
from skillsign.domain.manifest import Manifest
from skillsign.domain.signing import SignedEntry, assemble_sidecar
from skillsign.infra.signer import read_bundle
from tests.adapters import fields as typed_fields
from tests.adapters import sign_skill
from tests.integration.conftest import make_skill, sign_to_disk


def _make_test_cert(
    san_uri: str | None = "https://github.com/test-user",
    san_email: str | None = None,
) -> x509.Certificate:
    """Create a self-signed test certificate with a SAN URI or email."""
    key = ec.generate_private_key(ec.SECP256R1())
    subject = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "test")])
    san_names: list[x509.GeneralName] = []
    if san_uri:
        san_names.append(x509.UniformResourceIdentifier(san_uri))
    if san_email:
        san_names.append(x509.RFC822Name(san_email))
    builder = (
        x509.CertificateBuilder()
        .subject_name(subject)
        .issuer_name(subject)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(datetime.now(UTC))
        .not_valid_after(datetime.now(UTC) + timedelta(hours=1))
    )
    if san_names:
        builder = builder.add_extension(
            x509.SubjectAlternativeName(san_names),
            critical=False,
        )
    return builder.sign(key, hashes.SHA256())


def _make_mock_bundle(cert: x509.Certificate) -> MagicMock:
    """Create a mock Sigstore Bundle with realistic fields."""
    bundle = MagicMock()
    bundle.signing_certificate = cert
    bundle.signature = b"\x30\x44\x02\x20" + b"\xab" * 32 + b"\x02\x20" + b"\xcd" * 32

    # Mock log entry inner object
    log_entry = MagicMock()
    inner = MagicMock()
    inner.log_id.key_id = b"\xaa" * 32
    inner.integrated_time = 1709305323  # 2024-03-01T15:02:03Z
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


def _setup_skill_dir(
    tmp_path: pytest.TempPathFactory,
    *,
    skill_content: str = "# Test Skill\n\nDo something useful.\n",
    skill_id: str = "github.com/test-org/test-skill",
    skill_version: str = "1.0.0",
    create_sidecar: bool = False,
) -> tuple:
    """Create a skill directory with manifest and skill file."""
    skill_file = tmp_path / "SKILL.md"
    skill_file.write_text(skill_content)

    manifest = tmp_path / "skillsign.yaml"
    manifest.write_text(f"skill_id: {skill_id}\nskill_version: {skill_version}\n")

    if create_sidecar:
        sidecar = tmp_path / "SKILL.md.skillsign"
        sidecar.write_text("version: 1\n")

    return skill_file, skill_id, skill_version


# --- Happy path ---


@patch("skillsign.infra.auth.get_identity_token")
@patch("skillsign.infra.signer.ClientTrustConfig")
@patch("skillsign.infra.signer.SigningContext")
def test_sign_skill_happy_path(
    mock_ctx_cls: MagicMock,
    mock_trust_cls: MagicMock,
    mock_get_token: MagicMock,
    tmp_path: pytest.TempPathFactory,
) -> None:
    """Full signing flow with mocked Sigstore produces valid sidecar data."""
    skill_file, skill_id, skill_version = _setup_skill_dir(tmp_path)

    cert = _make_test_cert()
    mock_bundle = _make_mock_bundle(cert)

    mock_get_token.return_value = MagicMock()
    mock_signer = MagicMock()
    mock_signer.sign_artifact.return_value = mock_bundle
    mock_ctx = MagicMock()
    mock_ctx.signer.return_value.__enter__ = MagicMock(return_value=mock_signer)
    mock_ctx.signer.return_value.__exit__ = MagicMock(return_value=False)
    mock_ctx_cls.from_trust_config.return_value = mock_ctx

    result = sign_skill(skill_file)

    # Verify all required sidecar fields are present
    assert result["version"] == 2
    assert result["skill_id"] == skill_id
    assert result["skill_version"] == skill_version
    assert result["signer"] == "https://github.com/test-user"
    assert result["digest"].startswith("sha256:")
    assert len(result["digest"]) == 7 + 64  # "sha256:" + 64 hex chars
    assert result["rekor_log_id"] == "aa" * 32
    assert result["rekor_timestamp"] == "2024-03-01T15:02:03Z"
    assert "rekor_set" in result
    assert result["certificate"].startswith("-----BEGIN CERTIFICATE-----")
    assert result["signature"]  # non-empty Base64
    assert result["timestamp"]  # non-empty ISO 8601

    # Verify signature is valid Base64
    base64.b64decode(result["signature"])


@patch("skillsign.infra.auth.get_identity_token")
@patch("skillsign.infra.signer.ClientTrustConfig")
@patch("skillsign.infra.signer.SigningContext")
def test_digest_matches_expected(
    mock_ctx_cls: MagicMock,
    mock_trust_cls: MagicMock,
    mock_get_token: MagicMock,
    tmp_path: pytest.TempPathFactory,
) -> None:
    """Verify the digest field matches the expected computation."""
    content = "# Test Skill\n"
    skill_file, skill_id, skill_version = _setup_skill_dir(
        tmp_path, skill_content=content
    )

    cert = _make_test_cert()
    mock_bundle = _make_mock_bundle(cert)

    mock_get_token.return_value = MagicMock()
    mock_signer = MagicMock()
    mock_signer.sign_artifact.return_value = mock_bundle
    mock_ctx = MagicMock()
    mock_ctx.signer.return_value.__enter__ = MagicMock(return_value=mock_signer)
    mock_ctx.signer.return_value.__exit__ = MagicMock(return_value=False)
    mock_ctx_cls.from_trust_config.return_value = mock_ctx

    result = sign_skill(skill_file)

    # Compute expected digest manually
    listed = ",".join(
        f'{{"executable":false,"path":"{name}",'
        f'"sha256":"{hashlib.sha256((tmp_path / name).read_bytes()).hexdigest()}"}}'
        for name in ("SKILL.md", "skillsign.yaml")
    )
    signed_input = (
        f"skillsign:v2\x00[{listed}]\x00{skill_id}\x00{skill_version}".encode()
    )
    expected_hex = hashlib.sha256(signed_input).hexdigest()
    assert result["digest"] == f"sha256:{expected_hex}"


@patch("skillsign.infra.auth.get_identity_token")
@patch("skillsign.infra.signer.ClientTrustConfig")
@patch("skillsign.infra.signer.SigningContext")
def test_hashed_input_passed_to_signer(
    mock_ctx_cls: MagicMock,
    mock_trust_cls: MagicMock,
    mock_get_token: MagicMock,
    tmp_path: pytest.TempPathFactory,
) -> None:
    """Verify the Hashed object passed to sign_artifact has correct digest."""
    skill_file, _, _ = _setup_skill_dir(tmp_path)

    cert = _make_test_cert()
    mock_bundle = _make_mock_bundle(cert)

    mock_get_token.return_value = MagicMock()
    mock_signer = MagicMock()
    mock_signer.sign_artifact.return_value = mock_bundle
    mock_ctx = MagicMock()
    mock_ctx.signer.return_value.__enter__ = MagicMock(return_value=mock_signer)
    mock_ctx.signer.return_value.__exit__ = MagicMock(return_value=False)
    mock_ctx_cls.from_trust_config.return_value = mock_ctx

    sign_skill(skill_file)

    # Verify sign_artifact was called with a Hashed object
    call_args = mock_signer.sign_artifact.call_args
    hashed = call_args[0][0]
    assert hashed.algorithm.value == "SHA2_256"
    assert len(hashed.digest) == 32  # SHA-256 is 32 bytes


# --- Error paths ---


def test_sidecar_already_exists(tmp_path: pytest.TempPathFactory) -> None:
    """Signing fails if sidecar already exists (no --force)."""
    skill_file, _, _ = _setup_skill_dir(tmp_path, create_sidecar=True)

    with pytest.raises(SkillSignError, match="already exists") as exc_info:
        sign_skill(skill_file)
    assert exc_info.value.exit_code == 10


def test_missing_manifest(tmp_path: pytest.TempPathFactory) -> None:
    """Signing fails if skillsign.yaml is missing."""
    skill_file = tmp_path / "SKILL.md"
    skill_file.write_text("# Test\n")
    # No manifest created

    with pytest.raises(SkillSignError, match="not found") as exc_info:
        sign_skill(skill_file)
    assert exc_info.value.exit_code == 10


def test_invalid_manifest(tmp_path: pytest.TempPathFactory) -> None:
    """Signing fails if manifest has invalid skill_id."""
    skill_file = tmp_path / "SKILL.md"
    skill_file.write_text("# Test\n")
    manifest = tmp_path / "skillsign.yaml"
    manifest.write_text("skill_id: bad-id\nskill_version: 1.0\n")

    with pytest.raises(SkillSignError) as exc_info:
        sign_skill(skill_file)
    assert exc_info.value.exit_code == 10


def test_missing_skill_file(tmp_path: pytest.TempPathFactory) -> None:
    """Signing fails if SKILL.md doesn't exist."""
    manifest = tmp_path / "skillsign.yaml"
    manifest.write_text("skill_id: github.com/org/skill\nskill_version: 1.0\n")
    skill_file = tmp_path / "SKILL.md"
    # Don't create it

    with pytest.raises(SkillSignError, match="not found") as exc_info:
        sign_skill(skill_file)
    assert exc_info.value.exit_code == 10


@patch("skillsign.infra.auth.get_identity_token")
def test_auth_failure(
    mock_get_token: MagicMock,
    tmp_path: pytest.TempPathFactory,
) -> None:
    """Signing fails if OIDC authentication fails."""
    skill_file, _, _ = _setup_skill_dir(tmp_path)
    mock_get_token.side_effect = SkillSignError(
        "OIDC authentication failed", exit_code=10
    )

    with pytest.raises(SkillSignError, match="authentication") as exc_info:
        sign_skill(skill_file)
    assert exc_info.value.exit_code == 10


@patch("skillsign.infra.auth.get_identity_token")
@patch("skillsign.infra.signer.ClientTrustConfig")
@patch("skillsign.infra.signer.SigningContext")
def test_signing_failure(
    mock_ctx_cls: MagicMock,
    mock_trust_cls: MagicMock,
    mock_get_token: MagicMock,
    tmp_path: pytest.TempPathFactory,
) -> None:
    """Signing fails if Sigstore SDK signing/Rekor submission fails."""
    skill_file, _, _ = _setup_skill_dir(tmp_path)

    mock_get_token.return_value = MagicMock()
    mock_signer = MagicMock()
    mock_signer.sign_artifact.side_effect = RuntimeError("Rekor unavailable")
    mock_ctx = MagicMock()
    mock_ctx.signer.return_value.__enter__ = MagicMock(return_value=mock_signer)
    mock_ctx.signer.return_value.__exit__ = MagicMock(return_value=False)
    mock_ctx_cls.from_trust_config.return_value = mock_ctx

    with pytest.raises(SkillSignError, match="Signing failed") as exc_info:
        sign_skill(skill_file)
    assert exc_info.value.exit_code == 10


@patch("skillsign.infra.auth.get_identity_token")
@patch("skillsign.infra.signer.ClientTrustConfig")
@patch("skillsign.infra.signer.SigningContext")
def test_skill_file_is_signed_as_raw_bytes(
    mock_ctx_cls: MagicMock,
    mock_trust_cls: MagicMock,
    mock_get_token: MagicMock,
    tmp_path: pytest.TempPathFactory,
) -> None:
    """A skill file that is not UTF-8 is hashed as it is."""
    skill_file, _, _ = _setup_skill_dir(tmp_path)
    skill_file.write_bytes(b"\xff\xfe not text\r\n\x00")
    signer = mock_ctx_cls.from_trust_config.return_value.signer.return_value
    signer.__enter__.return_value.sign_artifact.return_value = _make_mock_bundle(
        _make_test_cert()
    )

    result = sign_skill(skill_file)

    assert result["files"][0].sha256 == (
        hashlib.sha256(skill_file.read_bytes()).hexdigest()
    )


# --- Email SAN tests ---


@patch("skillsign.infra.auth.get_identity_token")
@patch("skillsign.infra.signer.ClientTrustConfig")
@patch("skillsign.infra.signer.SigningContext")
def test_sign_skill_with_email_san(
    mock_ctx_cls: MagicMock,
    mock_trust_cls: MagicMock,
    mock_get_token: MagicMock,
    tmp_path: pytest.TempPathFactory,
) -> None:
    """Signing with an email SAN certificate extracts email as signer."""
    skill_file, skill_id, skill_version = _setup_skill_dir(tmp_path)

    cert = _make_test_cert(san_uri=None, san_email="user@gmail.com")
    mock_bundle = _make_mock_bundle(cert)

    mock_get_token.return_value = MagicMock()
    mock_signer = MagicMock()
    mock_signer.sign_artifact.return_value = mock_bundle
    mock_ctx = MagicMock()
    mock_ctx.signer.return_value.__enter__ = MagicMock(return_value=mock_signer)
    mock_ctx.signer.return_value.__exit__ = MagicMock(return_value=False)
    mock_ctx_cls.from_trust_config.return_value = mock_ctx

    result = sign_skill(skill_file)

    assert result["signer"] == "user@gmail.com"
    assert result["version"] == 2
    assert result["digest"].startswith("sha256:")


@patch("skillsign.infra.auth.get_identity_token")
@patch("skillsign.infra.signer.ClientTrustConfig")
@patch("skillsign.infra.signer.SigningContext")
def test_sign_skill_uri_san_preferred_over_email(
    mock_ctx_cls: MagicMock,
    mock_trust_cls: MagicMock,
    mock_get_token: MagicMock,
    tmp_path: pytest.TempPathFactory,
) -> None:
    """When both URI and email SANs are present, URI is preferred."""
    skill_file, _, _ = _setup_skill_dir(tmp_path)

    cert = _make_test_cert(
        san_uri="https://github.com/test-user",
        san_email="user@gmail.com",
    )
    mock_bundle = _make_mock_bundle(cert)

    mock_get_token.return_value = MagicMock()
    mock_signer = MagicMock()
    mock_signer.sign_artifact.return_value = mock_bundle
    mock_ctx = MagicMock()
    mock_ctx.signer.return_value.__enter__ = MagicMock(return_value=mock_signer)
    mock_ctx.signer.return_value.__exit__ = MagicMock(return_value=False)
    mock_ctx_cls.from_trust_config.return_value = mock_ctx

    result = sign_skill(skill_file)

    assert result["signer"] == "https://github.com/test-user"


def _assemble_from(*, bundle, **fields):
    """Assemble a sidecar from what the signer reads out of a bundle."""
    manifest = Manifest(fields.pop("skill_id"), fields.pop("skill_version"))
    assembled = assemble_sidecar(
        SignedEntry(**vars(read_bundle(bundle))),
        manifest=manifest,
        **fields,
    )
    return typed_fields(assembled)


def test_extract_san_no_san_raises(tmp_path: pytest.TempPathFactory) -> None:
    """Certificate with no SAN extension raises SkillSignError."""
    from skillsign.domain.signing import extract_san as _extract_san

    cert = _make_test_cert(san_uri=None, san_email=None)
    with pytest.raises(SkillSignError, match="SAN URI or email"):
        _extract_san(cert)


# --- _assemble_sidecar determinism ---


def test_assemble_sidecar_fixed_timestamp_is_deterministic() -> None:
    """_assemble_sidecar with a fixed timestamp produces deterministic output."""
    cert = _make_test_cert()
    mock_bundle = _make_mock_bundle(cert)
    digest_bytes = b"\x01" * 32

    fixed_ts = "2024-01-01T00:00:00Z"
    result1 = _assemble_from(
        bundle=mock_bundle,
        skill_id="github.com/org/skill",
        skill_version="1.0.0",
        digest_bytes=digest_bytes,
        entries=(),
        timestamp=fixed_ts,
    )
    result2 = _assemble_from(
        bundle=mock_bundle,
        skill_id="github.com/org/skill",
        skill_version="1.0.0",
        digest_bytes=digest_bytes,
        entries=(),
        timestamp=fixed_ts,
    )

    assert result1["timestamp"] == fixed_ts
    assert result2["timestamp"] == fixed_ts
    assert result1 == result2


@patch("skillsign.infra.auth.get_identity_token")
@patch("skillsign.infra.signer.ClientTrustConfig")
@patch("skillsign.infra.signer.SigningContext")
def test_sign_skill_takes_the_timestamp_from_datetime_now(
    mock_ctx_cls: MagicMock,
    mock_trust_cls: MagicMock,
    mock_get_token: MagicMock,
    tmp_path: pytest.TempPathFactory,
) -> None:
    """Signing stamps the sidecar with what datetime.now() says."""
    skill_file, _, _ = _setup_skill_dir(tmp_path)
    mock_signer = MagicMock()
    mock_signer.sign_artifact.return_value = _make_mock_bundle(_make_test_cert())
    mock_ctx = MagicMock()
    mock_ctx.signer.return_value.__enter__ = MagicMock(return_value=mock_signer)
    mock_ctx.signer.return_value.__exit__ = MagicMock(return_value=False)
    mock_ctx_cls.from_trust_config.return_value = mock_ctx

    fixed_now = "2025-06-15T12:34:56Z"

    class _MockDatetime:
        @staticmethod
        def now(tz: object = None) -> datetime:
            return datetime(2025, 6, 15, 12, 34, 56, tzinfo=UTC)

    with patch("skillsign.infra.clock.datetime", _MockDatetime):
        result = sign_skill(skill_file)

    assert result["timestamp"] == fixed_now


# --- The whole skill directory ---


def _sign_refused(skill_file) -> str:
    """Sign, expecting exit 10, no token request and no new sidecar."""
    before = set(skill_file.parent.iterdir())
    with pytest.raises(SkillSignError) as exc_info:
        sign_to_disk(skill_file)
    assert exc_info.value.exit_code == 10
    assert set(skill_file.parent.iterdir()) == before
    return str(exc_info.value)


def test_signed_sidecar_is_version_2_with_the_file_list(tmp_path, sigstore) -> None:
    skill_file = make_skill(tmp_path)
    text = sign_to_disk(skill_file).read_text()
    assert text.startswith("version: 2\n")
    assert "rekor_log_index: 12345\n" in text
    assert [line for line in text.splitlines() if "path:" in line] == [
        '  - path: "SKILL.md"',
        '  - path: "scripts/run.sh"',
        '  - path: "skillsign.yaml"',
    ]


def test_only_a_skill_file_can_be_signed(tmp_path, sigstore) -> None:
    skill_file = make_skill(tmp_path)
    other = skill_file.parent / "other.md"
    other.write_text("# other\n")
    assert "Only a SKILL.md" in _sign_refused(other)
    sigstore.assert_not_called()


@pytest.mark.parametrize("target", ["SKILL.md", "scripts", "nothing", None])
def test_link_or_fifo_in_a_skill_is_not_signed(tmp_path, sigstore, target) -> None:
    skill_file = make_skill(tmp_path)
    if target is None:
        os.mkfifo(tmp_path / "added")
    else:
        (tmp_path / "added").symlink_to(target)
    assert "added" in _sign_refused(skill_file)
    sigstore.assert_not_called()


@pytest.fixture
def unix_socket(tmp_path, monkeypatch) -> Iterator[None]:
    monkeypatch.chdir(tmp_path)
    with socket.socket(socket.AF_UNIX) as server:
        server.bind("sock")
        yield


def test_socket_in_a_skill_is_not_signed(tmp_path, sigstore, unix_socket) -> None:
    assert "sock: special file" in _sign_refused(make_skill(tmp_path))


def test_linked_sidecar_is_refused_even_with_force(tmp_path, sigstore) -> None:
    skill_file = make_skill(tmp_path)
    (tmp_path / "SKILL.md.skillsign").symlink_to("nothing")
    with pytest.raises(SkillSignError, match="not a regular file"):
        sign_skill(skill_file, force=True)


@pytest.mark.parametrize(
    ("limit", "value"),
    [
        ("MAX_FILES", 2),
        ("MAX_BYTES", 10),
        ("MAX_ENTRIES", 2),
        ("MAX_DEPTH", 0),
    ],
)
def test_skill_past_a_limit_is_not_signed(
    tmp_path, sigstore, monkeypatch, limit, value
) -> None:
    skill_file = make_skill(tmp_path)
    monkeypatch.setattr(skill_tree, limit, value)
    assert "too large" in _sign_refused(skill_file)
    sigstore.assert_not_called()


def test_sidecar_past_the_size_limit_is_not_written(
    tmp_path, sigstore, monkeypatch
) -> None:
    monkeypatch.setattr("skillsign.domain.sidecar.MAX_SIDECAR_SIZE", 100)
    assert "512 KiB" in _sign_refused(make_skill(tmp_path))


def _trust_config_with_two_rekor_versions() -> ClientTrustConfig:
    def service(url: str, version: int) -> dict:
        return {
            "url": url,
            "majorApiVersion": version,
            "validFor": {"start": "2020-01-01T00:00:00Z"},
            "operator": "sigstore.dev",
        }

    return ClientTrustConfig.from_json(
        json.dumps(
            {
                "mediaType": (
                    "application/vnd.dev.sigstore.clienttrustconfig.v0.1+json"
                ),
                "trustedRoot": {
                    "mediaType": (
                        "application/vnd.dev.sigstore.trustedroot+json;version=0.1"
                    ),
                    "tlogs": [],
                    "certificateAuthorities": [],
                    "ctlogs": [],
                },
                "signingConfig": {
                    "mediaType": (
                        "application/vnd.dev.sigstore.signingconfig.v0.2+json"
                    ),
                    "caUrls": [service("https://fulcio.invalid", 1)],
                    "rekorTlogUrls": [
                        service("https://rekor-v1.invalid", 1),
                        service("https://rekor-v2.invalid", 2),
                    ],
                    "rekorTlogConfig": {"selector": "ANY"},
                },
            }
        )
    )


@patch("skillsign.infra.auth.get_identity_token")
def test_sign_uses_the_version_1_log(mock_get_token, tmp_path) -> None:
    skill_file = make_skill(tmp_path)
    used: list[str] = []

    @contextlib.contextmanager
    def signer(context, *args, **kwargs):
        used.append(context._rekor.url)
        fake = MagicMock()
        fake.sign_artifact.return_value = _make_mock_bundle(_make_test_cert())
        yield fake

    with (
        patch(
            "skillsign.infra.signer.ClientTrustConfig.production",
            return_value=_trust_config_with_two_rekor_versions(),
        ),
        patch("sigstore.sign.SigningContext.signer", signer),
    ):
        sign_skill(skill_file)

    assert used == ["https://rekor-v1.invalid/api/v1"]


@patch("skillsign.infra.auth.get_identity_token")
def test_version_that_would_not_read_back_is_refused_before_a_token(
    mock_get_token: MagicMock,
    tmp_path: pytest.TempPathFactory,
) -> None:
    """Nothing is asked of anyone for a sidecar that could not be verified."""
    skill_file, _, _ = _setup_skill_dir(tmp_path, skill_version="'1.0 # beta'")

    with pytest.raises(SkillSignError, match="cannot be written") as exc_info:
        sign_skill(skill_file)
    assert exc_info.value.exit_code == 10
    mock_get_token.assert_not_called()
