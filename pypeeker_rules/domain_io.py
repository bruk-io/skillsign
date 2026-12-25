"""Reject what gives ``skillsign.domain`` a way to reach the world.

pypeeker's purity rule reads the bodies of functions and does not see
``urllib.request.urlopen``, ``os.environ``, ``os.urandom`` or a ``sigstore``
call, nor a clock that is only referred to, as in a ``now=datetime.now``
default. This rule rejects the imports that bring those in, and any reference to
a clock or a key generator. A key generator
imported by name is referred to with no module in front of it, so that import is
rejected itself.
"""

from collections.abc import Mapping
from typing import Any

from pypeeker.dsl import (
    MultiPartRule,
    RulePart,
    Selection,
    all_of,
    any_of,
    imports,
    opaque,
    references,
    register_dsl_rule,
    row,
)

_POLICED = "skillsign.domain"
# A module, and everything under it
_MODULES = (
    "sigstore",
    "click",
    "urllib.request",
    "os",
    "io",
    "glob",
    "tempfile",
    "shutil",
    "subprocess",
    "socket",
    "http.client",
    "time",
    "random",
    "secrets",
    "uuid",
    "logging",
)
# Only these names. pathlib.PurePosixPath does no I/O and stays allowed.
_NAMES = ("pathlib", "pathlib.Path")
_REFERENCES = (
    ".datetime.now",
    ".datetime.utcnow",
    ".date.today",
    ".generate_private_key",
)


@opaque("forbidden-import", reads=("imported_from",))
def _is_forbidden_import(record: Any) -> bool:
    name = record.imported_from or ""
    return (
        name in _NAMES
        or name.endswith(".generate_private_key")
        or any(name == m or name.startswith(f"{m}.") for m in _MODULES)
    )


@opaque(
    "referenced-name",
    reads=("receiver_root_imported_from", "receiver_chain", "symbol_id"),
)
def _referenced_name(record: Any) -> str:
    """Return the dotted name an attribute of an import refers to, or ``""``."""
    root = record.receiver_root_imported_from
    if not root:
        return ""
    leaf = record.symbol_id.replace(":", ".").rsplit(".", 1)[-1]
    return ".".join([root, *record.receiver_chain[1:], leaf])


def _forbidden_imports(options: Mapping[str, Any]) -> Selection:
    return imports().where(
        all_of(row.module.startswith(_POLICED), _is_forbidden_import.is_true())
    )


def _forbidden_references(options: Mapping[str, Any]) -> Selection:
    ends = any_of(*(_referenced_name.matches(f"*{name}") for name in _REFERENCES))
    return references().where(all_of(row.module.startswith(_POLICED), ends))


register_dsl_rule(
    MultiPartRule(
        rule_id="domain-imports-no-io",
        parts=(
            RulePart(
                build=_forbidden_imports,
                message="domain imports '{imported_from}', which reaches the world",
            ),
            RulePart(
                build=_forbidden_references,
                message="domain refers to a clock or a key generator",
            ),
        ),
    )
)
