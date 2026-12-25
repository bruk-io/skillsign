---
kind: plan
---
# Plan: CI and releases cannot be quietly subverted

## Files that change

- .github/workflows/ci.yml
- .github/workflows/e2e.yml
- .github/workflows/pages.yml
- .github/workflows/publish.yml
- pyproject.toml
- .gitignore
- uv.lock
- architecture/Makefile
- docs/Makefile
- scripts/deploy-pages
- tests/e2e/conftest.py
- tests/e2e/test_cli_e2e.py
- tests/e2e/test_sigstore_flow.py
- .claude/hooks/pre-push-checks.sh
- .claude/settings.json
- .claude-plugin/marketplace.json
- CLAUDE.md
- plugins/product-management/.claude-plugin/plugin.json
- plugins/product-management/agents/product-manager.md
- plugins/product-management/skills/skillsign-roadmap-context/SKILL.md
- plugins/scrum/.claude-plugin/plugin.json
- plugins/scrum/hooks/hooks.json
- plugins/scrum/hooks/review-dispatch
- plugins/scrum/hooks/task-completed-gate
- plugins/scrum/skills/sprint-evolution/SKILL.md
- plugins/scrum/skills/sprint-execution/SKILL.md
- plugins/scrum/skills/sprint-integration/SKILL.md
- plugins/scrum/skills/sprint-planning/SKILL.md
- plugins/scrum/skills/sprint-retrospective/SKILL.md
- plugins/scrum/skills/sprint-review/SKILL.md
- package.json (new)
- package-lock.json (new)
- .python-version (new)
- .node-version (new)
- scripts/check-pins (new)
- scripts/check_pins.py (new)
- scripts/smoke-wheel (new)
- tests/unit/test_e2e_cache_guard.py (new)
- tests/integration/test_check_pins.py (new)
- tests/integration/test_deploy_pages.py (new)
- entrypoint (new)
- scripts/lib.sh (new)
- .shellcheckrc (new)
- .gitattributes (new)
- .editorconfig (new)

## Order of work

The trusted-verification, whole-skill-signature and owner-standards work lands first. Read what is on `main` before each step. Where owner-standards has already added a file marked new above (most likely `entrypoint`, `scripts/lib.sh` and the shell settings files), edit it and do not copy the template over it.

### Step 1: fix the version of every tool the repository installs

Groundwork for step 2, which makes the workflows use these.

- `package.json`: private, `likec4` in `devDependencies` at an exact version (`npm install --save-dev --save-exact --ignore-scripts likec4@<version>`; 1.62.0 validates and builds the current models). Commit `package-lock.json`.
- `.node-version`: an exact Node 24 release. `.python-version`: an exact patch release, `3.15.0` today.
- `pyproject.toml`: `requires = ["setuptools==<latest release>"]`. `requires-python` and the dependency ranges stay, as `uv.lock` fixes what is installed.
- `pyproject.toml`: `[tool.uv] build-constraint-dependencies` pins, with `==`, the build requirements of every locked package that the runners build from source, and their own dependencies. The pypeeker git dependency that owner-standards adds is one: it needs `hatchling` and what `hatchling` depends on. Find any others (a package with no wheel for the pinned Python) with `uv sync --locked --group docs -v --no-cache`. Then run `uv lock`.
- `architecture/Makefile`: both targets call `../node_modules/.bin/likec4`, not `npx likec4`, so a missing install fails instead of downloading.
- `docs/Makefile`: `uv run --locked --group docs mkdocs ...` in `build` and `serve`.
- `.gitignore`: add `node_modules/`.

Run `npm ci --ignore-scripts && make build` and `uv build`.

### Step 2: pin every workflow
- delivers: R1, R2

In all four files under `.github/workflows/`:

