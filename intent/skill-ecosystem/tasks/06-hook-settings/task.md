---
kind: task
step: 5
delivers: [R10]
depends: [05-hook-command]
size: 3
---
# Task: Document the hook settings in the README

## What to build

Step 5 of the plan in `intent/skill-ecosystem/plan.md`; requirement R10 of the spec. The trusted-verification, whole-skill-signature, owner-standards, hardened-delivery and trust-policy intents must be on `main` first; do not start before they are.

In `README.md`, add the settings block that registers `skillsign hook claude-code` for `PreToolUse` with matcher `Skill` and for `UserPromptExpansion`, each with `"onFailure": "block"`. The example states trust with `--signer` and `--signer-issuer`, or with a `--policy` path that is absolute and outside any repository, or anchored at `${CLAUDE_PROJECT_DIR}` with a `--policy-digest`, and says that whoever can edit the policy controls what the hook trusts.

Check the block against the current Claude Code hooks documentation. Run it in an empty directory under `~/src/_/`, without changing user or repository settings: with a skill that must be blocked, from a subdirectory too, and once with `"disableAllHooks": true` in that directory's settings. State the lowest Claude Code version that honours `onFailure`, taken from its documentation or changelog (the documentation said v2.1.295 when this was planned). If the documentation has no `onFailure` or it behaves otherwise, stop and tell the owner, because R10 cannot be met as written.

State also:

- hooks in managed settings are the only install a settings file cannot turn off, and a user or project install is best effort; if the documentation still has them, point to `requiredMinimumVersion` and the managed setting that blocks skills-directory plugins;
- what is not covered: reading a `SKILL.md` or running a bundled script without the `Skill` tool, skills preloaded into a subagent, a file changed between check and load, skill descriptions already in context, a skill folder that loads as a plugin, and nested, `--add-dir`, enterprise, claude.ai-synced and plugin skills;
- plugin skills and built-in skills are blocked unless allowed with `--allow`, which does not verify them;
- a single-file command is blocked, with or without `--allow`, unless a VERIFIED skill directory of exactly its name is found;
- a skill called by a frontmatter `name` that differs from its directory is blocked, even when signed, and is called by its directory name instead;
- `--signer` and `--signer-issuer` do not limit the repository that calls a reusable workflow, so use `signer_repo` in a policy for one;
- the hook's exit `2` means blocked, whatever the result, unlike `verify`'s `2` for UNSIGNED.

## Done when

- The README block registers both events with `"onFailure": "block"` and names no relative policy path.
- The README states a minimum Claude Code version, and the pull request says where it was taken from.
- The pull request reports that the block was run in Claude Code and a skill was blocked, from a subdirectory too, and what happened with `disableAllHooks` set.
- The README says that only managed settings are a gate, lists each uncovered way of loading a skill named above, and gives the frontmatter-name, `--allow` and reusable-workflow limits.
