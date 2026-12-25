---
kind: intent
author: Bruk Habtu
---
# Intent: CI and releases cannot be quietly subverted

## Problem

Actions are referenced by movable tags, the docs deploy runs an unpinned package with write access, the end-to-end job gives every step a signing token, and the local push and task hooks do not block anything.

## Proposed outcome

- Every action and build tool is pinned.
- Only the step that needs a token or write access has it.
- The push and task hooks block when checks fail, or are removed.
- One command runs every check, and CI uses it.

## Affected users and systems

Maintainers and anyone who installs SkillSign.

## Constraints

- CI, docs deployment and end-to-end tests keep working.

## Open questions

### Q1: Should the in-repo scrum and product-management plugins be removed, now that asdlc carries the work loop?
