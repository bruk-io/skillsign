---
kind: intent
author: Bruk Habtu
---
# Intent: The docs and site say only what is true

## Problem

The README, documentation and site describe things that do not exist or do not hold, such as `--policy`, installing from PyPI, sample output and a CI example that cannot run. The architecture links are broken and the published latest version is old.

## Proposed outcome

- Every command and claim in the README, docs and site works as written or is marked as planned.
- The specification and the code agree, or the difference is written down.
- Instructions for agents in the repository name only tools and paths that exist.

## Affected users and systems

Readers of the site and README, and agents working in the repository.

## Constraints

- The site keeps building and deploying.

## Open questions

### Q1: Should the retrospective notes stay published?
