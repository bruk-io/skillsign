---
kind: task
step: 4
delivers: [R6, R7, R9]
depends: [03-type-passed-data]
size: 5
---
# Task: Make the unit tests use plain values only

## What to build

Step 4 of `intent/owner-standards/plan.md`; `spec.md` beside it holds the requirements. It starts from a `main` with the trusted-verification and whole-skill-signature intents on it. Where the code differs from the plan, follow the code.

This is the unit-test part of step 4 (R6, and R9 for the tests it touches). The integration tests that exist today are task `05-integration-tests-edge-only`; either can be built first. It is a 5 because it rewrites or moves several thousand lines of tests while keeping every assertion. It is not split further: the table of moved tests and the coverage figure cover the whole of `tests/unit/`.

- `tests/unit/` uses plain values only: no `mock`, `patch`, `monkeypatch`, `tmp_path`, key generation or clock. Certificates, signatures and times are constants in `tests/unit/material.py` (new).
- Every test that needs a file moves to `tests/integration/`: the I/O cases of `test_sidecar.py`, `test_manifest.py`, `test_cli.py` and `test_files.py`. The cases of `test_files.py` use real directories and are integration-marked. Do the same for `test_skill_tree.py` or any other unit file that does I/O.
- `test_auth.py` and `test_infra_tuf.py` move to `tests/integration/` and replace only the third-party calls.
- A moved test meets R7 where it lands: it passes a fake `Edges` (`src/skillsign/presentation/edges.py`) or replaces a third-party call that goes to the network, and patches no `skillsign` function and no private name. A test of a failed write or removal may make the standard-library call fail, patching it where the standard library defines it (`tempfile.mkstemp`, `pathlib.Path.rename`, `pathlib.Path.unlink`), so its assertion on the message stays.
- Remove the unit tests' use of the `MagicMock` helpers in `tests/conftest.py`. If task 05 has already landed and nothing else uses them, delete them.

The pull request description has a table: each removed or moved test, and the test that now makes its assertions. No assertion is loosened.

Run `uv run coverage run --branch --source=src/skillsign -m pytest tests/unit tests/integration && uv run coverage json`, then the same with `--ignore=tests/integration/test_behaviour.py`. In both runs the shares of lines and branches covered are not below the matching figures in the pull request description of task `01-record-behaviour`.

`tests/integration/test_behaviour.py` and `tests/fixtures/behaviour/` are not edited. Never run `tests/e2e/` with `SKILLSIGN_E2E` set: it signs against real Sigstore.

## Done when

- `grep -rnE "mock|patch|tmp_path|tempfile|datetime\.now|generate_private_key" tests/unit` prints nothing.
- No unit test uses a file, temporary directory, network, environment or clock.
- Each test this task moved patches no `skillsign` function and no private name.
- The pull request description accounts for every removed or moved test, and no assertion is removed or loosened.
- Line and branch coverage shares, with and without `test_behaviour.py`, are not below those recorded by task 01.
- `uv run ruff check . && uv run ruff format --check . && uv run mypy src/ && uv run pytest tests/` passes.
