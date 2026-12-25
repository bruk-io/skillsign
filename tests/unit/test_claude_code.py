"""Unit tests for the decisions of the Claude Code hook, on plain values."""

import pytest

from skillsign.domain.claude_code import (
    FoundCommand,
    FoundSkill,
    FrontmatterName,
    HookDecision,
    SkillLoad,
    SkillResult,
    claimed_by_command,
    decide_load,
    frontmatter_name,
    main_checkout,
    parse_event,
    pick_skills,
    places_not_loaded,
    search_directories,
    search_places,
)
from skillsign.domain.errors import SkillSignError
from skillsign.domain.verify import VerificationResult

_CWD = "/home/user/src/_/hookcap.QSgPGs/project"

# Copied from the events captured in tests/fixtures/claude_code/
_SKILL_EVENT = (
    '{"session_id":"00000000-0000-0000-0000-000000000000",'
    f'"cwd":"{_CWD}","permission_mode":"default",'
    '"hook_event_name":"PreToolUse","tool_name":"Skill",'
    '"tool_input":{"skill":"ordinary-skill"},'
    '"tool_use_id":"toolu_01CSC22hRY5hKwQXwcSX9uu5"}'
)
_EXPANSION_EVENT = (
    '{"session_id":"00000000-0000-0000-0000-000000000000",'
    f'"cwd":"{_CWD}","permission_mode":"default",'
    '"hook_event_name":"UserPromptExpansion","expansion_type":"slash_command",'
    '"command_name":"ordinary-skill","command_args":"",'
    '"command_source":"projectSettings","prompt":"/ordinary-skill"}'
)


def test_skill_tool_event_gives_the_name_from_tool_input() -> None:
    assert parse_event(_SKILL_EVENT) == SkillLoad("ordinary-skill", _CWD)


def test_typed_command_event_gives_the_name_and_source() -> None:
    assert parse_event(_EXPANSION_EVENT) == SkillLoad(
        "ordinary-skill", _CWD, typed=True, command_source="projectSettings"
    )


@pytest.mark.parametrize(
    "text",
    [
        _SKILL_EVENT.replace('"tool_name":"Skill"', '"tool_name":"Bash"'),
        _EXPANSION_EVENT.replace("slash_command", "mcp_prompt"),
    ],
    ids=["another-tool", "mcp-prompt"],
)
def test_what_is_not_a_skill_load(text: str) -> None:
    assert parse_event(text) is None


@pytest.mark.parametrize(
    "text",
    [
        "",
        "not json",
        "[]",
        "null",
        "[" * 100_000,
        "{}",
        _SKILL_EVENT.replace("PreToolUse", "PostToolUse"),
        _SKILL_EVENT.replace('"tool_name":"Skill",', ""),
        _SKILL_EVENT.replace('"skill":"ordinary-skill"', '"name":"x"'),
        _SKILL_EVENT.replace('{"skill":"ordinary-skill"}', '"x"'),
        _SKILL_EVENT.replace(f'"cwd":"{_CWD}",', ""),
        _EXPANSION_EVENT.replace('"expansion_type":"slash_command",', ""),
        _EXPANSION_EVENT.replace("slash_command", "something_new"),
        _EXPANSION_EVENT.replace('"command_name":"ordinary-skill",', ""),
        _EXPANSION_EVENT.replace('"command_source":"projectSettings",', ""),
    ],
)
def test_event_that_cannot_be_decided_raises(text: str) -> None:
    with pytest.raises(SkillSignError):
        parse_event(text)


@pytest.mark.parametrize("name", ["", "a/b", "/a", "a\\\\\\\\b", "..", "../x", "a..b"])
def test_name_that_could_leave_a_skills_directory_is_refused(name: str) -> None:
    with pytest.raises(SkillSignError, match="not a skill name"):
        parse_event(_SKILL_EVENT.replace('"ordinary-skill"', f'"{name}"'))


@pytest.mark.parametrize(
    "name", [" ok", "ok ", "ok\\n", "\\tok", "\\u00a0ok", "\\ufeffok", "ok\\ufeff", " "]
)
def test_name_with_space_around_it_is_refused(name: str) -> None:
    with pytest.raises(SkillSignError, match="space surrounds it"):
        parse_event(_SKILL_EVENT.replace('"ordinary-skill"', f'"{name}"'))


def test_places_cover_both_directories_their_parents_and_the_home() -> None:
    places = search_places(
        cwd="/a/b", project_dir="/c/d", home="/home/u", config_dir=None
    )

    assert places == (
        "/a/b/.claude",
        "/a/.claude",
        "/.claude",
        "/c/d/.claude",
        "/c/.claude",
        "/home/u/.claude",
    )


