"""Turn the arguments of ``verify`` into the list of files to check.

Every argument must yield at least one file, so nothing that was named goes
unchecked without an error.
"""

import os
from collections.abc import Iterator, Sequence
from pathlib import Path, PurePath

from skillsign.errors import SkillSignError
from skillsign.exit_codes import EXIT_CLI_ERROR

_GLOB_CHARS = frozenset("*?[")


def expand_paths(args: Sequence[str]) -> list[str]:
    """Return the files that the arguments name, in order and without repeats.

    An existing path is taken as named, even with ``*?[`` in it. A directory
    gives its ``*.md`` files and every ``SKILL.md`` below it. Anything else with
    ``*?[`` in it is a glob pattern that matches hidden entries and ignores
    case. Names are compared without regard to case throughout. Searching a
    directory that cannot be listed raises too.

    Raises:
        SkillSignError: An argument yields no file.
    """
    files: dict[str, None] = {}
    for arg in args:
        found = _expand(arg)
        if not found:
            raise SkillSignError(f"no files matched {arg!r}", exit_code=EXIT_CLI_ERROR)
        files.update(dict.fromkeys(found))
    return list(files)


def _expand(arg: str) -> list[str]:
    """Return the sorted files for one argument."""
    if os.path.isdir(arg):
        return sorted(_skill_files(arg))
    if os.path.exists(arg):
        return [arg]
    if _GLOB_CHARS.isdisjoint(arg):
        return []
    found: set[str] = set()
    for match in _matches(arg):
        if os.path.isdir(match):
            found.update(_skill_files(match))
        else:
            found.add(match)
    return sorted(found)


def _skill_files(directory: str) -> Iterator[str]:
    """Yield the ``*.md`` files in a directory and every ``SKILL.md`` below it."""
    for parent, _, names in _walk(directory):
        for name in names:
            folded = name.lower()
            if folded == "skill.md" or (parent == directory and folded.endswith(".md")):
                yield os.path.join(parent, name)


def _matches(pattern: str) -> Iterator[str]:
    """Yield the paths that match a glob pattern, ignoring case.

    The leading parts without ``*?[`` say where to search and are used as typed.
    ``**`` also matches hidden and symlinked directories.
    """
    parts = PurePath(pattern).parts
    first = next(
        (i for i, part in enumerate(parts) if not _GLOB_CHARS.isdisjoint(part)), None
    )
    if first is None:
        return
    base = os.path.join(*parts[:first]) if first else os.curdir
    if not os.path.isdir(base):
        return
    rest = os.path.join(*parts[first:])
    directories_only = pattern.endswith(os.sep)
    max_depth = None if "**" in rest else len(parts) - first

    for parent, subdirectories, names in _walk(base):
        relative = Path(parent).relative_to(base)
        candidates = subdirectories if directories_only else [*subdirectories, *names]
        for name in candidates:
            path = relative / name
            if path.full_match(rest, case_sensitive=False):
                yield str(path) if base == os.curdir else os.path.join(base, path)
        if max_depth is not None and len(relative.parts) + 1 >= max_depth:
            subdirectories.clear()


def _walk(top: str) -> Iterator[tuple[str, list[str], list[str]]]:
    """Walk a tree as ``os.walk`` does, following each real directory once.

    Real directories are visited before symlinked ones, and a symlink loop
    ends. Clearing the yielded list of subdirectories stops the descent. A
    directory that cannot be listed goes to ``_refuse``.
    """
    seen = {os.path.realpath(top)}
    for parent, subdirectories, names in os.walk(
        top, onerror=_refuse, followlinks=True
    ):
        for name in names:
            _require_readable_link(os.path.join(parent, name))
        subdirectories.sort(
            key=lambda name: (os.path.islink(os.path.join(parent, name)), name)
        )
        yield parent, subdirectories, names
        unvisited: list[str] = []
        for name in subdirectories:
            real = os.path.realpath(os.path.join(parent, name))
            if real not in seen:
                seen.add(real)
                unvisited.append(name)
        subdirectories[:] = unvisited


def _require_readable_link(path: str) -> None:
    """Refuse a symlink whose target cannot be inspected.

    ``os.walk`` lists such a link as a file, so a directory behind it would be
    skipped without a word. A link to nothing is harmless.
    """
    if not os.path.islink(path):
        return
    try:
        os.stat(path)
    except FileNotFoundError:
        return
    except OSError as e:
        _refuse(e)


def _refuse(error: OSError) -> None:
    """Fail on a part of a tree that cannot be searched.

    Raises:
        SkillSignError: Always.
    """
    raise SkillSignError(
        f"cannot search {error.filename}: {error.strerror}", exit_code=EXIT_CLI_ERROR
    ) from error
