---
kind: intent
author: Bruk Habtu
---
# Intent: Verify succeeds only for the right signer and file

## Problem

A security review of SkillSign found that `skillsign verify` can report success when it should not: someone other than the expected signer re-signs a skill, an expired signing key is reused, or the file checked is not the file named. Exit 0 is not a reason to trust a skill today.

## Proposed outcome

- Success means the signer is one the person running verify said they expect.
- An expired or captured key cannot produce a signature that verifies.
- Every file named is checked, or the command fails.
- Strict mode ties the transparency log entry to the signature being checked.
- An unreachable trust root fails instead of silently using unverified data.

## Affected users and systems

Anyone who signs or verifies skills, including CI pipelines that read exit codes.

## Constraints

- Exit codes keep the meanings the specification gives them.
- A genuine signature from the expected signer still verifies.

## Open questions

### Q1: Must the default mode verify the signed entry timestamp, as spec 8.2 step 9 says, or is a time window check enough?

### Q2: Which signer identities and issuers are accepted: GitHub only, or wider?
