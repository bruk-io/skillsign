"""Find the files that the arguments of ``verify`` name.

Every argument must yield at least one file, so nothing that was named goes
unchecked without an error. Which names in a directory count is passed in.
"""

import os
from collections.abc import Callable, Iterator, Sequence
from pathlib import Path, PurePath

from skillsign.infra.errors import InfraError

_GLOB_CHARS = frozenset("*?[")

_ESCAPE_HINT = "Write [[] for a literal [, [*] for * and [?] for ?"

# How often one pattern may search a directory again through another link to it
_MAX_REPEATS = 10_000

# Picks the names to check, given whether the directory is the one named
type _Select = Callable[[Sequence[str], bool], list[str]]

# Says whether a walk descends from a directory into one of its subdirectories
type _Follow = Callable[[str, str], bool]

# Told of each part of a tree that cannot be searched
type _Refused = Callable[[OSError], None]


def expand_paths(
    args: Sequence[str],
    *,
    select: _Select,
    covers: Callable[[str], bool] | None = None,
    max_repeats: int = _MAX_REPEATS,
) -> list[str]:
    """Return the files that the arguments name, in order and without repeats.

    An existing path is taken as named, even with ``*?[`` in it, unless it
    also matches other files as a pattern: then it has two readings and raises.
    A directory gives every ``SKILL.md`` at any depth. One that holds a
    ``SKILL.md`` of its own is one skill, so its other files are left to that
    skill's signature; one without gives its ``*.md`` files too.
    Anything else with ``*?[`` in it is a glob pattern that matches hidden
    entries and ignores case from the first part with a wildcard on; the
    directories before it are used as typed. A directory the pattern matches
    must hold a skill file, unless it is inside a matched one that does.
    Searching a directory that cannot be listed raises too, unless it is inside
    the directory of a returned file for which ``covers`` is True: the caller
    says by that that checking the file searches the whole directory, and so
    fails on it for that file alone.

    A leading directory of a pattern that is there as typed is searched as that
    directory. If its name, read as a pattern, matches another directory beside
    it as well, the argument has two readings and raises.

    Raises:
        InfraError: An argument or a directory it matches yields no file, or
            an argument has two readings.
    """
    files: dict[str, None] = {}
    unsearched: list[OSError] = []
    refused = _refuse if covers is None else unsearched.append
    for arg in args:
        found = _expand(arg, select, max_repeats, refused)
        if not found:
            # What could not be searched may be why, so it is what is said
            for error in unsearched:
                _refuse(error)
            raise InfraError(f"no files matched {arg!r}", 10)
        files.update(dict.fromkeys(found))
    if unsearched and covers is not None:
        _require_covered(unsearched, [PurePath(f).parent for f in files if covers(f)])
    return list(files)


def _require_covered(errors: Sequence[OSError], covered: Sequence[PurePath]) -> None:
    """Refuse what could not be searched and is inside no covered directory.

    It raises InfraError when there is such a part.
    """
    directories = set(covered)
    for error in errors:
        path = PurePath(error.filename)
        # ".." can leave a directory that the path is spelled under
        if not any(
            ".." not in path.relative_to(parent).parts
            for parent in path.parents
            if parent in directories
        ):
            _refuse(error)


def _expand(
    arg: str, select: _Select, max_repeats: int, refused: _Refused
) -> list[str]:
    """Return the sorted files for one argument.

    Raises:
        InfraError: A directory that a pattern matches holds no skill file.
    """
    if os.path.exists(arg):
        named = [arg]
        if os.path.isdir(arg):
            named = sorted(_skill_files(arg, select, refused))
        if not _GLOB_CHARS.isdisjoint(arg):
            _require_no_other_files(arg, named, select, max_repeats, refused)
        return named
    _require_no_broken_path(arg)
    if _GLOB_CHARS.isdisjoint(arg):
        return []
    literal = _count_literal_parts(PurePath(arg).parts)
    found, empty = _pattern_files(arg, literal, select, max_repeats, refused)
    if empty:
        raise InfraError(
            f"no skill file in {empty[0]!r}, which {arg!r} matches",
            10,
        )
    return sorted(found)


