"""Integration tests for the SkillSign CLI — faked identity provider and real files."""

import base64
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any
from unittest.mock import patch

import pytest
from click.testing import CliRunner, Result
from sigstore.models import TrustedRoot
from sigstore.oidc import Issuer

from skillsign.app import cli
from skillsign.domain.errors import SkillSignError
from skillsign.infra import policy as policy_source
from skillsign.infra.rekor import RekorRecord
from skillsign.presentation.edges import Edges
from tests.adapters import log_entry_from_sidecar, read_sidecar
from tests.conftest import (
    ISSUER,
    SIGNER_EMAIL,
    SIGNER_URL,
    file_entry,
    make_signed_sidecar,
    make_trust_root,
    write_sidecar_yaml,
)
from tests.integration.conftest import make_skill, setup_files, sign_to_disk
from tests.integration.fake_edges import (
    AMBIENT,
    RunOutToken,
    fake_edges,
    make_jwt,
    push_past,
    trust_config,
)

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
    token = make_jwt(email="https://github.com/testuser")

    with patch(AMBIENT, return_value=token):
        result = runner.invoke(cli, ["auth", "login"])
    assert result.exit_code == 0
    assert "https://github.com/testuser" in result.output
    assert "Authenticated as:" in result.output


def test_auth_login_failure(runner: CliRunner) -> None:
    with (
        patch(AMBIENT, return_value=None),
        patch.object(Issuer, "__init__", side_effect=ConnectionError("OIDC failed")),
    ):
        result = runner.invoke(cli, ["auth", "login"])
    assert result.exit_code == 10
    assert "OIDC failed" in result.output


def test_auth_status_no_ambient(runner: CliRunner) -> None:
    with patch(AMBIENT, return_value=None):
        result = runner.invoke(cli, ["auth", "status"])
    assert result.exit_code == 0
    assert "Not authenticated" in result.output


def test_auth_status_with_ambient(runner: CliRunner) -> None:
    token = make_jwt(
        iss="https://token.actions.githubusercontent.com",
        sub="https://github.com/org/repo/.github/workflows/ci.yml@refs/heads/main",
    )

    with patch(AMBIENT, return_value=token):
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
    with tempfile.TemporaryDirectory() as tmpdir:
        skill_path = Path(tmpdir) / "SKILL.md"
        skill_path.write_bytes(b"---\nskill_id: test/skill\nversion: '1.0'\n---\n# T\n")
        (Path(tmpdir) / "skillsign.yaml").write_text(
            "skill_id: github.com/test/skill\nskill_version: '1.0'\n"
        )

        result = runner.invoke(
            cli, ["--quiet", "sign", str(skill_path)], obj={"edges": fake_edges()}
        )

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
    edges = fake_edges(
        ambient_credential=lambda: "fake.jwt.token",
        read_token=lambda raw_token: RunOutToken(),
    )

    result = runner.invoke(cli, ["auth", "status"], obj={"edges": edges})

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
    with trust_config():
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

    def broken_trust_root(*, offline: bool) -> None:
        raise RuntimeError("boom")

    result = runner.invoke(
        cli,
        ["verify", *_EXPECT, str(skill_path)],
        obj={"edges": fake_edges(trust_root=broken_trust_root)},
    )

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
    runner: CliRunner, tmp_path: Path, sigstore: object
) -> None:
    skill_file = make_skill(tmp_path)
    sign_to_disk(skill_file)
    push_past(tmp_path, "MAX_FILES")

    result = runner.invoke(cli, ["verify", *_EXPECT, str(skill_file)])

    assert result.exit_code == 1
    assert "more than 1000 files" in result.output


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
    runner: CliRunner, tmp_path: Path
) -> None:
    skill_file = make_skill(tmp_path)
    (tmp_path / ".env").write_text("KEY=1")

    def no_token() -> None:
        raise SkillSignError("no token", exit_code=10)

    result = runner.invoke(
        cli,
        ["sign", str(skill_file)],
        obj={"edges": fake_edges(identity_token=no_token)},
    )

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


# ---------------------------------------------------------------------------
# Verify against a trust policy
# ---------------------------------------------------------------------------

