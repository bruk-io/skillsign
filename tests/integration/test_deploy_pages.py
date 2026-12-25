"""Run scripts/deploy-pages in temporary git repositories, and check pages.yml.

Nothing is pushed anywhere but to a bare repository beside the test's own.
"""

import json
import os
import shutil
import subprocess
from pathlib import Path
from typing import Any

import pytest
from ruamel.yaml import YAML

pytestmark = pytest.mark.integration

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "deploy-pages"
WORKFLOW: dict[str, Any] = YAML(typ="safe").load(
    (ROOT / ".github" / "workflows" / "pages.yml").read_text()
)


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
    """Make a repository with one commit, at version 1.2.3, and no remote."""
    path = tmp_path / "repo"
    path.mkdir()
    git(path, "init", "-q", "-b", "main")
    (path / "pyproject.toml").write_text('[project]\nversion = "1.2.3"\n')
    git(path, "add", "pyproject.toml")
    git(path, "commit", "-q", "-m", "Initial")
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
    # No v1.2.3 tag yet, so main is the latest there is
    assert "latest/index.html" in files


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


SEVERAL_LATEST = [
    {"version": "v1.0.0", "title": "v1.0.0", "aliases": ["latest"]},
    {"version": "v0.9.0", "title": "v0.9.0", "aliases": ["latest", "old"]},
    # The script has only ever given main the alias when latest/ holds main
    {"version": "main", "title": "main (dev)"},
]


def publish_earlier(repo: Path) -> None:
    """Make a gh-pages whose latest/ is older and whose aliases are several."""
    git(repo, "switch", "-q", "--orphan", "gh-pages")
    (repo / "latest").mkdir()
    (repo / "latest" / "index.html").write_text("<p>older</p>\n")
    (repo / "versions.json").write_text(json.dumps(SEVERAL_LATEST))
    git(repo, "add", "latest", "versions.json")
    git(repo, "commit", "-q", "-m", "Earlier")
    git(repo, "switch", "-q", "main")


def published_aliases(repo: Path) -> dict[str, list[str]]:
    """Return the aliases of each version in versions.json on gh-pages."""
    versions = json.loads(git(repo, "show", "gh-pages:versions.json"))
    return {v["version"]: v.get("aliases", []) for v in versions}


def latest_page(repo: Path) -> str:
    return git(repo, "show", "gh-pages:latest/index.html")


def add_origin(repo: Path) -> Path:
    """Give the repository a bare origin that holds what it has."""
    origin = repo.parent / "origin.git"
    git(repo, "init", "-q", "--bare", str(origin))
    git(repo, "remote", "add", "origin", str(origin))
    git(repo, "push", "-q", "origin", "--all")
    return origin


def test_main_without_a_release_tag_is_the_latest(repo: Path, build: Path) -> None:
    publish_earlier(repo)

    result = deploy(repo, "main", str(build))

    assert result.returncode == 0, result.stderr
    assert latest_page(repo) == "<p>home</p>\n"
    assert published_aliases(repo) == {
        "v1.0.0": [],
        "v0.9.0": ["old"],
        "main": ["latest"],
    }


def test_main_after_the_release_tag_leaves_latest(repo: Path, build: Path) -> None:
    publish_earlier(repo)
    git(repo, "tag", "v1.2.3")

    result = deploy(repo, "main", str(build))

    assert result.returncode == 0, result.stderr
    assert latest_page(repo) == "<p>older</p>\n"
    assert git(repo, "show", "gh-pages:main/index.html") == "<p>home</p>\n"
    assert published_aliases(repo)["main"] == []


def test_main_that_holds_latest_keeps_it_once_the_tag_exists(
    repo: Path, build: Path
) -> None:
    assert deploy(repo, "main", str(build)).returncode == 0
    git(repo, "tag", "v1.2.3")

    result = deploy(repo, "main", str(build))

    assert result.returncode == 0, result.stderr
    assert published_aliases(repo) == {"main": ["latest"]}


def test_a_release_is_the_only_latest(repo: Path, build: Path) -> None:
    publish_earlier(repo)

    result = deploy(repo, "v1.2.3", str(build))

    assert result.returncode == 0, result.stderr
    assert latest_page(repo) == "<p>home</p>\n"
    assert published_aliases(repo) == {
        "v1.2.3": ["latest"],
        "v1.0.0": [],
        "v0.9.0": ["old"],
        "main": [],
    }


