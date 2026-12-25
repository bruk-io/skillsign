---
kind: intent
author: Bruk Habtu
---
# Intent: A signature covers the whole skill

## Problem

Only SKILL.md is signed. A script or reference file beside it can be changed or added and verify still succeeds, even though the signed instructions tell the agent to use those files.

## Proposed outcome

- Changing, adding or removing any file in a signed skill makes verification fail.
- The format change is versioned, and an old sidecar gets a clear message saying to sign again.
- The specification describes what is covered.

## Affected users and systems

Skill authors, who sign again once, and anyone who verifies.

## Constraints

- The guarantees of the trusted-verification intent still hold.

## Open questions

### Q1: Is rekor_log_index, added without a version change, settled as part of the new format version?

### Q2: Should the sidecar become a standard Sigstore bundle?