_POLICY_HEAD = "version: 1\ndefault: deny\nrules:\n"
_ALLOW_SIGNER = f"  - allow:\n      signer: {SIGNER_URL}\n      issuer: {ISSUER}\n"
_ALLOW_OTHER = (
    f"  - allow:\n      signer: https://github.com/other/repo\n      issuer: {ISSUER}\n"
)


def _write_policy(tmp_path: Path, rules: str = _ALLOW_SIGNER) -> Path:
    path = tmp_path / "policy.yaml"
    path.write_text(_POLICY_HEAD + rules)
    return path


def _skill(tmp_path: Path, name: str = "skill", **kwargs: Any) -> Path:
    """Create a signed skill in a directory of its own. Returns its SKILL.md."""
    directory = tmp_path / name
    directory.mkdir()
    return setup_files(directory, **kwargs)[0]


def _invoke(*args: str | Path, edges: Edges | None = None) -> Result:
    return CliRunner().invoke(
        cli,
        ["--format", "json", "verify", *map(str, args)],
        obj={"edges": edges or fake_edges()},
    )


def _rows(result: Result) -> list[dict[str, Any]]:
    return json.loads(result.stdout)


@pytest.mark.parametrize(
    "trust",
    ["signer", "policy", "both"],
)
def test_each_way_of_stating_trust_verifies(tmp_path: Path, trust: str) -> None:
    policy = ["--policy", str(_write_policy(tmp_path))]
    options = {"signer": _EXPECT, "policy": policy, "both": _EXPECT + policy}[trust]

    result = _invoke(*options, _skill(tmp_path))

    assert result.exit_code == 0, result.output
    assert _rows(result)[0]["result"] == "VERIFIED"
    assert _rows(result)[0]["issuer"] == ISSUER


@pytest.mark.parametrize(
    ("rules", "reason"),
    [
        (_ALLOW_OTHER, "no rule matched"),
        (f"  - deny:\n      signer: {SIGNER_URL}\n", "rule 1 denies"),
    ],
)
def test_denied_signature_is_policy_fail(
    tmp_path: Path, rules: str, reason: str
) -> None:
    result = _invoke("--policy", _write_policy(tmp_path, rules), _skill(tmp_path))

    assert result.exit_code == 3, result.output
    assert _rows(result)[0]["result"] == "POLICY_FAIL"
    assert reason in _rows(result)[0]["error"]


def test_signer_and_policy_must_both_pass(tmp_path: Path) -> None:
    other = ["--signer", "https://github.com/other/repo", "--signer-issuer", ISSUER]
    policy = _write_policy(tmp_path)

    result = _invoke(*other, "--policy", policy, _skill(tmp_path))

    assert result.exit_code == 1, result.output
    assert _rows(result)[0]["result"] == "IDENTITY_MISMATCH"


@pytest.mark.parametrize(
    ("damage", "expected"),
    [("tamper", "TAMPERED"), ("malformed", "MALFORMED_SIDECAR")],
)
def test_policy_leaves_a_hard_failure_as_it_is(
    tmp_path: Path, damage: str, expected: str
) -> None:
    skill = _skill(tmp_path)
    if damage == "tamper":
        skill.write_bytes(b"changed\n")
    else:
        Path(f"{skill}.skillsign").write_text("version: 2\n")

    result = _invoke("--policy", _write_policy(tmp_path, _ALLOW_OTHER), skill)

    assert result.exit_code == 1, result.output
    assert _rows(result)[0]["result"] == expected


def test_sidecar_naming_an_allowed_signer_over_another_certificate(
    tmp_path: Path,
) -> None:
    skill = _skill(
        tmp_path,
        signer="https://github.com/attacker/repo",
        override_signer_in_sidecar=SIGNER_URL,
    )

    result = _invoke("--policy", _write_policy(tmp_path), skill)

    assert result.exit_code == 1, result.output
    assert _rows(result)[0]["result"] == "IDENTITY_MISMATCH"


def test_worst_exit_across_files_under_a_policy(tmp_path: Path) -> None:
    good = _skill(tmp_path, "good")
    unsigned = _skill(tmp_path, "unsigned")
    Path(f"{unsigned}.skillsign").unlink()
    tampered = _skill(tmp_path, "tampered")
    tampered.write_bytes(b"changed\n")
    policy = _write_policy(tmp_path)

    assert _invoke("--policy", policy, good, unsigned).exit_code == 3
    assert _invoke("--policy", policy, good, unsigned, tampered).exit_code == 1


