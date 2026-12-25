"""Check that only the end-to-end job that signs can ask for an OIDC token."""

from pathlib import Path
from typing import Any

import pytest
from ruamel.yaml import YAML

pytestmark = pytest.mark.integration

WORKFLOW = Path(__file__).resolve().parents[2] / ".github" / "workflows" / "e2e.yml"
DOCUMENT: dict[str, Any] = YAML(typ="safe").load(WORKFLOW.read_text())
JOBS: dict[str, Any] = DOCUMENT["jobs"]


def only_step(job: str, key: str, value: str) -> dict[str, Any]:
    """Return the only step of a job whose key contains the value."""
    (only,) = [s for s in JOBS[job]["steps"] if value in s.get(key, "")]
    return only


def test_only_the_signing_job_has_an_oidc_token() -> None:
    assert DOCUMENT["permissions"] == {"contents": "read"}
    assert set(JOBS) == {"sign", "verify"}
    assert JOBS["sign"]["permissions"] == {"contents": "read", "id-token": "write"}
    assert "permissions" not in JOBS["verify"]


def test_signing_job_runs_only_the_signing_tests_without_a_cache() -> None:
    assert "-m signing" in only_step("sign", "run", "pytest")["run"]
    assert only_step("sign", "uses", "setup-uv")["with"]["enable-cache"] is False


def test_verify_job_cannot_sign() -> None:
    run = only_step("verify", "run", "pytest")

    assert JOBS["verify"]["needs"] == "sign"
    assert '-m "not signing"' in run["run"]
    assert run["env"]["SKILLSIGN_E2E_CACHE_ONLY"] == "1"


def test_fixture_is_handed_over_at_the_path_the_tests_cache_it() -> None:
    upload = only_step("sign", "uses", "actions/upload-artifact@")["with"]
    download = only_step("verify", "uses", "actions/download-artifact@")["with"]

    assert upload["path"] == download["path"] == "tests/e2e/.cache/"
    assert upload["name"] == download["name"]
    assert upload["include-hidden-files"] is True
    assert upload["if-no-files-found"] == "error"
    assert upload["retention-days"] == 1
