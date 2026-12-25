"""Check that the publish workflow releases only the files that build made."""

import subprocess
from pathlib import Path
from typing import Any

import pytest
from ruamel.yaml import YAML

pytestmark = pytest.mark.integration

WORKFLOW = Path(__file__).resolve().parents[2] / ".github" / "workflows" / "publish.yml"
JOBS: dict[str, Any] = YAML(typ="safe").load(WORKFLOW.read_text())["jobs"]
WHEEL = "pkg-1.0-py3-none-any.whl"


def step(job: str, key: str, value: str) -> dict[str, Any]:
    """Return the only step of a job whose key starts with the value."""
    found: list[dict[str, Any]] = [
        s for s in JOBS[job]["steps"] if s.get(key, "").startswith(value)
    ]
    (only,) = found
    return only


def shell(script: str, cwd: Path, env: dict[str, str]) -> int:
    """Run a step's script as the runner does and return its exit status."""
    return subprocess.run(
        ["bash", "-e", "-c", script],
        cwd=cwd,
        env={"PATH": "/usr/bin:/bin:/usr/sbin:/sbin", **env},
        check=False,
        capture_output=True,
    ).returncode


@pytest.fixture
def built(tmp_path: Path) -> tuple[Path, str]:
    """Run the build job's hash step and return the files and the job output."""
    dist = tmp_path / "dist"
    dist.mkdir()
    (dist / WHEEL).write_bytes(b"wheel")
    (dist / "pkg-1.0.tar.gz").write_bytes(b"sdist")
    output = tmp_path / "output"
    script = step("build", "id", "hashes")["run"]
    assert shell(script, dist, {"GITHUB_OUTPUT": str(output)}) == 0
    first, *lines, last = output.read_text().splitlines()
    assert (first, last) == ("sha256<<EOF", "EOF")
    return dist, "\n".join(lines)


def check(dist: Path, expected: str) -> int:
    """Run the publish job's check of the downloaded files."""
    script = step("publish", "name", "Check that these are")["run"]
    return shell(script, dist, {"EXPECTED": expected})


@pytest.mark.parametrize("job", ["smoke", "publish"])
def test_artifact_is_downloaded_by_the_id_build_uploaded(job: str) -> None:
    download = step(job, "uses", "actions/download-artifact@")

    assert download["with"] == {
        "artifact-ids": "${{ needs.build.outputs.artifact-id }}",
        "path": "dist/",
    }
    assert JOBS["build"]["outputs"]["artifact-id"] == (
        "${{ steps.upload.outputs.artifact-id }}"
    )
    assert step("build", "id", "upload")["uses"].startswith("actions/upload-artifact@")


def test_publish_compares_with_the_hashes_from_build() -> None:
    check_step = step("publish", "name", "Check that these are")

    assert JOBS["build"]["outputs"]["sha256"] == "${{ steps.hashes.outputs.sha256 }}"
    assert check_step["env"] == {"EXPECTED": "${{ needs.build.outputs.sha256 }}"}
    names = [s.get("uses", s.get("name", "")) for s in JOBS["publish"]["steps"]]
    assert names[-2] == check_step["name"]
    assert names[-1].startswith("pypa/gh-action-pypi-publish@")


def test_unchanged_files_pass(built: tuple[Path, str]) -> None:
    assert check(*built) == 0


@pytest.mark.parametrize("name", [WHEEL, "extra.whl", ".hidden"])
def test_changed_or_added_file_fails(built: tuple[Path, str], name: str) -> None:
    dist, expected = built
    (dist / name).write_bytes(b"other")

    assert check(dist, expected) != 0


def test_missing_file_fails(built: tuple[Path, str]) -> None:
    dist, expected = built
    (dist / WHEEL).unlink()

    assert check(dist, expected) != 0


def test_missing_job_output_fails(built: tuple[Path, str]) -> None:
    assert check(built[0], "") != 0