@pytest.mark.parametrize(("options", "code"), [("policy", 3), ("signer", 2)])
def test_exit_code_of_an_unsigned_file(tmp_path: Path, options: str, code: int) -> None:
    skill = _skill(tmp_path)
    Path(f"{skill}.skillsign").unlink()
    stated = _EXPECT if options == "signer" else ["--policy", _write_policy(tmp_path)]

    result = _invoke(*stated, skill)

    assert result.exit_code == code, result.output
    assert _rows(result)[0]["result"] == "UNSIGNED"
    assert _rows(result)[0]["exit_code"] == code


@pytest.mark.parametrize(
    "options",
    [
        [],
        ["--signer", SIGNER_URL],
        ["--signer-issuer", ISSUER],
        ["--signer", SIGNER_URL, "--policy"],
        ["--signer-issuer", ISSUER, "--policy"],
    ],
)
def test_missing_or_half_stated_trust_exits_10(
    tmp_path: Path, options: list[str]
) -> None:
    if options[-1:] == ["--policy"]:
        options = [*options, str(_write_policy(tmp_path))]

    result = _invoke(*options, _skill(tmp_path))

    assert result.exit_code == 10
    assert "Missing" in result.stderr
    assert result.stdout == ""


@pytest.mark.parametrize(
    "policy", ["missing", "directory", "too-large", "malformed", "twice", "pipe"]
)
def test_unusable_policy_exits_10_with_no_file_result(
    tmp_path: Path, policy: str
) -> None:
    good = _write_policy(tmp_path)
    paths = {
        "missing": tmp_path / "nowhere.yaml",
        "directory": tmp_path,
        "too-large": tmp_path / "large.yaml",
        "malformed": tmp_path / "bad.yaml",
        "twice": good,
        "pipe": tmp_path / "pipe",
    }
    paths["too-large"].write_text(good.read_text() + "#" * 65_536)
    paths["malformed"].write_text("version: 1\ndefault: allow\n")
    os.mkfifo(paths["pipe"])
    options = ["--policy", paths[policy]]
    if policy == "twice":
        options += options

    result = _invoke(*_EXPECT, *options, _skill(tmp_path))

    assert result.exit_code == 10, result.output
    assert result.stdout == ""
    assert "Traceback" not in result.stderr


@pytest.mark.parametrize("where", ["working", "parent", "beside"])
def test_policy_file_lying_around_is_ignored(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, where: str
) -> None:
    directory = tmp_path / "parent" / "skill"
    directory.mkdir(parents=True)
    content = b"# Skill\n"
    (directory / "SKILL.md").write_bytes(content)
    permissive = (_POLICY_HEAD + _ALLOW_SIGNER).encode()
    entries = [file_entry("SKILL.md", content)]
    if where == "beside":
        (directory / ".skillsign-policy.yaml").write_bytes(permissive)
        entries.append(file_entry(".skillsign-policy.yaml", permissive))
    else:
        place = tmp_path if where == "working" else directory.parent
        (place / ".skillsign-policy.yaml").write_bytes(permissive)
    sidecar, _, _ = make_signed_sidecar(entries)
    write_sidecar_yaml(sidecar, directory / "SKILL.md.skillsign")
    monkeypatch.chdir(tmp_path)

    untrusting = _invoke(
        "--policy", _write_policy(tmp_path, _ALLOW_OTHER), directory / "SKILL.md"
    )
    stated_none = _invoke(directory / "SKILL.md")

    assert untrusting.exit_code == 3, untrusting.output
    assert stated_none.exit_code == 10


def test_policy_with_max_age_days_queries_rekor(tmp_path: Path) -> None:
    skill = _skill(tmp_path)
    policy = _write_policy(tmp_path, _ALLOW_SIGNER + "      max_age_days: 1\n")
    asked: list[int] = []

    def another_entry(log_index: int) -> RekorRecord:
        asked.append(log_index)
        return RekorRecord(body="e30=", integratedTime=1, logID="b" * 64, logIndex=1)

    result = _invoke(
        "--policy", policy, skill, edges=fake_edges(rekor_entry=another_entry)
    )

    assert asked
    assert result.exit_code == 1, result.output
    assert _rows(result)[0]["result"] == "INVALID_CERT"


