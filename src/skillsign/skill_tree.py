"""Read a skill directory: every file a signature covers, and nothing else.

This is the only code that walks a skill directory. No link below the directory
is followed, no special file is read, and the limits bound what a directory can
cost to read.
"""

import errno
import hashlib
import os
import stat
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from skillsign.digest import FileEntry, escape_path, is_valid_path
from skillsign.errors import SkillSignError
from skillsign.exit_codes import EXIT_CLI_ERROR

_SKILL_FILE_NAME = "skill.md"
_SIDECAR_SUFFIX = ".skillsign"
_CHUNK_SIZE = 65_536
_OPEN_FLAGS = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK

_MAX_FILES = 1_000
_MAX_BYTES = 50 * 1024 * 1024
_MAX_ENTRIES = 10_000
_MAX_DEPTH = 64

_SYMLINK = "symbolic link"
_SPECIAL = "special file"
_INVALID_NAME = "name that cannot be signed"
_SIDECAR_NOT_REGULAR = "sidecar that is not a regular file"
_SIDECAR_TWICE = "two files that both match the sidecar's name"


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
class SidecarLocation:
    """Where a skill's sidecar is, or would be written.

    ``matches`` holds every name in the directory that matches the sidecar's.
    Only a case-sensitive filesystem can hold more than one.
    """

    path: Path
    matches: tuple[str, ...]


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


class _LimitPassed(Exception):
    """Stop the walk: the message names the limit."""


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
    return _SYMLINK if stat.S_ISLNK(mode) else _SPECIAL


def find_sidecar(skill_file: Path) -> SidecarLocation:
    """Return where the sidecar of a skill file is.

    It is the entry beside the file whose name is the file's name on disk plus
    ``.skillsign``, ignoring case. Without one, it is that name.

    Raises:
        SkillSignError: The directory cannot be listed.
    """
    directory = skill_file.parent
    try:
        names = sorted(os.listdir(directory))
    except OSError as e:
        raise SkillSignError(
            _cannot_read(str(directory), e), exit_code=EXIT_CLI_ERROR
        ) from e
    skill_name = find_skill_name(names, skill_file.name).name or skill_file.name
    wanted = skill_name + _SIDECAR_SUFFIX
    matches = tuple(n for n in names if n.casefold() == wanted.casefold())
    if wanted in matches or not matches:
        return SidecarLocation(directory / wanted, matches)
    return SidecarLocation(directory / matches[0], matches)


def sidecar_exists(location: SidecarLocation) -> bool:
    """Return True if there is an entry of any kind where the sidecar is.

    A link to nothing counts, so a skill with one is not taken as unsigned.
    """
    return bool(location.matches) or os.path.lexists(location.path)


def read_skill_tree(skill_file: Path) -> SkillTree:
    """Walk the directory of ``skill_file`` and hash every file a signature covers.

    Every file at any depth is covered, hidden ones too, except the skill's own
    sidecar. The directory itself may be reached through a link. A directory or
    file that cannot be read is a SkillSignError with exit code 10.
    """
    sidecar = find_sidecar(skill_file)
    entries: list[FileEntry] = []
    refused: list[RefusedEntry] = []
    limit: str | None = None
    try:
        _walk(skill_file.parent, sidecar.matches, entries, refused)
    except _LimitPassed as e:
        limit = str(e)
    return SkillTree(
        entries=tuple(sorted(entries, key=lambda entry: entry.path)),
        refused=tuple(sorted(refused, key=lambda entry: entry.path)),
        limit=limit,
    )


