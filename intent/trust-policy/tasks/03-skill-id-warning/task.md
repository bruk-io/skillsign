---
kind: task
step: 3
delivers: [R17]
depends: [02-verify-with-policy]
size: 2
---
# Task: Warn on a skill_id owner mismatch when the policy says so

## What to build

Read `intent/trust-policy/spec.md` and step 3 of `intent/trust-policy/plan.md`. Build on `main` as it is when you start: the trusted-verification, whole-skill-signature, owner-standards and hardened-delivery work lands first. The paths below are those of the owner-standards layout. Where the code differs from them, follow the code, keep decisions in `domain`, I/O in `infra` and commands in `presentation`, and pass `scripts/check-architecture`.

Step 3 of the plan: `require_signer_id_match: false` turns SKILL_ID_MISMATCH into a warning. The policy field is already parsed by task 01 and `Trust` carries the policy after task 02.

- In the verification code (`domain/verify.py` and `presentation/verify.py`), when the policy has `require_signer_id_match` false, the owner-path check adds its message to a `warnings` list in the result metadata instead of returning SKILL_ID_MISMATCH, and verification goes on to the policy decision. Absent or `true`, and with no policy, a mismatch stays SKILL_ID_MISMATCH, exit `1`.
- In `presentation/cli.py` and `presentation/output.py`, print each warning under its file in text output, whatever the result, and add `warnings` (a list, empty when there is none) to each JSON entry, including ERROR entries. Task 05 adds to the same list.

## Done when

- Under `require_signer_id_match: false` a mismatch on an allowed signer is VERIFIED with a warning in both text and JSON output.
- The same mismatch with no allowing rule is POLICY_FAIL, and still shows the warning.
- With the field absent or `true`, or with no policy, the mismatch is SKILL_ID_MISMATCH with exit `1`.
- Every JSON entry has a `warnings` list.
- `tests/integration/test_behaviour.py` passes. Only the entries of `tests/fixtures/behaviour/expected.json` (and `material.json` if needed) that the new `warnings` key and warning lines change are edited, and the pull request names them.
- `uv run ruff check . && uv run ruff format --check . && uv run mypy src/ && uv run pytest tests/unit tests/integration` passes, or `./entrypoint check` where it exists. Nothing signs against real Sigstore.
