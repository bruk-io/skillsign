"""One module under src/ depends on sigstore's internals, and one version of it.

The private modules and the private state of a trust root can change in any
release, so they are read in one place and the version is pinned.
"""

import ast
import tomllib
from importlib.metadata import version
from pathlib import Path

import pytest

pytestmark = pytest.mark.integration

_REPO = Path(__file__).parents[2]
_SOURCE = _REPO / "src"
_OWNER = Path("skillsign/infra/sigstore_trust.py")
_PRIVATE = ("sigstore._internal", "sigstore._utils")
# Reached through any name that sigstore is bound to, or in a string handed to
# getattr or attrgetter
_PRIVATE_NAMES = frozenset({"_inner", "_internal", "_utils"})
# signer.py reads the private part of a bundle and log entry that it has just
# made. That is signing, not the trust root.
_SIGNING_READS = {Path("skillsign/infra/signer.py"): {"bundle", "bundle.log_entry"}}


def _is_private(module: str) -> bool:
    return any(module == name or module.startswith(f"{name}.") for name in _PRIVATE)


def _dotted(node: ast.expr) -> str:
    match node:
        case ast.Name(id=name):
            return name
        case ast.Attribute(value=value, attr=attr):
            return f"{_dotted(value)}.{attr}"
        case _:
            return "?"


def _taken_by_owner() -> frozenset[str]:
    """Return the names the owner imports from private modules.

    Importing one of them from the owner depends on sigstore all the same.
    """
    tree = ast.parse((_SOURCE / _OWNER).read_text(encoding="utf-8"))
    return frozenset(
        alias.asname or alias.name
        for node in ast.walk(tree)
        if isinstance(node, ast.ImportFrom) and _is_private(node.module or "")
        for alias in node.names
    )


def _names_private(text: str) -> bool:
    """Return True if a string is a dotted name with a private part."""
    parts = text.split(".")
    return all(part.isidentifier() for part in parts) and bool(
        _PRIVATE_NAMES.intersection(parts)
    )


def _breaches(path: Path, source: str) -> list[str]:
    """Return what a module takes from sigstore that only the owner may."""
    if path == _OWNER:
        return []
    allowed = _SIGNING_READS.get(path, set())
    reexported = _taken_by_owner()
    found: list[str] = []
    for node in ast.walk(ast.parse(source)):
        match node:
            case ast.Import(names=names):
                found += [a.name for a in names if _is_private(a.name)]
            case ast.ImportFrom(module=module, names=names, level=level):
                for name in (a.name for a in names):
                    full = f"{module}.{name}"
                    star = name == "*" and str(module).split(".")[0] == "sigstore"
                    if (level == 0 and _is_private(full)) or star or name in reexported:
                        found.append(full)
            case ast.Attribute(value=value, attr="_inner"):
                if _dotted(value) not in allowed:
                    found.append(f"{_dotted(value)}._inner")
            case ast.Attribute(attr=attr) if (
                attr in _PRIVATE_NAMES or attr in reexported
            ):
                found.append(_dotted(node))
            case ast.Constant(value=str(text)) if _names_private(text):
                # getattr(root, "_inner"), attrgetter(...) and import_module(...)
                found.append(repr(text))
    return found


def test_only_one_module_depends_on_sigstore_internals() -> None:
    modules = sorted(_SOURCE.rglob("*.py"))

    breaches = {
        str(path.relative_to(_SOURCE)): found
        for path in modules
        if (
            found := _breaches(
                path.relative_to(_SOURCE), path.read_text(encoding="utf-8")
            )
        )
    }

    assert _SOURCE / _OWNER in modules
    assert breaches == {}


@pytest.mark.parametrize(
    "source",
    [
        "import sigstore._internal.trust\n",
        "from sigstore._internal.trust import Keyring\n",
        "from sigstore._utils import KeyID\n",
        "from sigstore import _internal\n",
        "import sigstore\nsigstore._internal.trust.Keyring\n",
        "def f(root):\n    return root._inner.tlogs\n",
        'def f(root):\n    return getattr(root, "_inner")\n',
        'import importlib\nimportlib.import_module("sigstore._utils")\n',
        "import sigstore as s\ns._internal.trust.Keyring\n",
        "import sigstore as s\ns._utils.KeyID\n",
        "from sigstore import *\n",
        "from sigstore.models import *\n",
        'from operator import attrgetter\nattrgetter("_inner.tlogs")\n',
        'from operator import attrgetter\nattrgetter("_internal.trust")\n',
        "from skillsign.infra.sigstore_trust import KeyringPurpose\n",
        "from .sigstore_trust import KeyID\n",
        "from skillsign.infra import sigstore_trust\nsigstore_trust.KeyringPurpose\n",
    ],
)
def test_a_planted_dependency_is_found(source: str) -> None:
    assert _breaches(Path("skillsign/infra/rekor.py"), source)


def test_the_signing_exception_does_not_cover_a_trust_root() -> None:
    source = "def f(root):\n    return root._inner\n"

    assert _breaches(Path("skillsign/infra/signer.py"), source)


def test_the_package_requires_the_installed_sigstore_and_no_other() -> None:
    project = tomllib.loads((_REPO / "pyproject.toml").read_text(encoding="utf-8"))

    required = [
        line
        for line in project["project"]["dependencies"]
        if line.startswith("sigstore")
    ]

    assert required == [f"sigstore=={version('sigstore')}"]
