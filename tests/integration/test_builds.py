"""The docs build and the wheel check, run with what they build replaced."""

import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

pytestmark = pytest.mark.integration

ROOT = Path(__file__).resolve().parents[2]

# Stands in for "uv run ... mkdocs build": records the site directory it is given
_FAKE_UV = """#!/bin/sh
for last; do :; done
echo "$last" >> "$RECORD"
mkdir -p "$last"
echo page > "$last/index.html"
"""


def test_two_docs_builds_share_no_temporary_directory(tmp_path: Path) -> None:
    fake = tmp_path / "bin" / "uv"
    fake.parent.mkdir()
    fake.write_text(_FAKE_UV)
    fake.chmod(0o755)
    record = tmp_path / "record"
    env = os.environ | {
        "PATH": f"{fake.parent}{os.pathsep}{os.environ['PATH']}",
        "RECORD": str(record),
    }

    for name in ("one", "two"):
        subprocess.run(
            ["make", "-C", str(ROOT / "docs"), "build", f"BUILD_DIR={tmp_path / name}"],
            env=env,
            check=True,
            capture_output=True,
        )

    first, second = record.read_text().splitlines()
    assert first != second
    assert not Path(first).exists()
    assert (tmp_path / "two" / "index.html").read_text() == "page\n"


def test_checked_wheel_holds_no_deleted_module(tmp_path: Path) -> None:
    for name in ("pyproject.toml", "README.md", "LICENSE"):
        if (ROOT / name).exists():
            shutil.copy(ROOT / name, tmp_path / name)
    shutil.copytree(ROOT / "src" / "skillsign", tmp_path / "src" / "skillsign")
    stale = tmp_path / "build" / "lib" / "skillsign" / "deleted_module.py"
    stale.parent.mkdir(parents=True)
    stale.write_text("")
    smoke = tmp_path / "scripts" / "smoke-wheel"
    smoke.parent.mkdir()
    smoke.write_text('#!/bin/sh\nunzip -Z1 "$1" > names\n')
    smoke.chmod(0o755)
    entrypoint = (ROOT / "entrypoint").read_text()
    function = re.search(
        r"^function smoke_built_wheel\(\) \(\n.*?^\)\n", entrypoint, re.M | re.S
    )
    assert function

    subprocess.run(
        ["bash", "-euo", "pipefail", "-c", f"{function[0]}smoke_built_wheel"],
        cwd=tmp_path,
        check=True,
        capture_output=True,
    )

    names = (tmp_path / "names").read_text()
    assert "skillsign/app.py" in names
    assert "deleted_module" not in names
