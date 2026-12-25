---
kind: task
step: 6
delivers: [R13]
depends: [03-validity-periods, 04-check-sct]
size: 2
---
# Task: Describe the checks in the specification

## What to build

Step 6 of `intent/sigstore-trust-checks/plan.md`.

In `docs/spec.md`: Section 8.2 step 7 says the SET is checked only with the key that `rekor_log_id` names, whose period must hold the integrated time. Step 8 says only authorities whose period holds that time are used, and that the certificate needs a valid embedded SCT from a CT key of the trust root. The INVALID_CERT row of Section 8.3 names the SCT. Section 11 says CT log key periods are not applied, and that an offline run judges by the periods in the cache. Section 13 lists two choices the owner can override: a key or authority with no period or no start is not used, and sigstore is pinned to one exact version. Match the code as built in `src/skillsign/infra/sigstore_trust.py`.

## Done when

- Sections 8.2, 8.3, 11 and 13 of `docs/spec.md` say the above.
- Nothing in them contradicts the code.
- `./entrypoint check` passes.