- Every `uses:` is a 40-character commit SHA with the full release tag in a comment. Take the latest release of each action when the step is built (`gh api repos/<owner>/<repo>/commits/<tag> --jq .sha`), and use the same SHA in every file, `publish.yml` included.
- `runs-on: ubuntu-24.04`.
- `setup-uv` gets `version:` with an exact uv release. `uv python install` takes no argument, so it reads `.python-version`.
- `setup-node` gets `node-version-file: .node-version` and `package-manager-cache: false`, followed by `npm ci --ignore-scripts`.
- Each workflow sets `env: UV_LOCKED: "1"`, and each `uv sync` is `uv sync --locked`.
- Every `setup-uv` step sets `require-checksums: "true"`, and those in `publish.yml` set `enable-cache: false`.
- `scripts/smoke-wheel <wheel>` (bash, `set -euo pipefail`): in a temporary directory, make a venv with the locked runtime dependencies (`UV_PROJECT_ENVIRONMENT=<tmp>/venv uv sync --locked --no-dev --no-install-project`, which takes the pinned Python from `.python-version`), install the wheel into it with `uv pip install --no-deps`, and run from that directory the import that `publish.yml` runs on `main`. The hard-coded `--python 3.15` goes.
- `publish.yml`: `build` checks the tag, runs `uv build` and uploads `dist/` at once. A new job `smoke` with `needs: build` checks out, sets up uv and Python, downloads `dist/` and runs `scripts/smoke-wheel`. `publish` has `needs: [build, smoke]`.

### Step 3: split the end-to-end run by whether it signs
- delivers: R3

- `pyproject.toml`: register a `signing` marker.
- Mark `test_sign_creates_sidecar` in `tests/e2e/test_cli_e2e.py` and `test_sign_and_verify_round_trip` in `tests/e2e/test_sigstore_flow.py`, plus any other test on `main` by then that signs.
- `tests/e2e/conftest.py`: in `signed_artifacts`, when `_load_cached()` returns nothing and `SKILLSIGN_E2E_CACHE_ONLY` is set, call `pytest.fail` before anything signs. Put that decision in a plain function that the fixture calls, taking the cached artifacts, the cache-only flag and the signing function as arguments.
- `tests/unit/test_e2e_cache_guard.py`: load `tests/e2e/conftest.py` by path and call the function with no cache, the flag set and a signing function that records calls. It fails with `pytest.fail` and records none. No `skillsign` function is patched.
- `.github/workflows/e2e.yml`: top-level `permissions: contents: read`. Job `sign` adds `id-token: write`, sets `enable-cache: false` on `setup-uv`, runs `uv run pytest tests/e2e/ -m signing`, and uploads `tests/e2e/.cache/` with `include-hidden-files: true`, `if-no-files-found: error` and `retention-days: 1`. Job `verify` has `needs: sign`, no added permission, downloads the artifact to `tests/e2e/.cache/`, sets `SKILLSIGN_E2E_CACHE_ONLY=1` and runs `-m "not signing"`. Both set `SKILLSIGN_E2E=1`. The workflow is disabled on GitHub; do not enable it.

### Step 4: separate building the site from publishing it
- delivers: R4, R6

- `scripts/deploy-pages`: before `mktemp` or any git command, exit non-zero unless the version is `main` or matches `^v[0-9]+\.[0-9]+\.[0-9]+$`. Run the Python snippet as `python3 - "$WORK_DIR" "$VERSION" <<'PY'`, reading `sys.argv`, so no value is pasted into source.
- `scripts/deploy-pages`, at the same point: exit non-zero if the build directory is a symlink, or holds anything that is not a regular file or a directory, or any entry named `.git` in any case (`find "$BUILD_DIR" \( \( ! -type f ! -type d \) -o -iname .git \) -print`).
- `tests/integration/test_deploy_pages.py`: run the script in a temporary git repository with no remote. `main` and `v1.2.3` commit to `gh-pages`. `1.2.3`, `v1.2`, `v1.2.3-rc1` and `../x` fail, leaving no `gh-pages` branch and no new file. So do a build directory holding a symlink, a FIFO, a `.git` directory or a `.GIT` file.
- `.github/workflows/pages.yml`: top-level `contents: read`. Job `build` installs the pinned tools, runs `make build VERSION="$DEPLOY_VERSION"` and uploads `_build` with `include-hidden-files: true`. Job `deploy` has `needs: build`, `contents: write` and `if: github.event_name == 'release' || github.ref == 'refs/heads/main'`, so a manual run from another branch publishes nothing (this prevents accidents only, as a branch brings its own workflow file). It only checks out (keeping `fetch-depth: 0`), downloads `_build`, sets the git identity, runs `scripts/deploy-pages` and pushes. The push step alone has `GH_TOKEN`: `gh auth setup-git && git push origin gh-pages`, which keeps the token off the command line.

