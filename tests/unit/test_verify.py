"""Unit tests for the verification engine. No mocks, no I/O."""

import datetime
from typing import Any

import pytest

from skillsign.app import real_edges
from skillsign.domain.errors import SkillSignError
from skillsign.domain.skill_tree import RefusedEntry, SkillTree
from skillsign.domain.verify import (
    ExpectedSigner,
    VerificationResult,
    _difference_lines,
    _is_email_signer,
    certificate_issuer,
    exit_code_for,
    judge,
    judge_owner,
)
from skillsign.presentation.verify import as_trust
from skillsign.presentation.verify import verify_skill as _verify_skill
from tests.conftest import (
    ISSUER,
    ISSUER_V1_OID,
    SIGNER_EMAIL,
    SIGNER_URL,
    SKILL_ID,
    FakeTrustedRoot,
    file_entry,
    make_ca,
    make_signed_sidecar,
    make_test_cert,
    now_timestamp,
)


def verify_skill(*args, **kwargs):
    return _verify_skill(*args, edges=real_edges(), **kwargs)


_EXPECTED = ExpectedSigner(SIGNER_URL, ISSUER)
_CONTENT = b"# My Skill\n\nDoes stuff.\n"
_ROOT = FakeTrustedRoot()


def _verify(
    sidecar: dict[str, Any],
    *,
    content: bytes = _CONTENT,
    trusted_root: Any = _ROOT,
    expected: ExpectedSigner = _EXPECTED,
) -> tuple[VerificationResult, dict[str, Any]]:
    tree = SkillTree(entries=(file_entry("SKILL.md", content),), refused=())
    judged = judge(tree, sidecar, None, as_trust(trusted_root), expected)
    if judged.entry is None:
        return (judged.result, judged.meta)
    return judge_owner(sidecar, judged.meta)


# ---------------------------------------------------------------------------
# Exit code mapping
# ---------------------------------------------------------------------------


def test_exit_code_verified() -> None:
    assert exit_code_for(VerificationResult.VERIFIED) == 0


def test_exit_code_tampered() -> None:
    assert exit_code_for(VerificationResult.TAMPERED) == 1


def test_exit_code_invalid_cert() -> None:
    assert exit_code_for(VerificationResult.INVALID_CERT) == 1


def test_exit_code_identity_mismatch() -> None:
    assert exit_code_for(VerificationResult.IDENTITY_MISMATCH) == 1


def test_exit_code_unsigned() -> None:
    assert exit_code_for(VerificationResult.UNSIGNED) == 2


def test_exit_code_policy_fail() -> None:
    assert exit_code_for(VerificationResult.POLICY_FAIL) == 3


def test_exit_code_skill_id_mismatch() -> None:
    assert exit_code_for(VerificationResult.SKILL_ID_MISMATCH) == 1


def test_exit_code_malformed_sidecar() -> None:
    assert exit_code_for(VerificationResult.MALFORMED_SIDECAR) == 1


# ---------------------------------------------------------------------------
# _is_email_signer
# ---------------------------------------------------------------------------


def test_is_email_signer_true_for_email() -> None:
    assert _is_email_signer("user@example.com") is True


def test_is_email_signer_false_for_url() -> None:
    assert _is_email_signer("https://github.com/user") is False


def test_is_email_signer_false_for_url_with_at() -> None:
    assert _is_email_signer("https://user@github.com/repo") is False


# ---------------------------------------------------------------------------
# ExpectedSigner and certificate_issuer
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "identity",
    [
        "https://github.com/test-user",
        "https://github.com/octocat_corp",
        "https://github.com/octo_corp/r/.github/workflows/s.yml@refs/heads/main",
        "https://github.com/o/r/.github/workflows/ci.yml@refs/heads/main",
        "https://github.com/o/r/.github/workflows/ci.yml@refs/tags/v1.2.0",
        "user@example.com",
        "first.last+tag@mail.example.co.uk",
        "1234+user@users.noreply.github.com",
    ],
)
def test_expected_signer_accepts_github_url_and_email(identity: str) -> None:
    assert ExpectedSigner(identity, ISSUER).identity == identity


