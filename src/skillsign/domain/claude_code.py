"""The decisions of the Claude Code hook. Nothing here does I/O.

The hook is given an event that says Claude Code is about to load a skill. It
searches for every skill that could be meant, has each verified, and lets the
load go ahead only when what Claude Code will load is one of the verified ones.
Every doubt is settled by blocking.
"""

import json
import re
import unicodedata
from collections.abc import Collection, Mapping, Sequence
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
# Plain values that a YAML parser may turn into another text than the one written:
# a number as 0x10 or 1.0, or a YAML 1.1 boolean
_RETYPED = re.compile(
    r"[+-]?(?:0[xXoObB][0-9a-fA-F_]+"
    r"|(?:\.[0-9_]+|[0-9][0-9_]*(?::[0-5]?[0-9])*(?:\.[0-9_]*)?)(?:[eE][+-]?[0-9]+)?"
    r"|\.(?:inf|Inf|INF|nan|NaN|NAN))"
    r"|(?i:y|n|yes|no|on|off)"
)
_UTF16_MARKS = (b"\xff\xfe", b"\xfe\xff")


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
    """A skill on disk: its directory's name as listed, and its SKILL.md.

    ``vouches`` is False for one that is judged because Claude Code might load
    it, but whose being there does not show that Claude Code does.
    """

    directory: str
    path: str
    name: FrontmatterName
    vouches: bool = True


@dataclass(frozen=True)
class FoundCommand:
    """A ``.md`` file below the ``commands`` directory of a searched place.

    ``relative`` is its path below ``commands``, with ``/``, and ``name`` the
    frontmatter ``name`` it states.
    """

    place: str
    relative: str
    name: FrontmatterName

    @property
    def path(self) -> str:
        """Return the path of the file."""
        return f"{self.place}/commands/{self.relative}"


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


def search_directories(*, cwd: str, project_dir: str | None) -> tuple[str, ...]:
    """Return the working and project directories and each parent of both.

    A directory that is not an absolute path is refused, since it cannot be told
    which one is meant.
    """
    directories: dict[str, None] = {}
    for start in (cwd, project_dir):
        if start is None:
            continue
        directory = _absolute(start)
        for parent in (directory, *directory.parents):
            directories[str(parent)] = None
    return tuple(directories)


def main_checkout(worktree: str, *, common_dir: str, registered: bool) -> str:
    """Return the main checkout of a linked git worktree.

    It is the parent of the repository's ``.git`` directory, which the worktree
    shares. ``registered`` says that the repository names the worktree as one of
    its own.

    Raises:
        SkillSignError: It cannot be told which directory it is: the repository
            is bare, is a submodule's or lies apart from its checkout, or it does
            not name the worktree.
    """
    common = _absolute(common_dir)
    if not registered or common.name != ".git":
        raise SkillSignError(
            "cannot find the main checkout of the git worktree "
            f"{escape_path(worktree)}, whose skills Claude Code may load"
        )
    return str(common.parent)


def search_places(
    *,
    cwd: str,
    project_dir: str | None,
    home: str,
    config_dir: str | None,
    main_checkouts: Collection[str] = (),
) -> tuple[str, ...]:
    """Return the directories that hold ``skills/`` and ``commands/``.

    They are ``.claude`` under each of ``search_directories`` and under the main
    checkout of each linked worktree among those, then the configuration
    directory, or ``<home>/.claude`` without one. A directory that is not an
    absolute path is refused, since it cannot be told which one is meant.
    """
    directories = search_directories(cwd=cwd, project_dir=project_dir)
    places = {
        str(_absolute(directory) / ".claude"): None
        for directory in (*directories, *main_checkouts)
    }
    user = _absolute(config_dir) if config_dir else _absolute(home) / ".claude"
    places[str(user)] = None
    return tuple(places)


def places_not_loaded(
    places: Collection[str], read_through: Mapping[str, bool]
) -> frozenset[str]:
    """Return the places of main checkouts that Claude Code may not load from.

    ``places`` are those searched without any main checkout. ``read_through``
    says of each main checkout whether a worktree of it has no ``.claude/skills``
    of its own, which is when Claude Code loads the skills of the main one.
    """
    return frozenset(
        str(_absolute(main) / ".claude")
        for main, loaded in read_through.items()
        if not loaded and str(_absolute(main) / ".claude") not in places
    )


