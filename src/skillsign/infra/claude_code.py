"""Read what Claude Code could load a skill or command from.

A directory that is not there holds nothing. One that is there and cannot be
listed, or a skill file that cannot be read, is an error: what it holds is not
known.
"""

import os
import stat
from pathlib import Path

from skillsign.infra.errors import InfraError

# Links can multiply the paths to a directory without limit
_MAX_COMMAND_DIRECTORIES = 10_000


def project_directory() -> str | None:
    """Return the project directory that Claude Code gave the hook, or None."""
    return os.environ.get("CLAUDE_PROJECT_DIR") or None


def config_directory() -> str | None:
    """Return the configuration directory that was set, or None."""
    return os.environ.get("CLAUDE_CONFIG_DIR") or None


def home_directory() -> str:
    """Return the user's home directory.

    Raises:
        InfraError: There is none.
    """
    try:
        return str(Path.home())
    except RuntimeError as e:
        raise InfraError(f"cannot find the home directory: {e}", 10) from e


def skills_in(directory: str, *, limit: int) -> list[tuple[str, str, bytes]]:
    """Return the skills in a ``skills`` directory, links followed.

    Each is its directory's name, the path of its ``SKILL.md`` in any case and at
    most ``limit`` bytes of that file. A directory that cannot be listed or a
    skill file that cannot be read ends this with InfraError.
    """
    found: list[tuple[str, str, bytes]] = []
    for name in _names(directory):
        skill = os.path.join(directory, name)
        if not _is_directory(skill):
            continue
        for file in _names(skill):
            if file.casefold() == "skill.md":
                path = os.path.join(skill, file)
                found.append((name, path, _head(path, limit)))
    return found


def command_files_in(directory: str, *, limit: int) -> list[tuple[str, bytes]]:
    """Return the ``.md`` files below a ``commands`` directory, links followed.

    Each is its path relative to it and at most ``limit`` bytes of the file, none
    where a link leads nowhere.

    Raises:
        InfraError: A directory cannot be listed, a file cannot be read, or there
            are too many directories.
    """
    found: list[tuple[str, bytes]] = []
    # Each directory still to list, with the real directories on the way to it
    pending = [(directory, frozenset({os.path.realpath(directory)}))]
    listed = 0
    while pending:
        parent, above = pending.pop()
        listed += 1
        if listed > _MAX_COMMAND_DIRECTORIES:
            raise InfraError(f"too many directories below {directory}", 10)
        for name in _names(parent):
            path = os.path.join(parent, name)
            if _is_directory(path):
                real = os.path.realpath(path)
                if real not in above:
                    pending.append((path, above | {real}))
            elif name.lower().endswith(".md"):
                head = _head(path, limit) if _is_there(path) else b""
                found.append((os.path.relpath(path, directory), head))
    return sorted(found)


def _names(directory: str) -> list[str]:
    """Return the sorted names in a directory, none if there is no directory.

    Raises:
        InfraError: It cannot be listed.
    """
    try:
        return sorted(os.listdir(directory))
    except FileNotFoundError, NotADirectoryError:
        return []
    except (OSError, ValueError) as e:
        raise InfraError(f"cannot list {directory}: {e}", 10) from e


def _is_directory(path: str) -> bool:
    """Return True if the path is a directory or a link to one.

    Raises:
        InfraError: It cannot be told.
    """
    try:
        return stat.S_ISDIR(os.stat(path).st_mode)
    except FileNotFoundError:
        return False
    except OSError as e:
        raise InfraError(f"cannot read {path}: {e}", 10) from e


def _is_there(path: str) -> bool:
    """Return True if a path leads to something.

    Raises:
        InfraError: It cannot be told.
    """
    try:
        os.stat(path)
    except FileNotFoundError:
        return False
    except OSError as e:
        raise InfraError(f"cannot read {path}: {e}", 10) from e
    return True


def _head(path: str, limit: int) -> bytes:
    """Return at most ``limit`` bytes of a regular file.

    Raises:
        InfraError: The path is not a regular file or cannot be read.
    """
    try:
        # Non-blocking, so that opening a pipe does not wait for a writer
        descriptor = os.open(path, os.O_RDONLY | os.O_NONBLOCK)
        with os.fdopen(descriptor, "rb") as handle:
            if not stat.S_ISREG(os.fstat(descriptor).st_mode):
                raise InfraError(f"cannot read {path}: not a regular file", 10)
            return handle.read(limit)
    except OSError as e:
        raise InfraError(f"cannot read {path}: {e}", 10) from e
