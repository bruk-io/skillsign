"""Walk a skill directory and hash what is in it.

This is the only code that walks a skill directory. No link below the directory
is followed, no special file is read, and the limits bound what a directory can
cost to read. What a skill may hold is decided by the rules passed in.
"""

import errno
import hashlib
import os
import stat
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path

from skillsign.infra.errors import InfraError

_CHUNK_SIZE = 65_536
_OPEN_FLAGS = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK


@dataclass(frozen=True)
class WalkRules:
    """The limits, checks and reasons for refusal that a walk applies."""

    max_files: int
    max_bytes: int
    max_entries: int
    max_depth: int
    refused_kind: Callable[[int], str | None]
    is_valid_path: Callable[[str], bool]
    escape: Callable[[str], str]
    symlink: str
    special: str
    invalid_name: str
    sidecar_not_regular: str
    sidecar_twice: str


@dataclass(frozen=True)
class Walk:
    """What a walk found: (path, sha256, executable) and (path, reason).

    ``limit`` names the first limit that was passed. The walk stops there, so
    the lists are then incomplete.
    """

    entries: list[tuple[str, str, bool]]
    refused: list[tuple[str, str]]
    limit: str | None


class _LimitPassed(Exception):
    """Stop the walk: the message names the limit."""


def names_in(directory: Path) -> list[str]:
    """Return the names in a directory. Raises OSError if it cannot be listed."""
    return os.listdir(directory)


def cannot_read(path: str, error: OSError, escape: Callable[[str], str]) -> str:
    """Return the message for a part of a skill that cannot be read."""
    return f"cannot read {escape(path)}: {error.strerror}"


def walk(root: Path, sidecar_names: Sequence[str], rules: WalkRules) -> Walk:
    """Walk the directory of a skill and hash every file a signature covers.

    Every file at any depth is covered, hidden ones too, except the skill's own
    sidecar. The directory itself may be reached through a link.

    It raises InfraError when a directory or file cannot be read.
    """
    entries: list[tuple[str, str, bool]] = []
    refused: list[tuple[str, str]] = []
    limit: str | None = None
    try:
        _walk(root, sidecar_names, rules, entries, refused)
    except _LimitPassed as e:
        limit = str(e)
    return Walk(entries, refused, limit)


def _walk(
    root: Path,
    sidecar_names: Sequence[str],
    rules: WalkRules,
    entries: list[tuple[str, str, bool]],
    refused: list[tuple[str, str]],
) -> None:
    """Add what is below ``root`` to ``entries`` and ``refused``.

    Raises:
        InfraError: An entry cannot be inspected.
        _LimitPassed: The directory is larger or deeper than a skill may be.
    """
    seen = 0
    size = 0
    # Each directory still to list: its path on disk, its path in the skill
    # with a trailing "/", and how many directories below the root it is
    pending: list[tuple[str, str, int]] = [(str(root), "", 0)]
    while pending:
        directory, prefix, depth = pending.pop()
        found = _list(directory, rules, rules.max_entries - seen)
        seen += len(found)
        for entry in found:
            path = prefix + entry.name
            at_root = depth == 0 and entry.name in sidecar_names
            try:
                mode = entry.stat(follow_symlinks=False).st_mode
            except OSError as e:
                raise InfraError(_cannot_read(entry.path, e, rules), 10) from e
            if at_root:
                # The one entry left out, unless it cannot be a sidecar
                if len(sidecar_names) > 1:
                    refused.append((path, rules.sidecar_twice))
                elif not stat.S_ISREG(mode):
                    refused.append((path, rules.sidecar_not_regular))
                continue
            if kind := rules.refused_kind(mode):
                refused.append((path, kind))
            elif stat.S_ISDIR(mode):
                if depth == rules.max_depth:
                    raise _LimitPassed(
                        f"more than {rules.max_depth} directories below the skill"
                    )
                pending.append((entry.path, path + "/", depth + 1))
            elif not rules.is_valid_path(path):
                refused.append((path, rules.invalid_name))
            else:
                if len(entries) == rules.max_files:
                    raise _LimitPassed(f"more than {rules.max_files} files")
                result = _hash_file(entry.path, rules, rules.max_bytes - size)
                if isinstance(result, str):
                    refused.append((path, result))
                    continue
                digest, length, executable = result
                size += length
                entries.append((path, digest, executable))


def _list(directory: str, rules: WalkRules, room: int) -> list[os.DirEntry[str]]:
    """Return the entries of a directory, sorted by name.

    Raises:
        InfraError: The directory cannot be listed.
        _LimitPassed: It holds more than ``room`` entries.
    """
    found: list[os.DirEntry[str]] = []
    try:
        with os.scandir(directory) as iterator:
            for entry in iterator:
                if len(found) == room:
                    raise _LimitPassed(f"more than {rules.max_entries} entries")
                found.append(entry)
    except OSError as e:
        raise InfraError(_cannot_read(directory, e, rules), 10) from e
    return sorted(found, key=lambda entry: entry.name)


def _hash_file(path: str, rules: WalkRules, room: int) -> tuple[str, int, bool] | str:
    """Return a file's SHA-256, length and executable bit, or why it is refused.

    The entry may have been replaced since it was listed, so it is opened without
    following a link or blocking, and checked again.

    Raises:
        InfraError: The file cannot be read.
        _LimitPassed: It holds more than ``room`` bytes.
    """
    try:
        fd = os.open(path, _OPEN_FLAGS)
    except OSError as e:
        if e.errno == errno.ELOOP:
            return rules.symlink
        raise InfraError(_cannot_read(path, e, rules), 10) from e
    try:
        status = os.fstat(fd)
        if not stat.S_ISREG(status.st_mode):
            return rules.special
        digest = hashlib.sha256()
        length = 0
        # Count what is read, not the size on disk, so a growing file is caught
        while chunk := os.read(fd, min(_CHUNK_SIZE, room - length + 1)):
            length += len(chunk)
            if length > room:
                raise _LimitPassed(f"more than {rules.max_bytes} bytes of content")
            digest.update(chunk)
    except OSError as e:
        raise InfraError(_cannot_read(path, e, rules), 10) from e
    finally:
        os.close(fd)
    return digest.hexdigest(), length, status.st_mode & 0o111 != 0


def _cannot_read(path: str, error: OSError, rules: WalkRules) -> str:
    """Return the message for a part of a skill that cannot be read."""
    return cannot_read(path, error, rules.escape)
