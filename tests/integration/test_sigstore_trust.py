"""Which keys and authorities of a trust root verification uses.

Real files, real cryptography and real sigstore trust roots. Only the trust
root's source is faked.
"""

from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from cryptography.hazmat.primitives.asymmetric import ec
from sigstore.models import TrustedRoot

from skillsign.domain.identity import ExpectedSigner
from skillsign.domain.verify import Trust, VerificationResult
from tests.adapters import verify_skill
from tests.conftest import (
    ISSUER,
    SIGNER_URL,
    TEST_CA_CERT,
    TEST_CT_KEY,
    TEST_REKOR_KEY,
    make_signed_sidecar,
    sign_set,
    write_sidecar_yaml,
)
from tests.integration.fake_edges import trust_config
from tests.sigstore_material import Period, public_der, trusted_root

_CONTENT = b"# My Skill\n"
_SIGNED_AT = datetime.now(UTC).replace(microsecond=0)
_SECOND = timedelta(seconds=1)
_REKOR = public_der(TEST_REKOR_KEY.public_key())
_CT = public_der(TEST_CT_KEY.public_key())
_OTHER = public_der(ec.generate_private_key(ec.SECP256R1()).public_key())


def _stamp(moment: datetime) -> str:
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


def _period(start: timedelta, end: timedelta | None = None) -> Period:
    """Return a period whose ends are given from the signing time."""
    period = {"start": _stamp(_SIGNED_AT + start)}
    if end is not None:
        period["end"] = _stamp(_SIGNED_AT + end)
    return period


_ALWAYS = _period(timedelta(days=-3650))


def _root(
    *,
    authority: Period | None = _ALWAYS,
    rekor: Period | None = _ALWAYS,
    rekor_keys: list[tuple[bytes, Period | None]] | None = None,
) -> TrustedRoot:
    return trusted_root(
        authorities=[([TEST_CA_CERT], authority)],
        rekor_keys=rekor_keys or [(_REKOR, rekor)],
        ct_keys=[(_CT, _ALWAYS)],
    )


def _verify(
    tmp_path: Path, root: TrustedRoot, *, log_id: str | None = None
) -> tuple[VerificationResult, dict]:
    """Verify a skill logged at ``_SIGNED_AT`` against a trust root."""
    skill = tmp_path / "SKILL.md"
    skill.write_bytes(_CONTENT)
    sidecar, _, _ = make_signed_sidecar(_CONTENT, rekor_timestamp=_stamp(_SIGNED_AT))
    if log_id is not None:
        sidecar["rekor_log_id"] = log_id
        sidecar["rekor_set"] = sign_set(sidecar)
    write_sidecar_yaml(sidecar, Path(f"{skill}.skillsign"))
    with trust_config(lambda offline: root):
        return verify_skill(
            skill, trust=Trust(ExpectedSigner(SIGNER_URL, ISSUER), None)
        )


@pytest.mark.parametrize(
    "period",
    [
        pytest.param(_period(-_SECOND, _SECOND), id="inside"),
        pytest.param(_period(timedelta(), _SECOND), id="starts-that-instant"),
        pytest.param(_period(-_SECOND, timedelta()), id="ends-that-instant"),
        pytest.param(_period(-_SECOND), id="no-end"),
    ],
)
@pytest.mark.parametrize("holder", ["authority", "rekor"])
def test_a_period_that_contains_the_time_is_used(
    tmp_path: Path, holder: str, period: Period
) -> None:
    result, meta = _verify(tmp_path, _root(**{holder: period}))

    assert result is VerificationResult.VERIFIED, meta


_OUTSIDE = [
    pytest.param(_period(timedelta(days=-2), -_SECOND), id="ended-before"),
    pytest.param(_period(_SECOND), id="starts-after"),
]


@pytest.mark.parametrize("period", _OUTSIDE)
def test_an_authority_not_valid_at_the_time_is_invalid_cert(
    tmp_path: Path, period: Period | None
) -> None:
    result, meta = _verify(tmp_path, _root(authority=period))

    assert result is VerificationResult.INVALID_CERT
    assert "No Fulcio certificate authority" in meta["error"]


@pytest.mark.parametrize("period", [*_OUTSIDE, pytest.param(None, id="no-period")])
def test_a_rekor_key_not_valid_at_the_time_is_invalid_cert(
    tmp_path: Path, period: Period | None
) -> None:
    result, meta = _verify(tmp_path, _root(rekor=period))

    assert result is VerificationResult.INVALID_CERT
    assert "Rekor key was not valid" in meta["error"]


def test_an_authority_with_no_period_cannot_be_read() -> None:
    # sigstore refuses the whole root, so nothing is verified against it
    with pytest.raises(ValueError, match="validFor"):
        _root(authority=None)


@pytest.mark.parametrize("holder", ["authority", "rekor"])
def test_a_period_with_no_start_cannot_be_read(holder: str) -> None:
    with pytest.raises(ValueError, match="start"):
        _root(**{holder: {"end": _stamp(_SIGNED_AT)}})


def test_a_log_id_that_names_no_key_is_invalid_cert(tmp_path: Path) -> None:
    result, meta = _verify(tmp_path, _root(), log_id="ab" * 32)

    assert result is VerificationResult.INVALID_CERT
    assert "has log ID" in meta["error"]


def test_the_named_key_alone_is_tried(tmp_path: Path) -> None:
    root = _root(rekor_keys=[(_REKOR, _ALWAYS), (_OTHER, _ALWAYS)])
    named_other = trusted_root(
        authorities=[], rekor_keys=[(_OTHER, _ALWAYS)], ct_keys=[]
    )
    other_id = named_other._inner.tlogs[0].log_id.key_id.hex()

    result, meta = _verify(tmp_path, root, log_id=other_id)

    assert result is VerificationResult.INVALID_CERT
    assert "invalid signature" in meta["error"]


def test_the_key_is_found_among_several(tmp_path: Path) -> None:
    root = _root(rekor_keys=[(_OTHER, _ALWAYS), (_REKOR, _ALWAYS)])

    result, meta = _verify(tmp_path, root)

    assert result is VerificationResult.VERIFIED, meta
