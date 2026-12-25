---
kind: task
step: 4
delivers: []
depends: [04-capture-hook-events]
size: 3
---
# Task: Write the hook's pure decisions

## What to build

The second part of step 4 of the plan in `intent/skill-ecosystem/plan.md`. It supports R8 to R11 of the spec, which the command task delivers. The paths and names are those of the accepted plans of the earlier intents (trusted-verification, whole-skill-signature, owner-standards, hardened-delivery, trust-policy), which must be on `main` first. If `main` has moved or renamed one, follow the code and keep the behaviour.

Write `src/skillsign/claude_code.py`, pure, with no file, environment or clock access. The captured events in `tests/fixtures/claude_code/` are the source of the field names.

- Parse the event text into a skill name, or "not a skill load" (a `PreToolUse` for another tool, or a `UserPromptExpansion` for an MCP prompt). Raise on unreadable input, a missing field or an unknown event.
- List the candidate directories for a name, given `cwd` and the home directory: `.claude/skills/<name>` under `cwd` and under each parent, then `~/.claude/skills/<name>`. Refuse a name that is empty, contains a path separator or contains `..`.
- Turn the results for the directories found, and the `--allow` names, into allow or block, with a message naming the skill and each result. Allow only when every file found is VERIFIED, or none is found and the name is allowed. `--allow` never overrides the result of a skill that is on disk. Plugin skills, built-in skills and single-file commands are not looked up.

Add the module to the pure side of whatever import check owner-standards set up. Tests with no mocks and no I/O go in `tests/unit/test_claude_code.py`; they take the event text as literals copied from the captured events.

## Done when

- `claude_code.py` imports nothing that reads files, the environment or the clock, and the import check treats it as pure.
- Unit tests cover both events, another tool, an MCP prompt, unreadable input, a missing field and an unknown event.
- An empty name, a name with a path separator and one with `..` are refused.
- The decision blocks an unknown name, allows it with `--allow`, blocks when any one of several results is not VERIFIED, and blocks a failing skill on disk even when allowed by name.
- `./entrypoint check` passes, and nothing under `tests/e2e/` was run (it signs against real Sigstore).
