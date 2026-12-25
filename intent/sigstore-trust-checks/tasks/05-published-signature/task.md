---
kind: task
step: 5
delivers: [R8, R9, R12]
depends: [03-validity-periods, 04-check-sct]
size: 3
---
# Task: Prove the checks on a published signature, in every mode, and on errors

## What to build

Step 5 of `intent/sigstore-trust-checks/plan.md`.

Download `cosign-darwin-arm64.sigstore.json` from release `v3.1.7` of `sigstore/cosign` into `tests/fixtures/sigstore/` (new). Copy `trusted_root.json` from `sigstore/_store/https%3A%2F%2Ftuf-repo-cdn.sigstore.dev/` of the installed sigstore package beside it. A `README.md` there says where both came from and that this is not a SkillSign sidecar, so it does not cover the skill digest. The bundle is a production, keyless `hashedrekord` 0.0.1 entry with a SET; its rebuilt body was checked to equal the published one. Sign nothing.

`tests/integration/test_published_signature.py` (new) builds a `LogEntry` from the bundle, checks that `log_entry_from_sidecar` rebuilds the same body from the digest, signature and certificate, and runs the signature, SET, chain and SCT checks. It then edits the root (authority ended before the signature, Rekor key ended before it, log ID renamed, CT logs removed) and expects each to fail.

In `tests/integration/test_cli.py` and `tests/integration/test_hook.py` run one bad certificate through default, `--strict`, `--offline` and the hook. In `tests/integration/test_verify.py` make each of the three `TrustRoot` calls raise and expect INVALID_CERT; where one can raise out of `judge` today, catch it in `src/skillsign/domain/verify.py`.

## Done when

- The published signature passes every check against the committed production root.
- Each of the four edited roots fails it.
- A bad certificate is refused in default, `--strict`, `--offline` and the hook.
- An exception from any of the three `TrustRoot` calls gives INVALID_CERT.
- `./entrypoint check` passes.
