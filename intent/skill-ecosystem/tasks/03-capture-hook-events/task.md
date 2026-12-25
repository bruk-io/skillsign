---
kind: task
step: 3
delivers: []
size: 3
---
# Task: Capture real Claude Code hook events as fixtures

## What to build

The first part of step 3 of the plan in `intent/skill-ecosystem/plan.md`: capture the events. The pure module of the same step is the next task. The trusted-verification, whole-skill-signature, owner-standards, hardened-delivery and trust-policy intents must be on `main` first; do not start before they are.

In an empty directory under `~/src/_/`, give Claude Code a temporary settings file whose `PreToolUse` (matcher `Skill`) and `UserPromptExpansion` hooks write standard input to a file. Do not change any user or repository setting. Capture, both through the `Skill` tool and typed where the case allows:

- an ordinary project skill;
- a skill whose frontmatter `name` differs from its directory, invoked by each name;
- a nested skill whose name clashes with a top-level one;
- a built-in command or skill;
- a `.claude/commands` file;
- a plugin skill;
- a skill whose frontmatter `name` (not its directory) is also the name of a `.claude/commands` file, with a different body in each, so that the one Claude Code loads can be told apart.

Save one ordinary event of each kind as `tests/fixtures/claude_code/skill_event.json` and `tests/fixtures/claude_code/expansion_event.json`. Replace home paths, user names and session ids (transcript paths included), since the repository is public. Change nothing else. In `tests/fixtures/claude_code/README.md` (new) record the Claude Code version and, for each case, only the name string and `command_source` the event carried; for the collision case, record also which of the two files Claude Code loaded.

This needs a working Claude Code session. If an event cannot be captured, stop and tell the owner; do not write a fixture by hand. The spec expects the skill's name in `tool_input.skill` and the typed command's in `command_name`. If a field differs, keep what was captured and say so in the pull request, because the next task follows the event.

## Done when

- Both fixture files are events Claude Code wrote, edited only to replace home paths, user names and session ids.
- No file holds a real home path, user name or session id.
- The fixtures README gives the Claude Code version and the name string and `command_source` for each case listed above.
- The fixtures README says which file Claude Code loaded when a frontmatter `name` and a command file collide, through the `Skill` tool and typed where the case allows.
- The pull request says whether the skill and command names are in `tool_input.skill` and `command_name`.