def test_config_directory_replaces_the_one_in_the_home() -> None:
    places = search_places(
        cwd="/a", project_dir=None, home="/home/u", config_dir="/config"
    )

    assert places == ("/a/.claude", "/.claude", "/config")


@pytest.mark.parametrize(
    "directories",
    [
        {"cwd": "a"},
        {"project_dir": "a"},
        {"home": "u", "config_dir": None},
        {"config_dir": "config"},
    ],
)
def test_relative_directory_cannot_be_searched(directories: dict) -> None:
    arguments = {"cwd": "/a", "project_dir": "/a", "home": "/u", "config_dir": "/c"}

    with pytest.raises(SkillSignError, match="not an absolute"):
        search_places(**(arguments | directories))


@pytest.mark.parametrize(
    ("head", "name"),
    [
        (b"---\nname: front-name\n---\nBody\n", "front-name"),
        (b"\xef\xbb\xbf---\r\nname: front-name\r\n---\r\n", "front-name"),
        (b'---\nname: "front-name"  # why\n---\n', "front-name"),
        (b"---\nname: 'front-name'\n---\n", "front-name"),
        (b"---\nname : front-name # why\n---\n", "front-name"),
        (
            b"---\ndescription: >\n  text\n  name: x\nallowed-tools:\n- Read\n"
            b"name: front-name\n---\n",
            "front-name",
        ),
        (b"# No frontmatter\nname: x\n", None),
        (b"---\ndescription: text\n---\n", None),
        (b"---\nname:\n---\n", None),
        (b"---\nname: null\n---\n", None),
        (b"---\n---\n", None),
        (b"", None),
    ],
)
def test_frontmatter_name_that_can_be_read(head: bytes, name: str | None) -> None:
    assert frontmatter_name(head) == FrontmatterName(name)


@pytest.mark.parametrize(
    "block",
    [
        b"name: |\n  front-name",
        b"name: >-\n  front-name",
        b"name:\n  front-name",
        b"name: front\n  name",
        b"name: &a front-name",
        b"name: *a",
        b"name: !!str front-name",
        b"name: [front-name]",
        b'name: "front\\x2dname"',
        b'name: "front\nname"',
        b"name: a\nname: b",
        b'"name": front-name',
        b"'name': front-name",
        b"{name: front-name}",
        b"? name\n: front-name",
        b"<<: *base",
        b"  name: front-name",
        b"name: a: b",
        b"name: front\xe2\x80\xa8name",
        b"name: front\xffname",
    ],
)
def test_frontmatter_name_that_cannot_be_read(block: bytes) -> None:
    head = b"---\n" + block + b"\n---\n"

    assert frontmatter_name(head) == FrontmatterName(readable=False)


@pytest.mark.parametrize(
    "head",
    [
        b"---\nname: plug-skill---\n---\n",
        b"---\nname: plug-skill---\n",
        b'---\nname: "plug---skill"\n---\n',
        b"---\nname: a\n# ---\nname: b\n---\n",
        b"---\ndescription: a --- b\nname: front-name\n---\n",
        b"---\nname: front-name\n  ---\n---\n",
        b"---\xef\xbb\xbf\nname: plug-skill\n---\n",
        b"---\xc2\xa0\nname: plug-skill\n---\n",
        b"--- x\nname: plug-skill\n---\n",
        b"----\nname: plug-skill\n---\n",
    ],
)
def test_frontmatter_that_claude_code_may_split_elsewhere_is_unreadable(
    head: bytes,
) -> None:
    assert frontmatter_name(head) == FrontmatterName(readable=False)


def test_ascii_whitespace_may_follow_the_opening_dashes() -> None:
    head = b"--- \t\v\f\r\nname: front-name\n---\n"

    assert frontmatter_name(head) == FrontmatterName("front-name")


def test_frontmatter_that_does_not_end_is_unreadable() -> None:
    assert not frontmatter_name(b"---\nname: front-name\n").readable


def _skill(directory: str, name: str | None = None, *, root: str = "/p") -> FoundSkill:
    path = f"{root}/.claude/skills/{directory}/SKILL.md"
    return FoundSkill(directory, path, FrontmatterName(name))


def test_skill_is_picked_by_directory_or_frontmatter_name_ignoring_case() -> None:
    by_directory = _skill("Wanted")
    by_name = _skill("dir-name", "WANTED")
    other = _skill("other", "another")

    assert pick_skills([by_directory, by_name, other], "wanted") == (
        by_directory,
        by_name,
    )


