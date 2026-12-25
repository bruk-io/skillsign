---
kind: task
step: 3
delivers: [R1, R2, R3, R4, R5]
size: 3
---
# Task: Require the expected signer and issuer

## What to build

Step 3 of the plan.

- `src/skillsign/verify.py`: add a frozen dataclass `ExpectedSigner(identity, issuer)` whose construction raises `SkillSignError(exit_code=10)` unless `identity` is an `https://github.com/...` URL or an email address and `issuer` is not empty. `verify_skill` takes it as a required keyword argument. In `_verify_san_and_eku` compare the certificate's SAN with `identity`, exactly and case-sensitively, and the certificate's issuer with `issuer`; either difference is IDENTITY_MISMATCH. Keep the comparison with the sidecar's `signer`. The issuer is extension `1.3.6.1.4.1.57264.1.8` (a DER UTF8String), else `1.3.6.1.4.1.57264.1.1` (raw bytes); a certificate with neither matches nothing. Put `issuer` in the result metadata.
- `src/skillsign/cli.py`: `verify` gains `--signer` and `--signer-issuer`. A missing one exits 10 with a message naming it, before any file is checked. Text output of VERIFIED shows the issuer; JSON results have `issuer`.
- Tests: certificates from `make_test_cert` in `tests/conftest.py` carry the issuer extension, and every `verify` and `verify_skill` call passes a signer and issuer, including `tests/e2e/`, which takes the signer from the signed sidecar and the issuer from its certificate. Do not run the end-to-end tests: they sign against real Sigstore.

## Done when

- verify without --signer or without --signer-issuer exits 10 and prints no VERIFIED.
- A wrong signer, a wrong issuer and a certificate with no issuer extension each give IDENTITY_MISMATCH, exit 1.
- A --signer that is neither a GitHub URL nor an email address exits 10.
- Text and JSON output of a successful verification show the issuer.
- verify_skill cannot be called without an expected signer.
- ruff check, ruff format --check, mypy src/ and pytest tests/ pass.
