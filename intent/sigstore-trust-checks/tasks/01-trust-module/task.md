---
kind: task
step: 1
delivers: [R10, R11]
size: 2
---
# Task: Put the private sigstore use in one module and pin the version

## What to build

Step 1 of `intent/sigstore-trust-checks/plan.md`.

Make `src/skillsign/infra/sigstore_trust.py` (new) and move `verify_set` there from `src/skillsign/infra/rekor.py`, behaviour unchanged. `rekor.py` keeps `query_rekor_entry` and `RekorRecord`. Import from the new place in `as_trust_root` in `src/skillsign/presentation/verify.py`. In `pyproject.toml` change `sigstore>=4.2.0` to `sigstore==4.6.0` and run `uv lock`.

Add `tests/integration/test_sigstore_boundary.py` (new). It parses every file under `src/` and fails when a module other than `infra/sigstore_trust.py` imports `sigstore._internal` or `sigstore._utils`, or reads `_inner` of a trust root. `src/skillsign/infra/signer.py` reads `_inner` of a bundle it has just made; that is signing and stays. The same test checks that `pyproject.toml` names exactly one sigstore version and that it is the installed one.

## Done when

- Only `infra/sigstore_trust.py` imports sigstore private modules under `src/`.
- The boundary test fails when such an import is planted elsewhere.
- `pyproject.toml` requires `sigstore==4.6.0` and `uv.lock` agrees.
- `./entrypoint check` passes.
