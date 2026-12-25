---
kind: plan
---
# Plan: Verification rejects certificates and keys that Sigstore would not accept

## Files that change

- pyproject.toml
- uv.lock
- src/skillsign/infra/sigstore_trust.py (new)
- src/skillsign/infra/rekor.py
- src/skillsign/domain/verify.py
- src/skillsign/presentation/verify.py
- docs/spec.md
- tests/sigstore_material.py (new)
- tests/conftest.py
- tests/integration/fake_edges.py
- tests/unit/material.py
- tests/unit/test_verify.py
- tests/integration/test_verify.py
- tests/integration/test_cli.py
- tests/integration/test_hook.py
- tests/integration/test_behaviour.py
- tests/integration/test_sigstore_boundary.py (new)
- tests/integration/test_sigstore_trust.py (new)
- tests/integration/test_published_signature.py (new)
- tests/fixtures/behaviour/material.json
- tests/fixtures/behaviour/expected.json
- tests/fixtures/sigstore/cosign-darwin-arm64.sigstore.json (new)
- tests/fixtures/sigstore/trusted_root.json (new)
- tests/fixtures/sigstore/README.md (new)

## Order of work

Each step leaves `./entrypoint check` passing.

### Step 1: put the private sigstore use in one module and pin the version
- delivers: R10, R11

Make `src/skillsign/infra/sigstore_trust.py`. Move `verify_set` there from `src/skillsign/infra/rekor.py`, unchanged in behaviour, and leave the log query and `RekorRecord` in `rekor.py`. Import it from the new place in `as_trust_root` (`src/skillsign/presentation/verify.py`). Change `sigstore>=4.2.0` to `sigstore==4.6.0` in `pyproject.toml` and run `uv lock`. Add `tests/integration/test_sigstore_boundary.py`: it parses every file under `src/` and fails when a module other than `infra/sigstore_trust.py` imports `sigstore._internal` or `sigstore._utils`, or reads `_inner` of a trust root. `src/skillsign/infra/signer.py` reads `_inner` of a bundle it has just made. That is signing, not the trust root, and stays. The test also checks that `pyproject.toml` names exactly one version of sigstore and that it is the installed one.

### Step 2: give the test material SCTs and real trust roots

Groundwork for steps 3 and 4: today's test certificates have no SCT, and the fake roots have only `get_fulcio_certs` and `rekor_keyring`. Make `tests/sigstore_material.py` with two helpers: one adds an embedded SCT to a certificate, signed by a throwaway CT key, and one builds a `sigstore.models.TrustedRoot` from a dictionary of authorities, Rekor keys and CT keys, each with its validity period. To mint an SCT, build the certificate without it, sign over its TBS bytes and the SHA-256 of the issuer's public key (RFC 6962), then build again with the same serial and the SCT list as the last extension. The test CA needs `BasicConstraints` and the `keyCertSign` usage, or `verify_sct` refuses it as an issuer. Use both helpers in `tests/conftest.py` (`make_ca`, `make_test_cert`, `FakeTrustedRoot`), `tests/integration/fake_edges.py`, `tests/unit/material.py` and `tests/integration/test_behaviour.py`. Make every fixed certificate, signature and SET in `material.py` and `tests/fixtures/behaviour/material.json` again, since no private key was kept. Keep only public material in the files.

### Step 3: apply validity periods and pick the Rekor key by log ID
- delivers: R3, R4, R5, R6, R7

In `sigstore_trust.py` add `fulcio_certs(root, signed_at)` and give `verify_set` a `signed_at` argument, as the spec's design says. A period holds `signed_at` when `start <= signed_at` and `end` is None or `signed_at <= end`. No `valid_for`, or no `start`, means not used. `verify_set` must not call `Keyring.verify`. In `src/skillsign/domain/verify.py`, change `TrustRoot` to `fulcio_certs(signed_at)` and `check_set(log_id, payload, signature, signed_at)`: `_verify_signed_timestamp` passes the entry's integrated time, and `_verify_cert_chain` asks for the authorities of that time. Wire both in `as_trust_root`. Cases go in `tests/integration/test_sigstore_trust.py`, on roots built by the helper of step 2.

