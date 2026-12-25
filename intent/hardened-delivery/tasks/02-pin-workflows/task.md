---
kind: task
step: 2
delivers: [R1, R2]
depends: [01-pin-tool-versions]
size: 3
---
# Task: Pin every action, runner and tool in the workflows

## What to build

Step 2 of the plan; requirements R1 and R2. In all the files under `.github/workflows/` (`ci.yml`, `e2e.yml`, `pages.yml`, `publish.yml`):

- Every `uses:` is a 40-character commit SHA with the full release tag in a comment. Take the latest release of each action when this is built (`gh api repos/<owner>/<repo>/commits/<tag> --jq .sha`) and use the same SHA in every file, `publish.yml` included. Read each new major version's release notes for changed inputs or defaults.
- `runs-on: ubuntu-24.04`.
- `setup-uv` gets `version:` with an exact uv release. `uv python install` takes no argument, so it reads `.python-version`.
- `setup-node` gets `node-version-file: .node-version` and `package-manager-cache: false`, followed by `npm ci --ignore-scripts`. A job that builds the architecture needs both.
- Each workflow sets `env: UV_LOCKED: "1"`, and each `uv sync` is `uv sync --locked`.
- Every `setup-uv` step sets `require-checksums: "true"`, and those in `publish.yml` set `enable-cache: false`.
- `scripts/smoke-wheel <wheel>` (new, bash, `set -euo pipefail`): in a temporary directory, make a venv with the locked runtime dependencies (`UV_PROJECT_ENVIRONMENT=<tmp>/venv uv sync --locked --no-dev --no-install-project`, which takes the pinned Python from `.python-version`), install the wheel into it with `uv pip install --no-deps`, and run from that directory the import that `publish.yml` runs on `main`. Keep that list of modules as it is. The hard-coded `--python 3.15` goes.
- `publish.yml`: `build` checks the tag, runs `uv build` and uploads `dist/` at once. A new job `smoke` with `needs: build` checks out, sets up uv and Python, downloads `dist/` and runs `scripts/smoke-wheel`. `publish` has `needs: [build, smoke]`.

Keep every other check `ci.yml` runs on `main`, such as the architecture check. Do not publish a release or start the end-to-end or Pages workflows.

The trusted-verification, whole-skill-signature and owner-standards work is built before this. Read the files as they are on `main` first; names below are those of today.

## Done when

- Every `uses:` under `.github/workflows/` is a 40-character SHA with a release tag comment, and one action has one SHA in all files.
- `grep -rn "npx\|ubuntu-latest" .github architecture/Makefile` prints nothing.
- uv, Python and Node versions come from an exact value or a version file, and every `uv sync` is locked.
- No workflow step, the wheel smoke test included, resolves a version that the repository does not fix.
- Every `setup-uv` step requires checksums, and the ones in `publish.yml` have caching off.
- `publish.yml` uploads `dist/` before any dependency is installed, and `publish` needs `build` and `smoke`.
- `uv build` followed by `scripts/smoke-wheel` on the wheel succeeds locally, and `shellcheck` reports nothing for the script.
- The pull request's CI run passes.
