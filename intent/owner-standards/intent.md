---
kind: intent
author: Bruk Habtu
---
# Intent: The code and tests follow the owner's current standards

## Problem

The repository has not been updated in a long time. Logic and I/O are mixed, data is passed as untyped dictionaries, unit tests touch files and mock, integration tests patch internals, nothing checks import boundaries, and old rule files duplicate the current standards.

## Proposed outcome

- Logic that decides is separate from code that reads files or calls the network, and a check enforces it.
- Unit tests use no mocks and no I/O; integration tests fake only the edge of the world.
- Repository rules that duplicate or contradict the owner's plugins are gone.

## Affected users and systems

Anyone changing the code.

## Constraints

- Behaviour, output and exit codes do not change.
- No test is weakened or dropped to make it pass.

## Open questions

### Q1: Which import checker is used: pypeeker or import-linter?
