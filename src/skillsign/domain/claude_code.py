"""The decisions of the Claude Code hook. Nothing here does I/O.

The hook is given an event that says Claude Code is about to load a skill. It
searches for every skill that could be meant, has each verified, and lets the
load go ahead only when what Claude Code will load is one of the verified ones.
Every doubt is settled by blocking.
"""

import json
import re
import unicodedata
from collections.abc import Collection, Sequence
from dataclasses import dataclass
from pathlib import PurePosixPath
from typing import Any

from skillsign.domain.digest import escape_path
from skillsign.domain.errors import SkillSignError
from skillsign.domain.verify import VerificationResult

# How much of a SKILL.md is read to find its frontmatter
MAX_HEAD_SIZE = 65_536

# The command_source values of a typed command that no user or project file is
_UNFILED_SOURCES = frozenset({"builtin", "bundled", "plugin"})

# What may follow the dashes that open frontmatter
_ASCII_SPACE = " \t\n\v\f\r"

_LINE_BREAK = re.compile(r"\r\n|\r|\n")
_TOP_LEVEL_KEY = re.compile(r"([A-Za-z0-9_-]+)[ \t]*:(?:[ \t]+(.*))?")
_QUOTED = re.compile(r"""(?:"([^"\\]*)"|'([^']*)')(?:[ \t]+#.*)?""")
_COMMENT = re.compile(r"(?:^|[ \t]+)#.*")
# What a plain YAML value cannot start with and still be read as written
_INDICATORS = frozenset("[]{}&*!|>'\"%@`,?:-")
_NULLS = frozenset({"", "~", "null", "Null", "NULL"})


@dataclass(frozen=True)
class SkillLoad:
    """A skill or command that Claude Code is about to load.

    ``typed`` says that the user typed it, and ``command_source`` is then what
    Claude Code says it came from.
    """

    name: str
    cwd: str
    typed: bool = False
    command_source: str | None = None


@dataclass(frozen=True)
class FrontmatterName:
    """The ``name`` in the frontmatter of a SKILL.md.

    ``value`` is None where there is none, and where ``readable`` is False
    because it cannot be told what Claude Code would read.
    """

    value: str | None = None
    readable: bool = True


@dataclass(frozen=True)
class FoundSkill:
    """A skill on disk: its directory's name as listed, and its SKILL.md."""

    directory: str
    path: str
    name: FrontmatterName


@dataclass(frozen=True)
class SkillResult:
    """What verification said about one skill that was found."""

    skill: FoundSkill
    result: VerificationResult
    error: str | None = None


@dataclass(frozen=True)
class HookDecision:
    """Whether the load may go ahead, and if not, what to say."""

    allowed: bool
    message: str | None = None


def parse_event(text: str) -> SkillLoad | None:
    """Return the skill load that a hook event announces, or None if it is none.

    A ``PreToolUse`` for another tool is none, and so is the expansion of an MCP
    prompt.

    Raises:
        SkillSignError: The event cannot be read, lacks a field, is of an unknown
            kind or names something that cannot be a skill.
    """
    try:
        event = json.loads(text)
    except (ValueError, RecursionError) as e:
        raise SkillSignError(f"cannot read the hook event: {e}") from e
    if not isinstance(event, dict):
        raise SkillSignError("cannot read the hook event: it is not an object")
    match _text(event, "hook_event_name"):
        case "PreToolUse":
            if _text(event, "tool_name") != "Skill":
                return None
            tool_input = event.get("tool_input")
            if not isinstance(tool_input, dict):
                raise SkillSignError("the hook event has no tool_input")
            return _load(event, _text(tool_input, "skill"), source=None)
        case "UserPromptExpansion":
            match _text(event, "expansion_type"):
                case "mcp_prompt":
                    return None
                case "slash_command":
                    source = _text(event, "command_source")
                    return _load(event, _text(event, "command_name"), source=source)
                case other:
                    raise SkillSignError(f"unknown expansion_type: {other!r}")
        case other:
            raise SkillSignError(f"unknown hook event: {other!r}")


