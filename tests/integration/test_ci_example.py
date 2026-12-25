"""Check the CI verification example, by running the command it ships."""

import hashlib
import re
import shlex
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


def _command() -> list[str]:
    """Return the words of the only run step of the workflow."""
    (step,) = [s for s in STEPS if "run" in s]
    return shlex.split(step["run"].replace("\\\n", " "))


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
    args = words[words.index("skillsign") + 1 :]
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


def test_the_command_runs_the_locked_skillsign_beside_the_repository() -> None:
    words = _command()
    (step,) = [s for s in STEPS if "run" in s]
    checkouts = [s["with"] for s in STEPS if "checkout@" in s.get("uses", "")]
    own, skillsign = checkouts

    assert words[:3] == ["uv", "run", "--frozen"]
    assert words[words.index("--project") + 1] == f"../{skillsign['path']}"
    assert step["working-directory"] == own["path"]
    assert skillsign["repository"] == "bruk-io/skillsign"
    assert [c["persist-credentials"] for c in checkouts] == [False, False]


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
