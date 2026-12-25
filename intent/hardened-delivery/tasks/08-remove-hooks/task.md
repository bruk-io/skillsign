---
kind: task
step: 8
delivers: [R7]
size: 1
---
# Task: Remove the push hook

## What to build

Step 8 of the plan; requirement R7. Delete `.claude/hooks/pre-push-checks.sh` and `.claude/settings.json`, which holds nothing but that hook (check that is still so on `main`). The task hooks under `plugins/scrum/hooks/` go with the step 9 task.

Deleting `.claude/settings.json` changes agent configuration. If the session's permissions refuse it, stop and ask the owner to delete it (area of concern C6 of the spec). Do not work around the refusal.

Until branch protection is set by the owner (C3), nothing checks before a push; say so in the pull request.

The trusted-verification, whole-skill-signature and owner-standards work is built before this. Read the files as they are on `main` first; names below are those of today.

## Done when

- `git ls-files .claude/hooks .claude/settings.json` prints nothing.
- No other file under `.claude/` changes.
