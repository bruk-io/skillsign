---
kind: spec
---
# Spec: Verification rejects certificates and keys that Sigstore would not accept

## Requirements

### R1: a certificate with no SCT, or more than one, is INVALID_CERT

### R2: an SCT that no certificate transparency key in the trust root verifies is INVALID_CERT

### R3: a certificate is chained only to Fulcio authorities whose validity period contains the time the SET authenticates, else INVALID_CERT

### R4: a SET is checked only with the Rekor key that the log ID names

A log ID that names no key in the trust root is INVALID_CERT, even when another key there would verify the signature.

### R5: a SET from a Rekor key whose validity period does not contain the authenticated time is INVALID_CERT

### R6: a validity period includes both its ends, and one with no end is open-ended

### R7: a Rekor key or Fulcio authority with no validity period, or no start, is not used

### R8: R1 to R7 hold in default, --strict and --offline modes, and in the hook

### R9: a published production Sigstore signature passes the SET, certificate chain, SCT and validity period checks against a committed copy of the production trust root

### R10: only one module under src/ imports sigstore's private modules or reads private state of its trust root, and a test fails otherwise

### R11: the package requires one exact version of sigstore

### R12: any error raised while running these checks gives INVALID_CERT, never VERIFIED

### R13: the specification's verification algorithm and security considerations describe these checks

## Design

**One module for the trust root.** `src/skillsign/infra/sigstore_trust.py` (new) is the only place that touches sigstore internals. `verify_set` moves there from `src/skillsign/infra/rekor.py`, which keeps the log query. It offers three calls:

- `fulcio_certs(root, signed_at)`: the certificates of each authority in `root._inner.certificate_authorities` whose period contains `signed_at`, read through `sigstore._internal.trust.CertificateAuthority`. This replaces `TrustedRoot.get_fulcio_certs()`, which returns every authority whatever its period.
- `verify_set(root, log_id, payload, signature, signed_at)`: takes the entries of `root._inner.tlogs` whose `log_id.key_id` is `log_id`, keeps those whose key period contains `signed_at`, and verifies with `sigstore._internal.trust.Key`. It does not use `Keyring.verify`, which tries every key when the ID matches none. `signed_at` is the integrated time inside `payload`, so it is authenticated exactly when the signature verifies.
- `verify_sct(root, cert, issuers)`: calls `sigstore._internal.sct.verify_sct(cert, issuers, root.ct_keyring(KeyringPurpose.VERIFY))`, as `sigstore.verify.Verifier` does.

**Domain.** In `src/skillsign/domain/verify.py`, `TrustRoot` becomes `fulcio_certs(signed_at)`, `check_set(log_id, payload, signature, signed_at)` and `check_sct(cert, issuers)`. `_verify_cert_chain` builds its OpenSSL store from `fulcio_certs(signed_at)`, keeps the chain that `get_verified_chain()` returns and passes it, without the leaf, to `check_sct`. The issuer is always taken from that verified chain, never from the sidecar's `certificate_chain`. `src/skillsign/presentation/verify.py` wires the three calls in `as_trust_root`.

**Modes.** All three modes and the hook reach these checks through the one `judge` call, before the strict Rekor query. `--offline` differs only in where the trust root comes from. No new flag, result or exit code.

**Pin.** `pyproject.toml` requires `sigstore==4.6.0`, with `uv.lock` updated. An upgrade is then a deliberate change that runs the tests of R9 and R10.

**Real signature.** `tests/fixtures/sigstore/` (new) holds the Sigstore bundle of one cosign v3.1.7 release file (`cosign-darwin-arm64.sigstore.json` from `sigstore/cosign`) and a copy of the production `trusted_root.json` that sigstore 4.6.0 ships. It is a production, keyless, `hashedrekord` 0.0.1 entry, the kind SkillSign makes. A test checks that SkillSign's own rebuilt log entry equals the published body byte for byte, then runs the signature, SET, chain and SCT checks on it. Negative cases edit the trust root copy: an ended authority, an ended Rekor key, a renamed log ID, no CT log. It is not a SkillSign sidecar, because its digest is of a binary, so it does not cover the skill digest (steps 1 to 5).

**Test material.** The certificates in `tests/unit/material.py` and `tests/fixtures/behaviour/material.json` have no SCT, and their private keys were not kept, so they are made again with SCTs from a throwaway CT key. The fake trust roots become real `TrustedRoot` objects built from JSON, so the new module runs in the tests unmocked. Changed lines in `tests/fixtures/behaviour/expected.json` are recorded on purpose and reviewed.

**Docs.** `docs/spec.md` Section 8.2 steps 7 and 8, the INVALID_CERT row of 8.3, Section 11 and Section 13.

## How each constraint in the intent is met

| Constraint | Met by |
|---|---|
| A real sidecar made with production Sigstore that is inside the validity periods still verifies. | R6 and R9. See C2 for what the fixture does not cover |
| Use of private sigstore-python interfaces is contained and pinned. | R10 and R11 |
| Building and testing this signs nothing against real Sigstore. | the published bundle of R9 and locally minted test certificates |

## Open questions from intent

### Q1: Should the validity periods of certificate transparency log keys be applied to SCTs as well?
- answer: carried

See C1.

## Areas of concern

### C1: an SCT from a retired certificate transparency log is still accepted
- owner: Bruk Habtu

The audit named Fulcio authorities and Rekor keys only. sigstore-python 4.6.0 applies no period to CT keys when it verifies an old certificate, and this spec does the same. The production root has one ended CT key (to 2022-10-31). Applying periods would compare them with the SCT's timestamp. Proposed: leave it, and take it as separate work if wanted.

### C2: no real SkillSign sidecar is tested
- owner: Bruk Habtu

The end-to-end workflow is disabled and no signed fixture of it is stored, and signing is not allowed here. The published bundle covers the checks this intent adds, but not a sidecar written by `sign`. Proposed: before the next release, the owner runs `skillsign verify` on a sidecar they already hold.

### C3: an offline run judges against periods that may be out of date
- owner: Bruk Habtu

A key retired after the cache was written still verifies offline. Section 11 already says cached data is unchecked, and `--offline` warns. Proposed: document it and change nothing.
