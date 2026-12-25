---
kind: task
step: 6
delivers: [R12]
depends: [02-malformed-exit-4, 06-hook-command]
size: 3
---
# Task: Document the hook settings in the README

## What to build

Step 6 of the plan in `intent/skill-ecosystem/plan.md`; requirement R12 of the spec.

In `README.md`, add the settings block that registers `skillsign hook claude-code` (with its expected-signer options) for `PreToolUse` with matcher `Skill` and for `UserPromptExpansion`, each with `"onFailure": "block"`. Check the block against the current Claude Code hooks documentation and run it once in an empty directory under `~/src/_/`, without changing user or repository settings, with a skill that must be blocked. State the lowest Claude Code version that honours `onFailure`, taken from its documentation or changelog, not guessed. If the documentation has no `onFailure` or it behaves otherwise, stop and tell the owner, because R12 cannot be met as written.

State what is not covered: reading a `SKILL.md` or running a bundled script without the `Skill` tool, skills preloaded into a subagent, a file changed between check and load, and that plugin skills, built-in skills and single-file commands are blocked unless named with `--allow`, which does not verify them. Add exit `4` (a malformed sidecar) to the exit code table.

## Done when

- The README block registers both events with `"onFailure": "block"`.
- The README states a minimum Claude Code version, and the pull request says where it was taken from.
- The pull request reports that the block was run in Claude Code and a skill was blocked.
- The README lists each uncovered way of loading a skill named above.
- The exit code table has `4`.
