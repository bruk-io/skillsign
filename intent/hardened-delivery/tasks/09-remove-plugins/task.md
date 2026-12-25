---
kind: task
step: 9
delivers: [R7, R8]
depends: [07-one-check-command]
size: 2
---
# Task: Remove the scrum and product-management plugins

## What to build

Step 9 of the plan; requirement R8, and the rest of R7: the task hooks go with the scrum plugin.

- Delete `plugins/scrum/` (which holds the task hooks) and `plugins/product-management/`, and drop both entries from `.claude-plugin/marketplace.json`. `plugins/security/` stays.
- `CLAUDE.md`: drop the scrum and product-management rows of the documents table, the `product-manager` roster row and the scrum cycle under "How Work Gets Done", pointing to asdlc there. Keep the model assignment list without "retro synthesis" and "issue management". Replace `npx likec4 validate ./architecture` with `./entrypoint check`.
- Leave `docs/cycles/` as it is: it is a record.

Never commit `.claude/agent-memory/`.

The trusted-verification, whole-skill-signature and owner-standards work is built before this. Read the files as they are on `main` first; names below are those of today.

## Done when

- `git ls-files plugins/scrum plugins/product-management` prints nothing.
- `git ls-files '*hooks.json'` prints nothing.
- `grep -rniE "scrum|product-manag|sprint-" CLAUDE.md .claude-plugin plugins .claude/rules` prints nothing.
- `.claude-plugin/marketplace.json` is valid JSON and lists `security` only, plus any plugin added since.
- `./entrypoint check` passes.
