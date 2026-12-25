---
kind: task
step: 2
delivers: []
size: 5
---
# Task: Give the test material SCTs and real trust roots

## What to build

Step 2 of `intent/sigstore-trust-checks/plan.md`. This is groundwork: no behaviour of `src/` changes. It is a 5 because every fixed certificate, signature and SET is made again, and a test could then pass for a new, wrong reason. It is not split: both halves (unit material and behaviour material) need the same two helpers, and neither is useful alone.

Later tasks make verification require an embedded SCT and apply validity periods. Today's test certificates have no SCT, and the fake trust roots have only `get_fulcio_certs` and `rekor_keyring`.

Make `tests/sigstore_material.py` (new) with two helpers: one adds an embedded SCT to a certificate, signed by a throwaway CT key; one builds a `sigstore.models.TrustedRoot` from a dictionary of certificate authorities, Rekor keys and CT keys, each with its `validFor`. To mint an SCT, build the certificate without it, sign over its TBS bytes and the SHA-256 of the issuer's public key (RFC 6962), then build again with the same serial and validity and the SCT list (OID 1.3.6.1.4.1.11129.2.4.2) as the last extension. The test CA needs `BasicConstraints` and `keyCertSign`, or `sigstore._internal.sct.verify_sct` refuses it as an issuer.

Use the helpers in `tests/conftest.py` (`make_ca`, `make_test_cert`, `FakeTrustedRoot`), `tests/integration/fake_edges.py`, `tests/unit/material.py` (`FixedTrustedRoot`) and `tests/integration/test_behaviour.py`, which has a case where asking for the authorities raises. Make the certificates, signatures and SETs of `material.py` and `tests/fixtures/behaviour/material.json` again, since no private key was kept. Commit public material only.

## Done when

- Every fixed test certificate that should verify has an SCT that `verify_sct` accepts.
- The test trust roots are real `TrustedRoot` objects.
- No private key is committed.
- `tests/fixtures/behaviour/expected.json` changes only where a certificate, digest or log value changed, and no result or exit code changes.
- `./entrypoint check` passes.