@pytest.mark.parametrize(
    "identity",
    [
        "",
        "test-org",
        "github.com/test-org",
        "http://github.com/test-org",
        "https://github.com/",
        "https://gitlab.com/test-org",
        "https://github.com.evil.com/test-org",
        "user@localhost",
        "a@b@example.com",
        "*@example.com x",
        "github.com/o/r/.github/workflows/ci.yml@refs/heads/v1.2",
        "o/ci.yml@v1.beta",
        "git@github.com:my-org/repo",
        "mailto:a@example.com",
        "http:/github.com/a@b.cd",
        "http:/github.com/a@b.c",
        "a@.",
        "a@b..c",
        "a@example..com",
        "a@.example.com",
        "a@example.com.",
        "a@-example.com",
        "a@1.2",
        ".a@example.com",
        "a..b@example.com",
        "https://github.com//",
        "https://github.com/?tab=repositories",
        "https://github.com/#readme",
        "https://github.com/o/r?ref=main",
        "https://github.com/o/r#readme",
        "https://github.com//o/r",
        "https://github.com/o//r",
        "https://github.com/o/",
        "https://github.com/o/../r",
    ],
)
def test_expected_signer_rejects_other_identities(identity: str) -> None:
    with pytest.raises(SkillSignError) as exc_info:
        ExpectedSigner(identity, ISSUER)
    assert exc_info.value.exit_code == 10


def test_expected_signer_rejects_an_empty_issuer() -> None:
    with pytest.raises(SkillSignError) as exc_info:
        ExpectedSigner(SIGNER_URL, "")
    assert exc_info.value.exit_code == 10


def test_certificate_issuer_rejects_a_wrong_der_length() -> None:
    # The helper writes a one-byte length, which is wrong from 128 bytes up
    cert, _ = make_test_cert(issuer="https://issuer.example/" + "a" * 200)
    assert certificate_issuer(cert) is None


def test_certificate_issuer_reads_short_der_extension() -> None:
    cert, _ = make_test_cert()
    assert certificate_issuer(cert) == ISSUER


def test_certificate_issuer_falls_back_to_the_older_extension() -> None:
    cert, _ = make_test_cert(issuer_oid=ISSUER_V1_OID)
    assert certificate_issuer(cert) == ISSUER


def test_certificate_issuer_is_none_without_extension() -> None:
    cert, _ = make_test_cert(issuer=None)
    assert certificate_issuer(cert) is None


# ---------------------------------------------------------------------------
# judge, then judge_owner
# ---------------------------------------------------------------------------


def test_verified_carries_signer_and_issuer() -> None:
    sidecar, _, _ = make_signed_sidecar(_CONTENT)
    result, meta = _verify(sidecar)
    assert result == VerificationResult.VERIFIED, meta
    assert meta["signer"] == SIGNER_URL
    assert meta["issuer"] == ISSUER
    assert "error" not in meta


def test_verified_email_signer() -> None:
    sidecar, _, _ = make_signed_sidecar(_CONTENT, signer=SIGNER_EMAIL)
    result, meta = _verify(sidecar, expected=ExpectedSigner(SIGNER_EMAIL, ISSUER))
    assert result == VerificationResult.VERIFIED, meta


@pytest.mark.parametrize(
    "expected",
    [
        ExpectedSigner("https://github.com/other/repo", ISSUER),
        ExpectedSigner("https://github.com/Test-Org/repo", ISSUER),
        ExpectedSigner(SIGNER_URL, "https://accounts.google.com"),
    ],
    ids=["signer", "signer-case", "issuer"],
)
def test_wrong_signer_or_issuer_is_identity_mismatch(
    expected: ExpectedSigner,
) -> None:
    sidecar, _, _ = make_signed_sidecar(_CONTENT)
    result, _meta = _verify(sidecar, expected=expected)
    assert result == VerificationResult.IDENTITY_MISMATCH


def test_certificate_without_issuer_is_identity_mismatch() -> None:
    sidecar, _, _ = make_signed_sidecar(_CONTENT, issuer=None)
    result, _meta = _verify(sidecar)
    assert result == VerificationResult.IDENTITY_MISMATCH


def test_sidecar_signer_must_match_the_certificate() -> None:
    sidecar, _, _ = make_signed_sidecar(
        _CONTENT, override_signer_in_sidecar="https://github.com/attacker/evil"
    )
    result, _meta = _verify(sidecar)
    assert result == VerificationResult.IDENTITY_MISMATCH


def test_tampered_digest() -> None:
    sidecar, _, _ = make_signed_sidecar(_CONTENT)
    result, _meta = _verify(sidecar, content=b"# TAMPERED\n")
    assert result == VerificationResult.TAMPERED


def test_corrupt_signature() -> None:
    sidecar, _, _ = make_signed_sidecar(_CONTENT, corrupt_signature=True)
    result, _meta = _verify(sidecar)
    assert result == VerificationResult.TAMPERED


def test_invalid_certificate_pem() -> None:
    sidecar, _, _ = make_signed_sidecar(_CONTENT)
    result, _meta = _verify(sidecar | {"certificate": "not-a-valid-pem"})
    assert result == VerificationResult.INVALID_CERT