def test_signature_past_max_age_days_is_policy_fail(tmp_path: Path) -> None:
    skill = _skill(tmp_path)
    policy = _write_policy(tmp_path, _ALLOW_SIGNER + "      max_age_days: 1\n")
    record = log_entry_from_sidecar(read_sidecar(Path(f"{skill}.skillsign")))
    held = RekorRecord(
        body=base64.b64encode(record.body).decode(),
        integratedTime=record.integrated_time,
        logID=record.log_id,
        logIndex=record.log_index,
    )
    later = datetime.now(UTC) + timedelta(days=2)

    result = _invoke(
        "--policy",
        policy,
        skill,
        edges=fake_edges(rekor_entry=lambda _: held, now=lambda: later),
    )

    assert result.exit_code == 3, result.output


# The signed skill_id is github.com/test-org/my-skill
_OTHER_OWNER = "https://github.com/other-org/repo"
_LAX = "require_signer_id_match: false\n"


def _mismatched(tmp_path: Path, extra: str, allowed: str) -> tuple[Path, Path]:
    """Create a skill signed by another owner, and a policy for ``allowed``."""
    skill = _skill(tmp_path, signer=_OTHER_OWNER)
    rule = f"  - allow:\n      signer: {allowed}\n      issuer: {ISSUER}\n"
    policy = tmp_path / "policy.yaml"
    policy.write_text(_POLICY_HEAD + rule + extra)
    return skill, policy


def test_owner_mismatch_is_a_warning_when_the_policy_says_so(tmp_path: Path) -> None:
    skill, policy = _mismatched(tmp_path, _LAX, _OTHER_OWNER)

    result = _invoke("--policy", policy, skill)
    text = CliRunner().invoke(
        cli,
        ["verify", "--policy", str(policy), str(skill)],
        obj={"edges": fake_edges()},
    )

    assert result.exit_code == 0, result.output
    assert _rows(result)[0]["result"] == "VERIFIED"
    assert "Owner mismatch" in _rows(result)[0]["warnings"][0]
    assert "Warning: Owner mismatch" in text.stdout


def test_owner_mismatch_warning_does_not_get_past_the_policy(tmp_path: Path) -> None:
    skill, policy = _mismatched(tmp_path, _LAX, SIGNER_URL)

    result = _invoke("--policy", policy, skill)

    assert result.exit_code == 3, result.output
    assert _rows(result)[0]["result"] == "POLICY_FAIL"
    assert "Owner mismatch" in _rows(result)[0]["warnings"][0]


@pytest.mark.parametrize("setting", ["", "require_signer_id_match: true\n", None])
def test_owner_mismatch_fails_unless_the_policy_turns_it_off(
    tmp_path: Path, setting: str | None
) -> None:
    skill, policy = _mismatched(tmp_path, setting or "", _OTHER_OWNER)
    stated = ["--policy", policy]
    if setting is None:
        stated = ["--signer", _OTHER_OWNER, "--signer-issuer", ISSUER]

    result = _invoke(*stated, skill)

    assert result.exit_code == 1, result.output
    assert _rows(result)[0]["result"] == "SKILL_ID_MISMATCH"
    assert _rows(result)[0]["warnings"] == []


def test_error_entry_has_an_empty_warnings_list(tmp_path: Path) -> None:
    skill = _skill(tmp_path)
    script = skill.parent / "unreadable"
    script.write_bytes(b"")
    script.chmod(0)

    result = _invoke(*_EXPECT, skill)

    [row] = _rows(result)
    assert row["result"] == "ERROR"
    assert row["warnings"] == []


# ---------------------------------------------------------------------------
# --policy-digest and --signer-org
# ---------------------------------------------------------------------------

_ACTIONS = "https://token.actions.githubusercontent.com"
_WORKFLOW = "https://github.com/test-org/repo/.github/workflows/s.yml@refs/heads/main"


def _digest(path: Path) -> str:
    return f"sha256:{hashlib.sha256(path.read_bytes()).hexdigest()}"


def test_the_right_policy_digest_verifies(tmp_path: Path) -> None:
    policy = _write_policy(tmp_path)

    result = _invoke(
        "--policy", policy, "--policy-digest", _digest(policy), _skill(tmp_path)
    )

    assert result.exit_code == 0, result.output


