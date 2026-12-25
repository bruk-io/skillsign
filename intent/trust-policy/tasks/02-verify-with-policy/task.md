---
kind: task
step: 2
delivers: [R1, R2, R5, R9, R11, R14, R16]
depends: [01-policy-evaluation]
size: 5
---
# Task: Take stated trust in verify and add --policy

## What to build

Read `intent/trust-policy/spec.md` and step 2 of `intent/trust-policy/plan.md`. Build on `main` as it is when you start: the trusted-verification, whole-skill-signature, owner-standards and hardened-delivery work lands first. The paths below are those of the owner-standards layout. Where the code differs from them, follow the code, keep decisions in `domain`, I/O in `infra` and commands in `presentation`, and pass `scripts/check-architecture`.

Step 2 of the plan: verification takes stated trust and `verify` gains `--policy`. Uses `domain/policy.py` and `domain/identity.py` from task 01. It is a 5 because it makes the expected signer optional inside verification, where a mistake gives VERIFIED with nothing trusted, and it changes the library signature that every caller uses. It is not split: making the signer optional has no safe use until the policy can take its place, and `--policy` needs that change.

In `src/skillsign/domain/verify.py` and `src/skillsign/presentation/verify.py`:

- Add a frozen dataclass `Trust(signer: ExpectedSigner | None, policy: Policy | None)` that raises with exit `10` when both are `None`.
- `verify_skill` (which already takes `edges`) and the checks it calls take it as the required keyword `trust` in place of `expected_signer`.
- `_verify_san_and_eku` compares with the expected signer and issuer only when there is one. It always compares the certificate's identity with the sidecar's `signer` and always checks the EKU. The `issuer` in the result comes from `certificate_issuer(cert)`.
- `verify_skill` calls `effective_mode` before it reads anything (with `offline_age_skip=False` until task 05), reads the clock once through `edges` and passes `now` in.
- After the last existing check (the `skill_id` owner-path check), a new step 12 calls `decide` with the certificate's identity and issuer (never the sidecar's alone), the signed `skill_id` and the integrated time that the signed entry timestamp authenticated. A denial is `POLICY_FAIL` with an `error` that names the rule or says no rule matched. With a signer and a policy together both must pass.

In `src/skillsign/presentation/cli.py`:

- `--signer` and `--signer-issuer` stop being required by Click, and `verify` gains `--policy <file>`.
- `--policy` exits `10` when given twice, as `--signer` does: declare it with `multiple=True` and `callback=_only_once`, so that a later value cannot replace an earlier one. `_only_once` in `cli.py` returns `values[0]`, which raises for an option that is absent. It must return `None` then, for `--policy` and for `--signer` and `--signer-issuer`, which are no longer required.
- Before any path is expanded: exit `10`, naming what is missing, for no stated trust or for only one of `--signer` and `--signer-issuer` (also beside `--policy`). Then read the policy file once through a new `src/skillsign/infra/policy.py` (only if it is a regular file, at most 64KB plus one byte, otherwise `InfraError` with exit `10`), parse it, and call `effective_mode`. No policy file is looked for unless `--policy` names it.
- With a policy in use, an UNSIGNED result keeps its name and counts as exit `3`. `_EXIT_SEVERITY` already ranks `1`, `3`, `2`, `0`.

Correct the comment on `EXIT_POLICY_FAIL` in `src/skillsign/domain/exit_codes.py`. Update every `verify_skill` caller to pass `trust`: those in `tests/` (including `tests/e2e/test_sigstore_flow.py`, which is edited but not run) and any an earlier intent added under `src/`. New Click tests pass a fake `Edges` through the click context and patch no `skillsign` function.

## Done when

- With no `--signer`, `--signer-issuer` or `--policy`, and with only one of the first two (with or without `--policy`), `verify` exits `10`, names what is missing and reports no file as VERIFIED.
- `--policy` given twice exits `10` with no file result, and `verify` with any of `--signer`, `--signer-issuer` and `--policy` left out does not end in a traceback.
- `verify_skill` cannot be called without `trust`, and an empty `Trust` raises; a unit test shows it.
- `--policy` alone and `--signer` with `--signer-issuer` each verify a skill signed with the test trust root; a denied good signature is POLICY_FAIL, exit `3`, and the output names the rule or says none matched.
- A tampered, wrong-signer or malformed input under the same policy keeps its result and exit `1`, and a sidecar naming an allowed signer over another certificate is not VERIFIED. With several files, `1` outranks `3`, which outranks `2`, which outranks `0`.
- A missing policy file, a directory, a file over 64KB and a malformed policy exit `10` with no file result.
- Without `--policy`, the outcome is the same with and without a permissive `.skillsign-policy.yaml` in the working directory, in a parent of the skill and beside `SKILL.md`. The file beside the skill is there before signing, because one added afterwards is TAMPERED.
- An unsigned file is UNSIGNED with exit `3` under `--policy` and exit `2` with `--signer`.
- With a `max_age_days` policy and no `--strict`, the fake Rekor query is made and a differing entry is INVALID_CERT.
- `tests/integration/test_behaviour.py` passes. Only the entries of `tests/fixtures/behaviour/expected.json` (and `material.json` if needed) that `--policy` and the change to `--signer` (help text and the missing-trust message) change are edited, and the pull request names them.
- `uv run ruff check . && uv run ruff format --check . && uv run mypy src/ && uv run pytest tests/unit tests/integration` passes, or `./entrypoint check` where it exists. Nothing signs against real Sigstore.
