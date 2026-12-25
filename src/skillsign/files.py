"""Turn the arguments of ``verify`` into the list of files to check.

Every argument must yield at least one file, so nothing that was named goes
unchecked without an error.
"""

import os
from collections.abc import Callable, Iterator, Sequence
from pathlib import Path, PurePath

from skillsign.errors import SkillSignError
from skillsign.exit_codes import EXIT_CLI_ERROR

_GLOB_CHARS = frozenset("*?[")

_ESCAPE_HINT = "Write [[] for a literal [, [*] for * and [?] for ?"

# How often one pattern may search a directory again through another link to it
_MAX_REPEATS = 10_000

# Says whether a walk descends from a directory into one of its subdirectories
type _Follow = Callable[[str, str], bool]


def expand_paths(args: Sequence[str], *, max_repeats: int = _MAX_REPEATS) -> list[str]:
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
    Searching a directory that cannot be listed raises too.

    A leading directory of a pattern that is there as typed is searched as that
    directory. If its name, read as a pattern, matches another directory beside
    it as well, the argument has two readings and raises.

    Raises:
        SkillSignError: An argument or a directory it matches yields no file, or
            an argument has two readings.
    """
    files: dict[str, None] = {}
    for arg in args:
        found = _expand(arg, max_repeats)
        if not found:
            raise SkillSignError(f"no files matched {arg!r}", exit_code=EXIT_CLI_ERROR)
        files.update(dict.fromkeys(found))
    return list(files)


def _expand(arg: str, max_repeats: int) -> list[str]:
    """Return the sorted files for one argument.

    Raises:
        SkillSignError: A directory that a pattern matches holds no skill file.
    """
    if os.path.exists(arg):
        named = sorted(_skill_files(arg)) if os.path.isdir(arg) else [arg]
        if not _GLOB_CHARS.isdisjoint(arg):
            _require_no_other_files(arg, named, max_repeats)
        return named
    _require_no_broken_path(arg)
    if _GLOB_CHARS.isdisjoint(arg):
        return []
    literal = _count_literal_parts(PurePath(arg).parts)
    found, empty = _pattern_files(arg, literal, max_repeats)
    if empty:
        raise SkillSignError(
            f"no skill file in {empty[0]!r}, which {arg!r} matches",
            exit_code=EXIT_CLI_ERROR,
        )
    return sorted(found)


def _pattern_files(
    pattern: str, literal: int, max_repeats: int
) -> tuple[set[str], list[str]]:
    """Return what a pattern gives when its first parts are taken as typed.

    That is the files, and the matched directories that hold no skill file and
    are not inside a matched directory that does.
    """
    found: set[str] = set()
    filled: set[PurePath] = set()
    bare: list[str] = []
    for match in _matches(pattern, literal, max_repeats):
        if not os.path.isdir(match):
            found.add(match)
            continue
        files = set(_skill_files(match))
        found.update(files)
        if files:
            filled.add(PurePath(match))
        else:
            bare.append(match)
    return found, sorted(d for d in bare if filled.isdisjoint(PurePath(d).parents))


def _require_no_other_files(arg: str, named: Sequence[str], max_repeats: int) -> None:
    """Refuse an existing path that, read as a pattern, matches other files too.

    Raises:
        SkillSignError: There is such a file.
    """
    typed = {PurePath(path) for path in named}
    for literal in _readings(PurePath(arg).parts):
        matched, _ = _pattern_files(arg, literal, max_repeats)
        others = sorted(path for path in matched if PurePath(path) not in typed)
        if others:
            raise SkillSignError(
                f"cannot tell what {arg!r} means: there is a path of that name, "
                f"and as a pattern it also matches {others[0]!r}. {_ESCAPE_HINT}",
                exit_code=EXIT_CLI_ERROR,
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
        SkillSignError: A part of the path is a link to nothing, or cannot be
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
            raise SkillSignError(
                f"cannot read {path}: it is a link that leads nowhere",
                exit_code=EXIT_CLI_ERROR,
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
        SkillSignError: There is such a directory, or ``above`` cannot be listed.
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
            raise SkillSignError(
                f"cannot tell what {part!r} means: a directory has that name, and "
                f"as a pattern it also matches {other!r}. {_ESCAPE_HINT}",
                exit_code=EXIT_CLI_ERROR,
            )


def _skill_files(directory: str) -> Iterator[str]:
    """Yield every ``SKILL.md`` at any depth, and a directory's loose files.

    The loose files are the other ``*.md`` files directly in ``directory``. They
    are yielded only when it holds no ``SKILL.md``: with one, it is a skill, and
    its signature covers them. A loose file cannot be signed, so it is reported.
    """
    for parent, _, names in _walk(directory, _each_directory_once(directory)):
        # casefold, as lower() keeps U+017F, which macOS reads as an "s"
        folded = [name.casefold() for name in names]
        loose = parent == directory and "skill.md" not in folded
        for name, lowered in zip(names, folded, strict=True):
            if lowered == "skill.md" or (loose and lowered.endswith(".md")):
                yield os.path.join(parent, name)


def _matches(pattern: str, literal: int, max_repeats: int) -> Iterator[str]:
    """Yield the paths that match a glob pattern, ignoring case.

    The first ``literal`` parts, and the parts without ``*?[`` that follow them,
    say where to search and are used as typed. ``**`` also matches hidden and
    symlinked directories.

    Whether a path matches depends on its spelling, so every path to a
    directory is searched, not only the first one found.

    Raises:
        SkillSignError: Links lead back to the same directories too many times.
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
    for parent, subdirectories, names in _walk(base, follow):
        real = os.path.realpath(parent)
        repeats += real in searched
        searched.add(real)
        if repeats > max_repeats:
            raise SkillSignError(
                f"cannot search {pattern!r}: too many links lead to the same "
                "directories",
                exit_code=EXIT_CLI_ERROR,
            )
        relative = Path(parent).relative_to(base)
        candidates = subdirectories if directories_only else [*subdirectories, *names]
        for name in candidates:
            path = relative / name
            if path.full_match(rest, case_sensitive=False):
                yield str(path) if base == os.curdir else os.path.join(base, path)
        if max_depth is not None and len(relative.parts) + 1 >= max_depth:
            subdirectories.clear()


def _walk(top: str, follow: _Follow) -> Iterator[tuple[str, list[str], list[str]]]:
    """Walk a tree as ``os.walk`` does, through the links that ``follow`` allows.

    Real directories are visited before symlinked ones. Clearing the yielded
    list of subdirectories stops the descent. A directory that cannot be listed
    goes to ``_refuse``.
    """
    for parent, subdirectories, names in os.walk(
        top, onerror=_refuse, followlinks=True
    ):
        for name in names:
            _require_readable_link(os.path.join(parent, name))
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