@pytest.mark.parametrize(
    "case",
    ["wrong", "uppercase", "short", "no-prefix", "empty", "no-policy", "twice"],
)
def test_bad_policy_digest_exits_10(tmp_path: Path, case: str) -> None:
    policy = _write_policy(tmp_path)
    right = _digest(policy)
    value = {
        "wrong": "sha256:" + "0" * 64,
        "uppercase": "sha256:" + right.removeprefix("sha256:").upper(),
        "short": right[:-1],
        "no-prefix": right.removeprefix("sha256:"),
        "empty": "",
    }.get(case, right)
    options = ["--policy", policy, "--policy-digest", value]
    if case == "no-policy":
        options = [*_EXPECT, "--policy-digest", value]
    elif case == "twice":
        options += ["--policy-digest", value]

    result = _invoke(*options, _skill(tmp_path))

    assert result.exit_code == 10, result.output
    assert result.stdout == ""


def test_policy_file_is_read_once(tmp_path: Path) -> None:
    policy = _write_policy(tmp_path)
    skills = [_skill(tmp_path, "one"), _skill(tmp_path, "two")]

    with patch.object(
        policy_source, "read_bytes", wraps=policy_source.read_bytes
    ) as read:
        result = _invoke(
            "--policy", policy, "--policy-digest", _digest(policy), *skills
        )

    assert result.exit_code == 0, result.output
    assert read.call_count == 1


def test_signer_org_verifies_a_workflow_of_the_organisation(tmp_path: Path) -> None:
    skill = _skill(tmp_path, signer=_WORKFLOW, issuer=_ACTIONS)

    result = _invoke("--signer-org", "test-org", skill)

    assert result.exit_code == 0, result.output
    assert _rows(result)[0]["result"] == "VERIFIED"


@pytest.mark.parametrize(
    ("signer", "issuer"),
    [(_WORKFLOW, ISSUER), (SIGNER_URL, _ACTIONS)],
)
def test_signer_org_denies_any_other_signer(
    tmp_path: Path, signer: str, issuer: str
) -> None:
    skill = _skill(tmp_path, signer=signer, issuer=issuer)

    result = _invoke("--signer-org", "test-org", skill)

    assert result.exit_code == 3, result.output
    assert _rows(result)[0]["result"] == "POLICY_FAIL"


def test_unsigned_file_under_signer_org_exits_3(tmp_path: Path) -> None:
    skill = _skill(tmp_path)
    Path(f"{skill}.skillsign").unlink()

    result = _invoke("--signer-org", "test-org", skill)

    assert result.exit_code == 3, result.output
    assert _rows(result)[0]["result"] == "UNSIGNED"


@pytest.mark.parametrize(
    "options",
    [
        ["--signer-org", "Test-Org"],
        ["--signer-org", ""],
        ["--signer-org", "test-org", "--signer-org", "test-org"],
        ["--signer-org", "test-org", "--signer", SIGNER_URL],
        ["--signer-org", "test-org", "--signer-issuer", ISSUER],
        ["--signer-org", "test-org", "--policy", "POLICY"],
    ],
)
def test_unusable_signer_org_exits_10(tmp_path: Path, options: list[str]) -> None:
    policy = str(_write_policy(tmp_path))
    options = [policy if option == "POLICY" else option for option in options]

    result = _invoke(*options, _skill(tmp_path))

    assert result.exit_code == 10, result.output
    assert result.stdout == ""


def test_missing_trust_names_every_way_to_state_it(tmp_path: Path) -> None:
    result = _invoke(_skill(tmp_path))

    assert result.exit_code == 10
    for option in ("--signer", "--signer-issuer", "--signer-org", "--policy"):
        assert option in result.stderr


# ---------------------------------------------------------------------------
# --offline and --offline-age-skip
# ---------------------------------------------------------------------------

_UNCHECKED = "cached trust data was not checked"


def _never(*_: object, **__: object) -> None:
    raise AssertionError("an edge that reaches the network was called")


def _offline_only(*, offline: bool) -> TrustedRoot:
    assert offline, "an offline run asked for refreshed trust data"
    return make_trust_root()


def _cached_trust_root(*, offline: bool) -> TrustedRoot:
    return make_trust_root()