@pytest.mark.parametrize(
    ("files", "name", "claimed"),
    [
        (["collide.md"], "collide", True),
        (["Collide.MD"], "collide", True),
        (["a/b.md"], "a:b", True),
        (["a/b.md"], "b", False),
        (["collide.md"], "other", False),
        ([], "collide", False),
        (["dataviz/SKILL.md"], "dataviz", True),
        (["DataViz/skill.MD"], "dataviz", True),
        (["a/b/Skill.md"], "b", True),
        (["a/b/Skill.md"], "a:b", True),
        (["a/b/SKILL.md"], "a", False),
        (["dataviz/SKILL.md"], "dataviz:SKILL", True),
        (["dataviz/notes.md"], "dataviz", False),
        (["SKILL.md"], "commands", True),
    ],
)
def test_command_file_claims_its_name(
    files: list[str], name: str, claimed: bool
) -> None:
    assert claimed_by_command(files, name) is claimed


def _result(
    skill: FoundSkill, result: VerificationResult = VerificationResult.VERIFIED
) -> SkillResult:
    return SkillResult(skill, result)


def _found_command(
    relative: str, name: FrontmatterName | None = None, *, root: str = "/p"
) -> FoundCommand:
    return FoundCommand(f"{root}/.claude", relative, name or FrontmatterName())


def _decide(
    name: str,
    results: list[SkillResult] | None = None,
    *,
    allow: tuple[str, ...] = (),
    searched: tuple[FoundSkill, ...] = (),
    command_files: tuple[str, ...] = (),
    commands: tuple[FoundCommand, ...] = (),
    workflows: tuple[str, ...] = (),
    source: str | None = None,
) -> HookDecision:
    load = SkillLoad(name, _CWD, typed=source is not None, command_source=source)
    return decide_load(
        load,
        results or [],
        allow=allow,
        searched=searched,
        commands=commands + tuple(_found_command(path) for path in command_files),
        workflows=workflows,
    )


def test_unknown_name_is_blocked() -> None:
    decision = _decide("unknown")

    assert not decision.allowed
    assert "'unknown'" in decision.message


@pytest.mark.parametrize("source", [None, "builtin", "bundled", "plugin"])
def test_allowed_name_that_nothing_claims_goes_ahead(source: str | None) -> None:
    assert _decide("dataviz", allow=("dataviz",), source=source).allowed


def test_allow_is_for_the_exact_name() -> None:
    assert not _decide("Dataviz", allow=("dataviz",)).allowed


@pytest.mark.parametrize("source", ["projectSettings", "userSettings", "newer"])
def test_allow_does_not_cover_a_typed_command_from_a_file(source: str) -> None:
    assert not _decide("x", allow=("x",), source=source).allowed


def test_allow_does_not_cover_a_name_a_command_file_claims() -> None:
    assert not _decide("x", allow=("x",), command_files=("x.md",)).allowed


def test_allow_does_not_cover_a_name_a_command_directory_claims() -> None:
    files = ("x/SKILL.md",)

    assert not _decide("x", allow=("x",), command_files=files).allowed


def test_allow_is_off_while_a_searched_name_is_unreadable() -> None:
    hidden = FoundSkill("y", "/p/y/SKILL.md", FrontmatterName(readable=False))

    assert not _decide("x", allow=("x",), searched=(hidden,)).allowed


def test_verified_directory_of_the_name_goes_ahead() -> None:
    assert _decide("wanted", [_result(_skill("wanted"))]).allowed


def test_command_file_beside_a_verified_directory_blocks() -> None:
    # This was allowed, on the premise that Claude Code prefers a skill to a
    # command of its own place. It does not for a skill with
    # disable-model-invocation, or with paths that nothing has matched
    results = [_result(_skill("collide"))]

    decision = _decide("collide", results, command_files=("collide.md",))

    assert not decision.allowed
    assert "command file" in decision.message


def test_command_file_of_another_name_does_not_block() -> None:
    results = [_result(_skill("wanted"))]

    assert _decide("wanted", results, command_files=("other.md",)).allowed


@pytest.mark.parametrize("found", [True, False], ids=["skill found", "allowed name"])
def test_workflow_script_blocks_whatever_is_asked_for(found: bool) -> None:
    # Its name is stated in JavaScript, which is not read
    results = [_result(_skill("wanted"))] if found else []
    workflows = ("/p/.claude/workflows/other.js",)

    decision = _decide("wanted", results, allow=("wanted",), workflows=workflows)

    assert not decision.allowed
    assert workflows[0] in decision.message


