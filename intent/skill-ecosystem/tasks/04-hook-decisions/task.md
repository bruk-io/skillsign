---
kind: task
step: 3
delivers: []
depends: [03-capture-hook-events]
size: 5
---
# Task: Write the hook's pure decisions

## What to build

The second part of step 3 of the plan in `intent/skill-ecosystem/plan.md`. It supports R6 to R9 of the spec, which the command task delivers. The paths are those of the owner-standards layout. The trusted-verification, whole-skill-signature, owner-standards, hardened-delivery and trust-policy intents must be on `main` first; do not start before they are. Where the code differs from the paths below, follow the code, keep decisions in `domain`, I/O in `infra` and commands in `presentation`, and pass `scripts/check-architecture`.

It is a 5 because every rule here decides whether an unverified skill loads. It is not split: the pieces are one small pure module that is only meaningful together.

Write `src/skillsign/domain/claude_code.py` (new), pure, using `str` or `PurePosixPath`. The captured events and `tests/fixtures/claude_code/README.md` are the source of field names and `command_source` values.

- Parse the event text into a skill name and, for a typed command, its `command_source`, or "not a skill load" (a `PreToolUse` for another tool, or a `UserPromptExpansion` for an MCP prompt). Raise on unreadable input, a missing field or an unknown event.
- List the places to search, given `cwd`, the project directory, the home directory and the config directory: `.claude` under `cwd`, under the project directory and under each parent of both, then the config directory, or `<home>/.claude` without one. Each has `skills/` and `commands/`. Refuse a name that is empty, contains a path separator or contains `..`.
- Read the frontmatter `name` from the first bytes of a `SKILL.md`: a plain or quoted one-line value, "none", or "unreadable". Do not use a full YAML parser.
- Pick the skills whose directory name or frontmatter `name` equals the requested name, ignoring case.
- Say whether a command file claims the name (`commands/<a>/<b>.md` claims `a:b`).
- Turn the results for the skills found into allow or block, with a message naming the skill and each result, control characters escaped with `escape_path` from the whole-skill-signature work. When any skill is found, allow only when one of them has a directory of exactly the requested name, in the same case, and every one of them is VERIFIED. A match by frontmatter `name` alone never allows: the security review saw `Skill(front-name)` load `sub/.claude/skills/front-name` while `.claude/skills/dir-name` with `name: front-name` was the skill found (see the fixtures' `README.md`). A block for want of the exact directory says so and names the directories that matched. When none is found, allow only when `--allow` applies: to a name it lists, when no command file claims it, no searched skill has an unreadable `name` and, for a typed command, `command_source` is `builtin`, `bundled` or `plugin`. A typed built-in skill reports `bundled`, not `builtin`; only a built-in command reports `builtin`.

A typed command for a project skill carries its directory name, even when typed by its frontmatter `name`, so it meets the exact-directory rule.

Tests with no mocks and no I/O go in `tests/unit/test_claude_code.py`; they take the event text as literals copied from the captured events.

## Done when

- `domain/claude_code.py` reads no file, environment or clock, and `scripts/check-architecture` passes.
- Unit tests cover both events, another tool, an MCP prompt, unreadable input, a missing field and an unknown event.
- An empty name, a name with a path separator and one with `..` are refused.
- The places include the project directory, its parents and the config directory, and `<home>/.claude` only when no config directory is given.
- A skill is picked by directory name and by frontmatter `name`, ignoring case.
- The decision blocks an unknown name and allows it with `--allow`; it blocks with `--allow` when a command file claims the name, a `name` is unreadable or `command_source` is a project or user one; it blocks when any one of several results is not VERIFIED.
- A typed `bundled`, `builtin` or `plugin` name that is listed in `--allow` is allowed.
- A VERIFIED match by frontmatter `name` only is blocked, with and without `--allow`, and so is a VERIFIED directory match in another case. A unit test uses the case the security review observed.
- A VERIFIED directory of exactly the requested name is allowed. It is blocked while a command file claims the name or a searched place holds a workflow script. (Changed on 2026-12-25: this line said it was allowed beside a command file that claims the name. Claude Code loads such a command in place of a skill with `disable-model-invocation` or unmatched `paths`; see the design in `spec.md`.)
- Control characters in a skill name or path are escaped in the message.
- `./entrypoint check` passes, and nothing under `tests/e2e/` was run (it signs against real Sigstore).
