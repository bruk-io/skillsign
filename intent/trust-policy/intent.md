---
kind: intent
author: Bruk Habtu
---
# Intent: Teams can state whom they trust

## Problem

The specification describes a trust policy and the roadmap promises it, but none of it is built: no policy file, no signer or organisation matching, no maximum age, no offline mode, no example workflow.

## Proposed outcome

- A policy file decides which signers are trusted for which skills, and verify reports POLICY_FAIL when it is not met.
- The policy, organisation, digest and offline options in the specification work.
- A CI workflow example verifies the skills in a repository and runs as written.

## Affected users and systems

Teams that verify skills in CI.

## Constraints

- Verification without a policy keeps the guarantees of the trusted-verification intent.

## Open questions

### Q1: The specification requires a policy signer to be an HTTPS URL but also matches email signers: which holds?
