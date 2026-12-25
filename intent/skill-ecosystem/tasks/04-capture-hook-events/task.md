---
kind: task
step: 4
delivers: []
size: 2
---
# Task: Capture real Claude Code hook events as fixtures

## What to build

The first part of step 4 of the plan in `intent/skill-ecosystem/plan.md`: capture the events. The pure module of the same step is the next task.

In an empty directory under `~/src/_/`, give Claude Code a temporary settings file whose `PreToolUse` (matcher `Skill`) and `UserPromptExpansion` hooks write standard input to a file. Do not change any user or repository settings. Then use one skill through the `Skill` tool and type one slash command. Save the two events as:

- `tests/fixtures/claude_code/skill_event.json`
- `tests/fixtures/claude_code/expansion_event.json`

Replace home paths, user names and session ids (transcript paths included), since the repository is public. Change nothing else. Record the Claude Code version in the pull request.

This needs a working Claude Code session. If either event cannot be captured, stop and tell the owner; do not write a fixture by hand. The spec expects the skill's name in `tool_input.skill` and the typed command's in `command_name`. If a field differs, keep what was captured and say so in the pull request, because the next task follows the event.

## Done when

- Both fixture files are events Claude Code wrote, edited only to replace home paths, user names and session ids.
- Neither file holds a real home path, user name or session id.
- The pull request states the Claude Code version and whether the skill and command names are in `tool_input.skill` and `command_name`.