### Step 4: check the SCT
- delivers: R1, R2

In `sigstore_trust.py` add `verify_sct(root, cert, issuers)`. Add `check_sct(cert, issuers)` to `TrustRoot` and wire it. In `_verify_cert_chain`, keep the result of `get_verified_chain()`, turn each certificate after the leaf into a `cryptography` certificate with `to_cryptography()`, and pass that list to `check_sct`. A failure is INVALID_CERT with a message naming the SCT. Never take the issuer from the sidecar's `certificate_chain`. Cases: no SCT, an SCT from a key that is not in the root, a root with no CT key, and a certificate changed after its SCT was signed. Record the changed lines of `tests/fixtures/behaviour/expected.json` with `SKILLSIGN_RECORD_BEHAVIOUR=1` and read the diff.

### Step 5: prove it on a published signature, in every mode, and on errors
- delivers: R8, R9, R12

Download `cosign-darwin-arm64.sigstore.json` from the `v3.1.7` release of `sigstore/cosign` into `tests/fixtures/sigstore/`. Copy `trusted_root.json` from `sigstore/_store/https%3A%2F%2Ftuf-repo-cdn.sigstore.dev/` of the installed package beside it. `README.md` there says where both came from and what they do not cover. `tests/integration/test_published_signature.py` builds a `LogEntry` from the bundle, checks that `log_entry_from_sidecar` rebuilds the same body from the digest, signature and certificate, and runs the signature, SET, chain and SCT checks. It then edits the root: the authority ended before the signature, the Rekor key ended before it, the log ID renamed, the CT logs removed. Each must fail. In `tests/integration/test_cli.py` and `tests/integration/test_hook.py`, run one bad certificate through default, `--strict`, `--offline` and the hook. In `tests/integration/test_verify.py`, make each of the three `TrustRoot` calls raise and expect INVALID_CERT. Where a call can raise out of `judge` today, catch it in `src/skillsign/domain/verify.py`.

### Step 6: describe the checks in the specification
- delivers: R13

In `docs/spec.md`, say in Section 8.2 step 7 that the key is the one `rekor_log_id` names and that its period must contain the integrated time; in step 8 that only authorities whose period contains that time are used, and that the certificate needs a valid SCT; in the INVALID_CERT row of Section 8.3 name the SCT. In Section 11 say that CT log key periods are not applied and that an offline run judges by the periods in the cache. Add the choices of R7 and R11 to Section 13.

## Risks

- A mistake in step 3 or 4 refuses good signatures. R9 guards this for one production signature. No sidecar written by `sign` is tested (C2).
- Step 2 is the riskiest: it remakes every fixed certificate and SET, and a test could pass for a new, wrong reason. Each rejection test should check the message as well as the result.
- The pin stops a user installing SkillSign beside another sigstore version.
- An SCT from a retired CT log is still accepted (C1).
- Offline runs use the periods the cache holds (C3).

## Proof

- R1, R2: the SCT cases of step 4 in `tests/integration/test_sigstore_trust.py`.
- R3: an authority ended before, and one starting after, the SET time are INVALID_CERT, in the same file.
- R4: an unknown log ID is INVALID_CERT although another key in the root verifies the signature.
- R5, R6, R7: ended, boundary-instant, open-ended and missing periods, in the same file.
- R8: the mode cases of step 5 in `test_cli.py` and `test_hook.py`.
- R9: `uv run pytest tests/integration/test_published_signature.py` passes.
- R10, R11: `uv run pytest tests/integration/test_sigstore_boundary.py` passes, and fails with a planted import.
- R12: the raising cases in `tests/integration/test_verify.py`.
- R13: a reader compares `docs/spec.md` Sections 8.2, 8.3, 11 and 13 with step 6.
