---
kind: plan
---
# Plan: Verify succeeds only for the right signer and file

## Files that change

- src/skillsign/log_entry.py (new)
- src/skillsign/files.py (new)
- src/skillsign/verify.py
- src/skillsign/cli.py
- src/skillsign/sidecar.py
- src/skillsign/infra/rekor.py
- tests/conftest.py
- tests/integration/conftest.py
- tests/integration/test_verify.py
- tests/integration/test_cli.py
- tests/integration/test_integration.py
- tests/unit/test_log_entry.py (new)
- tests/unit/test_files.py (new)
- tests/unit/test_verify.py
- tests/unit/test_cli.py
- tests/unit/test_sidecar.py
- tests/e2e/test_cli_e2e.py
- tests/e2e/test_sigstore_flow.py
- docs/spec.md
- README.md

## Order of work

### Step 1: verify the signed entry timestamp and bind the log entry
- delivers: R6, R7, R8

New pure module `src/skillsign/log_entry.py`: from a parsed sidecar, build the canonical `hashedrekord` 0.0.1 body (RFC 8785, with the `rfc8785` package sigstore already depends on; the public key is the Base64 of the PEM text in `certificate`) and the SET payload `{body, integratedTime, logID, logIndex}`, where `integratedTime` is `rekor_timestamp` in whole seconds. In `src/skillsign/infra/rekor.py`, add `verify_set(trusted_root, log_id, payload, signature)` using `trusted_root.rekor_keyring(KeyringPurpose.VERIFY).verify(key_id=KeyID(bytes.fromhex(log_id)), ...)`; it is the only code that imports sigstore's private types. In `src/skillsign/verify.py`, check the SET after the signature and before the chain; give `_verify_cert_chain` the authenticated time and remove its fallback to `not_valid_before`; check the validity window against that time and delete `_verify_set_temporal_window`. `_verify_strict_rekor` then runs in addition, comparing the fetched entry's `body` (parsed and re-canonicalised), `logIndex`, `logID` and `integratedTime` with the rebuilt entry. `src/skillsign/sidecar.py` rejects a fractional `rekor_timestamp`. Correct the module docstring.

Test support: `tests/integration/conftest.py` signs each sidecar's SET with a test Rekor key and provides a test trust root whose `get_fulcio_certs` and `rekor_keyring` return the test CA and that key. `tests/integration/test_verify.py` stops faking anything but the trust root and `query_rekor_entry`.

### Step 2: fail when the trust root cannot be refreshed
- delivers: R9

In `src/skillsign/verify.py`, remove both retries with `get_trusted_root(offline=True)`, in `verify_skill` and `_verify_cert_chain`. Offline data is read only when `verify_skill(offline=True)`. The step 1 SET check returns INVALID_CERT with the same "trust root unavailable" message when there is no root.

### Step 3: require the expected signer and issuer
- delivers: R1, R2, R3, R4, R5

In `src/skillsign/verify.py`, add a frozen dataclass `ExpectedSigner(identity, issuer)` whose construction rejects anything that is not an `https://github.com/` URL or an email address, and an empty issuer (`SkillSignError`, exit 10). `verify_skill` takes it as a required keyword argument. Step 8 compares the certificate's SAN with `identity` and the issuer from extension `1.3.6.1.4.1.57264.1.8` (DER UTF8String), or `1.3.6.1.4.1.57264.1.1` (raw bytes), with `issuer`, and keeps the check against the sidecar's `signer`. The result metadata gains `issuer`. In `src/skillsign/cli.py`, add `--signer` and `--signer-issuer` to `verify`, exit 10 naming whichever is missing, and print the issuer in text and as `issuer` in JSON. Test certificates in `tests/conftest.py` gain the issuer extension. Update every `verify` call in the tests, including `tests/e2e/`, which takes the signer from the signed sidecar and the issuer from its certificate.

### Step 4: check every file named
- delivers: R10, R11, R12, R13, R14

New module `src/skillsign/files.py` with `expand_paths(args)`, replacing `_expand_paths` in `src/skillsign/cli.py`, raising `SkillSignError` with exit 10 for an argument that yields nothing. Order: an existing file is taken as is; a directory gives its direct `*.md` files (case ignored) and every `SKILL.md` below it, walked with `os.walk(followlinks=True)`, skipping real paths already visited and raising on `onerror`; otherwise the argument is a pattern, matched with hidden entries included and case ignored, with matched directories expanded as directories. Text output ends with the number of files checked. Its tests use real temporary directories, so they are integration-marked even where the file is under `tests/unit/`; move the cases from `tests/unit/test_cli.py`.

### Step 5: bring the specification and README into line
- delivers: R15

In `docs/spec.md`: sections 2, 4.2 (accepted identities and issuers), 6.2 (`rekor_log_id` is the log key ID, `rekor_log_index` listed, whole-second `rekor_timestamp`), 8.1, 8.2, 8.3, 9.1, 9.3, 11 and a new section recording the three decisions as ones the owner can override. In `README.md`, the `verify` usage shows the two options.

## Risks

Step 1 is the riskiest: a rebuilt body that differs by one byte rejects every genuine signature. The method was checked on a real signature, and the proof below repeats that with the built code. Step 3 breaks every existing `verify` call (C2). The private sigstore types can change under an upgrade (C4). A key captured while valid can still sign (C1). Older sidecars stay rejected (C3). The end-to-end tests are changed and cannot be run here.

## Proof

- R1: `tests/integration/test_cli.py`: `verify` without either option exits 10 and prints no VERIFIED.
- R2, R3: `tests/integration/test_verify.py`: wrong signer, wrong issuer and no issuer extension each give IDENTITY_MISMATCH, exit 1.
- R4: `tests/unit/test_verify.py`: `ExpectedSigner` accepts a GitHub URL and an email, rejects anything else with exit 10.
- R5: `tests/integration/test_cli.py`: text and JSON output carry the issuer.
- R6: `tests/integration/test_verify.py`: a junk SET, and a changed timestamp, log index or log ID, each give INVALID_CERT in both modes. By hand: rebuild and verify the SET of a real signature of this tool against the production Rekor key, with no signing.
- R7: `tests/integration/test_verify.py`: an expired certificate whose SET carries a later time is INVALID_CERT; one whose SET carries a time inside its window verifies.
- R8: `tests/integration/test_verify.py`: a fetched entry with another certificate, signature, index or log ID is INVALID_CERT under `--strict`.
- R9: `tests/integration/test_verify.py`: a trust root source that fails online but answers offline gives INVALID_CERT.
- R10 to R14: `tests/unit/test_files.py` and `tests/integration/test_cli.py`: each case named in the requirements.
- R15: read `docs/spec.md` against R1 to R13.
- All: `uv run ruff check . && uv run ruff format --check . && uv run mypy src/ && uv run pytest tests/` passes.
