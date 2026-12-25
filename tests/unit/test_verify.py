"""Unit tests for the verification engine. Plain values only, no I/O."""

from pathlib import Path
from typing import Any

import pytest
from cryptography import x509

from skillsign.domain.errors import SkillSignError
from skillsign.domain.identity import ExpectedSigner
from skillsign.domain.skill_tree import RefusedEntry, SkillTree
from skillsign.domain.verify import (
    CertificateSource,
    Trust,
    VerificationResult,
    _difference_lines,
    _is_email_signer,
    certificate_issuer,
    certificate_source,
    exit_code_for,
    judge,
    judge_owner,
)
from skillsign.presentation.verify import as_trust_root
from tests.adapters import as_meta, as_sidecar, verify_skill
from tests.unit.material import (
    BARE_SOURCE_CERT,
    CONTENT,
    CORRUPT_SIGNATURE_SIDECAR,
    DEEP_PATH_SOURCE_CERT,
    DEFAULT_SIDECAR,
    EMAIL_SIGNER_SIDECAR,
    ISSUER,
    LOGGED_AFTER_EXPIRY_SIDECAR,
    LOGGED_IN_EXPIRED_WINDOW_SIDECAR,
    LONG_ISSUER_CERT,
    NO_EKU_SIDECAR,
    NO_ISSUER_CERT,
    NO_ISSUER_SIDECAR,
    OLD_ISSUER_CERT,
    OTHER_CA_CERT,
    OTHER_HOST_SOURCE_CERT,
    OTHER_OWNER_SIDECAR,
    OWNER_IN_OTHER_CASE_SIDECAR,
    SHORT_ISSUER_CERT,
    SIGNER_EMAIL,
    SIGNER_URL,
    SKILL_ID,
    SOURCE_CERT,
    FixedTrustedRoot,
    file_entry,
)

_EXPECTED = ExpectedSigner(SIGNER_URL, ISSUER)
_ROOT = FixedTrustedRoot()


def _verify(
    sidecar: dict[str, Any],
    *,
    content: bytes = CONTENT,
    trusted_root: Any = _ROOT,
    expected: ExpectedSigner = _EXPECTED,
) -> tuple[VerificationResult, dict[str, Any]]:
    tree = SkillTree(entries=(file_entry("SKILL.md", content),), refused=())
    typed = as_sidecar(sidecar)
    trust = Trust(expected, None)
    judged = judge(tree, typed, None, as_trust_root(trusted_root), trust)
    if judged.entry is None:
        return as_meta(judged.outcome)
    return as_meta(judge_owner(typed, judged.outcome.details))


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


def _certificate(pem: str) -> x509.Certificate:
    return x509.load_pem_x509_certificate(pem.encode())


@pytest.mark.parametrize(
    ("pem", "source"),
    [
        (SOURCE_CERT, CertificateSource("Caller-Org/app_one", "refs/tags/v1")),
        (OTHER_HOST_SOURCE_CERT, CertificateSource(None, "refs/heads/main")),
        (DEEP_PATH_SOURCE_CERT, CertificateSource(None, "refs/heads/main")),
        (BARE_SOURCE_CERT, CertificateSource(None, None)),
        (NO_ISSUER_CERT, CertificateSource(None, None)),
    ],
    ids=["not-the-san", "other-host", "deep-path", "undecodable", "absent"],
)
def test_certificate_source_reads_only_its_own_extensions(
    pem: str, source: CertificateSource
) -> None:
    assert certificate_source(_certificate(pem)) == source


def test_certificate_issuer_rejects_a_wrong_der_length() -> None:
    # The helper wrote a one-byte length, which is wrong from 128 bytes up
    assert certificate_issuer(_certificate(LONG_ISSUER_CERT)) is None


def test_certificate_issuer_reads_short_der_extension() -> None:
    assert certificate_issuer(_certificate(SHORT_ISSUER_CERT)) == ISSUER


def test_certificate_issuer_falls_back_to_the_older_extension() -> None:
    assert certificate_issuer(_certificate(OLD_ISSUER_CERT)) == ISSUER


def test_certificate_issuer_is_none_without_extension() -> None:
    assert certificate_issuer(_certificate(NO_ISSUER_CERT)) is None


# ---------------------------------------------------------------------------
# judge, then judge_owner
# ---------------------------------------------------------------------------


def test_verified_carries_signer_and_issuer() -> None:
    sidecar = DEFAULT_SIDECAR
    result, meta = _verify(sidecar)
    assert result == VerificationResult.VERIFIED, meta
    assert meta["signer"] == SIGNER_URL
    assert meta["issuer"] == ISSUER
    assert "error" not in meta


def test_verified_email_signer() -> None:
    sidecar = EMAIL_SIGNER_SIDECAR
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
    sidecar = DEFAULT_SIDECAR
    result, _meta = _verify(sidecar, expected=expected)
    assert result == VerificationResult.IDENTITY_MISMATCH


