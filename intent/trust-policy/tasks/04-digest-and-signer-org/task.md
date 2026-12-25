---
kind: task
step: 4
delivers: [R1, R12, R13, R14]
depends: [02-verify-with-policy]
size: 3
---
# Task: Add --policy-digest and --signer-org

## What to build

Read `intent/trust-policy/spec.md` and step 4 of `intent/trust-policy/plan.md`. Build on `main` as it is when you start: the trusted-verification, whole-skill-signature, owner-standards and hardened-delivery work lands first. The paths below are those of the owner-standards layout. Where the code differs from them, follow the code, keep decisions in `domain`, I/O in `infra` and commands in `presentation`, and pass `scripts/check-architecture`.

Step 4 of the plan: two options on `verify` in `src/skillsign/presentation/cli.py`, using the `--policy` handling and `Trust` of task 02 and `signer_org_policy` of task 01.

- `--policy-digest <value>`: the value is `sha256:` and 64 lowercase hex characters, and needs `--policy`. The policy bytes are read once, hashed with SHA-256, compared, and then those same bytes are parsed. A mismatch, a badly formed value or no `--policy` exits `10`.
- `--signer-org <org>`: builds the policy with `signer_org_policy` and uses it as `--policy` would. It exits `10` when given with `--policy`, `--signer` or `--signer-issuer`. It is the third way to state trust, so the message for no stated trust names it too, and it makes an unsigned file count as exit `3`.

Each of `--policy-digest` and `--signer-org` exits `10` when given twice, as `--signer` does: declare it with `multiple=True` and `callback=_only_once`. `_only_once` must return `None` when the option is absent.

All these errors are found before the first skill file is read.

## Done when

- The right digest verifies; a wrong digest, a badly formed one and `--policy-digest` without `--policy` each exit `10` with no file result.
- `--policy-digest` given twice and `--signer-org` given twice each exit `10` with no file result.
- The bytes hashed are the bytes parsed: the policy file is read once.
- `--signer-org` verifies a GitHub Actions workflow identity of that organisation and reports POLICY_FAIL, exit `3`, for any other signer.
- `--signer-org` with `--policy`, `--signer` or `--signer-issuer` exits `10`, as does a value with an uppercase letter.
- An unsigned file is UNSIGNED with exit `3` under `--signer-org`.
- The exit `10` message for no stated trust names all three ways.
- `tests/integration/test_behaviour.py` passes. Only the entries of `tests/fixtures/behaviour/expected.json` (and `material.json` if needed) that the two new options (help text and the missing-trust message) change are edited, and the pull request names them.
- `uv run ruff check . && uv run ruff format --check . && uv run mypy src/ && uv run pytest tests/unit tests/integration` passes, or `./entrypoint check` where it exists. Nothing signs against real Sigstore.
