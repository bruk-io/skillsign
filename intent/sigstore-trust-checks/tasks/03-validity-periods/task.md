---
kind: task
step: 3
delivers: [R3, R4, R5, R6, R7]
depends: [01-trust-module, 02-test-material]
size: 3
---
# Task: Apply validity periods and pick the Rekor key by log ID

## What to build

Step 3 of `intent/sigstore-trust-checks/plan.md`.

In `src/skillsign/infra/sigstore_trust.py`:
- add `fulcio_certs(root, signed_at)`: the certificates of each authority in `root._inner.certificate_authorities` (read through `sigstore._internal.trust.CertificateAuthority`) whose period holds `signed_at`. It replaces `get_fulcio_certs()`.
- give `verify_set` a `signed_at` argument. Take the entries of `root._inner.tlogs` whose `log_id.key_id` equals the log ID, keep those whose `public_key.valid_for` holds `signed_at`, and verify with `sigstore._internal.trust.Key`. Never call `Keyring.verify`, which tries every key when the ID matches none.

A period holds `signed_at` when `start <= signed_at` and `end` is None or `signed_at <= end`. No `valid_for`, or no `start`, means the key or authority is not used.

In `src/skillsign/domain/verify.py` change `TrustRoot` to `fulcio_certs(signed_at)` and `check_set(log_id, payload, signature, signed_at)`; `_verify_signed_timestamp` passes the entry's integrated time and `_verify_cert_chain` asks for the authorities of that time. Wire both in `as_trust_root` in `src/skillsign/presentation/verify.py`. Put cases in `tests/integration/test_sigstore_trust.py` (new), on roots from `tests/sigstore_material.py`.

## Done when

- A certificate from an authority ended before, or starting after, the SET time is INVALID_CERT.
- An unknown log ID is INVALID_CERT even when another key in the root verifies the signature.
- A SET from a key whose period does not hold the integrated time is INVALID_CERT.
- Both end instants are accepted, and a period with no end is open-ended.
- A key or authority with no period or no start is not used.
- `./entrypoint check` passes.
