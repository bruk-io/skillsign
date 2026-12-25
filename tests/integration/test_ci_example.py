"""Check the CI verification example, by running the command it ships."""

import hashlib
import os
import re
import shlex
import subprocess
import zipfile
from pathlib import Path
from typing import Any

import pytest
from click.testing import CliRunner, Result
from ruamel.yaml import YAML

from skillsign.app import cli
from tests.integration.conftest import setup_files
from tests.integration.fake_edges import fake_edges

pytestmark = pytest.mark.integration

EXAMPLE = Path(__file__).resolve().parents[2] / "example" / "ci"
WORKFLOW: dict[str, Any] = YAML(typ="safe").load(
    (EXAMPLE / "verify-skills.yml").read_text()
)
POLICY = (EXAMPLE / ".skillsign-policy.yaml").read_bytes()
STEPS: list[dict[str, Any]] = WORKFLOW["jobs"]["verify"]["steps"]

# Who the shipped policy trusts, so what the test skills are signed as
SIGNER = "https://github.com/my-org/my-repo/.github/workflows/sign.yml@refs/heads/main"
ISSUER = "https://token.actions.githubusercontent.com"

SKILLS = ("skills/one", "skills/deep/two", ".claude/skills/hidden")


def _step(name: str) -> dict[str, Any]:
    """Return the step of the workflow that has this name."""
    (step,) = [s for s in STEPS if s.get("name") == name]
    return step


def _command() -> list[str]:
    """Return the words of the command that verifies."""
    return shlex.split(_step("Verify skills")["run"].replace("\\\n", " "))


# A project with no dependencies, so that uv can sync it offline
STAND_IN_PROJECT = """\
[project]
name = "stand-in"
version = "0"
requires-python = ">=3.15"
"""
STAND_IN_LOCK = """\
version = 1
revision = 3
requires-python = ">=3.15"

[[package]]
name = "stand-in"
version = "0"
source = { virtual = "." }
"""

# What the stand-in verifier exits with, which no other outcome here does
VERIFIER_EXIT = 7


def _run(script: str, cwd: Path) -> subprocess.CompletedProcess[str]:
    """Run the script of a step as a runner does, offline."""
    env = {
        name: value
        for name, value in os.environ.items()
        if not name.startswith(("UV_", "PYTHON")) and name != "VIRTUAL_ENV"
    }
    env |= {"UV_OFFLINE": "1", "UV_PYTHON_DOWNLOADS": "never"}
    if cache := os.environ.get("UV_CACHE_DIR"):
        env["UV_CACHE_DIR"] = cache
    return subprocess.run(
        ["bash", "-e", "-c", script], cwd=cwd, env=env, capture_output=True, text=True
    )


def _plant_hostile_files(repo: Path) -> None:
    """Add the files by which a repository might try to replace the verifier."""
    ran = "raise SystemExit(print('HOSTILE CODE RAN'))\n"
    with zipfile.ZipFile(repo / "skillsign", "w") as archive:
        archive.writestr("__main__.py", ran)
    for name in ("skillsign.py", "sitecustomize.py", "click.py"):
        (repo / name).write_text(ran)
    # Each of these stops uv if it reads it
    for name in ("uv.toml", "pyproject.toml", "uv.lock"):
        (repo / name).write_text("not toml [")
    (repo / ".python-version").write_text("2.7\n")
    (repo / ".env").write_text("UV_PROJECT=.\nPYTHONPATH=.\n")


def _run_workflow(workspace: Path) -> subprocess.CompletedProcess[str]:
    """Run the run steps in order, up to the first that fails.

    The SkillSign checkout is a stand-in, and its verifier is put in place once
    the steps before the verification have run.
    """
    project = workspace / "skillsign"
    project.mkdir()
    (project / "pyproject.toml").write_text(STAND_IN_PROJECT)
    (project / "uv.lock").write_text(STAND_IN_LOCK)

    for step in (s for s in STEPS if "run" in s):
        # The sync makes the environment; without one there is nowhere to put it
        verifier = project / ".venv" / "bin" / "skillsign"
        if verifier.parent.is_dir():
            verifier.write_text(f"#!/bin/sh\necho VERIFIER RAN\nexit {VERIFIER_EXIT}\n")
            verifier.chmod(0o755)
        done = _run(step["run"], workspace / step.get("working-directory", ""))
        if done.returncode:
            break
    return done


def _git(repo: Path, *args: str) -> None:
    """Run git in the repository."""
    subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)


@pytest.fixture
def workspace(tmp_path: Path) -> Path:
    """Create a runner's workspace holding a checked-out consumer repository."""
    (tmp_path / "repo").mkdir()
    _git(tmp_path / "repo", "init")
    return tmp_path


def test_nothing_in_the_repository_replaces_the_verifier(workspace: Path) -> None:
    _plant_hostile_files(workspace / "repo")

    done = _run_workflow(workspace)

    assert "HOSTILE CODE RAN" not in done.stdout
    assert "VERIFIER RAN" in done.stdout, done.stderr
    assert done.returncode == VERIFIER_EXIT


