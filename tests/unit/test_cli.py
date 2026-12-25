"""Unit tests for the SkillSign CLI."""

import pytest
from click.testing import CliRunner

from skillsign.app import cli
from tests.unit.material import NAMED_CERT, NAMELESS_CERT

_EXPECT = [
    "--signer",
    "https://github.com/test-org/repo",
    "--signer-issuer",
    "https://github.com/login/oauth",
]


@pytest.fixture
def runner() -> CliRunner:
    return CliRunner()


def test_cli_help_exits_zero(runner: CliRunner) -> None:
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "SKILL.md" in result.output


def test_cli_version(runner: CliRunner) -> None:
    result = runner.invoke(cli, ["--version"])
    assert result.exit_code == 0
    assert "0.2.1" in result.output


def test_auth_help(runner: CliRunner) -> None:
    result = runner.invoke(cli, ["auth", "--help"])
    assert result.exit_code == 0
    assert "login" in result.output
    assert "status" in result.output


def test_sign_help(runner: CliRunner) -> None:
    result = runner.invoke(cli, ["sign", "--help"])
    assert result.exit_code == 0


def test_verify_help(runner: CliRunner) -> None:
    result = runner.invoke(cli, ["verify", "--help"])
    assert result.exit_code == 0


def test_inspect_help(runner: CliRunner) -> None:
    result = runner.invoke(cli, ["inspect", "--help"])
    assert result.exit_code == 0


def test_unsign_help(runner: CliRunner) -> None:
    result = runner.invoke(cli, ["unsign", "--help"])
    assert result.exit_code == 0


def test_cli_lists_all_commands(runner: CliRunner) -> None:
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    for cmd in ("auth", "sign", "verify", "inspect", "unsign"):
        assert cmd in result.output


def test_exit_10_for_unknown_command(runner: CliRunner) -> None:
    result = runner.invoke(cli, ["bogus-command"])
    assert result.exit_code == 10


def test_exit_10_for_unknown_flag(runner: CliRunner) -> None:
    result = runner.invoke(cli, ["sign", "--unknown-flag"])
    assert result.exit_code == 10


def test_exit_10_for_verify_missing_required_arg(runner: CliRunner) -> None:
    result = runner.invoke(cli, ["verify"])
    assert result.exit_code == 10


def test_exit_code_constants_have_correct_values() -> None:
    from skillsign.domain.exit_codes import (
        EXIT_CLI_ERROR,
        EXIT_FAILURE,
        EXIT_POLICY_FAIL,
        EXIT_UNSIGNED,
        EXIT_VERIFIED,
    )

    assert EXIT_VERIFIED == 0
    assert EXIT_FAILURE == 1
    assert EXIT_UNSIGNED == 2
    assert EXIT_POLICY_FAIL == 3
    assert EXIT_CLI_ERROR == 10


def test_skillsign_error_default_exit_code() -> None:
    from skillsign.domain.errors import SkillSignError
    from skillsign.domain.exit_codes import EXIT_FAILURE

    err = SkillSignError("test failure")
    assert err.exit_code == EXIT_FAILURE


def test_skillsign_error_custom_exit_code() -> None:
    from skillsign.domain.errors import SkillSignError
    from skillsign.domain.exit_codes import (
        EXIT_CLI_ERROR,
        EXIT_POLICY_FAIL,
        EXIT_UNSIGNED,
    )

    err = SkillSignError("unsigned", exit_code=EXIT_UNSIGNED)
    assert err.exit_code == 2

    err = SkillSignError("policy fail", exit_code=EXIT_POLICY_FAIL)
    assert err.exit_code == 3

    err = SkillSignError("cli error", exit_code=EXIT_CLI_ERROR)
    assert err.exit_code == 10


def test_exit_severity_tampered_beats_policy_fail() -> None:
    """TAMPERED(1) + POLICY_FAIL(3) must yield exit 1, not 3."""
    from skillsign.presentation.cli import _EXIT_SEVERITY

    # Severity of 1 (TAMPERED/hard failure) must be higher than 3 (POLICY_FAIL)
    assert _EXIT_SEVERITY[1] > _EXIT_SEVERITY[3]


def test_exit_severity_policy_fail_beats_unsigned() -> None:
    """POLICY_FAIL(3) must rank above UNSIGNED(2)."""
    from skillsign.presentation.cli import _EXIT_SEVERITY

    assert _EXIT_SEVERITY[3] > _EXIT_SEVERITY[2]


def test_exit_severity_unsigned_beats_verified() -> None:
    """UNSIGNED(2) must rank above VERIFIED(0)."""
    from skillsign.presentation.cli import _EXIT_SEVERITY

    assert _EXIT_SEVERITY[2] > _EXIT_SEVERITY[0]


def test_extract_cert_names_returns_subject_and_issuer() -> None:
    from skillsign.domain.sidecar import certificate_names as _extract_cert_names

    subject_cn, issuer_cn = _extract_cert_names(NAMED_CERT)
    assert subject_cn == "SkillSign Test"
    assert issuer_cn == "SkillSign Issuer"


def test_extract_cert_names_no_cn_falls_back_to_unknown() -> None:
    from skillsign.domain.sidecar import certificate_names as _extract_cert_names

    subject_cn, issuer_cn = _extract_cert_names(NAMELESS_CERT)
    assert subject_cn == "<unknown>"
    assert issuer_cn == "<unknown>"


def test_format_inspect_output_contains_all_fields() -> None:
    from tests.adapters import format_inspect_output as _format_inspect_output

    data = {
        "signer": "https://github.com/test-org/repo",
        "skill_id": "github.com/test-org/my-skill",
        "skill_version": "1.0.0",
        "timestamp": "2026-01-01T00:00:00Z",
        "digest": "sha256:" + "a" * 64,
        "rekor_log_id": "b" * 64,
        "rekor_log_index": 12345,
        "rekor_timestamp": "2026-01-01T00:00:01Z",
        "certificate": NAMED_CERT,
    }
    output = _format_inspect_output(
        "SKILL.md", data, "SkillSign Test", "SkillSign Issuer"
    )

    assert "SKILL.md: SIGNED" in output
    assert "https://github.com/test-org/repo" in output
    assert "github.com/test-org/my-skill" in output
    assert "1.0.0" in output
    assert "2026-01-01T00:00:00Z" in output
    assert "sha256:" + "a" * 64 in output
    assert "b" * 64 in output
    assert "SkillSign Test" in output
    assert "SkillSign Issuer" in output


def test_format_inspect_output_label_alignment() -> None:
    from tests.adapters import format_inspect_output as _format_inspect_output

    data = {
        "signer": "https://github.com/test-org/repo",
        "skill_id": "github.com/test-org/my-skill",
        "skill_version": "1.0.0",
        "timestamp": "2026-01-01T00:00:00Z",
        "digest": "sha256:" + "a" * 64,
        "rekor_log_id": "b" * 64,
        "rekor_log_index": 12345,
        "rekor_timestamp": "2026-01-01T00:00:01Z",
        "certificate": NAMED_CERT,
    }
    from skillsign.domain.sidecar import certificate_names as _extract_cert_names

    subject_cn, issuer_cn = _extract_cert_names(NAMED_CERT)
    output = _format_inspect_output("SKILL.md", data, subject_cn, issuer_cn)
    lines = output.splitlines()

    # First line is the file header
    assert lines[0] == "SKILL.md: SIGNED"
    # All subsequent lines are indented
    for line in lines[1:]:
        assert line.startswith("  ")
