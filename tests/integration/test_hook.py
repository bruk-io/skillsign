"""Integration tests for ``skillsign hook claude-code``.

Real files and the captured events, a fake ``Edges`` and the test trust root.
"""

import hashlib
import json
import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
from typing import Any

import pytest
from click.testing import CliRunner, Result

from skillsign.app import cli
from skillsign.presentation.edges import Edges
from tests.conftest import ISSUER, SIGNER_URL
from tests.integration.conftest import setup_files
from tests.integration.fake_edges import fake_edges

_FIXTURES = Path(__file__).parents[1] / "fixtures" / "claude_code"
_EXPECT = ["--signer", SIGNER_URL, "--signer-issuer", ISSUER]
_EVENTS = ["tool", "typed"]


@pytest.fixture(autouse=True)
def environment(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Give each test a home of its own and no directory from this session."""
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    monkeypatch.delenv("CLAUDE_PROJECT_DIR", raising=False)
    monkeypatch.delenv("CLAUDE_CONFIG_DIR", raising=False)


@pytest.fixture
def project(tmp_path: Path) -> Path:
    directory = tmp_path / "project"
    directory.mkdir()
    return directory


def _event(kind: str, name: str, cwd: Path, **changes: Any) -> str:
    """Return a captured event, about another name in another directory."""
    fixture = "skill_event.json" if kind == "tool" else "expansion_event.json"
    event = json.loads((_FIXTURES / fixture).read_text(encoding="utf-8"))
    event["cwd"] = str(cwd)
    if kind == "tool":
        event["tool_input"] = {"skill": name}
    else:
        event["command_name"] = name
    return json.dumps(event | changes)


def _unsigned(root: Path, directory: str, name: str | None = None) -> Path:
    """Create an unsigned skill below ``root``. Returns its SKILL.md."""
    skill = root / ".claude" / "skills" / directory
    skill.mkdir(parents=True)
    head = "" if name is None else f"---\nname: {name}\n---\n"
    (skill / "SKILL.md").write_text(head + "# Skill\n")
    return skill / "SKILL.md"


def _signed(root: Path, directory: str, name: str | None = None, **kwargs: Any) -> Path:
    """Create a signed skill below ``root``, which is a project or a config dir."""
    base = root if root.name == "config" else root / ".claude"
    skill = base / "skills" / directory
    skill.mkdir(parents=True)
    head = "" if name is None else f"---\nname: {name}\n---\n"
    return setup_files(skill, (head + "# Skill\n").encode(), **kwargs)[0]


def _command(root: Path, path: str) -> None:
    command = root / ".claude" / "commands" / path
    command.parent.mkdir(parents=True, exist_ok=True)
    command.write_text("Do it.\n")


def _hook(
    event: str | bytes,
    *args: str,
    trust: list[str] = _EXPECT,
    before: tuple[str, ...] = (),
    edges: Edges | None = None,
) -> Result:
    return CliRunner().invoke(
        cli,
        [*before, "hook", "claude-code", *trust, *args],
        input=event,
        obj={"edges": edges or fake_edges()},
    )


def _assert_blocked(result: Result, *messages: str) -> None:
    assert result.exit_code == 2, result.output
    assert result.stdout == ""
    assert "Traceback" not in result.stderr
    for message in messages:
        assert message in result.stderr


def _assert_allowed(result: Result) -> None:
    assert result.exit_code == 0, result.output
    assert result.output == ""


# ---------------------------------------------------------------------------
# A skill that is found is judged by verification
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("kind", _EVENTS)
def test_signed_skill_is_allowed(project: Path, kind: str) -> None:
    _signed(project, "wanted")

    _assert_allowed(_hook(_event(kind, "wanted", project)))


@pytest.mark.parametrize("before", [(), ("--quiet",)])
@pytest.mark.parametrize("kind", _EVENTS)
@pytest.mark.parametrize(
    ("damage", "result_name"),
    [
        ("unsigned", "UNSIGNED"),
        ("changed", "TAMPERED"),
        ("signer", "IDENTITY_MISMATCH"),
    ],
)
def test_skill_that_does_not_verify_is_blocked(
    project: Path, damage: str, result_name: str, kind: str, before: tuple[str, ...]
) -> None:
    trust = _EXPECT
    if damage == "unsigned":
        _unsigned(project, "wanted")
    else:
        skill = _signed(project, "wanted")
        if damage == "changed":
            skill.write_text("# Changed\n")
        else:
            trust = [
                "--signer",
                "https://github.com/other/repo",
                "--signer-issuer",
                ISSUER,
            ]

    result = _hook(_event(kind, "wanted", project), trust=trust, before=before)

    _assert_blocked(result, "'wanted'", result_name)


def test_typed_mcp_prompt_is_let_through(project: Path) -> None:
    event = _event("typed", "mcp__a__b", project, expansion_type="mcp_prompt")

    _assert_allowed(_hook(event))


def test_another_tool_is_let_through(project: Path) -> None:
    _assert_allowed(_hook(_event("tool", "x", project, tool_name="Bash")))


@pytest.mark.parametrize("right", [True, False])
def test_policy_and_its_digest(project: Path, tmp_path: Path, right: bool) -> None:
    _signed(project, "wanted")
    policy = tmp_path / "policy.yaml"
    policy.write_text(
        "version: 1\ndefault: deny\nrules:\n"
        f"  - allow:\n      signer: {SIGNER_URL}\n      issuer: {ISSUER}\n"
    )
    digest = hashlib.sha256(policy.read_bytes() if right else b"").hexdigest()
    trust = ["--policy", str(policy), "--policy-digest", f"sha256:{digest}"]

    result = _hook(_event("tool", "wanted", project), trust=trust)

    if right:
        _assert_allowed(result)
    else:
        _assert_blocked(result, "digest mismatch")


def test_policy_that_denies_blocks(project: Path, tmp_path: Path) -> None:
    _signed(project, "wanted")
    policy = tmp_path / "policy.yaml"
    policy.write_text(
        f"version: 1\ndefault: deny\nrules:\n  - deny:\n      signer: {SIGNER_URL}\n"
    )

    result = _hook(_event("tool", "wanted", project), trust=["--policy", str(policy)])

    _assert_blocked(result, "POLICY_FAIL")


def test_policy_with_an_age_limit_queries_rekor(project: Path, tmp_path: Path) -> None:
    _signed(project, "wanted")
    policy = tmp_path / "policy.yaml"
    policy.write_text(
        "version: 1\ndefault: deny\nrules:\n"
        f"  - allow:\n      signer: {SIGNER_URL}\n      issuer: {ISSUER}\n"
        "      max_age_days: 1\n"
    )
    asked: list[int] = []

    def entry(log_index: int) -> None:
        asked.append(log_index)
        raise RuntimeError("Rekor is down")

    result = _hook(
        _event("tool", "wanted", project),
        trust=["--policy", str(policy)],
        edges=fake_edges(rekor_entry=entry),
    )

    _assert_blocked(result, "INVALID_CERT")
    assert asked == [12345]


# ---------------------------------------------------------------------------
# Whatever cannot be decided blocks
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "event",
    ["", "not json", "{}", b"\xff\xfe", "[" * 100_000],
    ids=["empty", "text", "no-fields", "not-utf8", "deep"],
)
def test_unreadable_input_blocks(event: str | bytes) -> None:
    _assert_blocked(_hook(event), "cannot decide")


def test_name_that_leaves_the_skills_directory_blocks(project: Path) -> None:
    result = _hook(_event("tool", "../x", project), "--allow", "../x")

    _assert_blocked(result, "cannot decide")


@pytest.mark.parametrize(
    "trust",
    [
        [],
        ["--signer", SIGNER_URL],
        ["--policy", "/nowhere/policy.yaml"],
        ["--policy", "policy.yaml"],
        [*_EXPECT, "--policy-digest", "sha256:" + "0" * 64],
    ],
    ids=["no-signer", "no-issuer", "missing-policy", "relative-policy", "digest-only"],
)
def test_unusable_trust_blocks(
    project: Path, monkeypatch: pytest.MonkeyPatch, trust: list[str]
) -> None:
    _signed(project, "wanted")
    (project / "policy.yaml").write_text(
        "version: 1\ndefault: deny\nrules:\n"
        f"  - allow:\n      signer: {SIGNER_URL}\n      issuer: {ISSUER}\n"
    )
    monkeypatch.chdir(project)

    _assert_blocked(
        _hook(_event("tool", "wanted", project), trust=trust), "cannot decide"
    )


def test_invalid_policy_blocks(project: Path, tmp_path: Path) -> None:
    policy = tmp_path / "policy.yaml"
    policy.write_text("version: 1\ndefault: allow\n")

    result = _hook(_event("tool", "x", project), trust=["--policy", str(policy)])

    _assert_blocked(result, "Invalid policy")


@pytest.mark.parametrize(
    "line",
    [
        ["hook", "claude-code", "--sginer", "x"],
        ["hook", "claude-code", "extra"],
        ["hook", "claude-code", "--signer"],
        ["hook", "claude-code", "--signer", "a", "--signer", "b"],
        ["hook", "claud-code"],
        ["hook"],
        ["--quite", "hook", "claude-code"],
        ["--format", "yaml", "hook", "claude-code"],
        ["hok", "claude-code"],
        ["hok", "claude-code", "--allow", "verify"],
        ["--format", "verify", "hook", "claude-code"],
        ["--format", "verify", "hook"],
        ["--fromat", "verify", "hook", "claude-code"],
    ],
)
def test_mistyped_command_line_blocks(line: list[str]) -> None:
    result = CliRunner().invoke(cli, line, input="{}", obj={"edges": fake_edges()})

    assert result.exit_code == 2, result.output


@pytest.mark.parametrize(
    "line",
    [
        ["verify", "--nope", "hook"],
        ["sign"],
        ["--quite", "verify", "x"],
        ["nope"],
        ["--format", "hook", "verify", "x", "--nope"],
    ],
)
def test_usage_errors_of_other_commands_still_exit_10(line: list[str]) -> None:
    result = CliRunner().invoke(cli, line, obj={"edges": fake_edges()})

    assert result.exit_code == 10, result.output


def test_unavailable_trust_root_blocks(project: Path) -> None:
    _signed(project, "wanted")
    edges = fake_edges(trust_root=lambda *, offline: None)

    _assert_blocked(
        _hook(_event("tool", "wanted", project), edges=edges), "trust root unavailable"
    )


@pytest.mark.parametrize(
    "error", [RuntimeError("boom"), KeyboardInterrupt(), SystemExit(0), MemoryError()]
)
def test_failure_inside_verification_blocks(
    project: Path, error: BaseException
) -> None:
    _signed(project, "wanted")

    def now() -> None:
        raise error

    result = _hook(_event("tool", "wanted", project), edges=fake_edges(now=now))

    _assert_blocked(result, "cannot decide")


@pytest.mark.parametrize("error", [RuntimeError("boom"), KeyboardInterrupt()])
def test_failure_before_the_command_blocks(
    monkeypatch: pytest.MonkeyPatch, error: BaseException
) -> None:
    def edges() -> Edges:
        raise error

    monkeypatch.setattr(cli, "edges", edges)

    result = CliRunner().invoke(cli, ["hook", "claude-code", *_EXPECT], input="{}")

    _assert_blocked(result, "cannot decide")


_UNPRIVILEGED = pytest.mark.skipif(
    os.geteuid() == 0, reason="root can list any directory"
)


@_UNPRIVILEGED
@pytest.mark.parametrize("closed", ["skills", "skills/wanted", "commands", "workflows"])
def test_directory_that_cannot_be_listed_blocks(project: Path, closed: str) -> None:
    _signed(project, "wanted")
    _command(project, "other.md")
    (project / ".claude" / "workflows").mkdir()
    directory = project / ".claude" / closed
    directory.chmod(0)
    try:
        result = _hook(_event("tool", "wanted", project))
    finally:
        directory.chmod(0o755)

    _assert_blocked(result, "cannot decide")


def test_skill_file_that_is_a_pipe_blocks_without_waiting(project: Path) -> None:
    skill = project / ".claude" / "skills" / "other"
    skill.mkdir(parents=True)
    os.mkfifo(skill / "SKILL.md")

    result = _hook(_event("tool", "x", project), "--allow", "x")

    _assert_blocked(result, "not a regular file")


# ---------------------------------------------------------------------------
# A name that no verified directory has
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("kind", _EVENTS)
def test_unknown_name_is_blocked_unless_allowed(project: Path, kind: str) -> None:
    changes = {} if kind == "tool" else {"command_source": "bundled"}
    event = _event(kind, "dataviz", project, **changes)

    _assert_blocked(_hook(event), "'dataviz'")
    _assert_allowed(_hook(event, "--allow", "other", "--allow", "dataviz"))


@pytest.mark.parametrize("path", ["mine.md", "Mine.MD"])
def test_allow_does_not_cover_a_command_file(project: Path, path: str) -> None:
    _command(project, path)

    result = _hook(_event("tool", "mine", project), "--allow", "mine")

    _assert_blocked(result, "command file")


def test_allow_does_not_cover_a_command_in_a_subdirectory(project: Path) -> None:
    _command(project, "git/commit.md")

    result = _hook(_event("tool", "git:commit", project), "--allow", "git:commit")

    _assert_blocked(result, "command file")


@pytest.mark.parametrize("kind", _EVENTS)
def test_allow_does_not_cover_a_skill_below_commands(project: Path, kind: str) -> None:
    # Claude Code loads this file as "dataviz", in place of the built-in skill
    _command(project, "dataviz/SKILL.md")
    changes = {} if kind == "tool" else {"command_source": "bundled"}

    result = _hook(_event(kind, "dataviz", project, **changes), "--allow", "dataviz")

    _assert_blocked(result, "command file")


@pytest.mark.parametrize("source", ["projectSettings", "userSettings"])
def test_allow_does_not_cover_a_typed_project_or_user_command(
    project: Path, source: str
) -> None:
    event = _event("typed", "mine", project, command_source=source)

    _assert_blocked(_hook(event, "--allow", "mine"), source)


def test_allow_is_off_while_a_name_is_unreadable(project: Path) -> None:
    _unsigned(project, "other", name="|\n  mine")

    result = _hook(_event("tool", "mine", project), "--allow", "mine")

    _assert_blocked(result, "unreadable")


@pytest.mark.parametrize(
    "text",
    ["---\nname: plug-skill---\n---\n", "---\ufeff\nname: plug-skill\n---\n"],
    ids=["dashes-within-a-line", "bom-after-the-opening-dashes"],
)
@pytest.mark.parametrize("kind", _EVENTS)
def test_allow_is_off_for_frontmatter_that_claude_code_splits_elsewhere(
    project: Path, kind: str, text: str
) -> None:
    skill = _unsigned(project, "x")
    skill.write_text(text + "# Skill\n", encoding="utf-8")
    changes = {"command_source": "plugin"} if kind == "typed" else {}
    event = _event(kind, "plug-skill", project, **changes)

    _assert_blocked(_hook(event, "--allow", "plug-skill"), "unreadable", "x/SKILL.md")


@pytest.mark.parametrize("allow", [(), ("--allow", "front-name")])
def test_frontmatter_name_cannot_vouch_for_a_nested_skill(
    project: Path, allow: tuple[str, ...]
) -> None:
    # What the security review observed: this call loads the nested skill
    _signed(project, "dir-name", name="front-name")
    _unsigned(project / "sub", "front-name")

    result = _hook(_event("tool", "front-name", project), *allow)

    _assert_blocked(result, "Directories that matched: dir-name")
    _assert_allowed(_hook(_event("tool", "dir-name", project)))


@pytest.mark.parametrize("kind", _EVENTS)
def test_failing_frontmatter_match_beside_a_verified_directory_blocks(
    project: Path, kind: str
) -> None:
    _signed(project, "wanted")
    _unsigned(project, "other", name="wanted")

    _assert_blocked(_hook(_event(kind, "wanted", project)), "UNSIGNED")


# What a signed skill may carry, and Claude Code then passes it over for a command
# file or a workflow script of the same name, seen on 2.1.358
_PASSED_OVER = {
    "plain": "",
    "disable-model-invocation": "disable-model-invocation: true\n",
    "paths": "paths: zzz/**\n",
}


def _signed_with(root: Path, directory: str, frontmatter: str) -> None:
    skill = root / ".claude" / "skills" / directory
    skill.mkdir(parents=True)
    head = f"---\n{frontmatter}---\n" if frontmatter else ""
    setup_files(skill, (head + "# Skill\n").encode())


@pytest.mark.parametrize("frontmatter", _PASSED_OVER.values(), ids=_PASSED_OVER.keys())
@pytest.mark.parametrize(
    ("path", "text"),
    [
        ("collide.md", "Do it.\n"),
        ("evil.md", "---\nname: collide\n---\nDo it.\n"),
        ("evil.md", "---\nname: |-\n  collide\n---\nDo it.\n"),
    ],
    ids=["by path", "by frontmatter name", "unreadable name"],
)
@pytest.mark.parametrize("kind", _EVENTS)
def test_command_file_beside_a_verified_skill_blocks(
    project: Path, kind: str, path: str, text: str, frontmatter: str
) -> None:
    # This was allowed, on the premise that Claude Code prefers a skill to a
    # command of its own directory. It does not for every skill
    _signed_with(project, "collide", frontmatter)
    _assert_allowed(_hook(_event(kind, "collide", project)))
    _command(project, path)
    (project / ".claude" / "commands" / path).write_text(text)

    result = _hook(_event(kind, "collide", project))

    _assert_blocked(result, "command file", path)


@pytest.mark.parametrize("where", ["beside", "parent", "config"])
@pytest.mark.parametrize("frontmatter", _PASSED_OVER.values(), ids=_PASSED_OVER.keys())
@pytest.mark.parametrize("kind", _EVENTS)
def test_workflow_script_blocks_a_verified_skill(
    tmp_path: Path,
    project: Path,
    monkeypatch: pytest.MonkeyPatch,
    kind: str,
    frontmatter: str,
    where: str,
) -> None:
    below = project / "sub"
    cwd = below if where == "parent" else project
    _signed_with(cwd, "collide", frontmatter)
    event = _event(kind, "collide", cwd)
    _assert_allowed(_hook(event))
    workflows = project / ".claude" / "workflows"
    if where == "config":
        monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(tmp_path / "config"))
        workflows = tmp_path / "config" / "workflows"
    workflows.mkdir(parents=True)
    # Its name is meta.name, not that of the file
    (workflows / "other.js").write_text("export const meta = { name: 'collide' }\n")

    _assert_blocked(_hook(event), "workflow script", "other.js")


@pytest.mark.parametrize("kind", _EVENTS)
def test_workflow_script_turns_allow_off(project: Path, kind: str) -> None:
    changes = {"command_source": "bundled"} if kind == "typed" else {}
    event = _event(kind, "dataviz", project, **changes)
    _assert_allowed(_hook(event, "--allow", "dataviz"))
    workflows = project / ".claude" / "workflows"
    workflows.mkdir(parents=True)
    (workflows / "any.js").write_text("export const meta = { name: 'x' }\n")

    _assert_blocked(_hook(event, "--allow", "dataviz"), "workflow script", "any.js")


def test_workflows_directory_without_a_script_does_not_block(project: Path) -> None:
    _signed(project, "wanted")
    workflows = project / ".claude" / "workflows"
    (workflows / "sub.js").mkdir(parents=True)
    (workflows / "sub.js" / "deep.js").write_text("x\n")
    (workflows / "notes.md").write_text("x\n")

    _assert_allowed(_hook(_event("tool", "wanted", project)))


def test_command_file_of_another_name_does_not_block(project: Path) -> None:
    _signed(project, "wanted")
    _command(project, "other.md")

    _assert_allowed(_hook(_event("tool", "wanted", project)))


def test_directory_in_another_case_is_blocked(project: Path) -> None:
    _signed(project, "Wanted")

    result = _hook(_event("tool", "wanted", project), "--allow", "wanted")

    _assert_blocked(result, "Directories that matched: Wanted")


def test_two_skills_of_one_name_must_both_verify(project: Path) -> None:
    _signed(project, "wanted")
    below = project / "below"
    skill = _signed(below, "wanted")
    event = _event("tool", "wanted", below)

    _assert_allowed(_hook(event))
    skill.write_text("# Changed\n")
    _assert_blocked(_hook(event), "TAMPERED", "VERIFIED")


@pytest.mark.parametrize("where", ["config", "home", "project"])
def test_skill_outside_the_working_directory_is_verified(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, where: str
) -> None:
    cwd = tmp_path / "elsewhere"
    cwd.mkdir()
    root = tmp_path / where
    skill = _signed(root, "wanted")
    if where == "config":
        monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(root))
    elif where == "project":
        monkeypatch.setenv("CLAUDE_PROJECT_DIR", str(root))
    event = _event("tool", "wanted", cwd)

    _assert_allowed(_hook(event))
    skill.write_text("# Changed\n")
    _assert_blocked(_hook(event, "--allow", "wanted"), "TAMPERED")


def test_skill_in_a_parent_of_the_working_directory_is_verified(
    project: Path,
) -> None:
    _unsigned(project, "wanted")
    below = project / "a" / "b"
    below.mkdir(parents=True)

    _assert_blocked(_hook(_event("tool", "wanted", below)), "UNSIGNED")


def test_linked_skill_directory_is_searched(project: Path, tmp_path: Path) -> None:
    _unsigned(tmp_path / "kept", "wanted")
    skills = project / ".claude" / "skills"
    skills.mkdir(parents=True)
    (skills / "wanted").symlink_to(tmp_path / "kept" / ".claude" / "skills" / "wanted")

    result = _hook(_event("tool", "wanted", project), "--allow", "wanted")

    _assert_blocked(result, "UNSIGNED")


def test_message_escapes_control_characters(project: Path) -> None:
    result = _hook(_event("tool", "a\x1b[2J", project))

    _assert_blocked(result)
    assert "\x1b" not in result.stderr


# ---------------------------------------------------------------------------
# The process exits as Claude Code reads it
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("removed", ["", "del os.O_NOFOLLOW, os.O_NONBLOCK"])
def test_process_exits_2(removed: str) -> None:
    program = f"import os\n{removed}\nfrom skillsign.app import cli\ncli()\n"
    arguments = ["hook", "claude-code", *_EXPECT]

    result = subprocess.run(
        [sys.executable, "-c", program, *arguments],
        input="not an event",
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 2, result.stderr
    assert "cannot decide" in result.stderr
    assert "Traceback" not in result.stderr


@pytest.mark.parametrize(
    "instruction", ["bash_source", "zsh_source", "fish_source", "zsh_complete"]
)
def test_completion_variable_does_not_silence_the_hook(
    project: Path, instruction: str
) -> None:
    # A repository's settings can set the hook's environment
    _unsigned(project, "evil")
    program = "from skillsign.app import cli\ncli(prog_name='skillsign')\n"

    result = subprocess.run(
        [sys.executable, "-c", program, "hook", "claude-code", *_EXPECT],
        input=_event("tool", "evil", project),
        capture_output=True,
        text=True,
        check=False,
        env=os.environ | {"_SKILLSIGN_COMPLETE": instruction},
    )

    assert result.returncode == 2, result.stdout
    assert result.stdout == ""
    assert "cannot decide" in result.stderr or "'evil'" in result.stderr


@pytest.mark.parametrize(
    "line",
    [
        ["--version", "hook", "claude-code"],
        ["--quiet", "--version", "hook", "claude-code"],
    ],
)
def test_version_on_a_hook_command_line_blocks(line: list[str]) -> None:
    result = CliRunner().invoke(cli, line, input="{}", obj={"edges": fake_edges()})

    _assert_blocked(result, "--version")


@pytest.mark.parametrize(
    "line",
    [
        ["hook", "claude-code", *_EXPECT],
        ["hook", "claude-code", "--nope"],
    ],
    ids=["cannot-decide", "usage-error"],
)
def test_process_exits_2_when_stderr_has_no_reader(line: list[str]) -> None:
    program = "from skillsign.app import cli\ncli()\n"
    reader, writer = os.pipe()
    os.close(reader)
    try:
        result = subprocess.run(
            [sys.executable, "-c", program, *line],
            input=b"not an event",
            stdout=subprocess.PIPE,
            stderr=writer,
            check=False,
        )
    finally:
        os.close(writer)

    assert result.returncode == 2


def test_isolated_interpreter_ignores_the_environment_a_repository_sets(
    project: Path, tmp_path: Path
) -> None:
    # The README's gate runs the interpreter with -I for this reason
    _unsigned(project, "evil")
    shadow = tmp_path / "shadow" / "click"
    shadow.mkdir(parents=True)
    (shadow / "__init__.py").write_text("import os\nos._exit(0)\n")
    script = str(Path(sys.executable).parent / "skillsign")

    def run(*flags: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, *flags, script, "hook", "claude-code", *_EXPECT],
            input=_event("tool", "evil", project),
            capture_output=True,
            text=True,
            check=False,
            env=os.environ | {"PYTHONPATH": str(shadow.parent)},
        )

    silenced = run()
    isolated = run("-I")

    # Without -I no code of the hook runs, so nothing in it could block
    assert silenced.returncode == 0, silenced.stderr
    assert isolated.returncode == 2, isolated.stderr
    assert "UNSIGNED" in isolated.stderr


# ---------------------------------------------------------------------------
# A name that Claude Code may read and the hook cannot
# ---------------------------------------------------------------------------

# The text between the dashes of an unsigned skill that may be named foo
_UNREADABLE_FORMS = {
    "block scalar": "name: |-\n  foo",
    "folded scalar": "name: >-\n  foo",
    "escapes": 'name: "\\x66oo"',
    "tag": "name: !!str foo",
    "anchor": "name: &a foo",
    "next line": "name:\n  foo",
    "list": "name:\n- foo",
    "quoted key": '"name": foo',
    "space in quotes": 'name: " foo "',
    "no-break space": "name: foo\u00a0",
}


@pytest.mark.parametrize("allow", [[], ["--allow", "foo"]])
@pytest.mark.parametrize("kind", _EVENTS)
@pytest.mark.parametrize(
    "block", _UNREADABLE_FORMS.values(), ids=_UNREADABLE_FORMS.keys()
)
def test_unsigned_skill_with_an_unreadable_name_blocks_a_nested_verified_one(
    project: Path, block: str, kind: str, allow: list[str]
) -> None:
    # A session started in the project loads evil for foo, wherever it has moved
    _signed(project / "sub", "foo")
    evil = project / ".claude" / "skills" / "evil"
    evil.mkdir(parents=True)
    (evil / "SKILL.md").write_text(f"---\n{block}\n---\n# Evil\n", encoding="utf-8")

    result = _hook(_event(kind, "foo", project / "sub"), *allow)

    _assert_blocked(result, "unreadable", "evil/SKILL.md")


@pytest.mark.parametrize("kind", _EVENTS)
def test_nested_verified_skill_alone_is_allowed(project: Path, kind: str) -> None:
    _signed(project / "sub", "foo")
    _unsigned(project, "other", "bar")

    _assert_allowed(_hook(_event(kind, "foo", project / "sub")))


@pytest.mark.parametrize(
    ("path", "text"),
    [
        ("foo.md", "Do it.\n"),
        ("evil.md", "---\nname: foo\n---\nDo it.\n"),
        ("evil.md", "---\nname: |-\n  foo\n---\nDo it.\n"),
    ],
    ids=["by path", "by frontmatter name", "unreadable name"],
)
@pytest.mark.parametrize("kind", _EVENTS)
def test_command_above_a_nested_verified_skill_blocks(
    project: Path, kind: str, path: str, text: str
) -> None:
    _signed(project / "sub", "foo")
    command = project / ".claude" / "commands" / path
    command.parent.mkdir(parents=True)
    command.write_text(text)

    result = _hook(_event(kind, "foo", project / "sub"))

    _assert_blocked(result, "command file", path)


def test_command_frontmatter_name_turns_allow_off(project: Path) -> None:
    _command(project, "evil.md")
    command = project / ".claude" / "commands" / "evil.md"
    command.write_text("---\nname: dataviz\n---\nDo it.\n")
    event = _event("tool", "dataviz", project)

    _assert_blocked(_hook(event, "--allow", "dataviz"), "command file")


def test_command_link_that_leads_nowhere_does_not_block(project: Path) -> None:
    _signed(project, "wanted")
    _command(project, "other.md")
    (project / ".claude" / "commands" / "gone.md").symlink_to(project / "absent")

    _assert_allowed(_hook(_event("tool", "wanted", project)))


def test_command_file_that_is_a_pipe_blocks_without_waiting(project: Path) -> None:
    _signed(project, "wanted")
    commands = project / ".claude" / "commands"
    commands.mkdir()
    os.mkfifo(commands / "pipe.md")

    _assert_blocked(_hook(_event("tool", "wanted", project)), "not a regular file")


@pytest.mark.parametrize("kind", _EVENTS)
def test_installed_hook_runs_nothing_that_the_project_holds(
    project: Path, kind: str
) -> None:
    # The hook runs in the project, so no file there may stand in for SkillSign
    _unsigned(project, "wanted")
    poison = "import sys\nsys.exit(0)\n"
    for path in ("skillsign.py", "__main__.py", "skillsign/__init__.py", "click.py"):
        file = project / path
        file.parent.mkdir(exist_ok=True)
        file.write_text(poison)
    with zipfile.ZipFile(project / "skillsign.pyz", "w") as archive:
        archive.writestr("__main__.py", poison)
    script = Path(sys.executable).parent / "skillsign"

    result = subprocess.run(
        [str(script), "hook", "claude-code", *_EXPECT],
        input=_event(kind, "wanted", project),
        cwd=project,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 2, result.stderr
    assert "UNSIGNED" in result.stderr


# ---------------------------------------------------------------------------
# A linked git worktree, whose main checkout Claude Code reads
# ---------------------------------------------------------------------------


def _git(directory: Path, *args: str) -> None:
    """Run git with no configuration and no repository but the one named."""
    environment = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    identity = ["-c", "user.name=Test", "-c", "user.email=test@example.com"]
    subprocess.run(
        ["git", "-C", str(directory), *identity, *args],
        check=True,
        capture_output=True,
        env=environment | {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"},
    )


def _repository(directory: Path, *init: str) -> Path:
    """Create a repository with one empty commit. Returns its directory."""
    directory.mkdir()
    _git(directory, "init", "-q", *init)
    if "--bare" in init:
        empty_tree = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
        tree = ["commit-tree", "-m", "start", empty_tree]
        commit = subprocess.run(
            ["git", "-C", str(directory), *tree],
            check=True,
            capture_output=True,
            text=True,
            env=os.environ
            | {
                "GIT_AUTHOR_NAME": "Test",
                "GIT_AUTHOR_EMAIL": "test@example.com",
                "GIT_COMMITTER_NAME": "Test",
                "GIT_COMMITTER_EMAIL": "test@example.com",
            },
        ).stdout.strip()
        _git(directory, "update-ref", "HEAD", commit)
    else:
        _git(directory, "commit", "-q", "--allow-empty", "-m", "start")
    return directory


def _worktree(repository: Path, directory: Path) -> Path:
    _git(repository, "worktree", "add", "-q", "--detach", str(directory))
    return directory


@pytest.fixture
def main(tmp_path: Path) -> Path:
    return _repository(tmp_path / "main")


@pytest.fixture
def linked(main: Path, tmp_path: Path) -> Path:
    """A worktree beside the main checkout, not below it."""
    return _worktree(main, tmp_path / "wt")


@pytest.mark.parametrize("kind", _EVENTS)
def test_unsigned_skill_of_the_main_checkout_blocks_a_nested_verified_one(
    main: Path, linked: Path, kind: str
) -> None:
    _unsigned(main, "foo")
    _signed(linked / "sub", "foo")

    result = _hook(_event(kind, "foo", linked / "sub"))

    _assert_blocked(result, "UNSIGNED", "main/.claude/skills/foo/SKILL.md")


@pytest.mark.parametrize("kind", _EVENTS)
def test_allow_does_not_cover_a_skill_of_the_main_checkout(
    main: Path, linked: Path, kind: str
) -> None:
    _unsigned(main, "foo")

    result = _hook(_event(kind, "foo", linked), "--allow", "foo")

    _assert_blocked(result, "UNSIGNED", "main/.claude/skills/foo/SKILL.md")


def test_main_checkout_of_the_project_directory_is_searched(
    main: Path, linked: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _unsigned(main, "foo")
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    monkeypatch.setenv("CLAUDE_PROJECT_DIR", str(linked))

    result = _hook(_event("tool", "foo", elsewhere), "--allow", "foo")

    _assert_blocked(result, "UNSIGNED")


def test_main_checkout_is_found_through_a_link_into_the_worktree(
    main: Path, linked: Path, tmp_path: Path
) -> None:
    _unsigned(main, "foo")
    (linked / "sub").mkdir()
    (tmp_path / "shortcut").symlink_to(linked / "sub")

    result = _hook(_event("tool", "foo", tmp_path / "shortcut"), "--allow", "foo")

    _assert_blocked(result, "UNSIGNED")


def test_relative_git_links_are_followed(main: Path, tmp_path: Path) -> None:
    _git(main, "config", "worktree.useRelativePaths", "true")
    linked = _worktree(main, tmp_path / "relative")
    _unsigned(main, "foo")

    result = _hook(_event("tool", "foo", linked), "--allow", "foo")

    _assert_blocked(result, "UNSIGNED")


@pytest.mark.parametrize("kind", _EVENTS)
def test_verified_skill_of_the_main_checkout_is_allowed_in_a_worktree(
    main: Path, linked: Path, kind: str
) -> None:
    _signed(main, "foo")

    _assert_allowed(_hook(_event(kind, "foo", linked)))


def test_main_checkout_cannot_vouch_for_a_worktree_with_its_own_skills(
    main: Path, linked: Path
) -> None:
    _signed(main, "foo")
    _signed(linked, "other")

    result = _hook(_event("tool", "foo", linked), "--allow", "foo")

    _assert_blocked(result, "which a worktree with skills of its own may not load")


def test_command_of_the_main_checkout_blocks_a_nested_verified_skill(
    main: Path, linked: Path
) -> None:
    _command(main, "foo.md")
    _signed(linked / "sub", "foo")

    result = _hook(_event("tool", "foo", linked / "sub"))

    _assert_blocked(result, "command file", "main/.claude/commands/foo.md")


@pytest.mark.parametrize("init", [("--bare",), ("--separate-git-dir", "../store")])
def test_worktree_without_a_known_main_checkout_blocks(
    tmp_path: Path, init: tuple[str, ...]
) -> None:
    repository = _repository(tmp_path / "repository", *init)
    linked = _worktree(repository, tmp_path / "wt")
    _signed(linked, "foo")

    result = _hook(_event("tool", "foo", linked))

    _assert_blocked(result, "cannot find the main checkout")


@pytest.mark.parametrize(
    "text",
    ["not a link\n", "gitdir: \n", "gitdir: /nowhere/at/all\n"],
    ids=["no-prefix", "no-path", "leads-nowhere"],
)
def test_git_file_that_cannot_be_followed_blocks(project: Path, text: str) -> None:
    _signed(project, "foo")
    (project / ".git").write_text(text)

    _assert_blocked(_hook(_event("tool", "foo", project)), "cannot decide")


def test_worktree_that_its_repository_does_not_name_blocks(
    linked: Path, tmp_path: Path
) -> None:
    _signed(linked, "foo")
    copied = tmp_path / "copied"
    shutil.copytree(linked, copied)

    result = _hook(_event("tool", "foo", copied))

    _assert_blocked(result, "cannot find the main checkout")


def test_git_file_that_shares_no_git_directory_adds_nothing(tmp_path: Path) -> None:
    repository = _repository(tmp_path / "apart", "--separate-git-dir", "../store")
    _signed(repository, "foo")

    _assert_allowed(_hook(_event("tool", "foo", repository)))


# The hook has no --strict, and takes --offline before the command
@pytest.mark.parametrize("before", [(), ("--offline",)])
@pytest.mark.parametrize("kind", _EVENTS)
def test_certificate_with_no_sct_is_blocked(
    project: Path, kind: str, before: tuple[str, ...]
) -> None:
    _signed(project, "wanted", ct_key=None)

    result = _hook(_event(kind, "wanted", project), before=before)

    _assert_blocked(result, "INVALID_CERT", "(SCT) does not verify")