@pytest.mark.parametrize(
    "result",
    [r for r in VerificationResult if r is not VerificationResult.VERIFIED],
)
def test_one_failed_skill_among_several_blocks(result: VerificationResult) -> None:
    results = [
        _result(_skill("wanted")),
        _result(_skill("wanted", root="/q"), result),
    ]

    decision = _decide("wanted", results, allow=("wanted",))

    assert not decision.allowed
    assert f"/q/.claude/skills/wanted/SKILL.md: {result.value}" in decision.message


@pytest.mark.parametrize("allow", [(), ("front-name",)])
def test_match_by_frontmatter_name_alone_is_blocked(allow: tuple[str, ...]) -> None:
    # Observed: Skill(front-name) loaded sub/.claude/skills/front-name while this
    # was the only skill of that name that a search from the project root finds
    results = [_result(_skill("dir-name", "front-name"))]

    decision = _decide("front-name", results, allow=allow)

    assert not decision.allowed
    assert "Directories that matched: dir-name" in decision.message


@pytest.mark.parametrize("allow", [(), ("wanted",)])
def test_directory_match_in_another_case_is_blocked(allow: tuple[str, ...]) -> None:
    assert not _decide("wanted", [_result(_skill("Wanted"))], allow=allow).allowed


def test_message_escapes_control_characters() -> None:
    skill = FoundSkill("a\nb", "/p/a\x1b[2J/SKILL.md", FrontmatterName("x\ry"))

    decision = _decide(
        "x\ry", [SkillResult(skill, VerificationResult.TAMPERED, "bad\nline")]
    )

    assert decision.message.isprintable()


# ---------------------------------------------------------------------------
# A name that Claude Code may read and this cannot
# ---------------------------------------------------------------------------

_UNREADABLE_FORMS = {
    "block scalar": b"name: |-\n  foo",
    "folded scalar": b"name: >-\n  foo",
    "escapes": b'name: "\\x66oo"',
    "tag": b"name: !!str foo",
    "anchor": b"name: &a foo",
    "next line": b"name:\n  foo",
    "list": b"name:\n- foo",
    "list after a comment": b"name:\n# why\n- foo",
    "quoted key": b'"name": foo',
    "flow mapping": b"{name: foo}",
    "space in quotes": b'name: " foo "',
    "no-break space": b"name: foo\xc2\xa0",
    "byte order mark": b"name: foo\xef\xbb\xbf",
    "zero width space": b"name: fo\xe2\x80\x8bo",
    "hexadecimal": b"name: 0x10",
    "float": b"name: 1.0",
    "exponent": b"name: 1e3",
    "leading zeros": b"name: 007",
    "signed": b"name: +1",
    "infinity": b"name: .inf",
    "yaml 1.1 boolean": b"name: yes",
}


@pytest.mark.parametrize(
    "block", _UNREADABLE_FORMS.values(), ids=_UNREADABLE_FORMS.keys()
)
def test_name_that_may_be_read_as_another_is_unreadable(block: bytes) -> None:
    head = b"---\n" + block + b"\n---\n"

    assert frontmatter_name(head) == FrontmatterName(readable=False)


@pytest.mark.parametrize("mark", [b"\xff\xfe", b"\xfe\xff"])
def test_utf16_file_is_unreadable(mark: bytes) -> None:
    assert not frontmatter_name(mark + b"-\x00-\x00-\x00").readable


def test_name_behind_two_byte_order_marks_is_read() -> None:
    head = b"\xef\xbb\xbf" * 2 + b"---\nname: foo\n---\n"

    assert frontmatter_name(head) == FrontmatterName("foo")


@pytest.mark.parametrize("name", ["3d-printing", "v1.2.3", "true", "yes-man"])
def test_plain_name_that_stays_text_is_read(name: str) -> None:
    head = f"---\nname: {name}\n---\n".encode()

    assert frontmatter_name(head) == FrontmatterName(name)


@pytest.mark.parametrize(
    "block", _UNREADABLE_FORMS.values(), ids=_UNREADABLE_FORMS.keys()
)
def test_unreadable_name_beside_a_verified_nested_skill_blocks(block: bytes) -> None:
    # sub/.claude/skills/foo is signed, .claude/skills/evil may be named foo, and
    # a session started in /p loads evil for Skill(foo) with cwd /p/sub
    signed = _skill("foo", root="/p/sub")
    name = frontmatter_name(b"---\n" + block + b"\n---\n")
    evil = FoundSkill("evil", "/p/.claude/skills/evil/SKILL.md", name)
    searched = (signed, evil)
    results = [_result(each) for each in pick_skills(searched, "foo")]

    decision = _decide("foo", results, allow=("foo",), searched=searched)

    assert [each.skill for each in results] == [signed]
    assert not decision.allowed
    assert "/p/.claude/skills/evil/SKILL.md" in decision.message


