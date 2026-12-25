---
kind: task
step: 5
delivers: [R15]
depends: [01-verify-set, 02-fail-without-trust-root, 03-expected-signer, 04-check-every-file]
size: 2
---
# Task: Bring the specification and README into line

## What to build

Step 5 of the plan. Describe what tasks 01 to 04 built; read the code first. In `docs/spec.md`: sections 2 and 4.2 (GitHub and email identities, named with their issuer), 6.2 (`rekor_log_id` is the log key ID, `rekor_log_index` is listed, `rekor_timestamp` is whole seconds), 8.1, 8.2, 8.3, 9.1, 9.3 and 11, and a new section recording three decisions taken for the owner, stated as ones the owner can override: the default mode verifies the SET and trusts only its authenticated time; success requires an expected signer and issuer from flags or policy; GitHub and email identities are accepted only when named explicitly. In `README.md`, the `verify` usage shows `--signer` and `--signer-issuer`.

## Done when

- docs/spec.md states what requirements R1 to R13 of the intent's spec state, with nothing that contradicts the code.
- docs/spec.md records the three decisions and says the owner can override them.
- The verify command in README.md works as written apart from the placeholder identity.
