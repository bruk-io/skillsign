"""Which certificates can complete a chain to a Fulcio root.

Real files, real cryptography and real sigstore trust roots. Only the trust
root's source is faked.
"""

from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import NameOID
from sigstore.models import TrustedRoot

from skillsign.domain.identity import ExpectedSigner
from skillsign.domain.verify import Trust, VerificationResult
from tests.adapters import verify_skill
from tests.conftest import (
    ISSUER,
    SIGNER_URL,
    TEST_CA_CERT,
    TEST_CA_KEY,
    TEST_CT_KEY,
    TEST_REKOR_KEY,
    make_signed_sidecar,
    sign_set,
    write_sidecar_yaml,
)
from tests.integration.fake_edges import trust_config
from tests.sigstore_material import public_der, trusted_root, with_sct

_CONTENT = b"# My Skill\n"
_ALWAYS = {"start": "2000-01-01T00:00:00Z"}
_ENDED = {"start": "2000-01-01T00:00:00Z", "end": "2001-01-01T00:00:00Z"}

type _Authority = tuple[x509.Certificate, ec.EllipticCurvePrivateKey]


def _intermediate(name: str) -> _Authority:
    """Issue an intermediate authority from the test CA."""
    key = ec.generate_private_key(ec.SECP256R1())
    cert = (
        x509.CertificateBuilder()
        .subject_name(x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, name)]))
        .issuer_name(TEST_CA_CERT.subject)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(datetime.now(UTC) - timedelta(days=30))
        .not_valid_after(datetime.now(UTC) + timedelta(days=30))
        .add_extension(x509.BasicConstraints(ca=True, path_length=0), critical=True)
        .sign(TEST_CA_KEY, hashes.SHA256())
    )
    return cert, key


_OLD = _intermediate("Old Intermediate")
_NEW = _intermediate("New Intermediate")


def _issued_by(cert: x509.Certificate, authority: _Authority) -> x509.Certificate:
    """Issue a leaf again from another authority, with an SCT that names it."""
    issuer, key = authority
    replaced = (
        x509.AuthorityKeyIdentifier,
        x509.PrecertificateSignedCertificateTimestamps,
    )
    builder = (
        x509.CertificateBuilder()
        .subject_name(cert.subject)
        .issuer_name(issuer.subject)
        .public_key(cert.public_key())
        .serial_number(cert.serial_number)
        .not_valid_before(cert.not_valid_before_utc)
        .not_valid_after(cert.not_valid_after_utc)
    )
    for extension in cert.extensions:
        if not isinstance(extension.value, replaced):
            builder = builder.add_extension(extension.value, extension.critical)
    return with_sct(builder.sign(key, hashes.SHA256()), key, TEST_CT_KEY)


def _shared_root(*, old: dict[str, str]) -> TrustedRoot:
    """Return two authorities under one root, the older one with a given period."""
    return trusted_root(
        authorities=[
            ([_OLD[0], TEST_CA_CERT], old),
            ([_NEW[0], TEST_CA_CERT], _ALWAYS),
        ],
        rekor_keys=[(public_der(TEST_REKOR_KEY.public_key()), _ALWAYS)],
        ct_keys=[(public_der(TEST_CT_KEY.public_key()), _ALWAYS)],
    )


def _pem(cert: x509.Certificate) -> str:
    return cert.public_bytes(serialization.Encoding.PEM).decode()


def _verify(
    tmp_path: Path, root: TrustedRoot, authority: _Authority, *, carried: bool
) -> tuple[VerificationResult, dict]:
    """Verify a skill whose certificate an intermediate issued.

    With ``carried`` the sidecar holds that intermediate as its chain.
    """
    skill = tmp_path / "SKILL.md"
    skill.write_bytes(_CONTENT)
    sidecar, _, cert = make_signed_sidecar(_CONTENT)
    # The SET covers the certificate, so the leaf is replaced before it is signed
    leaf = _issued_by(cert, authority)
    sidecar["certificate"] = _pem(leaf)
    sidecar["rekor_set"] = sign_set(sidecar)
    if carried:
        sidecar["certificate_chain"] = _pem(authority[0])
    write_sidecar_yaml(sidecar, Path(f"{skill}.skillsign"))
    with trust_config(lambda offline: root):
        return verify_skill(
            skill, trust=Trust(ExpectedSigner(SIGNER_URL, ISSUER), None)
        )


@pytest.mark.parametrize("authority", [_OLD, _NEW], ids=["old", "new"])
def test_the_intermediate_comes_from_the_trust_root(
    tmp_path: Path, authority: _Authority
) -> None:
    result, meta = _verify(
        tmp_path, _shared_root(old=_ALWAYS), authority, carried=False
    )

    assert result is VerificationResult.VERIFIED, meta


@pytest.mark.parametrize("carried", [False, True], ids=["bare", "in-sidecar"])
def test_an_ended_intermediate_cannot_reach_a_shared_root(
    tmp_path: Path, carried: bool
) -> None:
    result, meta = _verify(tmp_path, _shared_root(old=_ENDED), _OLD, carried=carried)

    assert result is VerificationResult.INVALID_CERT, meta
    assert "Certificate chain validation failed" in meta["error"]
