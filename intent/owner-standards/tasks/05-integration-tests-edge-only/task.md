---
kind: task
step: 4
delivers: [R6, R7, R9]
depends: [03-type-passed-data]
size: 5
---
# Task: Make the integration tests fake only the edge

## What to build

Step 4 of `intent/owner-standards/plan.md`; `spec.md` beside it holds the requirements. It starts from a `main` with the trusted-verification and whole-skill-signature intents on it. Where the code differs from the plan, follow the code.

This is the integration-test part of step 4 (R7, and R9 for the tests it touches). The unit tests are task `04-unit-tests-plain-values`; either can be built first. It is a 5 because replacing patches of `skillsign` functions with a fake edge needs a test trust root that the fixtures really chain to, so verification code that was skipped now runs. It is not split further: the fixtures are shared by all these files.

- The tests in `tests/integration/` (`test_cli.py`, `test_integration.py`, `test_signing.py`, `test_verify.py`, `test_skill_tree.py` and `conftest.py`) pass a fake `Edges` (`src/skillsign/presentation/edges.py`), or replace a third-party call that goes to the network. They patch no `skillsign` function and no private name. Real temporary directories are allowed. A test of a failed write or removal may make the standard-library call fail, patching it where the standard library defines it (`tempfile.mkstemp`, `pathlib.Path.rename`, `pathlib.Path.unlink`), so its assertion on the message stays.
- The skips of `_verify_cert_chain` become a test trust root that the fixtures chain to. No private key from a real service is used.
- Move the `MagicMock` helpers out of `tests/conftest.py`. If unit tests still use one because task 04 has not landed, leave that one for task 04.
- `patch_signing_infra` patches functions that do not exist and has no callers: check with `grep -rn patch_signing_infra tests`, then delete it.

The pull request description has a table: each removed or moved test, and the test that now makes its assertions. No assertion is loosened.

Run `uv run coverage run --branch --source=src/skillsign -m pytest tests/unit tests/integration && uv run coverage json`, then the same with `--ignore=tests/integration/test_behaviour.py`. In both runs the shares of lines and branches covered are not below the matching figures in the pull request description of task `01-record-behaviour`.

`tests/integration/test_behaviour.py` and `tests/fixtures/behaviour/` are not edited. Never run `tests/e2e/` with `SKILLSIGN_E2E` set: it signs against real Sigstore.

## Done when

- `grep -rnE "patch(\.object)?\(\s*['\"]skillsign|['\"]skillsign\.[a-z_.]*\._|setattr\(.*skillsign" tests/integration` prints nothing, and neither does `grep -rnE "^\s*['\"]skillsign\." tests/integration`.
- Each remaining replacement is of a third-party call that goes to the network, or of a standard-library filesystem call made to fail, including those made with `patch.object` or on an imported module object.
- No integration test skips certificate chain verification.
- `patch_signing_infra` is gone.
- The pull request description accounts for every removed or moved test, and no assertion is removed or loosened.
- Line and branch coverage shares, with and without `test_behaviour.py`, are not below those recorded by task 01.
- `uv run ruff check . && uv run ruff format --check . && uv run mypy src/ && uv run pytest tests/` passes.
