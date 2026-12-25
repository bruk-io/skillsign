---
kind: task
step: 7
delivers: [R9, R11]
depends: [01-pin-tool-versions, 02-pin-workflows, 06-check-action-pins]
size: 5
---
# Task: Make one command run every check, and have CI use it

## What to build

Step 7 of the plan; requirements R9 and R11. It is a 5 because it brings together every check in the repository, adds a shell contract with five commands, and moves CI onto it, where Linux may differ from a maintainer's machine. It is not split: the pull request's CI run through the command is the proof of the command.

Load the `repo-architecture:writing-the-entrypoint` skill.

- `entrypoint` (new, unless `main` already has one): from the skill's template. `check` exports `UV_LOCKED=1` and runs, stopping at the first failure: `shellcheck` on `entrypoint` and the shell scripts, `uv run ruff check .`, `uv run ruff format --check .`, `uv run mypy src/`, `uv run pytest tests/ --ignore=tests/e2e`, `make build` (validates and builds the architecture, site and docs), `uv build --wheel` into a temporary directory followed by `scripts/smoke-wheel` (from the step 2 task) on the result, `scripts/check-pins`, and every other check `ci.yml` or `check` has on `main` by then, such as `scripts/check-architecture`.
- `test`, `setup` and `doctor` are filled in as the contract asks: `setup` runs `uv sync --locked --group docs` and `npm ci --ignore-scripts`, and `doctor` checks uv, the Node version and ShellCheck. `run` says there is no app to run. `test` never sets `SKILLSIGN_E2E`, so the signing tests skip unless the caller exports it, and the usage text says so.
- Copy the template's `.shellcheckrc` and merge its `.gitattributes` and `.editorconfig`. Fix what ShellCheck reports in `scripts/deploy-pages` without changing what it does.
- `.github/workflows/ci.yml`: checkout, uv, Python, Node, `npm ci --ignore-scripts`, `uv sync --locked --group docs`, then `./entrypoint check`. No other check step. Keep the pins, `persist-credentials: false` and read-only permissions.

ShellCheck comes with the runner image and is not installed by the workflow. `tests/e2e/` is never run by `check`: it signs against real Sigstore.

The trusted-verification, whole-skill-signature and owner-standards work is built before this. Read the files as they are on `main` first; names below are those of today.

## Done when

- `./entrypoint check` exits 0 on the branch, and its output shows the built wheel being installed and imported.
- `entrypoint` sets `SKILLSIGN_E2E` nowhere, and the usage text says signing tests run only when the caller exports it.
- With a tagged action added, and separately an unformatted file, each uncommitted, `./entrypoint check` exits non-zero.
- Every check `ci.yml` ran on `main` before this change is run by `check`.
- The only check step in `ci.yml` is `./entrypoint check`, and it passes on the pull request.
- `setup`, `test`, `doctor` and `run` behave as described above, and an unknown test layer exits 64.
