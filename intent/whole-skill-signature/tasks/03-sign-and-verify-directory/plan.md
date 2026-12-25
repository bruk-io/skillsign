---
kind: plan
---
# Plan: Sign and verify the whole directory with sidecar version 2

## Files that change

- src/skillsign/signing.py
- src/skillsign/sidecar.py
- src/skillsign/verify.py
- src/skillsign/errors.py
- src/skillsign/cli.py
- src/skillsign/digest.py
- src/skillsign/skill_tree.py
- src/skillsign/canonical.py
- tests/conftest.py
- tests/unit/test_canonical.py
- tests/unit/test_digest.py
- tests/unit/test_sidecar.py
- tests/unit/test_verify.py
- tests/unit/test_cli.py
- tests/unit/test_helpers.py
- tests/integration/conftest.py
- tests/integration/test_signing.py
- tests/integration/test_verify.py
- tests/integration/test_cli.py
- tests/integration/test_integration.py
- tests/e2e/conftest.py
- tests/e2e/test_cli_e2e.py
- tests/e2e/test_sigstore_flow.py

## Order of work

### Step 1: replace the signed bytes and the sidecar format in one change
- delivers: R1, R2, R3, R4, R5, R6, R8, R9, R10, R11, R13, R17, R18, R19

The signer, the sidecar reader and writer and the verifier move together, as the task says. The reader checks the size, the version line and the layout of every line before it parses, parses once, and then requires the bytes to equal what the writer makes of the parsed values. The file list must be in the writer's order, since `sign` could not have written another.

## Risks

A fault in the walk, the manifest or the writer's quoting either accepts a changed skill or rejects every genuine one. Guards: the pinned signed bytes of task 01, tests that sign and then verify through the real reader and writer, round trips of awkward file names, and one test for each way a skill can change.

The existing tests sign a file beside unrelated files. Each such test gets a directory per skill, without changing what it expects. The test that expects a file that is not UTF-8 to be refused is replaced, because decision 2 of the spec signs raw bytes.

## Proof

The "Done when" list of the task, each item as a test under `tests/unit/` or `tests/integration/`. The end-to-end tests are updated and not run.
