"""Integration tests for the SkillSign CLI — mocked OIDC and file I/O."""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from click.testing import CliRunner

from skillsign.app import cli
from skillsign.domain.errors import SkillSignError
from tests.adapters import as_sidecar
from tests.conftest import ISSUER, SIGNER_EMAIL, SIGNER_URL, FakeTrustedRoot
from tests.integration.conftest import make_skill, setup_files, sign_to_disk

_EXPECT = ["--signer", SIGNER_URL, "--signer-issuer", ISSUER]


@pytest.fixture
def runner() -> CliRunner:
    return CliRunner()


@pytest.fixture
def tmp_skill_file() -> str:
    """Create a temporary file that exists on disk for click.Path(exists=True) tests."""
    with tempfile.NamedTemporaryFile(suffix=".md", delete=False) as f:
        f.write(b"# SKILL\n")
        path = f.name
    yield path
    if os.path.exists(path):
        os.unlink(path)


# ---------------------------------------------------------------------------
# A platform without the open flags, such as Windows, exits 10
# ---------------------------------------------------------------------------

# A process of its own, so the skillsign modules are imported without the flags
_WITHOUT_OPEN_FLAGS = """
import os
del os.O_NOFOLLOW, os.O_NONBLOCK
from skillsign.app import cli
cli()
"""