def _pattern_files(
    pattern: str, literal: int, select: _Select, max_repeats: int, refused: _Refused
) -> tuple[set[str], list[str]]:
    """Return what a pattern gives when its first parts are taken as typed.

    That is the files, and the matched directories that hold no skill file and
    are not inside a matched directory that does.
    """
    found: set[str] = set()
    filled: set[PurePath] = set()
    bare: list[str] = []
    for match in _matches(pattern, literal, max_repeats, refused):
        if not os.path.isdir(match):
            found.add(match)
            continue
        files = set(_skill_files(match, select, refused))
        found.update(files)
        if files:
            filled.add(PurePath(match))
        else:
            bare.append(match)
    return found, sorted(d for d in bare if filled.isdisjoint(PurePath(d).parents))


def _require_no_other_files(
    arg: str,
    named: Sequence[str],
    select: _Select,
    max_repeats: int,
    refused: _Refused,
) -> None:
    """Refuse an existing path that, read as a pattern, matches other files too.

    Raises:
        InfraError: There is such a file.
    """
    typed = {PurePath(path) for path in named}
    for literal in _readings(PurePath(arg).parts):
        matched, _ = _pattern_files(arg, literal, select, max_repeats, refused)
        others = sorted(path for path in matched if PurePath(path) not in typed)
        if others:
            raise InfraError(
                f"cannot tell what {arg!r} means: there is a path of that name, "
                f"and as a pattern it also matches {others[0]!r}. {_ESCAPE_HINT}",
                10,
            )


def _readings(parts: Sequence[str]) -> Iterator[int]:
    """Yield each number of leading parts that can be taken as typed.

    A pattern can be read from its first part on, or from below any leading
    directory with ``*?[`` in its name that is there as typed.
    """
    yield 0
    for end in range(1, len(parts)):
        part = parts[end - 1]
        if part == "**" or not os.path.isdir(os.path.join(*parts[:end])):
            return
        if not _GLOB_CHARS.isdisjoint(part):
            yield end


def _require_no_broken_path(arg: str) -> None:
    """Refuse an argument that is there on disk but cannot be followed.

    Such a path must not be read as a pattern, which could match other files.

    Raises:
        InfraError: A part of the path is a link to nothing, or cannot be
            inspected.
    """
    parts = PurePath(arg).parts
    for end in range(1, len(parts) + 1):
        path = os.path.join(*parts[:end])
        try:
            os.lstat(path)
        except FileNotFoundError, NotADirectoryError:
            return
        except OSError as e:
            _refuse(e)
        if os.path.islink(path) and not os.path.exists(path):
            raise InfraError(
                f"cannot read {path}: it is a link that leads nowhere",
                10,
            )


def _count_literal_parts(parts: Sequence[str]) -> int:
    """Count the leading parts of a pattern that name directories as typed.

    ``**`` is never counted: it stands for any number of directories, also when
    one is called that. A name that has two readings ends the command in
    ``_require_one_reading``.
    """
    for count, part in enumerate(parts):
        if part == "**" or not os.path.isdir(os.path.join(*parts[: count + 1])):
            return count
        if not _GLOB_CHARS.isdisjoint(part):
            _require_one_reading(parts[:count], part)
    return len(parts)


def _require_one_reading(above: Sequence[str], part: str) -> None:
    """Refuse an existing directory name that also matches another directory.

    Raises:
        InfraError: There is such a directory, or ``above`` cannot be listed.
    """
    parent = os.path.join(*above) if above else os.curdir
    try:
        names = sorted(os.listdir(parent))
    except OSError as e:
        _refuse(e)
    for name in names:
        other = os.path.join(parent, name)
        if (
            name != part
            and PurePath(name).full_match(part, case_sensitive=False)
            and os.path.isdir(other)
        ):
            raise InfraError(
                f"cannot tell what {part!r} means: a directory has that name, and "
                f"as a pattern it also matches {other!r}. {_ESCAPE_HINT}",
                10,
            )


def _skill_files(directory: str, select: _Select, refused: _Refused) -> Iterator[str]:
    """Yield the files to check at any depth below ``directory``."""
    follow = _each_directory_once(directory)
    for parent, _, names in _walk(directory, follow, refused):
        for name in select(names, parent == directory):
            yield os.path.join(parent, name)