def search_places(
    *, cwd: str, project_dir: str | None, home: str, config_dir: str | None
) -> tuple[str, ...]:
    """Return the directories that hold ``skills/`` and ``commands/``.

    They are ``.claude`` under the working directory, under the project directory
    and under each parent of both, then the configuration directory, or
    ``<home>/.claude`` without one. A directory that is not an absolute path is
    refused, since it cannot be told which one is meant.
    """
    places: dict[str, None] = {}
    for start in (cwd, project_dir):
        if start is None:
            continue
        directory = _absolute(start)
        for parent in (directory, *directory.parents):
            places[str(parent / ".claude")] = None
    user = _absolute(config_dir) if config_dir else _absolute(home) / ".claude"
    places[str(user)] = None
    return tuple(places)


def frontmatter_name(head: bytes) -> FrontmatterName:
    """Return the ``name`` that the first bytes of a SKILL.md give the skill.

    Only a name written on one line, plain or quoted, is read. Anything that
    could give a name in another way is unreadable.

    Claude Code ends the block at the first ``---`` anywhere, also within a
    line, and counts more as whitespace than this does, U+FEFF among it. So
    dashes inside the block, and a first line that starts with them and holds
    more than ASCII whitespace besides, are unreadable.
    """
    text = head.decode("utf-8", errors="surrogateescape").removeprefix("\ufeff")
    first, *lines = _LINE_BREAK.split(text)
    unreadable = FrontmatterName(readable=False)
    if not first.startswith("---"):
        return FrontmatterName()
    if first.rstrip(_ASCII_SPACE) != "---":
        return unreadable
    end = next((i for i, line in enumerate(lines) if line.rstrip() == "---"), None)
    if end is None or any("---" in line for line in lines[:end]):
        return unreadable
    block = [
        line
        for line in lines[:end]
        if line.strip() and not line.lstrip().startswith("#")
    ]
    # A surrogate, a control or a separator may break a line where this does not
    if any(
        unicodedata.category(char) in ("Cc", "Cs", "Zl", "Zp") and char != "\t"
        for line in block
        for char in line
    ):
        return unreadable
    # An indented first line would make every key an indented one
    if block and block[0][0] in " \t":
        return unreadable
    values: list[tuple[int, str]] = []
    for position, line in enumerate(block):
        if line[0] in " \t" or line == "-" or line.startswith("- "):
            continue
        key = _TOP_LEVEL_KEY.fullmatch(line.rstrip())
        if key is None:
            return unreadable
        if key[1] == "name":
            values.append((position, (key[2] or "").strip()))
    if not values:
        return FrontmatterName()
    if len(values) > 1:
        return unreadable
    [(position, value)] = values
    # An indented line after it would carry on the value
    if position + 1 < len(block) and block[position + 1][0] in " \t":
        return unreadable
    return _scalar(value)


def pick_skills(skills: Sequence[FoundSkill], name: str) -> tuple[FoundSkill, ...]:
    """Return the skills that could be meant by a name, ignoring case.

    A skill goes by its directory's name and by its frontmatter ``name``.
    """
    wanted = _folded(name)
    return tuple(
        skill
        for skill in skills
        if _folded(skill.directory) == wanted
        or (skill.name.value is not None and _folded(skill.name.value) == wanted)
    )


def claimed_by_command(command_files: Sequence[str], name: str) -> bool:
    """Return True if a command file has the name.

    ``command_files`` are paths below a ``commands`` directory, with ``/``:
    ``a/b.md`` has the name ``a:b``. A ``SKILL.md`` also has the name of its
    directory, which is what Claude Code loads it under.
    """
    wanted = _folded(name)
    return any(
        _folded(claimed) == wanted
        for path in command_files
        for claimed in _command_names(path)
    )


def decide_load(
    load: SkillLoad,
    results: Sequence[SkillResult],
    *,
    allow: Collection[str],
    searched: Sequence[FoundSkill],
    command_files: Sequence[str],
) -> HookDecision:
    """Return whether a load may go ahead.

    ``results`` holds one entry for every skill that ``pick_skills`` picked.
    When there is one, a directory of exactly the requested name must be among
    them and every one must be VERIFIED: a match by frontmatter ``name`` alone
    may not be what Claude Code loads. When there is none, only a name in
    ``allow`` that nothing on disk can claim goes ahead.
    """
    if results:
        return _decide_found(load, results)
    reason = "no skill that can be verified has this name"
    if load.name not in allow:
        return _block(load, f"{reason}, and it is not allowed with --allow")
    if claimed_by_command(command_files, load.name):
        return _block(load, f"{reason}, and --allow does not cover a command file")
    unreadable = [skill.path for skill in searched if not skill.name.readable]
    if unreadable:
        return _block(
            load,
            f"{reason}, and --allow cannot be used while a skill's name is "
            f"unreadable: {', '.join(unreadable)}",
        )
    if load.typed and load.command_source not in _UNFILED_SOURCES:
        return _block(
            load,
            f"{reason}, and --allow covers only a built-in or plugin command, not "
            f"one from {load.command_source}",
        )
    return HookDecision(allowed=True)