def frontmatter_name(head: bytes) -> FrontmatterName:
    """Return the ``name`` that the first bytes of a markdown file state.

    Only a name written on one line, plain or quoted, is read. Anything that
    could give a name in another way is unreadable, and so is a name that may
    be read as another text: one that YAML may take for a number or a boolean,
    or one with space around it or a character that does not print.

    Claude Code ends the block at the first ``---`` anywhere, also within a
    line, and counts more as whitespace than this does, U+FEFF among it. So
    dashes inside the block, and a first line that starts with them and holds
    more than ASCII whitespace besides, are unreadable.
    """
    unreadable = FrontmatterName(readable=False)
    # Claude Code may read such a file as UTF-16, which this does not
    if head.startswith(_UTF16_MARKS):
        return unreadable
    text = head.decode("utf-8", errors="surrogateescape").lstrip("\ufeff")
    first, *lines = _LINE_BREAK.split(text)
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
        key = _TOP_LEVEL_KEY.fullmatch(line.rstrip(" \t"))
        if key is None:
            return unreadable
        if key[1] == "name":
            values.append((position, (key[2] or "").strip(" \t")))
    if not values:
        return FrontmatterName()
    if len(values) > 1:
        return unreadable
    [(position, value)] = values
    # An indented line after it would carry on the value, and a "-" may start a
    # list that is the value
    if position + 1 < len(block) and block[position + 1][0] in " \t-":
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
    commands: Sequence[FoundCommand],
    workflows: Collection[str],
) -> HookDecision:
    """Return whether a load may go ahead.

    ``results`` holds one entry for every skill that ``pick_skills`` picked, and
    ``workflows`` the path of every workflow script of a searched place. When
    there is a result, a directory of exactly the requested name that vouches
    must be among them and every one must be VERIFIED: a match by frontmatter
    ``name`` alone may not be what Claude Code loads. No other skill may have a
    name that cannot be read, no command file may claim the name or have one
    that cannot be read, and there may be no workflow script, since its name is
    not read. That holds wherever the file lies: Claude Code passes over a skill
    that the model may not invoke, or whose ``paths`` nothing has matched, and
    loads a command or a workflow of the same directory. When there is no
    result, only a name in ``allow`` that nothing on disk can claim goes ahead.
    """
    if results:
        return _decide_found(
            load, results, searched=searched, commands=commands, workflows=workflows
        )
    reason = "no skill that can be verified has this name"
    if load.name not in allow:
        return _block(load, f"{reason}, and it is not allowed with --allow")
    if any(_claims(command, load.name) for command in commands):
        return _block(load, f"{reason}, and --allow does not cover a command file")
    if workflows:
        return _block(
            load,
            f"{reason}, and --allow cannot be used while there is a workflow script, "
            f"which may have any name: {', '.join(workflows)}",
        )
    unreadable = [skill.path for skill in searched if not skill.name.readable]
    unreadable += [each.path for each in commands if not each.name.readable]
    if unreadable:
        return _block(
            load,
            f"{reason}, and --allow cannot be used while a name is unreadable: "
            f"{', '.join(unreadable)}",
        )
    if load.typed and load.command_source not in _UNFILED_SOURCES:
        return _block(
            load,
            f"{reason}, and --allow covers only a built-in or plugin command, not "
            f"one from {load.command_source}",
        )
    return HookDecision(allowed=True)


def _decide_found(
    load: SkillLoad,
    results: Sequence[SkillResult],
    *,
    searched: Sequence[FoundSkill],
    commands: Sequence[FoundCommand],
    workflows: Collection[str],
) -> HookDecision:
    """Return the decision for a name that skills on disk go by."""
    named = [each.skill for each in results if each.skill.directory == load.name]
    exact = [skill for skill in named if skill.vouches]
    failed = any(each.result is not VerificationResult.VERIFIED for each in results)
    if exact and not failed:
        if doubt := _doubt(load.name, results, searched, commands, workflows):
            return _block(load, doubt)
        return HookDecision(allowed=True)
    found = "; ".join(
        f"{each.skill.path}: {each.result.value}"
        + (f" ({each.error})" if each.error else "")
        for each in results
    )
    if named and failed:
        return _block(load, found)
    if named:
        return _block(
            load,
            "the only skill in a directory of exactly this name is in a main "
            "checkout, which a worktree with skills of its own may not load: "
            f"{', '.join(skill.path for skill in named)}",
        )
    directories = ", ".join(each.skill.directory for each in results)
    return _block(
        load,
        "no skill in a directory of exactly this name, so Claude Code may load "
        f"another one. Directories that matched: {directories}. {found}",
    )


def _doubt(
    name: str,
    results: Sequence[SkillResult],
    searched: Sequence[FoundSkill],
    commands: Sequence[FoundCommand],
    workflows: Collection[str],
) -> str | None:
    """Return why Claude Code may load something beside the verified results.

    ``results`` are all VERIFIED here. A skill whose name cannot be read may go
    by the requested one, so it must be among them. A command file or a workflow
    script cannot be verified, and Claude Code does not always prefer a skill to
    one, not even to one of the skill's own ``.claude`` directory.
    """
    judged = {each.skill for each in results}
    unreadable = [
        skill.path
        for skill in searched
        if not skill.name.readable and skill not in judged
    ]
    if unreadable:
        return (
            "the name of a skill that was not verified is unreadable, so it may "
            f"be this one: {', '.join(unreadable)}"
        )
    others = [
        command.path
        for command in commands
        if not command.name.readable or _claims(command, name)
    ]
    if others:
        return (
            "a command file that cannot be verified has or may have this name: "
            f"{', '.join(others)}"
        )
    if workflows:
        return (
            "a workflow script, which cannot be verified and may have any name: "
            f"{', '.join(workflows)}"
        )
    return None


def _claims(command: FoundCommand, name: str) -> bool:
    """Return True if a command file goes by the name, by its path or its own."""
    stated = command.name.value
    return claimed_by_command([command.relative], name) or (
        stated is not None and _folded(stated) == _folded(name)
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
    unreadable = FrontmatterName(readable=False)
    if quoted := _QUOTED.fullmatch(value):
        text = quoted[1] if quoted[1] is not None else quoted[2]
    else:
        text = _COMMENT.sub("", value).rstrip(" \t")
        if text in _NULLS:
            return FrontmatterName()
        if text[0] in _INDICATORS or ": " in text or text.endswith(":"):
            return unreadable
        if _RETYPED.fullmatch(text):
            return unreadable
    # Claude Code may trim what this keeps
    if text != text.strip() or not text.isprintable():
        return unreadable
    return FrontmatterName(text)


def _folded(name: str) -> str:
    """Return a name as it is compared where case is ignored."""
    return unicodedata.normalize("NFC", name).casefold()
