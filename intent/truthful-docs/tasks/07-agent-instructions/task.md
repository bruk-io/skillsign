---
kind: task
step: 7
delivers: [R8]
depends: [02-specification]
size: 3
---
# Task: Clear stale instructions for agents

## What to build

Step 7 of the plan. The owner-standards and hardened-delivery work removes plugins and rules; this task only clears what still points at things that are gone.

In `CLAUDE.md`: remove the path to a local knowhere checkout (say how the marketplace is installed, or drop the section); name no removed plugin, agent or rule; correct the layout (it says flat, but the package is in `src/skillsign/`), the view and file counts, and the specification summary, taken from the corrected `docs/spec.md`. In `plugins/security/skills/skillsign-security-review/SKILL.md`, replace `SkillSignSpec1.0.md` with `docs/spec.md` and give the skills their full names (`skillsign-sigstore-protocol` and the rest).

Then read every file under `.claude/`, `plugins/` and `.claude-plugin/` for a path, command, agent, skill or rule that does not exist, and fix it. A tool from outside the repository is named by how it is installed. The plugins that remain match `.claude-plugin/marketplace.json`. Never touch or commit `.claude/agent-memory/`.

This is a size 3: each edit is small, and the work is looking up every name.

This intent is built after the other six, which move code, remove plugins and add commands. Start by reading what is on `main`; paths and names below are those of today, and where something has moved, change it where it now is. No file under `src/` changes.

## Done when

- Each path, command, agent, skill and rule named in `CLAUDE.md`, `.claude/`, `plugins/` and `.claude-plugin/` exists; the pull request says how that was checked.
- No file there holds a path on one machine.
- The plugins in `plugins/` match `.claude-plugin/marketplace.json`.
- Nothing under `.claude/agent-memory/` is in the diff.