def _decide_found(load: SkillLoad, results: Sequence[SkillResult]) -> HookDecision:
    """Return the decision for a name that skills on disk go by."""
    exact = any(each.skill.directory == load.name for each in results)
    failed = any(each.result is not VerificationResult.VERIFIED for each in results)
    if exact and not failed:
        return HookDecision(allowed=True)
    found = "; ".join(
        f"{each.skill.path}: {each.result.value}"
        + (f" ({each.error})" if each.error else "")
        for each in results
    )
    if exact:
        return _block(load, found)
    directories = ", ".join(each.skill.directory for each in results)
    return _block(
        load,
        "no skill in a directory of exactly this name, so Claude Code may load "
        f"another one. Directories that matched: {directories}. {found}",
    )


def _command_names(path: str) -> tuple[str, ...]:
    """Return every name that a file below a ``commands`` directory may have.

    ``a/b/SKILL.md`` may be ``a:b``, which is how Claude Code joins
    directories, or ``b``, and is ``a:b:SKILL`` as any command file would be.
    """
    parts = PurePosixPath(path).with_suffix("").parts
    joined = ":".join(parts)
    if _folded(parts[-1]) != "skill":
        return (joined,)
    # One directly in ``commands`` has that directory's name
    directories = parts[:-1] or ("commands",)
    return (joined, ":".join(directories), directories[-1])


def _block(load: SkillLoad, reason: str) -> HookDecision:
    """Return the decision that blocks, with its message on one safe line."""
    message = f"skillsign: blocked skill '{load.name}': {reason}"
    return HookDecision(allowed=False, message=escape_path(message))


def _text(fields: dict[str, Any], key: str) -> str:
    """Return a string field of an event.

    Raises:
        SkillSignError: It is not there, or is not a string.
    """
    value = fields.get(key)
    if not isinstance(value, str):
        raise SkillSignError(f"the hook event has no {key}")
    return value


def _load(event: dict[str, Any], name: str, *, source: str | None) -> SkillLoad:
    """Return the load of a name.

    Claude Code may trim a name before it looks it up, so one with space around it
    could load a directory that was not judged.

    Raises:
        SkillSignError: The name could reach outside a skills directory, or starts
            or ends with whitespace or U+FEFF.
    """
    if not name or "/" in name or "\\" in name or ".." in name:
        raise SkillSignError(f"not a skill name that can be looked for: {name!r}")
    if name != name.strip().strip("\ufeff"):
        raise SkillSignError(f"not a skill name, space surrounds it: {name!r}")
    return SkillLoad(
        name=name,
        cwd=_text(event, "cwd"),
        typed=source is not None,
        command_source=source,
    )


def _absolute(path: str) -> PurePosixPath:
    """Return the path, which must be absolute.

    Raises:
        SkillSignError: It is not.
    """
    directory = PurePosixPath(path)
    if not directory.is_absolute():
        raise SkillSignError(f"not an absolute directory: {path!r}")
    return directory


def _scalar(value: str) -> FrontmatterName:
    """Return the name that the text after ``name:`` states."""
    if quoted := _QUOTED.fullmatch(value):
        return FrontmatterName(quoted[1] if quoted[1] is not None else quoted[2])
    plain = _COMMENT.sub("", value).rstrip()
    if plain in _NULLS:
        return FrontmatterName()
    if plain[0] in _INDICATORS or ": " in plain or plain.endswith(":"):
        return FrontmatterName(readable=False)
    return FrontmatterName(plain)


def _folded(name: str) -> str:
    """Return a name as it is compared where case is ignored."""
    return unicodedata.normalize("NFC", name).casefold()