def _walk(
    root: Path,
    sidecar_names: Sequence[str],
    entries: list[FileEntry],
    refused: list[RefusedEntry],
) -> None:
    """Add what is below ``root`` to ``entries`` and ``refused``.

    Raises:
        SkillSignError: An entry cannot be inspected.
        _LimitPassed: The directory is larger or deeper than a skill may be.
    """
    seen = 0
    size = 0
    # Each directory still to list: its path on disk, its path in the skill
    # with a trailing "/", and how many directories below the root it is
    pending: list[tuple[str, str, int]] = [(str(root), "", 0)]
    while pending:
        directory, prefix, depth = pending.pop()
        found = _list(directory, _MAX_ENTRIES - seen)
        seen += len(found)
        for entry in found:
            path = prefix + entry.name
            at_root = depth == 0 and entry.name in sidecar_names
            try:
                mode = entry.stat(follow_symlinks=False).st_mode
            except OSError as e:
                raise SkillSignError(
                    _cannot_read(entry.path, e), exit_code=EXIT_CLI_ERROR
                ) from e
            if at_root:
                # The one entry left out, unless it cannot be a sidecar
                if len(sidecar_names) > 1:
                    refused.append(RefusedEntry(path, _SIDECAR_TWICE))
                elif not stat.S_ISREG(mode):
                    refused.append(RefusedEntry(path, _SIDECAR_NOT_REGULAR))
                continue
            if kind := refused_kind(mode):
                refused.append(RefusedEntry(path, kind))
            elif stat.S_ISDIR(mode):
                if depth == _MAX_DEPTH:
                    raise _LimitPassed(
                        f"more than {_MAX_DEPTH} directories below the skill"
                    )
                pending.append((entry.path, path + "/", depth + 1))
            elif not is_valid_path(path):
                refused.append(RefusedEntry(path, _INVALID_NAME))
            else:
                if len(entries) == _MAX_FILES:
                    raise _LimitPassed(f"more than {_MAX_FILES} files")
                result = _hash_file(entry.path, _MAX_BYTES - size)
                if isinstance(result, str):
                    refused.append(RefusedEntry(path, result))
                    continue
                digest, length, executable = result
                size += length
                entries.append(FileEntry(path, digest, executable))


def _list(directory: str, room: int) -> list[os.DirEntry[str]]:
    """Return the entries of a directory, sorted by name.

    Raises:
        SkillSignError: The directory cannot be listed.
        _LimitPassed: It holds more than ``room`` entries.
    """
    found: list[os.DirEntry[str]] = []
    try:
        with os.scandir(directory) as iterator:
            for entry in iterator:
                if len(found) == room:
                    raise _LimitPassed(f"more than {_MAX_ENTRIES} entries")
                found.append(entry)
    except OSError as e:
        raise SkillSignError(
            _cannot_read(directory, e), exit_code=EXIT_CLI_ERROR
        ) from e
    return sorted(found, key=lambda entry: entry.name)


def _hash_file(path: str, room: int) -> tuple[str, int, bool] | str:
    """Return a file's SHA-256, length and executable bit, or why it is refused.

    The entry may have been replaced since it was listed, so it is opened without
    following a link or blocking, and checked again.

    Raises:
        SkillSignError: The file cannot be read.
        _LimitPassed: It holds more than ``room`` bytes.
    """
    try:
        fd = os.open(path, _OPEN_FLAGS)
    except OSError as e:
        if e.errno == errno.ELOOP:
            return _SYMLINK
        raise SkillSignError(_cannot_read(path, e), exit_code=EXIT_CLI_ERROR) from e
    try:
        status = os.fstat(fd)
        if not stat.S_ISREG(status.st_mode):
            return _SPECIAL
        digest = hashlib.sha256()
        length = 0
        # Count what is read, not the size on disk, so a growing file is caught
        while chunk := os.read(fd, min(_CHUNK_SIZE, room - length + 1)):
            length += len(chunk)
            if length > room:
                raise _LimitPassed(f"more than {_MAX_BYTES} bytes of content")
            digest.update(chunk)
    except OSError as e:
        raise SkillSignError(_cannot_read(path, e), exit_code=EXIT_CLI_ERROR) from e
    finally:
        os.close(fd)
    return digest.hexdigest(), length, status.st_mode & 0o111 != 0


def _cannot_read(path: str, error: OSError) -> str:
    """Return the message for a part of a skill that cannot be read."""
    return f"cannot read {escape_path(path)}: {error.strerror}"