def test_a_release_tag_that_only_origin_has_is_seen(repo: Path, build: Path) -> None:
    publish_earlier(repo)
    add_origin(repo)
    git(repo, "tag", "v1.2.3")
    git(repo, "push", "-q", "origin", "v1.2.3")
    git(repo, "tag", "-d", "v1.2.3")

    result = deploy(repo, "main", str(build))

    assert result.returncode == 0, result.stderr
    assert latest_page(repo) == "<p>older</p>\n"


def test_an_origin_without_gh_pages_is_accepted(repo: Path, build: Path) -> None:
    add_origin(repo)

    result = deploy(repo, "main", str(build))

    assert result.returncode == 0, result.stderr
    assert latest_page(repo) == "<p>home</p>\n"


def test_main_fails_if_origin_cannot_be_read(repo: Path, build: Path) -> None:
    git(repo, "remote", "add", "origin", str(repo.parent / "nowhere.git"))

    result = deploy(repo, "main", str(build))

    assert result.returncode != 0
    assert "ERROR" in result.stderr
    assert git(repo, "branch", "--list", "gh-pages") == ""


def _steps(job: str) -> list[dict[str, Any]]:
    return WORKFLOW["jobs"][job]["steps"]


def test_a_rejected_push_is_made_again_on_the_new_gh_pages(
    repo: Path, build: Path, tmp_path: Path
) -> None:
    publish_earlier(repo)
    add_origin(repo)
    (repo / "scripts").mkdir()
    shutil.copy(SCRIPT, repo / "scripts" / "deploy-pages")
    shutil.copytree(build, repo / "_build")
    assert deploy(repo, "main", "_build").returncode == 0
    # A release reaches origin before main is pushed
    other = tmp_path / "other"
    git(repo, "clone", "-q", str(tmp_path / "origin.git"), str(other))
    git(other, "switch", "-q", "gh-pages")
    (other / "release.txt").write_text("released\n")
    git(other, "add", "release.txt")
    git(other, "commit", "-q", "-m", "Release")
    git(other, "push", "-q", "origin", "gh-pages")
    git(other, "tag", "v1.2.3", "origin/main")
    git(other, "push", "-q", "origin", "v1.2.3")
    stubs = tmp_path / "stubs"
    stubs.mkdir()
    (stubs / "gh").write_text("#!/bin/sh\n")
    (stubs / "gh").chmod(0o755)
    (step,) = [s for s in _steps("deploy") if s.get("name") == "Push gh-pages"]
    env = git_env(tmp_path)
    env |= {"PATH": f"{stubs}:{env['PATH']}", "DEPLOY_VERSION": "main"}

    done = subprocess.run(
        ["bash", "-eo", "pipefail", "-c", step["run"]],
        cwd=repo,
        env=env,
        capture_output=True,
        text=True,
    )

    assert done.returncode == 0, done.stderr
    assert "Push rejected" in done.stdout
    origin = tmp_path / "origin.git"
    assert git(origin, "show", "gh-pages:release.txt") == "released\n"
    assert git(origin, "show", "gh-pages:main/index.html") == "<p>home</p>\n"
    # The tag appeared meanwhile, so main no longer replaces latest/
    assert git(origin, "show", "gh-pages:latest/index.html") == "<p>older</p>\n"


def test_pages_deploys_main_on_push_and_keeps_its_other_triggers() -> None:
    assert set(WORKFLOW["on"]) == {"push", "release", "workflow_dispatch"}
    assert WORKFLOW["on"]["push"] == {"branches": ["main"]}
    assert WORKFLOW["concurrency"] == {
        "group": "pages-${{ github.ref }}",
        "cancel-in-progress": False,
    }


def test_pages_checks_main_before_it_is_uploaded() -> None:
    steps = _steps("build")
    (check,) = [s for s in steps if "./entrypoint check" in s.get("run", "")]
    (upload,) = [s for s in steps if "upload-artifact@" in s.get("uses", "")]

    assert check["if"] == "env.DEPLOY_VERSION == 'main'"
    assert "./entrypoint setup" in check["run"]
    assert "continue-on-error" not in check
    assert "if" not in upload
    assert steps.index(check) < steps.index(upload)


def test_only_the_publishing_job_can_write_and_it_installs_nothing() -> None:
    build, publish = WORKFLOW["jobs"]["build"], WORKFLOW["jobs"]["deploy"]
    used = [s["uses"].split("@")[0] for s in _steps("deploy") if "uses" in s]

    assert WORKFLOW["permissions"] == {"contents": "read"}
    assert "permissions" not in build
    assert publish["permissions"] == {"contents": "write"}
    assert publish["needs"] == "build"
    assert used == ["actions/checkout", "actions/download-artifact"]
