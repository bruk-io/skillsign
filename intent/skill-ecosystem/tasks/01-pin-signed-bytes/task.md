---
kind: task
step: 1
delivers: [R16]
size: 1
---
# Task: Pin the version 2 signed bytes

## What to build

Step 1 of the plan in `intent/skill-ecosystem/plan.md`. The paths and names are those of the accepted plans of the earlier intents (trusted-verification, whole-skill-signature, owner-standards, hardened-delivery, trust-policy), which must be on `main` first. If `main` has moved or renamed one, follow the code and keep the behaviour.

Add to `tests/unit/test_digest.py` a test with a literal expected value: the version 2 digest that `src/skillsign/digest.py` builds (`compute_skill_digest`) for a fixed list of `FileEntry` values (one plain file, one executable), a fixed `skill_id` and a fixed `skill_version`. Compute the value from the code on `main` as it is when this task starts, and write it into the test as a string literal. Change no code under `src/`.

This work must change neither the signed bytes nor the sidecar format, so no later task of this intent edits `digest.py`, `sidecar.py`, `signing.py` or `skill_tree.py`. If an existing pinned test from the whole-skill-signature work already covers exactly this digest value, say so in the pull request and add only what it does not cover.

## Done when

- A unit test compares the version 2 digest of one plain and one executable file, with a `skill_id` and `skill_version`, to a literal value.
- No file under `src/` changes.
- `./entrypoint check` passes, and nothing under `tests/e2e/` was run (it signs against real Sigstore).
