---
kind: task
step: 1
delivers: [R6, R7, R8]
size: 5
---
# Task: Verify the signed entry timestamp and bind the log entry

## What to build

Step 1 of `intent/trusted-verification/plan.md`; read it and `spec.md`. It is a 5 because a rebuilt entry that differs by one byte rejects every genuine signature, and the integration fixtures have to change with it. It is not split: the SET check and the fixtures that can satisfy it change together, and strict mode reuses the same rebuilt entry.

- `src/skillsign/log_entry.py` (new, pure): from the dict `read_sidecar` returns, build the `hashedrekord` 0.0.1 body as RFC 8785 JSON (`rfc8785`, already installed with sigstore): `{"apiVersion": "0.0.1", "kind": "hashedrekord", "spec": {"data": {"hash": {"algorithm": "sha256", "value": <hex of digest>}}, "signature": {"content": <signature as stored>, "publicKey": {"content": <Base64 of the certificate PEM text>}}}}`. The SET payload is RFC 8785 JSON of `{"body": <Base64 of that body>, "integratedTime": <rekor_timestamp as whole Unix seconds>, "logID": <rekor_log_id>, "logIndex": <rekor_log_index>}`. This was checked against a real signature of this tool.
- `src/skillsign/infra/rekor.py`: add `verify_set(trusted_root, log_id, payload, signature)` calling `trusted_root.rekor_keyring(KeyringPurpose.VERIFY).verify(key_id=KeyID(bytes.fromhex(log_id)), signature=..., data=payload)`. `KeyringPurpose` is in `sigstore._internal.trust`, `KeyID` in `sigstore._utils`; import them nowhere else.
- `src/skillsign/verify.py`: check the SET after the signature and before the chain, INVALID_CERT on failure, also when there is no trust root (say it is unavailable). Pass the authenticated time to `_verify_cert_chain`, remove its fallback to `not_valid_before`, check the certificate window against that time and delete `_verify_set_temporal_window`. Under `strict`, `_verify_strict_rekor` also runs and compares the fetched entry's body (parsed and re-canonicalised), `logIndex`, `logID` and `integratedTime` with the rebuilt entry. Correct the module docstring.
- `src/skillsign/sidecar.py`: a fractional `rekor_timestamp` is MALFORMED_SIDECAR.
- `tests/integration/conftest.py`: sign each sidecar's SET with a test Rekor key; provide a test trust root whose `get_fulcio_certs` and `rekor_keyring` return the test CA and that key. `tests/integration/test_verify.py` fakes only the trust root and `query_rekor_entry`. New `tests/unit/test_log_entry.py` with no mocks or I/O.

## Done when

- A junk SET, and a changed rekor_timestamp, rekor_log_index or rekor_log_id, each give INVALID_CERT in default and strict mode.
- An expired certificate whose SET carries a later time is INVALID_CERT; one whose SET carries a time inside its window verifies.
- Under --strict, a fetched entry with another certificate, signature, digest, log index or log ID is INVALID_CERT.
- The SET of a real signature made by this tool verifies with the built code against the production Rekor key, checked by hand without signing anything.
- ruff check, ruff format --check, mypy src/ and pytest tests/ pass.
