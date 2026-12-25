---
kind: task
step: 1
delivers: [R14]
size: 1
---
# Task: Pin the version 2 signed bytes

## What to build

Step 1 of the plan in `intent/skill-ecosystem/plan.md`. The paths are those of the owner-standards layout. The trusted-verification, whole-skill-signature, owner-standards, hardened-delivery and trust-policy intents must be on `main` first; do not start before they are. Where the code differs from the paths below, follow the code, keep decisions in `domain`, I/O in `infra` and commands in `presentation`, and pass `scripts/check-architecture`.

Add to `tests/unit/test_digest.py` a test with a literal expected value: the version 2 digest that `src/skillsign/domain/digest.py` builds for a fixed file list (one plain file, one executable), a fixed `skill_id` and a fixed `skill_version`. Compute the value from the code on `main` as it is when this task starts, and write it into the test as a string literal. Change no code under `src/`.

This intent must change neither the signed bytes nor the sidecar format, so no later task of it changes how the digest is built, how a sidecar is parsed or written, how a signature is made or how a skill directory is walked. If an existing pinned test from the whole-skill-signature work already covers exactly this digest value, say so in the pull request and add only what it does not cover.

## Done when

- A unit test compares the version 2 digest of one plain and one executable file, with a `skill_id` and `skill_version`, to a literal value.
- No file under `src/` changes.
- `./entrypoint check` passes, and nothing under `tests/e2e/` was run (it signs against real Sigstore).
