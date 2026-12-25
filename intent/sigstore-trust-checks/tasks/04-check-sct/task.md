---
kind: task
step: 4
delivers: [R1, R2]
depends: [01-trust-module, 02-test-material]
size: 3
---
# Task: Check the certificate's SCT

## What to build

Step 4 of `intent/sigstore-trust-checks/plan.md`.

In `src/skillsign/infra/sigstore_trust.py` add `verify_sct(root, cert, issuers)`, which calls `sigstore._internal.sct.verify_sct(cert, issuers, root.ct_keyring(KeyringPurpose.VERIFY))` and raises on any failure. Add `check_sct(cert, issuers)` to `TrustRoot` in `src/skillsign/domain/verify.py` and wire it in `as_trust_root` in `src/skillsign/presentation/verify.py`. In `_verify_cert_chain`, keep the result of `get_verified_chain()`, turn each certificate after the leaf into a `cryptography` certificate with `to_cryptography()`, and pass that list to `check_sct`. A failure is INVALID_CERT with a message naming the SCT. Never take the issuer from the sidecar's `certificate_chain`.

Add cases to `tests/integration/test_sigstore_trust.py`. Record changed lines of `tests/fixtures/behaviour/expected.json` with `SKILLSIGN_RECORD_BEHAVIOUR=1` and read the diff.

## Done when

- A certificate with no SCT is INVALID_CERT.
- An SCT from a CT key that is not in the root is INVALID_CERT.
- A root with no CT key gives INVALID_CERT.
- A certificate changed after its SCT was signed is INVALID_CERT.
- `./entrypoint check` passes.
