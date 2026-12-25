"""Run scripts/deploy-pages in a temporary git repository with no remote."""

import json
import os
import subprocess
from pathlib import Path

import pytest

pytestmark = pytest.mark.integration

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "deploy-pages"


def git_env(home: Path) -> dict[str, str]:
    """Return an environment that reads no user or system git configuration."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env |= {
        "HOME": str(home),
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_AUTHOR_NAME": "Test",
        "GIT_AUTHOR_EMAIL": "test@example.com",
        "GIT_COMMITTER_NAME": "Test",
        "GIT_COMMITTER_EMAIL": "test@example.com",
        # A commit can start maintenance in the background, whose lock file
        # would then come or go between two snapshots
        "GIT_CONFIG_COUNT": "1",
        "GIT_CONFIG_KEY_0": "maintenance.auto",
        "GIT_CONFIG_VALUE_0": "false",
    }
    return env


def git(repo: Path, *args: str) -> str:
    """Run git in the repository and return what it printed."""
    return subprocess.run(
        ["git", *args],
        cwd=repo,
        env=git_env(repo.parent),
        check=True,
        capture_output=True,
        text=True,
    ).stdout


def deploy(repo: Path, version: str, build: str) -> subprocess.CompletedProcess[str]:
    """Run the deploy script from inside the repository."""
    return subprocess.run(
        [str(SCRIPT), version, build],
        cwd=repo,
        env=git_env(repo.parent),
        check=False,
        capture_output=True,
        text=True,
    )


def snapshot(root: Path) -> set[str]:
    """List every path below the directory, git internals included."""
    return {str(p.relative_to(root)) for p in root.rglob("*")}


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    """Make a repository with one commit and no remote."""
    path = tmp_path / "repo"
    path.mkdir()
    git(path, "init", "-q", "-b", "main")
    git(path, "commit", "-q", "--allow-empty", "-m", "Initial")
    return path


@pytest.fixture
def build(tmp_path: Path) -> Path:
    """Make a build directory with a page and a hidden file."""
    path = tmp_path / "build"
    (path / "docs").mkdir(parents=True)
    (path / "index.html").write_text("<p>home</p>\n")
    (path / "docs" / ".hidden").write_text("hidden\n")
    return path


def assert_refused(repo: Path, version: str, build: str) -> None:
    """Check the script fails and leaves no branch and no new file."""
    before = snapshot(repo.parent)

    result = deploy(repo, version, build)

    assert result.returncode != 0
    assert "ERROR" in result.stderr
    assert snapshot(repo.parent) == before
    assert git(repo, "branch", "--list", "gh-pages") == ""


def test_git_runs_no_background_maintenance(repo: Path) -> None:
    assert git(repo, "config", "maintenance.auto") == "false\n"


@pytest.mark.parametrize("version", ["main", "v1.2.3"])
def test_accepted_version_is_committed_to_gh_pages(
    repo: Path, build: Path, version: str
) -> None:
    result = deploy(repo, version, str(build))

    assert result.returncode == 0, result.stderr
    assert git(repo, "show", f"gh-pages:{version}/index.html") == "<p>home</p>\n"
    versions = json.loads(git(repo, "show", "gh-pages:versions.json"))
    assert [v["version"] for v in versions] == [version]
    files = git(repo, "ls-tree", "-r", "--name-only", "gh-pages").splitlines()
    assert ("latest/index.html" in files) == (version != "main")


@pytest.mark.parametrize("version", ["1.2.3", "v1.2", "v1.2.3-rc1", "../x"])
def test_other_version_is_refused(repo: Path, build: Path, version: str) -> None:
    assert_refused(repo, version, str(build))


def test_symlink_in_build_is_refused(repo: Path, build: Path) -> None:
    (build / "docs" / "link").symlink_to(build / "index.html")

    assert_refused(repo, "main", str(build))


def test_fifo_in_build_is_refused(repo: Path, build: Path) -> None:
    os.mkfifo(build / "docs" / "pipe")

    assert_refused(repo, "main", str(build))


def test_git_directory_in_build_is_refused(repo: Path, build: Path) -> None:
    (build / "docs" / ".git").mkdir()

    assert_refused(repo, "main", str(build))


def test_git_file_in_any_case_is_refused(repo: Path, build: Path) -> None:
    (build / "docs" / ".GIT").write_text("gitdir: elsewhere\n")

    assert_refused(repo, "main", str(build))


@pytest.mark.parametrize("suffix", ["", "/"])
def test_build_directory_that_is_a_symlink_is_refused(
    repo: Path, build: Path, suffix: str
) -> None:
    link = build.parent / "link"
    link.symlink_to(build, target_is_directory=True)

    assert_refused(repo, "main", f"{link}{suffix}")
