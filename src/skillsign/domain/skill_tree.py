"""What a skill directory may hold, and what its names mean."""

import stat
from collections.abc import Sequence
from dataclasses import dataclass

from skillsign.domain.digest import FileEntry

_SKILL_FILE_NAME = "skill.md"
SIDECAR_SUFFIX = ".skillsign"

MAX_FILES = 1_000
MAX_BYTES = 50 * 1024 * 1024
MAX_ENTRIES = 10_000
MAX_DEPTH = 64

SYMLINK = "symbolic link"
SPECIAL = "special file"
INVALID_NAME = "name that cannot be signed"
SIDECAR_NOT_REGULAR = "sidecar that is not a regular file"
SIDECAR_TWICE = "two files that both match the sidecar's name"


@dataclass(frozen=True)
class SkillName:
    """What a directory listing says about the name of a skill file.

    ``name`` is the name on disk that was asked for, or None if there is no
    single such name. ``skill_md_count`` counts the names that are some spelling
    of ``SKILL.md``.
    """

    name: str | None
    skill_md_count: int


@dataclass(frozen=True)
class RefusedEntry:
    """An entry that a skill must not hold, by its path inside the skill."""

    path: str
    reason: str


@dataclass(frozen=True)
class SkillTree:
    """What a walk of a skill directory found, each list sorted by path.

    ``limit`` names the first limit that was passed. The walk stops there, so
    the lists are then incomplete.
    """

    entries: tuple[FileEntry, ...]
    refused: tuple[RefusedEntry, ...]
    limit: str | None = None


def find_skill_name(names: Sequence[str], requested: str) -> SkillName:
    """Return the name that ``requested`` refers to among ``names``.

    That is the exact name if it is there, else the only one that equals it when
    case is ignored.
    """
    folded = requested.casefold()
    matches = [name for name in names if name.casefold() == folded]
    name: str | None = None
    if requested in matches:
        name = requested
    elif len(matches) == 1:
        name = matches[0]
    return SkillName(
        name=name,
        skill_md_count=sum(n.casefold() == _SKILL_FILE_NAME for n in names),
    )


def refused_kind(mode: int) -> str | None:
    """Return why an entry with this ``st_mode`` is refused, or None.

    Regular files and directories are accepted.
    """
    if stat.S_ISREG(mode) or stat.S_ISDIR(mode):
        return None
    return SYMLINK if stat.S_ISLNK(mode) else SPECIAL


def match_sidecar(names: Sequence[str], requested: str) -> tuple[str, tuple[str, ...]]:
    """Return the sidecar's name beside a skill file, and every name that matches.

    It is the entry whose name is the file's name on disk plus ``.skillsign``,
    ignoring case. Without one, it is that name. Only a case-sensitive
    filesystem can hold more than one match.
    """
    ordered = sorted(names)
    skill_name = find_skill_name(ordered, requested).name or requested
    wanted = skill_name + SIDECAR_SUFFIX
    matches = tuple(n for n in ordered if n.casefold() == wanted.casefold())
    if wanted in matches or not matches:
        return wanted, matches
    return matches[0], matches