def _cached_edges(**changes: Any) -> Edges:
    edges = {"trust_root": _offline_only, "rekor_entry": _never}
    return fake_edges(**(edges | changes))


def _run(*args: str | Path, edges: Edges | None = None) -> Result:
    """Run the command line as typed, group options first."""
    return CliRunner().invoke(
        cli, [*map(str, args)], obj={"edges": edges or _cached_edges()}
    )


@pytest.mark.parametrize("where", ["group", "command"])
def test_offline_verifies_and_warns(tmp_path: Path, where: str) -> None:
    skill = _skill(tmp_path)
    args = ["--offline", "verify"] if where == "group" else ["verify", "--offline"]

    text = _run(*args, *_EXPECT, skill)
    as_json = _run("--format", "json", *args, *_EXPECT, skill)

    assert text.exit_code == 0, text.output
    assert f"Warning: offline: the {_UNCHECKED}" in text.stdout
    assert _UNCHECKED in _rows(as_json)[0]["warnings"][0]


def test_offline_still_checks_the_signed_entry_timestamp(tmp_path: Path) -> None:
    skill = _skill(tmp_path)
    sidecar = Path(f"{skill}.skillsign")
    record = read_sidecar(sidecar)
    sidecar.write_text(
        sidecar.read_text().replace(
            record["rekor_set"], base64.b64encode(b"bad").decode()
        )
    )

    result = _run("--format", "json", "--offline", "verify", *_EXPECT, skill)

    assert result.exit_code == 1, result.output
    assert _rows(result)[0]["result"] == "INVALID_CERT"
    assert _UNCHECKED in _rows(result)[0]["warnings"][0]


def test_offline_without_trust_data_is_invalid_cert(tmp_path: Path) -> None:
    edges = _cached_edges(trust_root=lambda *, offline: None)

    result = _run("--offline", "verify", *_EXPECT, _skill(tmp_path), edges=edges)

    assert result.exit_code == 1, result.output
    assert "INVALID_CERT" in result.stdout


@pytest.mark.parametrize(
    "case", ["strict", "aged-policy", "skip-without-offline", "skip-alone"]
)
def test_offline_conflicts_exit_10(tmp_path: Path, case: str) -> None:
    aged = _write_policy(tmp_path, _ALLOW_SIGNER + "      max_age_days: 1\n")
    options = {
        "strict": ["--offline", "--strict", *_EXPECT],
        "aged-policy": ["--offline", "--policy", aged],
        "skip-without-offline": ["--offline-age-skip", "--policy", aged],
        "skip-alone": ["--offline-age-skip", *_EXPECT],
    }[case]
    edges = fake_edges(trust_root=_never, rekor_entry=_never, now=_never)

    result = _run("verify", *options, _skill(tmp_path), edges=edges)

    assert result.exit_code == 10, result.output
    assert result.stdout == ""


@pytest.mark.parametrize("command", [["sign", "SKILL"], ["auth", "login"]])
def test_offline_refuses_to_sign_or_log_in(tmp_path: Path, command: list[str]) -> None:
    skill = make_skill(tmp_path / "unsigned")
    command = [str(skill) if part == "SKILL" else part for part in command]
    edges = fake_edges(
        trust_root=_never,
        identity_token=_never,
        ambient_credential=_never,
        read_token=_never,
        sign=_never,
        now=_never,
    )

    result = _run("--offline", *command, edges=edges)

    assert result.exit_code == 10, result.output
    assert "--offline cannot be used" in result.stderr
    assert not Path(f"{skill}.skillsign").exists()


def test_offline_age_skip_matches_the_rest_and_says_so(tmp_path: Path) -> None:
    skill = _skill(tmp_path)
    aged = _write_policy(tmp_path, _ALLOW_SIGNER + "      max_age_days: 1\n")
    edges = _cached_edges(now=lambda: datetime.now(UTC) + timedelta(days=9))
    options = ["verify", "--offline", "--offline-age-skip", "--policy", aged, skill]

    text = _run(*options, edges=edges)
    as_json = _run("--format", "json", *options, edges=edges)

    assert text.exit_code == 0, text.output
    assert "max_age_days of policy rule 1 was not checked" in text.stdout
    warnings = _rows(as_json)[0]["warnings"]
    assert any("max_age_days" in warning for warning in warnings)