def test_certificate_without_issuer_is_identity_mismatch() -> None:
    sidecar = NO_ISSUER_SIDECAR
    result, _meta = _verify(sidecar)
    assert result == VerificationResult.IDENTITY_MISMATCH


def test_sidecar_signer_must_match_the_certificate() -> None:
    sidecar = DEFAULT_SIDECAR | {"signer": "https://github.com/attacker/evil"}
    result, _meta = _verify(sidecar)
    assert result == VerificationResult.IDENTITY_MISMATCH


def test_tampered_digest() -> None:
    sidecar = DEFAULT_SIDECAR
    result, _meta = _verify(sidecar, content=b"# TAMPERED\n")
    assert result == VerificationResult.TAMPERED


def test_corrupt_signature() -> None:
    sidecar = CORRUPT_SIGNATURE_SIDECAR
    result, _meta = _verify(sidecar)
    assert result == VerificationResult.TAMPERED


def test_invalid_certificate_pem() -> None:
    sidecar = DEFAULT_SIDECAR
    result, _meta = _verify(sidecar | {"certificate": "not-a-valid-pem"})
    assert result == VerificationResult.INVALID_CERT


def test_missing_eku() -> None:
    sidecar = NO_EKU_SIDECAR
    result, _meta = _verify(sidecar)
    assert result == VerificationResult.INVALID_CERT


def test_no_trust_root_is_invalid_cert() -> None:
    sidecar = DEFAULT_SIDECAR
    result, meta = _verify(sidecar, trusted_root=None)
    assert result == VerificationResult.INVALID_CERT
    assert "unavailable" in meta["error"]


def test_certificate_from_another_ca_is_invalid_cert() -> None:
    sidecar = DEFAULT_SIDECAR
    result, meta = _verify(sidecar, trusted_root=FixedTrustedRoot(OTHER_CA_CERT))
    assert result == VerificationResult.INVALID_CERT
    assert "chain" in meta["error"].lower()


@pytest.mark.parametrize(
    "changes",
    [
        {"rekor_set": "anVuaw=="},
        {"rekor_timestamp": "2026-01-01T00:29:30Z"},
        {"rekor_log_index": 12346},
        {"rekor_log_id": "b" * 64},
        {"rekor_log_index": 2**60},
    ],
    ids=["junk-set", "timestamp", "log-index", "log-id", "index-too-large"],
)
def test_set_that_does_not_cover_the_entry_is_invalid_cert(
    changes: dict[str, Any],
) -> None:
    sidecar = DEFAULT_SIDECAR
    result, _meta = _verify(sidecar | changes)
    assert result == VerificationResult.INVALID_CERT


# Signed with a certificate that was valid for ten minutes from 00:00


def test_expired_certificate_signed_inside_its_window_verifies() -> None:
    result, meta = _verify(LOGGED_IN_EXPIRED_WINDOW_SIDECAR)
    assert result == VerificationResult.VERIFIED, meta


def test_expired_certificate_logged_later_is_invalid_cert() -> None:
    result, meta = _verify(LOGGED_AFTER_EXPIRY_SIDECAR)
    assert result == VerificationResult.INVALID_CERT
    assert "outside" in meta["error"]


def test_expired_certificate_with_backdated_timestamp_is_invalid_cert() -> None:
    backdated = "2026-01-01T00:05:00Z"
    result, meta = _verify(LOGGED_AFTER_EXPIRY_SIDECAR | {"rekor_timestamp": backdated})
    assert result == VerificationResult.INVALID_CERT
    assert "timestamp" in meta["error"].lower()


def test_skill_id_owner_mismatch() -> None:
    sidecar = OTHER_OWNER_SIDECAR
    result, _meta = _verify(sidecar)
    assert result == VerificationResult.SKILL_ID_MISMATCH


def test_skill_id_owner_compare_ignores_case() -> None:
    sidecar = OWNER_IN_OTHER_CASE_SIDECAR
    result, meta = _verify(sidecar)
    assert result == VerificationResult.VERIFIED, meta
    assert meta["skill_id"] != SKILL_ID


# ---------------------------------------------------------------------------
# offline + strict mutual exclusion
# ---------------------------------------------------------------------------


def test_verify_skill_rejects_offline_and_strict() -> None:
    with pytest.raises(SkillSignError, match="mutually exclusive") as exc_info:
        verify_skill(
            Path("/nonexistent"),
            trust=Trust(_EXPECTED, None),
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


def test_trust_cannot_be_empty() -> None:
    with pytest.raises(SkillSignError) as exc_info:
        Trust(None, None)
    assert exc_info.value.exit_code == 10


def test_verify_skill_cannot_be_called_without_trust() -> None:
    with pytest.raises(TypeError):
        verify_skill(Path("/nonexistent"))