### Step 5: take away the permissions no job uses
- delivers: R5

Every workflow starts from `permissions: contents: read`, and every `actions/checkout` sets `persist-credentials: false`. Only `pages.yml`'s `deploy` writes contents. `publish.yml`'s `publish` job keeps `id-token: write` alone.

### Step 6: check that actions stay pinned
- delivers: R10

- `pyproject.toml` and `uv.lock`: add a YAML parser, `ruamel.yaml`, to the `dev` group at an exact version.
- `scripts/check-pins` (bash, made from the plugin's `templates/scripts/example` with the `repo-architecture:writing-the-entrypoint` skill, which also supplies `scripts/lib.sh`): takes a workflow directory, `.github/workflows` by default, and runs `scripts/check_pins.py` on it with `uv run --locked`. No network once the locked dependencies are installed.
- `scripts/check_pins.py`: reads each `*.yml` and `*.yaml` file with the parser, never by scanning lines, and checks every `uses` key it finds. Each must be written as `uses: value` on one line, bare or quoted with at most a trailing comment, and that value must be the one the parser read, so a value continued on the next line fails. A local `./` reference is followed, from the current directory: a folder's `action.yml` or `action.yaml`, or the workflow file it names, is checked the same way, and a missing one fails. A `docker://` reference needs `@sha256:` and 64 hex characters at its end, and anything else must end in `@` and exactly 40 hex characters. It fails closed on a file it cannot parse, anything but one document holding a mapping or a list, an alias, a collection used as a key, a multi-line quoted string or flow collection, and a line break other than LF or CRLF. It prints `file:line` for each failure and exits 1. A directory with no workflow files is a failure.
- `tests/integration/test_check_pins.py`: run it on temporary directories holding a tagged action, a branch, a short SHA, a pinned action, a quoted one, a ref with more than 40 characters after `@`, a local action that uses a tagged one, a missing local action, a flow mapping, a quoted key, a value continued on the next line and a file that does not parse.

### Step 7: make one command run every check, and have CI use it
- delivers: R9, R11

- `entrypoint`: from the skill's template, or the one already there. Its `check` runs, stopping at the first failure, with `UV_LOCKED=1` exported: `shellcheck` on `entrypoint` and the shell scripts, `uv run ruff check .`, `uv run ruff format --check .`, `uv run mypy src/`, `uv run pytest tests/ --ignore=tests/e2e`, `make build` (validates and builds the architecture, site and docs), `uv build --wheel` into a temporary directory followed by `scripts/smoke-wheel` on the result, `scripts/check-pins`, and every other check `ci.yml` or `check` has on `main` by then, such as the import checker.
- `test`, `setup` and `doctor` are filled in as the contract asks. `test` never sets `SKILLSIGN_E2E`, so the signing tests skip unless the caller exports it, and the usage text says so. `setup` runs `uv sync --locked --group docs` and `npm ci --ignore-scripts`, and `doctor` checks uv, the Node version and ShellCheck. `run` says there is no app to run.
- Copy `.shellcheckrc` and merge `.gitattributes` and `.editorconfig` from the templates. Fix what ShellCheck reports in `scripts/deploy-pages`.
- `.github/workflows/ci.yml`: checkout, uv, Python, Node, `npm ci --ignore-scripts`, `uv sync --locked --group docs`, then `./entrypoint check`. No other check step.

### Step 8: remove the hooks
- delivers: R7

Delete `.claude/hooks/pre-push-checks.sh` and `.claude/settings.json`. The task hooks go with `plugins/scrum/` in step 9. If the session's permissions refuse to delete `settings.json`, stop and ask the owner to delete it (C6).

### Step 9: remove the scrum and product-management plugins
- delivers: R7, R8

- Delete `plugins/scrum/` and `plugins/product-management/`, and drop both entries from `.claude-plugin/marketplace.json`.
- `CLAUDE.md`: drop both rows of the documents table, the `product-manager` roster row and the scrum cycle under "How Work Gets Done", pointing to asdlc there. Keep the model assignment list without "retro synthesis" and "issue management". Replace `npx likec4 validate ./architecture` with `./entrypoint check`.
- Leave `docs/cycles/` as it is.

## Risks

- The riskiest step is 3, with 4 close behind: neither the end-to-end run nor the deploy can be tried before merge (C4). The E2E Tests workflow is disabled, so after merge the owner has to enable it and then dispatch it. A wrong artifact path, hidden-file setting or push credential shows only on the first real run.
- Newer major versions of the actions can change inputs or defaults. Read each release's notes in step 2. `publish.yml` first runs at the first release.
- `npm ci --ignore-scripts` works for LikeC4 1.62.0 on macOS; the pull request's CI is the first proof on Linux.
- ShellCheck comes with the runner image and is not installed by a workflow, so its version moves with the image, as does a local copy.
- Steps 2 to 5 and 7 edit the same workflow files, and later intents (truthful-docs changes `pages.yml` and `deploy-pages`) edit them again. Those changes must keep the two jobs, the version check and the pins.
- C1: all the code run in `sign`, and the setup actions in the `publish` and `deploy` jobs, still hold that job's access.
- C2: `deploy` publishes whatever plain files `build` produced.
- C3: nothing here stops a direct push to an unprotected `main` or a moved release tag. No repository setting is changed, and the `pypi` environment and the PyPI name are left to the owner.
- C5: the pins go stale. No update routine is added.
- C6: after step 8 nothing checks before a push.
- C7: the signing job has no protected environment.

## Proof

- R1: `scripts/check-pins` prints nothing and exits 0.
- R2: a person reads the four workflows for the runner label, uv, Python and Node versions and locked installs; `uv lock --check` and `npm ci --ignore-scripts` succeed; `pyproject.toml` lists exact build constraints for each package built from source; `grep -rn "npx\|ubuntu-latest" .github architecture/Makefile` prints nothing.
- R3: `e2e.yml` shows `id-token: write` on `sign` only; `uv run pytest tests/e2e --collect-only -m signing` lists only the signing tests; `tests/unit/test_e2e_cache_guard.py` passes.
- R4: `pages.yml` shows `contents: write` on `deploy` only, and `deploy` has no install step; the refused build directories in `tests/integration/test_deploy_pages.py`.
- R5: every workflow has top-level `contents: read`, and each checkout has `persist-credentials: false`.
- R6: `tests/integration/test_deploy_pages.py`, and `deploy` in `pages.yml` carries the `if` on the ref.
- R7: `git ls-files .claude/hooks .claude/settings.json '*hooks.json'` prints nothing, after steps 8 and 9.
- R8: `git ls-files plugins/scrum plugins/product-management` prints nothing; `grep -rniE "scrum|product-manag|sprint-" CLAUDE.md .claude-plugin plugins .claude/rules` prints nothing.
- R9: `./entrypoint check` exits 0 on the branch. With a tagged action added, then an unformatted file, each uncommitted, it exits non-zero. Its output shows the wheel smoke test running.
- R10: `tests/integration/test_check_pins.py`.
- R11: `ci.yml`'s only check step is `./entrypoint check`, and it passes on the pull request.
