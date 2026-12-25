"""scripts/check-architecture passes the tree and fails on each planted breach."""

import shutil
import subprocess
from pathlib import Path

import pytest

pytestmark = pytest.mark.integration

_REPO = Path(__file__).parents[2]
_SCRIPT = _REPO / "scripts" / "check-architecture"
# A domain module to plant in, so that no real file is edited
_PLANTED = "src/skillsign/domain/planted.py"


def _copy_of_the_tree(root: Path) -> Path:
    ignore = shutil.ignore_patterns("__pycache__", "*.egg-info")
    for directory in ("src", "pypeeker_rules"):
        shutil.copytree(_REPO / directory, root / directory, ignore=ignore)
    shutil.copy(_REPO / "pyproject.toml", root / "pyproject.toml")
    return root


def _check(root: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [_SCRIPT, root], capture_output=True, text=True, check=False, timeout=600
    )


def test_the_tree_as_it_is_passes(tmp_path: Path) -> None:
    result = _check(_copy_of_the_tree(tmp_path))

    assert result.returncode == 0, result.stdout + result.stderr


@pytest.mark.parametrize(
    ("source", "rule"),
    [
        pytest.param(
            "from skillsign.infra import clock\n\n__all__ = ['clock']\n",
            "import-boundaries",
            id="imports-infra",
        ),
        pytest.param(
            "def read(path: str) -> str:\n"
            "    with open(path) as handle:\n"
            "        return handle.read()\n",
            "no-impure-functions",
            id="impure-function",
        ),
        pytest.param(
            "import urllib.request\n\n__all__ = ['urllib']\n",
            "domain-imports-no-io",
            id="forbidden-library",
        ),
        pytest.param(
            "import datetime\n\nSTARTED = datetime.datetime.now()\n",
            "domain-imports-no-io",
            id="clock-at-module-level",
        ),
        pytest.param(
            "import datetime\n\n\ndef stamp(now=datetime.datetime.now) -> int:\n"
            "    return 1\n",
            "domain-imports-no-io",
            id="clock-as-default",
        ),
        pytest.param(
            "from cryptography.hazmat.primitives.asymmetric import ec\n\n"
            "MAKE = ec.generate_private_key\n",
            "domain-imports-no-io",
            id="key-generator-attribute",
        ),
        pytest.param(
            "from cryptography.hazmat.primitives.asymmetric.ec import (\n"
            "    generate_private_key,\n)\n\nMAKE = generate_private_key\n",
            "domain-imports-no-io",
            id="key-generator-imported-and-referred-to",
        ),
        pytest.param(
            "from cryptography.hazmat.primitives.asymmetric.ec import (\n"
            "    SECP256R1,\n    generate_private_key,\n)\n\n\n"
            "def make() -> object:\n    return generate_private_key(SECP256R1())\n",
            "domain-imports-no-io",
            id="key-generator-imported-and-called",
        ),
        pytest.param(
            "from cryptography.hazmat.primitives.asymmetric.ec import (\n"
            "    generate_private_key,\n)\n\n\n"
            "def stamp(make=generate_private_key) -> int:\n    return 1\n",
            "domain-imports-no-io",
            id="key-generator-imported-as-default",
        ),
        pytest.param(
            "from cryptography.hazmat.primitives.asymmetric.ec import (\n"
            "    SECP256R1,\n    generate_private_key as gpk,\n)\n\n"
            "KEY = gpk(SECP256R1())\n",
            "domain-imports-no-io",
            id="key-generator-imported-under-another-name",
        ),
    ],
)
def test_a_breach_fails_and_names_the_file(
    tmp_path: Path, source: str, rule: str
) -> None:
    root = _copy_of_the_tree(tmp_path)
    (root / _PLANTED).write_text(source)

    result = _check(root)

    found = [line for line in result.stdout.splitlines() if f"[{rule}]" in line]
    assert result.returncode != 0, result.stdout
    assert any(line.startswith(f"{_PLANTED}:") for line in found), result.stdout
