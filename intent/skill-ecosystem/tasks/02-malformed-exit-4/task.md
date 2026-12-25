---
kind: task
step: 2
delivers: [R2, R3]
size: 3
---
# Task: Exit 4 for a malformed sidecar

## What to build

Step 2 of the plan in `intent/skill-ecosystem/plan.md`; requirements R2 and R3 of the spec. The paths and names are those of the accepted plans of the earlier intents (trusted-verification, whole-skill-signature, owner-standards, hardened-delivery, trust-policy), which must be on `main` first. If `main` has moved or renamed one, follow the code and keep the behaviour.

- `src/skillsign/exit_codes.py`: add `EXIT_MALFORMED: int = 4` and take MALFORMED_SIDECAR out of the comment on `EXIT_FAILURE`.
- `src/skillsign/errors.py`: `MalformedSidecarError` passes `EXIT_MALFORMED`, which covers `inspect`.
- `src/skillsign/verify.py`: map `VerificationResult.MALFORMED_SIDECAR` to it in the table behind `exit_code_for`.
- `src/skillsign/cli.py`: the severity order across several files becomes `1`, `4`, `3`, `2`, `0` (`_EXIT_SEVERITY = {0: 0, 2: 1, 3: 2, 4: 3, 1: 4}`). An exit `10` still stops the run at once, and Click usage errors stay `10`.

This changes what two earlier requirements say: whole-skill-signature.R11 gives a version 1 sidecar exit `1`, and trust-policy.R2 lists MALFORMED_SIDECAR under `1`. Both now give `4`. Change the assertions that expect `1` for a malformed sidecar, version 1 included, in `tests/unit/test_sidecar.py`, `tests/unit/test_verify.py`, `tests/unit/test_cli.py`, `tests/integration/test_verify.py` and `tests/integration/test_cli.py`. Change no other assertion.

Do not edit `docs/`, `README.md` or `architecture/`: other tasks and the truthful-docs intent cover them.

## Done when

- A malformed sidecar and a version 1 sidecar exit `4` from `verify` and from `inspect`, in text, JSON and quiet modes.
- A unit test shows that no other verification result maps to `4`.
- Across several files, `1` wins over `4` and `4` wins over `3`.
- A usage error still exits `10`.
- The only existing assertions changed are those that expected `1` for a malformed sidecar.
- `./entrypoint check` passes, and nothing under `tests/e2e/` was run (it signs against real Sigstore).