def _matches(
    pattern: str, literal: int, max_repeats: int, refused: _Refused
) -> Iterator[str]:
    """Yield the paths that match a glob pattern, ignoring case.

    The first ``literal`` parts, and the parts without ``*?[`` that follow them,
    say where to search and are used as typed. ``**`` also matches hidden and
    symlinked directories.

    Whether a path matches depends on its spelling, so every path to a
    directory is searched, not only the first one found.

    Raises:
        InfraError: Links lead back to the same directories too many times.
    """
    parts = PurePath(pattern).parts
    wildcards = (
        i for i in range(literal, len(parts)) if not _GLOB_CHARS.isdisjoint(parts[i])
    )
    first = next(wildcards, None)
    if first is None:
        return
    base = os.path.join(*parts[:first]) if first else os.curdir
    if not os.path.isdir(base):
        return
    rest = os.path.join(*parts[first:])
    directories_only = pattern.endswith(os.sep)
    max_depth = None if "**" in rest else len(parts) - first

    # A pattern without ** ends by its depth, so no link needs to be left out
    follow = _each_path_without_loops(base) if max_depth is None else _each_path
    searched: set[str] = set()
    repeats = 0
    for parent, subdirectories, names in _walk(base, follow, refused):
        real = os.path.realpath(parent)
        repeats += real in searched
        searched.add(real)
        if repeats > max_repeats:
            raise InfraError(
                f"cannot search {pattern!r}: too many links lead to the same "
                "directories",
                10,
            )
        relative = Path(parent).relative_to(base)
        candidates = subdirectories if directories_only else [*subdirectories, *names]
        for name in candidates:
            path = relative / name
            if path.full_match(rest, case_sensitive=False):
                yield str(path) if base == os.curdir else os.path.join(base, path)
        if max_depth is not None and len(relative.parts) + 1 >= max_depth:
            subdirectories.clear()


def _walk(
    top: str, follow: _Follow, refused: _Refused
) -> Iterator[tuple[str, list[str], list[str]]]:
    """Walk a tree as ``os.walk`` does, through the links that ``follow`` allows.

    Real directories are visited before symlinked ones. Clearing the yielded
    list of subdirectories stops the descent. A directory that cannot be listed
    or a link that cannot be followed goes to ``refused``.
    """
    for parent, subdirectories, names in os.walk(
        top, onerror=refused, followlinks=True
    ):
        for name in names:
            _require_readable_link(os.path.join(parent, name), refused)
        subdirectories.sort(
            key=lambda name: (os.path.islink(os.path.join(parent, name)), name)
        )
        yield parent, subdirectories, names
        subdirectories[:] = [
            name
            for name in subdirectories
            if follow(parent, os.path.join(parent, name))
        ]


def _each_directory_once(top: str) -> _Follow:
    """Follow one path to each real directory below ``top``."""
    seen = {os.path.realpath(top)}

    def follow(_: str, child: str) -> bool:
        real = os.path.realpath(child)
        if real in seen:
            return False
        seen.add(real)
        return True

    return follow


def _each_path_without_loops(top: str) -> _Follow:
    """Follow every path below ``top`` that does not come back to itself."""
    ancestors = {top: frozenset({os.path.realpath(top)})}

    def follow(parent: str, child: str) -> bool:
        real = os.path.realpath(child)
        if real in ancestors[parent]:
            return False
        ancestors[child] = ancestors[parent] | {real}
        return True

    return follow


def _each_path(_: str, __: str) -> bool:
    """Follow every path."""
    return True


def _require_readable_link(path: str, refused: _Refused) -> None:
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
        refused(e)


def _refuse(error: OSError) -> None:
    """Fail on a part of a tree that cannot be searched.

    Raises:
        InfraError: Always.
    """
    raise InfraError(f"cannot search {error.filename}: {error.strerror}", 10) from error


def exists(path: Path) -> bool:
    """Return True if there is an entry of any kind at ``path``, a link too."""
    return os.path.lexists(path)