def test_missing_eku() -> None:
    sidecar, _, _ = make_signed_sidecar(_CONTENT, include_code_signing_eku=False)
    result, _meta = _verify(sidecar)
    assert result == VerificationResult.INVALID_CERT


def test_no_trust_root_is_invalid_cert() -> None:
    sidecar, _, _ = make_signed_sidecar(_CONTENT)
    result, meta = _verify(sidecar, trusted_root=None)
    assert result == VerificationResult.INVALID_CERT
    assert "unavailable" in meta["error"]


def test_certificate_from_another_ca_is_invalid_cert() -> None:
    other_ca, _ = make_ca()
    sidecar, _, _ = make_signed_sidecar(_CONTENT)
    result, meta = _verify(sidecar, trusted_root=FakeTrustedRoot(other_ca))
    assert result == VerificationResult.INVALID_CERT
    assert "chain" in meta["error"].lower()


@pytest.mark.parametrize(
    "changes",
    [
        {"rekor_set": "anVuaw=="},
        {"rekor_timestamp": now_timestamp(datetime.timedelta(seconds=-30))},
        {"rekor_log_index": 12346},
        {"rekor_log_id": "b" * 64},
        {"rekor_log_index": 2**60},
    ],
    ids=["junk-set", "timestamp", "log-index", "log-id", "index-too-large"],
)
def test_set_that_does_not_cover_the_entry_is_invalid_cert(
    changes: dict[str, Any],
) -> None:
    sidecar, _, _ = make_signed_sidecar(_CONTENT)
    result, _meta = _verify(sidecar | changes)
    assert result == VerificationResult.INVALID_CERT


def _expired_sidecar(signed_ago: datetime.timedelta) -> dict[str, Any]:
    """Sign with a certificate that was valid for ten minutes, 30 days ago."""
    issued = datetime.datetime.now(datetime.UTC) - datetime.timedelta(days=30)
    sidecar, _, _ = make_signed_sidecar(
        _CONTENT,
        not_before=issued,
        not_after=issued + datetime.timedelta(minutes=10),
        rekor_timestamp=now_timestamp(-signed_ago),
    )
    return sidecar


def test_expired_certificate_signed_inside_its_window_verifies() -> None:
    sidecar = _expired_sidecar(datetime.timedelta(days=30, minutes=-5))
    result, meta = _verify(sidecar)
    assert result == VerificationResult.VERIFIED, meta


def test_expired_certificate_logged_later_is_invalid_cert() -> None:
    sidecar = _expired_sidecar(datetime.timedelta())
    result, meta = _verify(sidecar)
    assert result == VerificationResult.INVALID_CERT
    assert "outside" in meta["error"]


def test_expired_certificate_with_backdated_timestamp_is_invalid_cert() -> None:
    sidecar = _expired_sidecar(datetime.timedelta())
    backdated = now_timestamp(-datetime.timedelta(days=30, minutes=-5))
    result, meta = _verify(sidecar | {"rekor_timestamp": backdated})
    assert result == VerificationResult.INVALID_CERT
    assert "timestamp" in meta["error"].lower()


def test_skill_id_owner_mismatch() -> None:
    sidecar, _, _ = make_signed_sidecar(_CONTENT, skill_id="github.com/other-org/x")
    result, _meta = _verify(sidecar)
    assert result == VerificationResult.SKILL_ID_MISMATCH


def test_skill_id_owner_compare_ignores_case() -> None:
    sidecar, _, _ = make_signed_sidecar(_CONTENT, skill_id="github.com/Test-Org/x")
    result, meta = _verify(sidecar)
    assert result == VerificationResult.VERIFIED, meta
    assert meta["skill_id"] != SKILL_ID


# ---------------------------------------------------------------------------
# offline + strict mutual exclusion
# ---------------------------------------------------------------------------


def test_verify_skill_rejects_offline_and_strict() -> None:
    from pathlib import Path

    import pytest

    from skillsign.domain.errors import SkillSignError

    with pytest.raises(SkillSignError, match="mutually exclusive") as exc_info:
        verify_skill(
            Path("/nonexistent"),
            expected_signer=_EXPECTED,
            offline=True,
            strict=True,
        )
    assert exc_info.value.exit_code == 10


def test_difference_lines_list_every_path_once() -> None:
    signed = [file_entry(name, b"old") for name in ("SKILL.md", "gone", "linked")]
    found = [file_entry("SKILL.md", b"new"), file_entry("new\nfile", b"")]
    refused = [
        RefusedEntry("linked", "symbolic link"),
        RefusedEntry("pipe", "special file"),
    ]

    assert _difference_lines(signed, found, refused) == (
        "changed: SKILL.md",
        "changed: linked (symbolic link)",
        "added: new\\nfile",
        "added: pipe (special file)",
        "removed: gone",
    )