def test_verified_skill_with_an_unreadable_name_does_not_block_itself() -> None:
    skill = FoundSkill(
        "foo", "/p/.claude/skills/foo/SKILL.md", FrontmatterName(readable=False)
    )

    assert _decide("foo", [_result(skill)], searched=(skill,)).allowed


@pytest.mark.parametrize(
    "command",
    [
        _found_command("foo.md"),
        _found_command("evil.md", FrontmatterName("Foo")),
        _found_command("evil.md", FrontmatterName(readable=False)),
    ],
    ids=["by path", "by frontmatter name", "unreadable name"],
)
def test_command_of_another_place_blocks_a_verified_skill(
    command: FoundCommand,
) -> None:
    results = [_result(_skill("foo", root="/p/sub"))]

    decision = _decide("foo", results, commands=(command,))

    assert not decision.allowed
    assert command.path in decision.message


@pytest.mark.parametrize(
    "name", [FrontmatterName("foo"), FrontmatterName(readable=False)]
)
def test_command_file_frontmatter_name_turns_allow_off(name: FrontmatterName) -> None:
    command = _found_command("evil.md", name)

    assert not _decide("foo", allow=("foo",), commands=(command,)).allowed


def test_search_directories_are_both_directories_and_their_parents() -> None:
    assert search_directories(cwd="/a/b", project_dir="/a/c") == (
        "/a/b",
        "/a",
        "/",
        "/a/c",
    )


def test_places_include_the_main_checkout_of_a_worktree() -> None:
    places = search_places(
        cwd="/wt",
        project_dir=None,
        home="/home/u",
        config_dir=None,
        main_checkouts=("/main",),
    )

    assert places == ("/wt/.claude", "/.claude", "/main/.claude", "/home/u/.claude")


def test_main_checkout_is_the_parent_of_the_shared_git_directory() -> None:
    assert main_checkout("/wt", common_dir="/main/.git", registered=True) == "/main"


@pytest.mark.parametrize(
    ("common_dir", "registered"),
    [
        ("/repos/project.git", True),
        ("/main/.git/modules/sub", True),
        ("/elsewhere/store", True),
        ("/main/.git", False),
    ],
    ids=["bare", "submodule", "separate-git-dir", "not-registered"],
)
def test_main_checkout_that_cannot_be_told_is_refused(
    common_dir: str, registered: bool
) -> None:
    with pytest.raises(SkillSignError, match="cannot find the main checkout"):
        main_checkout("/wt", common_dir=common_dir, registered=registered)


@pytest.mark.parametrize(
    ("read_through", "places", "not_loaded"),
    [
        ({"/main": True}, ("/wt/.claude",), set()),
        ({"/main": False}, ("/wt/.claude",), {"/main/.claude"}),
        ({"/main": False}, ("/main/.claude",), set()),
    ],
    ids=["read through", "own skills", "searched anyway"],
)
def test_main_checkout_that_claude_code_may_not_load(
    read_through: dict[str, bool], places: tuple[str, ...], not_loaded: set[str]
) -> None:
    assert places_not_loaded(places, read_through) == not_loaded


def test_skill_that_does_not_vouch_cannot_allow_a_name_alone() -> None:
    skill = FoundSkill(
        "foo", "/main/.claude/skills/foo/SKILL.md", FrontmatterName(), vouches=False
    )

    decision = _decide("foo", [_result(skill)], searched=(skill,))

    assert not decision.allowed
    assert "main checkout" in decision.message


def test_skill_that_does_not_vouch_still_has_to_verify() -> None:
    own = _skill("foo", root="/wt")
    main = FoundSkill(
        "foo", "/main/.claude/skills/foo/SKILL.md", FrontmatterName(), vouches=False
    )
    results = [_result(own), _result(main, VerificationResult.UNSIGNED)]

    decision = _decide("foo", results, searched=(own, main))

    assert not decision.allowed
    assert "UNSIGNED" in decision.message


def test_skill_that_does_not_vouch_does_not_cover_a_command_beside_it() -> None:
    own = _skill("foo", root="/wt")
    main = FoundSkill(
        "foo", "/main/.claude/skills/foo/SKILL.md", FrontmatterName(), vouches=False
    )
    command = _found_command("foo.md", root="/main")

    decision = _decide(
        "foo",
        [_result(own), _result(main)],
        searched=(own, main),
        commands=(command,),
    )

    assert not decision.allowed
    assert command.path in decision.message