# ---------------------------------------------------------------------------
# signer_repo and signer_ref: the values come from the certificate's extensions
# ---------------------------------------------------------------------------

# A reusable workflow: the SAN names its repository, the extensions the caller's
_SHARED = "https://github.com/test-org/signing/.github/workflows/sign.yml@refs/heads/v9"
_CALLER_URI = "https://github.com/Caller-Org/app"


def _called(tmp_path: Path, **extensions: Any) -> Path:
    return _skill(tmp_path, signer=_SHARED, **extensions)


def _source_rule(action: str, field: str) -> str:
    lines = [f"  - {action}:", f"      signer: {_SHARED}", f"      issuer: {ISSUER}"]
    return "\n".join([*lines, f"      {field}", ""])


@pytest.mark.parametrize(
    ("field", "code"),
    [
        ("signer_repo: caller-org/app", 0),
        ("signer_repo: test-org/signing", 3),
        ("signer_ref: refs/tags/v1", 0),
        ("signer_ref: refs/tags/V1", 3),
        ("signer_ref: refs/heads/v9", 3),
    ],
)
def test_source_fields_are_matched_against_the_extensions(
    tmp_path: Path, field: str, code: int
) -> None:
    skill = _called(
        tmp_path, source_repository_uri=_CALLER_URI, source_ref="refs/tags/v1"
    )
    policy = _write_policy(tmp_path, _source_rule("allow", field))

    result = _invoke("--policy", policy, skill)

    assert result.exit_code == code, result.output


@pytest.mark.parametrize(
    "extensions",
    [{}, {"source_repository_uri": "https://gitlab.com/caller-org/app"}],
    ids=["absent", "other-host"],
)
def test_certificate_without_a_source_matches_no_rule_naming_it(
    tmp_path: Path, extensions: dict[str, str]
) -> None:
    skill = _called(tmp_path, **extensions)
    field = "signer_repo: caller-org/app"
    allow = _write_policy(tmp_path, _source_rule("allow", field))

    assert _invoke("--policy", allow, skill).exit_code == 3

    allow_all = f"  - allow:\n      signer: {_SHARED}\n      issuer: {ISSUER}\n"
    deny = _write_policy(tmp_path, _source_rule("deny", field) + allow_all)

    assert _invoke("--policy", deny, skill).exit_code == 0


def test_deny_rule_naming_the_callers_repository_denies(tmp_path: Path) -> None:
    skill = _called(tmp_path, source_repository_uri=_CALLER_URI)
    rules = _source_rule("deny", "signer_repo: caller-org/app")
    rules += f"  - allow:\n      signer: {_SHARED}\n      issuer: {ISSUER}\n"

    result = _invoke("--policy", _write_policy(tmp_path, rules), skill)

    assert result.exit_code == 3, result.output
    assert "rule 1 denies" in _rows(result)[0]["error"]


@pytest.mark.parametrize(
    "rules",
    [
        _source_rule("allow", "signer_repo: Caller-Org/app"),
        _source_rule("allow", "signer_ref: main"),
        "  - deny:\n      signer_repo: caller-org/app\n",
        "  - deny:\n      signer_ref: refs/heads/main\n",
    ],
    ids=["uppercase", "short-ref", "deny-repo-only", "deny-ref-only"],
)
def test_unusable_source_rule_exits_10(tmp_path: Path, rules: str) -> None:
    result = _invoke("--policy", _write_policy(tmp_path, rules), _called(tmp_path))

    assert result.exit_code == 10, result.output
    assert result.stdout == ""


@pytest.mark.parametrize("mode", [[], ["--strict"], ["--offline"]])
def test_a_certificate_with_no_sct_is_refused_in_every_mode(
    tmp_path: Path, mode: list[str]
) -> None:
    skill, _ = setup_files(tmp_path, ct_key=None)
    trust_root = _offline_only if mode == ["--offline"] else _cached_trust_root
    edges = fake_edges(trust_root=trust_root, rekor_entry=_never)

    result = _run("--format", "json", "verify", *mode, *_EXPECT, skill, edges=edges)

    assert result.exit_code == 1, result.output
    assert _rows(result)[0]["result"] == "INVALID_CERT"
    assert "(SCT) does not verify" in _rows(result)[0]["error"]