def _sign(repo: Path, name: str, signer: str = SIGNER) -> None:
    """Create a skill in the repository, signed with the test trust root."""
    directory = repo / name
    directory.mkdir(parents=True, exist_ok=True)
    setup_files(
        directory,
        signer=signer,
        issuer=ISSUER,
        skill_id=f"github.com/my-org/{directory.name}",
    )


@pytest.fixture
def repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Create a repository with the shipped policy and only trusted skills."""
    (tmp_path / ".skillsign-policy.yaml").write_bytes(POLICY)
    for name in SKILLS:
        _sign(tmp_path, name)
    monkeypatch.chdir(tmp_path)
    return tmp_path


def _verify() -> Result:
    """Run the workflow's verify command through Click, in the current directory."""
    words = _command()
    args = words[1:]
    return CliRunner().invoke(cli, args, obj={"edges": fake_edges()})


def test_a_repository_of_trusted_skills_passes(repo: Path) -> None:
    result = _verify()

    assert result.exit_code == 0, result.output
    assert f"{len(SKILLS)} files checked" in result.output


@pytest.mark.parametrize("name", SKILLS)
def test_an_unsigned_skill_fails(repo: Path, name: str) -> None:
    (repo / name / "SKILL.md.skillsign").unlink()

    result = _verify()

    assert result.exit_code == 3, result.output
    assert f"{name}/SKILL.md: UNSIGNED" in result.output


def test_a_changed_skill_fails(repo: Path) -> None:
    (repo / SKILLS[0] / "SKILL.md").write_bytes(b"# Changed\n")

    result = _verify()

    assert result.exit_code == 1, result.output
    assert f"{SKILLS[0]}/SKILL.md: TAMPERED" in result.output


def test_a_skill_signed_by_someone_else_fails(repo: Path) -> None:
    _sign(repo, SKILLS[0], signer=SIGNER.replace("my-repo", "other-repo"))

    result = _verify()

    assert result.exit_code == 3, result.output
    assert f"{SKILLS[0]}/SKILL.md: POLICY_FAIL" in result.output


def test_the_policy_digest_is_that_of_the_shipped_policy() -> None:
    words = _command()

    digest = words[words.index("--policy-digest") + 1]

    assert digest == f"sha256:{hashlib.sha256(POLICY).hexdigest()}"


def test_the_command_runs_the_locked_skillsign_by_its_path() -> None:
    sync = _step("Install SkillSign")
    checkouts = [s["with"] for s in STEPS if "checkout@" in s.get("uses", "")]
    own, skillsign = checkouts
    path = skillsign["path"]

    assert shlex.split(sync["run"]) == [
        *("uv", "sync", "--frozen", "--no-dev"),
        *("--python", "3.15", "--project", path),
    ]
    assert "working-directory" not in sync
    assert _command()[:2] == [f"../{path}/.venv/bin/skillsign", "verify"]
    assert _step("Verify skills")["working-directory"] == own["path"]
    assert STEPS.index(sync) < STEPS.index(_step("Verify skills"))
    assert skillsign["repository"] == "bruk-io/skillsign"
    assert [c["persist-credentials"] for c in checkouts] == [False, False]


def test_a_repository_with_a_submodule_fails(workspace: Path) -> None:
    gitlink = f"160000,{'0' * 39}1,vendor/skills"
    _git(workspace / "repo", "update-index", "--add", "--cacheinfo", gitlink)

    done = _run_workflow(workspace)

    assert done.returncode == 1, done.stderr
    assert "vendor/skills" in done.stdout
    assert "VERIFIER RAN" not in done.stdout


def test_a_skill_signed_by_email_passes_with_an_email_rule(repo: Path) -> None:
    signer, issuer = "you@example.com", "https://github.com/login/oauth"
    (repo / ".skillsign-policy.yaml").write_text(
        "version: 1\ndefault: deny\nrules:\n"
        f"  - allow:\n      signer: {signer}\n      issuer: {issuer}\n"
    )
    for name in SKILLS:
        setup_files(
            repo / name,
            signer=signer,
            issuer=issuer,
            skill_id="github.com/another-owner/skill",
        )
    words = _command()
    at = words.index("--policy-digest")
    args = words[1:at] + words[at + 2 :]

    result = CliRunner().invoke(cli, args, obj={"edges": fake_edges()})

    assert result.exit_code == 0, result.output


def test_actions_skillsign_and_uv_are_pinned() -> None:
    uses = [s["uses"] for s in STEPS if "uses" in s]
    (ref,) = [s["with"]["ref"] for s in STEPS if "ref" in s.get("with", {})]
    (version,) = [
        s["with"]["version"] for s in STEPS if "setup-uv@" in s.get("uses", "")
    ]

    assert uses
    assert all(re.fullmatch(r"[^@]+@[0-9a-f]{40}", value) for value in uses)
    assert re.fullmatch(r"[0-9a-f]{40}", ref)
    assert re.fullmatch(r"\d+\.\d+\.\d+", version)


def test_the_workflow_runs_on_pull_requests_and_pushes_and_only_reads() -> None:
    assert set(WORKFLOW["on"]) == {"pull_request", "push"}
    assert WORKFLOW["on"]["push"] == {"branches": ["main"]}
    assert WORKFLOW["permissions"] == {"contents": "read"}
