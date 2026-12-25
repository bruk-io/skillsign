---
kind: task
step: 5
delivers: [R18, R19, R20]
depends: [02-verify-with-policy, 03-skill-id-warning]
size: 3
---
# Task: Expose --offline and --offline-age-skip

## What to build

Read `intent/trust-policy/spec.md` and step 5 of `intent/trust-policy/plan.md`. Build on `main` as it is when you start: the trusted-verification, whole-skill-signature, owner-standards and hardened-delivery work lands first and moves or renames files. The paths below are those of `main` with only trusted-verification built. Where a file has moved (owner-standards splits `src/skillsign/` into `domain/`, `infra/`, `presentation/` and `app.py`), change it where it now is, keep pure decisions apart from I/O and satisfy the import and purity check.

Step 5 of the plan: expose `--offline` and `--offline-age-skip`. `effective_mode` (task 01) already decides the combinations, and the `warnings` list comes from task 03.

- In `src/skillsign/cli.py`, accept `--offline` on the `cli` group and on `verify`, either one turning it on, and `--offline-age-skip` on `verify`. Call `effective_mode` with both before any path is expanded, also when there is no policy, so that conflicts exit `10` with no file read.
- Pass both to `verify_skill`, which gains `offline_age_skip` and hands them to `effective_mode`. `src/skillsign/infra/tuf.py` already passes `offline` to sigstore, which then reads its cache or bundled data and refreshes nothing.
- When the decision says an age limit was not checked, add that to `warnings`.

## Done when

- `skillsign --offline verify` and `skillsign verify --offline` both verify offline.
- A test shows that an offline run asks only for cached trust data, never queries Rekor, still rejects a bad signed entry timestamp and is INVALID_CERT with no usable trust data.
- `--offline` with `--strict`, `--offline` with a `max_age_days` policy and no `--offline-age-skip`, and `--offline-age-skip` without `--offline` each exit `10`.
- With `--offline --offline-age-skip` a `max_age_days` rule matches on its other fields, and text and JSON output warn that the age was not checked.
- `uv run ruff check . && uv run ruff format --check . && uv run mypy src/ && uv run pytest tests/unit tests/integration` passes, or `./entrypoint check` where it exists. Nothing signs against real Sigstore.
