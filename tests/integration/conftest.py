"""Integration test configuration.

Applies pytest.mark.integration to all tests in this directory.
Provides shared fixtures for file I/O based verification tests.
"""

from pathlib import Path
from typing import Any

import pytest

from tests.conftest import make_signed_sidecar, write_sidecar_yaml

pytestmark = pytest.mark.integration


def setup_files(
    tmp_path: Path,
    skill_content: bytes = b"# My Skill\n\nDoes stuff.\n",
    **sidecar_kwargs: Any,
) -> tuple[Path, Path]:
    """Write skill file and sidecar to tmp_path. Returns (skill_path, sidecar_path)."""
    skill_path = tmp_path / "SKILL.md"
    skill_path.write_bytes(skill_content)

    sidecar, _, _ = make_signed_sidecar(skill_content, **sidecar_kwargs)
    sidecar_path = Path(str(skill_path) + ".skillsign")
    write_sidecar_yaml(sidecar, sidecar_path)

    return skill_path, sidecar_path