@pytest.mark.parametrize("command", ["sign", "verify", "inspect", "unsign"])
def test_platform_without_open_flags_exits_10(tmp_path: Path, command: str) -> None:
    skill_path, sidecar_path = setup_files(tmp_path)
    before = sidecar_path.read_bytes()
    options = _EXPECT if command == "verify" else []

    result = subprocess.run(
        [sys.executable, "-c", _WITHOUT_OPEN_FLAGS, command, *options, skill_path],
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 10, result.stderr
    assert "Windows is not supported" in result.stderr
    assert "Traceback" not in result.stderr
    assert result.stdout == ""
    assert sidecar_path.read_bytes() == before


# The same platform, with a CI token that names a signer. The issuer is removed,
# so that no test run can start a browser login.
_AUTH_WITHOUT_OPEN_FLAGS = """
import os
del os.O_NOFOLLOW, os.O_NONBLOCK
import types
import sigstore.oidc

class Token:
    identity = "t@example.com"
    federated_issuer = "https://issuer.example.com"

    def __init__(self, raw, client_id):
        pass

    def in_validity_period(self):
        return True

sigstore.oidc.IdentityToken = Token
sigstore.oidc.detect_credential = lambda client_id: "raw"
sigstore.oidc.Issuer = None
from skillsign.app import cli
cli()
"""


@pytest.mark.parametrize("output_format", ["text", "json"])
@pytest.mark.parametrize("command", ["login", "status"])
def test_platform_without_open_flags_runs_auth(
    command: str, output_format: str
) -> None:
    result = subprocess.run(
        [
            sys.executable,
            "-c",
            _AUTH_WITHOUT_OPEN_FLAGS,
            "--format",
            output_format,
            "auth",
            command,
        ],
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    assert result.stderr == ""
    assert "t@example.com" in result.stdout
    assert "https://issuer.example.com" in result.stdout


# ---------------------------------------------------------------------------
# Verify: UNSIGNED exit code 2 (spec Section 9.3)
# ---------------------------------------------------------------------------


def test_verify_unsigned_exits_2(runner: CliRunner, tmp_skill_file: str) -> None:
    result = runner.invoke(cli, ["verify", *_EXPECT, tmp_skill_file])
    assert result.exit_code == 2
    assert "UNSIGNED" in result.output


# ---------------------------------------------------------------------------
# Unimplemented commands exit 10
# ---------------------------------------------------------------------------


def test_inspect_no_sidecar_exits_2(runner: CliRunner, tmp_skill_file: str) -> None:
    result = runner.invoke(cli, ["inspect", tmp_skill_file])
    assert result.exit_code == 2
    assert "UNSIGNED" in result.output


def test_inspect_valid_sidecar_exits_0(runner: CliRunner) -> None:
    """inspect command displays metadata from a valid sidecar and exits 0."""
    from tests.conftest import make_signed_sidecar, write_sidecar_yaml

    with tempfile.TemporaryDirectory() as tmpdir:
        skill_path = Path(tmpdir) / "SKILL.md"
        skill_content = b"# My Skill\n\nDoes stuff.\n"
        skill_path.write_bytes(skill_content)

        sidecar, _, _ = make_signed_sidecar(skill_content)
        sidecar_path = Path(str(skill_path) + ".skillsign")
        write_sidecar_yaml(sidecar, sidecar_path)

        result = runner.invoke(cli, ["inspect", str(skill_path)])

    assert result.exit_code == 0, result.output
    assert "SIGNED" in result.output
    assert sidecar["signer"] in result.output
    assert sidecar["skill_id"] in result.output
    assert sidecar["skill_version"] in result.output
    assert sidecar["digest"] in result.output
    assert sidecar["rekor_log_id"] in result.output


def test_inspect_malformed_sidecar_exits_1(runner: CliRunner) -> None:
    """inspect command reports error and exits 1 for malformed sidecar."""
    with tempfile.TemporaryDirectory() as tmpdir:
        skill_path = Path(tmpdir) / "SKILL.md"
        skill_path.write_bytes(b"# My Skill\n")

        sidecar_path = Path(str(skill_path) + ".skillsign")
        sidecar_path.write_text("version: 1\nskill_id: bad\n")

        result = runner.invoke(cli, ["inspect", str(skill_path)])

    assert result.exit_code == 1
    assert "Error:" in result.output


# ---------------------------------------------------------------------------
# unsign command
# ---------------------------------------------------------------------------


def test_unsign_deletes_sidecar_and_exits_zero(runner: CliRunner) -> None:
    with tempfile.TemporaryDirectory() as tmpdir:
        skill = Path(tmpdir) / "SKILL.md"
        sidecar = Path(str(skill) + ".skillsign")
        skill.write_text("# SKILL\n")
        sidecar.write_text("sidecar content")

        result = runner.invoke(cli, ["unsign", str(skill)])

        assert result.exit_code == 0
        assert f"Removed: {sidecar}" in result.output
        assert not sidecar.exists()
        assert skill.exists()


def test_unsign_no_sidecar_exits_2(runner: CliRunner, tmp_skill_file: str) -> None:
    result = runner.invoke(cli, ["unsign", tmp_skill_file])
    assert result.exit_code == 2
    assert "no sidecar found" in result.output


# ---------------------------------------------------------------------------
# Auth commands (mocked OIDC)
# ---------------------------------------------------------------------------


def test_auth_login_success(runner: CliRunner) -> None:
    from unittest.mock import MagicMock, patch

    mock_token = MagicMock()
    mock_token.identity = "https://github.com/testuser"
    mock_token.federated_issuer = "https://accounts.google.com"

    with patch("skillsign.infra.auth.get_identity_token", return_value=mock_token):
        result = runner.invoke(cli, ["auth", "login"])
    assert result.exit_code == 0
    assert "https://github.com/testuser" in result.output
    assert "Authenticated as:" in result.output


def test_auth_login_failure(runner: CliRunner) -> None:
    from unittest.mock import patch

    from skillsign.domain.errors import SkillSignError

    with patch(
        "skillsign.infra.auth.get_identity_token",
        side_effect=SkillSignError("OIDC failed", exit_code=10),
    ):
        result = runner.invoke(cli, ["auth", "login"])
    assert result.exit_code == 10
    assert "OIDC failed" in result.output


def test_auth_status_no_ambient(runner: CliRunner) -> None:
    from unittest.mock import patch

    with patch("skillsign.infra.auth.detect_ambient_credential", return_value=None):
        result = runner.invoke(cli, ["auth", "status"])
    assert result.exit_code == 0
    assert "Not authenticated" in result.output


def test_auth_status_with_ambient(runner: CliRunner) -> None:
    from unittest.mock import MagicMock, patch

    mock_token = MagicMock()
    mock_token.identity = (
        "https://github.com/org/repo/.github/workflows/ci.yml@refs/heads/main"
    )
    mock_token.federated_issuer = "https://token.actions.githubusercontent.com"
    mock_token.in_validity_period.return_value = True

    with (
        patch(
            "skillsign.infra.auth.detect_ambient_credential",
            return_value="fake.jwt.token",
        ),
        patch("sigstore.oidc.IdentityToken", return_value=mock_token),
    ):
        result = runner.invoke(cli, ["auth", "status"])
    assert result.exit_code == 0
    assert "Authenticated as:" in result.output


# ---------------------------------------------------------------------------
# --quiet flag suppresses stdout, exit codes unchanged
# ---------------------------------------------------------------------------


def test_quiet_verify_unsigned_suppresses_output(
    runner: CliRunner, tmp_skill_file: str
) -> None:
    result = runner.invoke(cli, ["--quiet", "verify", *_EXPECT, tmp_skill_file])
    assert result.exit_code == 2
    assert result.output == ""


def test_quiet_sign_suppresses_output(runner: CliRunner) -> None:
    from unittest.mock import patch

    with tempfile.TemporaryDirectory() as tmpdir:
        skill_path = Path(tmpdir) / "SKILL.md"
        skill_path.write_bytes(b"---\nskill_id: test/skill\nversion: '1.0'\n---\n# T\n")

        mock_sidecar = {
            "signer": "user@example.com",
            "skill_id": "test/skill",
            "skill_version": "1.0",
            "files": (),
        }
        with (
            patch(
                "skillsign.presentation.sign.sign_skill",
                return_value=as_sidecar(mock_sidecar),
            ),
            patch("skillsign.presentation.skills.write_sidecar"),
        ):
            result = runner.invoke(cli, ["--quiet", "sign", str(skill_path)])

    assert result.exit_code == 0
    assert result.output == ""


def test_quiet_with_json_format_still_suppresses(
    runner: CliRunner, tmp_skill_file: str
) -> None:
    result = runner.invoke(
        cli, ["--quiet", "--format", "json", "verify", *_EXPECT, tmp_skill_file]
    )
    assert result.exit_code == 2
    assert result.output == ""


def test_auth_status_expired_token(runner: CliRunner) -> None:
    from unittest.mock import MagicMock, patch

    mock_token = MagicMock()
    mock_token.in_validity_period.return_value = False

    with (
        patch(
            "skillsign.infra.auth.detect_ambient_credential",
            return_value="fake.jwt.token",
        ),
        patch("sigstore.oidc.IdentityToken", return_value=mock_token),
    ):
        result = runner.invoke(cli, ["auth", "status"])
    assert result.exit_code == 0
    assert "Token expired" in result.output


# ---------------------------------------------------------------------------
# Verify: --strict flag
# ---------------------------------------------------------------------------


def test_verify_strict_flag_accepted(runner: CliRunner, tmp_skill_file: str) -> None:
    result = runner.invoke(cli, ["verify", *_EXPECT, "--strict", tmp_skill_file])
    # UNSIGNED because no sidecar — but the flag was accepted without error
    assert result.exit_code == 2
    assert "UNSIGNED" in result.output


def test_verify_strict_help_text(runner: CliRunner) -> None:
    result = runner.invoke(cli, ["verify", "--help"])
    assert result.exit_code == 0
    assert "--strict" in result.output


# ---------------------------------------------------------------------------
# Verify: glob pattern expansion
# ---------------------------------------------------------------------------


def test_verify_glob_pattern_expands_multiple_files(
    runner: CliRunner, tmp_path: Path
) -> None:
    """A glob pattern matching multiple .md files runs verify on all of them."""
    (tmp_path / "a.md").write_text("# A\n")
    (tmp_path / "b.md").write_text("# B\n")
    pattern = str(tmp_path / "*.md")

    result = runner.invoke(cli, ["verify", *_EXPECT, pattern])

    # Both files are unsigned — worst exit is 2 (UNSIGNED)
    assert result.exit_code == 2
    assert "UNSIGNED" in result.output


def test_verify_glob_pattern_no_match_exits_10(
    runner: CliRunner, tmp_path: Path
) -> None:
    """A glob pattern that matches no files exits 10 with an error message."""
    pattern = str(tmp_path / "*.md")

    result = runner.invoke(cli, ["verify", *_EXPECT, pattern])

    assert result.exit_code == 10
    assert "no files matched" in result.output


def test_verify_directory_arg_finds_md_files(runner: CliRunner, tmp_path: Path) -> None:
    """Passing a directory verifies all *.md files in it."""
    (tmp_path / "SKILL.md").write_text("# SKILL\n")
    (tmp_path / "other.md").write_text("# other\n")
    (tmp_path / "readme.txt").write_text("not md\n")

    result = runner.invoke(cli, ["verify", *_EXPECT, str(tmp_path)])

    assert result.exit_code == 2
    assert "UNSIGNED" in result.output


def test_verify_directory_with_no_md_files_exits_10(
    runner: CliRunner, tmp_path: Path
) -> None:
    """A directory with no *.md files exits 10."""
    (tmp_path / "readme.txt").write_text("no md files here\n")

    result = runner.invoke(cli, ["verify", *_EXPECT, str(tmp_path)])

    assert result.exit_code == 10
    assert "no files matched" in result.output


def test_verify_glob_json_output_is_array(runner: CliRunner, tmp_path: Path) -> None:
    """--format json with a glob pattern always returns a JSON array."""
    (tmp_path / "a.md").write_text("# A\n")
    (tmp_path / "b.md").write_text("# B\n")
    pattern = str(tmp_path / "*.md")

    result = runner.invoke(cli, ["--format", "json", "verify", *_EXPECT, pattern])

    assert result.exit_code == 2
    data = json.loads(result.output)
    assert isinstance(data, list)
    assert len(data) == 2
    assert all(item["result"] == "UNSIGNED" for item in data)


def test_verify_recursive_glob(runner: CliRunner, tmp_path: Path) -> None:
    """A ** glob finds nested .md files recursively."""
    sub = tmp_path / "sub"
    sub.mkdir()
    (tmp_path / "root.md").write_text("# root\n")
    (sub / "nested.md").write_text("# nested\n")
    pattern = str(tmp_path / "**" / "*.md")

    result = runner.invoke(cli, ["verify", *_EXPECT, pattern])

    assert result.exit_code == 2
    assert result.output.count("UNSIGNED") == 2


# ---------------------------------------------------------------------------
# Verify: the expected signer and issuer
# ---------------------------------------------------------------------------


@pytest.fixture
def trust_root():
    """Fake the edge: the Sigstore trust root."""
    with patch("skillsign.infra.tuf.get_trusted_root", return_value=FakeTrustedRoot()):
        yield


@pytest.mark.parametrize(
    ("options", "missing"),
    [
        (["--signer-issuer", ISSUER], "--signer"),
        (["--signer", SIGNER_URL], "--signer-issuer"),
    ],
)
def test_verify_without_expected_signer_or_issuer_exits_10(
    runner: CliRunner,
    tmp_path: Path,
    trust_root: None,
    options: list[str],
    missing: str,
) -> None:
    skill_path, _ = setup_files(tmp_path)
    result = runner.invoke(cli, ["verify", *options, str(skill_path)])
    assert result.exit_code == 10
    assert f"Missing option '{missing}'" in result.output
    assert "VERIFIED" not in result.output


@pytest.mark.parametrize(
    "identity",
    [
        "test-org",
        "github.com/o/r/.github/workflows/ci.yml@refs/heads/v1.2",
        "git@github.com:my-org/repo",
        "mailto:a@example.com",
        "http:/github.com/a@b.c",
        "a@.",
        "a@b..c",
        "https://github.com//",
        "https://github.com/?tab=repositories",
        "https://github.com/#readme",
    ],
)
def test_verify_unusable_signer_exits_10(
    runner: CliRunner, tmp_path: Path, trust_root: None, identity: str
) -> None:
    skill_path, _ = setup_files(tmp_path)
    options = ["--signer", identity, "--signer-issuer", ISSUER]
    result = runner.invoke(cli, ["verify", *options, str(skill_path)])
    assert result.exit_code == 10
    assert "VERIFIED" not in result.output


def test_verify_wrong_signer_exits_1(
    runner: CliRunner, tmp_path: Path, trust_root: None
) -> None:
    skill_path, _ = setup_files(tmp_path)
    options = ["--signer", "https://github.com/other", "--signer-issuer", ISSUER]
    result = runner.invoke(cli, ["verify", *options, str(skill_path)])
    assert result.exit_code == 1
    assert "IDENTITY_MISMATCH" in result.output


def test_verify_text_output_shows_issuer_and_count(
    runner: CliRunner, tmp_path: Path, trust_root: None
) -> None:
    skill_path, _ = setup_files(tmp_path)
    result = runner.invoke(cli, ["verify", *_EXPECT, str(skill_path)])
    assert result.exit_code == 0, result.output
    assert f"Signer: {SIGNER_URL}" in result.output
    assert f"Issuer: {ISSUER}" in result.output
    assert result.output.endswith("1 file checked\n")


def test_verify_json_output_has_issuer(
    runner: CliRunner, tmp_path: Path, trust_root: None
) -> None:
    skill_path, _ = setup_files(tmp_path)
    result = runner.invoke(
        cli, ["--format", "json", "verify", *_EXPECT, str(skill_path)]
    )
    assert result.exit_code == 0, result.output
    assert json.loads(result.output)[0]["issuer"] == ISSUER


# ---------------------------------------------------------------------------
# Verify: every file named is checked
# ---------------------------------------------------------------------------


def test_verify_checks_the_named_file_not_a_pattern(
    runner: CliRunner, tmp_path: Path, trust_root: None
) -> None:
    named = tmp_path / "deploy[1]"
    decoy = tmp_path / "deploy1"
    named.mkdir()
    decoy.mkdir()
    (named / "SKILL.md").write_text("# unsigned\n")
    (decoy / "notes.txt").write_text("not a skill\n")

    result = runner.invoke(cli, ["verify", *_EXPECT, str(named / "SKILL.md")])

    assert result.exit_code == 2
    assert "VERIFIED" not in result.output


def test_verify_file_named_like_a_pattern_exits_10(
    runner: CliRunner, tmp_path: Path, trust_root: None
) -> None:
    skill_path, sidecar_path = setup_files(tmp_path)
    skill_path.rename(tmp_path / "*.md")
    sidecar_path.rename(tmp_path / "*.md.skillsign")
    (tmp_path / "unsigned.md").write_text("# unsigned\n")

    result = runner.invoke(cli, ["verify", *_EXPECT, str(tmp_path / "*.md")])

    assert result.exit_code == 10
    assert "[*]" in result.output
    assert "VERIFIED" not in result.output


def test_verify_unmatched_argument_exits_10_beside_a_match(
    runner: CliRunner, tmp_path: Path, trust_root: None
) -> None:
    skill_path, _ = setup_files(tmp_path)
    missing = str(tmp_path / "nothing" / "*.md")
    result = runner.invoke(cli, ["verify", *_EXPECT, str(skill_path), missing])
    assert result.exit_code == 10
    assert "VERIFIED" not in result.output


def test_verify_directory_reports_an_unsigned_nested_skill(
    runner: CliRunner, tmp_path: Path, trust_root: None
) -> None:
    (tmp_path / "signed").mkdir()
    setup_files(tmp_path / "signed")
    nested = tmp_path / ".claude" / "skills" / "x"
    nested.mkdir(parents=True)
    (nested / "SKILL.MD").write_text("# unsigned\n")

    result = runner.invoke(cli, ["verify", *_EXPECT, str(tmp_path)])

    assert result.exit_code == 2
    assert "UNSIGNED" in result.output
    assert result.output.endswith("2 files checked\n")


# ---------------------------------------------------------------------------
# File names are not options
# ---------------------------------------------------------------------------


def test_verify_file_named_like_signer_cannot_replace_the_signer(
    runner: CliRunner,
    tmp_path: Path,
    trust_root: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    setup_files(tmp_path, signer=SIGNER_EMAIL)
    injected = f"--signer={SIGNER_EMAIL}"
    (tmp_path / injected).write_text("planted\n")
    monkeypatch.chdir(tmp_path)
    expect = ["--signer", "victim@example.com", "--signer-issuer", ISSUER]

    result = runner.invoke(cli, ["verify", *expect, injected, "SKILL.md"])

    assert result.exit_code == 10
    assert "like an option" in result.output
    assert "VERIFIED" not in result.output


@pytest.mark.parametrize("name", ["--help", "--strict"])
def test_verify_file_named_like_an_option_exits_10(
    runner: CliRunner, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, name: str
) -> None:
    (tmp_path / "SKILL.md").write_text("# unsigned\n")
    (tmp_path / name).mkdir()
    monkeypatch.chdir(tmp_path)

    result = runner.invoke(cli, ["verify", *_EXPECT, name, "SKILL.md"])

    assert result.exit_code == 10
    assert "like an option" in result.output


@pytest.mark.parametrize("command", ["sign", "inspect", "unsign"])
def test_single_file_command_refuses_a_file_named_help(
    runner: CliRunner, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, command: str
) -> None:
    (tmp_path / "--help").write_text("planted\n")
    monkeypatch.chdir(tmp_path)

    result = runner.invoke(cli, [command, "--help"])

    assert result.exit_code == 10


def test_verify_after_double_dash_takes_names_as_files(
    runner: CliRunner,
    tmp_path: Path,
    trust_root: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    (tmp_path / "--help").write_text("# unsigned\n")
    monkeypatch.chdir(tmp_path)

    result = runner.invoke(cli, ["verify", *_EXPECT, "--", "--help"])

    assert result.exit_code == 2
    assert "--help: UNSIGNED" in result.output


def _skills_beside_a_double_dash_directory(root: Path) -> None:
    """Create a signed good/SKILL.md beside an unsigned --/SKILL.md."""
    (root / "good").mkdir()
    setup_files(root / "good")
    (root / "--").mkdir()
    (root / "--" / "SKILL.md").write_text("# unsigned\n")


@pytest.mark.parametrize("args", [["--", "good"], ["--"]])
def test_verify_path_called_double_dash_is_not_dropped(
    runner: CliRunner,
    tmp_path: Path,
    trust_root: None,
    monkeypatch: pytest.MonkeyPatch,
    args: list[str],
) -> None:
    _skills_beside_a_double_dash_directory(tmp_path)
    monkeypatch.chdir(tmp_path)

    result = runner.invoke(cli, ["verify", *_EXPECT, *args])

    assert result.exit_code == 10
    assert "'--' is a path here" in result.output
    assert "VERIFIED" not in result.output


@pytest.mark.parametrize("args", [["--", "--", "good"], ["./--", "./good"], ["*"]])
def test_verify_checks_a_path_called_double_dash_when_named(
    runner: CliRunner,
    tmp_path: Path,
    trust_root: None,
    monkeypatch: pytest.MonkeyPatch,
    args: list[str],
) -> None:
    _skills_beside_a_double_dash_directory(tmp_path)
    monkeypatch.chdir(tmp_path)

    result = runner.invoke(cli, ["verify", *_EXPECT, *args])

    assert result.exit_code == 2
    assert "UNSIGNED" in result.output
    assert result.output.endswith("2 files checked\n")


@pytest.mark.parametrize("command", [[], ["auth"]])
def test_bare_group_prints_its_help_over_several_lines(
    runner: CliRunner, command: list[str]
) -> None:
    result = runner.invoke(cli, command)

    assert result.exit_code == 10
    assert "\\n" not in result.output
    assert "\nCommands:\n" in result.output


@pytest.mark.parametrize(
    ("option", "value"),
    [("--signer", SIGNER_URL), ("--signer-issuer", ISSUER)],
)
def test_verify_repeated_expectation_exits_10(
    runner: CliRunner,
    tmp_path: Path,
    trust_root: None,
    option: str,
    value: str,
) -> None:
    skill_path, _ = setup_files(tmp_path)

    result = runner.invoke(cli, ["verify", *_EXPECT, option, value, str(skill_path)])

    assert result.exit_code == 10
    assert "only once" in result.output
    assert "VERIFIED" not in result.output


# ---------------------------------------------------------------------------
# Unprintable characters cannot add lines to the output
# ---------------------------------------------------------------------------


def test_verify_escapes_newlines_in_a_file_name(
    runner: CliRunner, tmp_path: Path, trust_root: None
) -> None:
    forged = tmp_path / "x\nSKILL.md: VERIFIED\n.md"
    forged.write_text("# unsigned\n")

    result = runner.invoke(cli, ["verify", *_EXPECT, str(forged)])

    assert result.exit_code == 2
    assert len(result.output.splitlines()) == 2
    assert "x\\nSKILL.md: VERIFIED\\n.md: UNSIGNED" in result.output


def test_verify_escapes_newlines_in_a_sidecar_error(
    runner: CliRunner, tmp_path: Path, trust_root: None
) -> None:
    skill_path = tmp_path / "SKILL.md"
    skill_path.write_text("# skill\n")
    Path(f"{skill_path}.skillsign").write_text("SKILL.md: VERIFIED\n  x: [\n")

    result = runner.invoke(cli, ["verify", *_EXPECT, str(skill_path)])

    assert result.exit_code == 1
    assert len(result.output.splitlines()) == 3


def test_usage_error_escapes_newlines_in_a_file_name(runner: CliRunner) -> None:
    result = runner.invoke(cli, ["inspect", __file__, "x\nVERIFIED"])

    assert result.exit_code == 10
    assert "x\\nVERIFIED" in result.output


# ---------------------------------------------------------------------------
# Version 1 sidecars, sidecars that are not files, and files that cannot be read
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("command", [["verify", *_EXPECT], ["inspect"]])
@pytest.mark.parametrize("with_log_index", [True, False])
def test_version_1_sidecar_fails_and_says_to_sign_again(
    runner: CliRunner, tmp_path: Path, command: list[str], with_log_index: bool
) -> None:
    skill_path, sidecar_path = setup_files(tmp_path)
    text = sidecar_path.read_text().replace("version: 2", "version: 1")
    if not with_log_index:
        text = text.replace("rekor_log_index: 12345\n", "")
    sidecar_path.write_text(text)

    result = runner.invoke(cli, [*command, str(skill_path)])

    assert result.exit_code == 1
    assert "skillsign sign --force" in result.output


@pytest.mark.parametrize("kind", ["link", "dangling", "fifo"])
def test_inspect_of_a_sidecar_that_is_not_a_file_exits_1(
    runner: CliRunner, tmp_path: Path, kind: str
) -> None:
    skill_file = make_skill(tmp_path)
    sidecar_path = tmp_path / "SKILL.md.skillsign"
    if kind == "fifo":
        os.mkfifo(sidecar_path)
    else:
        sidecar_path.symlink_to("SKILL.md" if kind == "link" else "nothing")

    result = runner.invoke(cli, ["inspect", str(skill_file)])

    assert result.exit_code == 1
    assert "not a regular file" in result.output


def test_unsign_removes_a_dangling_link(runner: CliRunner, tmp_path: Path) -> None:
    skill_file = make_skill(tmp_path)
    sidecar_path = tmp_path / "SKILL.md.skillsign"
    sidecar_path.symlink_to("nothing")

    result = runner.invoke(cli, ["unsign", str(skill_file)])

    assert result.exit_code == 0, result.output
    assert not sidecar_path.is_symlink()


def test_sign_force_writes_over_a_sidecar_spelled_another_way(
    runner: CliRunner, tmp_path: Path, sigstore: object
) -> None:
    skill_file = make_skill(tmp_path)
    (tmp_path / "skill.md.SKILLSIGN").write_text("old")

    result = runner.invoke(cli, ["sign", "--force", str(skill_file)])

    assert result.exit_code == 0, result.output
    assert [p.name.casefold() for p in tmp_path.glob("*.*")].count(
        "skill.md.skillsign"
    ) == 1
    verified = runner.invoke(cli, ["verify", *_EXPECT, str(skill_file)])
    assert verified.exit_code == 0, verified.output


def _tampered_beside_unreadable(root: Path) -> tuple[Path, Path]:
    """Create a tampered skill and a signed one with an unreadable file."""
    tampered = make_skill(root / "a")
    sign_to_disk(tampered)
    tampered.write_text("changed")
    unreadable = make_skill(root / "b")
    sign_to_disk(unreadable)
    (unreadable.parent / "scripts" / "run.sh").chmod(0)
    return tampered, unreadable


@pytest.mark.skipif(os.geteuid() == 0, reason="permissions do not apply")
@pytest.mark.parametrize("output_format", ["text", "json"])
def test_unreadable_file_does_not_lose_the_other_results(
    runner: CliRunner, tmp_path: Path, sigstore: object, output_format: str
) -> None:
    tampered, unreadable = _tampered_beside_unreadable(tmp_path)
    args = ["--format", output_format, "verify", *_EXPECT]

    both = runner.invoke(cli, [*args, str(unreadable), str(tampered)])
    alone = runner.invoke(cli, [*args, str(unreadable)])

    assert both.exit_code == 1, both.output
    assert alone.exit_code == 10, alone.output
    assert "cannot read" in both.stderr
    if output_format == "json":
        results = json.loads(both.stdout)
        assert [item["result"] for item in results] == ["ERROR", "TAMPERED"]
    else:
        assert "TAMPERED" in both.stdout


def test_unexpected_error_from_one_file_counts_as_exit_10(
    runner: CliRunner, tmp_path: Path
) -> None:
    skill_path, _ = setup_files(tmp_path)

    with patch(
        "skillsign.presentation.verify.verify_skill", side_effect=RuntimeError("boom")
    ):
        result = runner.invoke(cli, ["verify", *_EXPECT, str(skill_path)])

    assert result.exit_code == 10
    assert "ERROR" in result.stderr
    assert "boom" in result.stderr


# ---------------------------------------------------------------------------
# The files are named and shown, and no name adds a line of output
# ---------------------------------------------------------------------------


def test_verify_names_every_differing_file_in_text_and_json(
    runner: CliRunner, tmp_path: Path, sigstore: object
) -> None:
    skill_file = make_skill(tmp_path)
    sign_to_disk(skill_file)
    skill_file.write_text("changed")
    (tmp_path / "scripts" / "run.sh").unlink()
    (tmp_path / "add\ned").write_text("new")

    text = runner.invoke(cli, ["verify", *_EXPECT, str(skill_file)])
    as_json = runner.invoke(
        cli, ["--format", "json", "verify", *_EXPECT, str(skill_file)]
    )

    assert text.exit_code == as_json.exit_code == 1
    expected = [
        "changed: SKILL.md",
        "added: add\\ned (name that cannot be signed)",
        "removed: scripts/run.sh",
    ]
    assert [line.strip() for line in text.output.splitlines()[2:5]] == expected
    error = json.loads(as_json.output)[0]["error"]
    assert [line.strip() for line in error.splitlines()[1:]] == expected


def test_verify_past_a_limit_names_the_limit(
    runner: CliRunner,
    tmp_path: Path,
    sigstore: object,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    skill_file = make_skill(tmp_path)
    sign_to_disk(skill_file)
    monkeypatch.setattr("skillsign.domain.skill_tree.MAX_FILES", 2)

    result = runner.invoke(cli, ["verify", *_EXPECT, str(skill_file)])

    assert result.exit_code == 1
    assert "more than 2 files" in result.output


def test_nested_directory_name_adds_no_line_and_is_escaped(
    runner: CliRunner, tmp_path: Path, trust_root: None
) -> None:
    nested = tmp_path / "x\nSKILL.md: VERIFIED\u202e\u2028"
    nested.mkdir()
    setup_files(nested)

    verified = runner.invoke(cli, ["verify", *_EXPECT, str(tmp_path)])
    inspected = runner.invoke(cli, ["inspect", str(nested / "SKILL.md")])

    escaped = "x\\nSKILL.md: VERIFIED\\u202e\\u2028"
    assert verified.output.count("\n") == 5
    assert f"{escaped}/SKILL.md: VERIFIED" in verified.output
    assert f"{escaped}/SKILL.md: SIGNED" in inspected.output
    assert "\u202e" not in verified.output + inspected.output


def test_sign_shows_the_files_before_asking_for_a_token(
    runner: CliRunner, tmp_path: Path, sigstore: MagicMock
) -> None:
    skill_file = make_skill(tmp_path)
    (tmp_path / ".env").write_text("KEY=1")
    sigstore.side_effect = SkillSignError("no token", exit_code=10)

    result = runner.invoke(cli, ["sign", str(skill_file)])

    assert result.exit_code == 10
    assert result.stderr.splitlines() == [
        "Files to sign (4):",
        "  .env",
        "  SKILL.md",
        "  scripts/run.sh",
        "  skillsign.yaml",
        "Warning: hidden files are included: .env",
        "Error: no token",
    ]


def test_sign_and_inspect_list_the_files(
    runner: CliRunner, tmp_path: Path, sigstore: object
) -> None:
    skill_file = make_skill(tmp_path)
    files = ["SKILL.md", "scripts/run.sh", "skillsign.yaml"]

    signed = runner.invoke(cli, ["--format", "json", "sign", str(skill_file)])
    inspected = runner.invoke(cli, ["--format", "json", "inspect", str(skill_file)])
    text = runner.invoke(cli, ["inspect", str(skill_file)])

    assert json.loads(signed.stdout)["files"] == files
    assert json.loads(inspected.stdout)["files"] == files
    assert "Timestamp (unsigned):" in text.output
    assert "Files:                 3\n    SKILL.md\n" in text.output


def test_quiet_sign_lists_nothing(
    runner: CliRunner, tmp_path: Path, sigstore: object
) -> None:
    result = runner.invoke(cli, ["--quiet", "sign", str(make_skill(tmp_path))])
    assert result.exit_code == 0
    assert result.output == ""


# ---------------------------------------------------------------------------
# A directory with a SKILL.md is one skill
# ---------------------------------------------------------------------------


def test_verify_directory_fails_for_an_altered_sibling_md(
    runner: CliRunner, tmp_path: Path, sigstore: object
) -> None:
    skill_file = make_skill(tmp_path)
    reference = tmp_path / "reference.md"
    reference.write_text("# reference\n")
    sign_to_disk(skill_file)

    before = runner.invoke(cli, ["verify", *_EXPECT, str(tmp_path)])
    reference.write_text("# altered\n")
    after = runner.invoke(cli, ["verify", *_EXPECT, str(tmp_path)])

    assert before.exit_code == 0, before.output
    assert before.output.endswith("1 file checked\n")
    assert after.exit_code == 1
    assert "changed: reference.md" in after.output


def test_verify_help_says_a_skill_directory_is_one_skill(runner: CliRunner) -> None:
    result = runner.invoke(cli, ["verify", "--help"])
    assert "is one skill" in " ".join(result.output.split())
