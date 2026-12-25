---
kind: intent
author: Bruk Habtu
---
# Intent: Verification rejects certificates and keys that Sigstore would not accept

## Problem

This intent comes from a security audit of the finished verifier. It is not in the owner's own words: the findings below are the audit's.

1. (medium) Verification never checks the signed certificate timestamp (SCT) embedded in the Fulcio certificate. A certificate that never reached a certificate transparency log is accepted.
2. (low) The trust root's validity periods are ignored. A retired Fulcio certificate authority or a retired Rekor key still verifies.

## Proposed outcome

- A signature whose certificate has no SCT, or an SCT that no certificate transparency log in the trust root signed, is not VERIFIED.
- A certificate that chains only to a Fulcio certificate authority whose validity period does not contain the time the signed entry timestamp authenticates is not VERIFIED.
- A signed entry timestamp is checked only with the Rekor key that the log ID names, with no fallback to another key, and is rejected when that key's validity period does not contain the time it authenticates.
- A validity period with no end is treated as open-ended.
- All of this holds in default, `--strict` and `--offline` modes.

## Affected users and systems

People and pipelines that run `skillsign verify`, the Claude Code hook, and callers of the library's `verify_skill`.

## Constraints

- A real sidecar made with production Sigstore that is inside the validity periods still verifies.
- Use of private sigstore-python interfaces is contained and pinned.
- Building and testing this signs nothing against real Sigstore.

## Open questions

### Q1: Should the validity periods of certificate transparency log keys be applied to SCTs as well?
