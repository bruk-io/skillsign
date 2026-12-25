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
- The `publish.yml` smoke test: `uv export --locked --no-dev --no-emit-project -o "$RUNNER_TEMP/requirements.txt"`, make a fresh venv in `$RUNNER_TEMP`, install that file into it, then the built wheel with `--no-deps`, and run the same import from outside the source tree. Replace the hard-coded `--python 3.15` with the pinned one. Keep the list of imported modules as it is on `main`.

Keep every other check `ci.yml` runs on `main`, such as the architecture check. Do not publish a release or start the end-to-end or Pages workflows.

The trusted-verification, whole-skill-signature and owner-standards work is built before this. Read the files as they are on `main` first; names below are those of today.

## Done when

- Every `uses:` under `.github/workflows/` is a 40-character SHA with a release tag comment, and one action has one SHA in all files.
- `grep -rn "npx\|ubuntu-latest" .github architecture/Makefile` prints nothing.
- uv, Python and Node versions come from an exact value or a version file, and every `uv sync` is locked.
- No workflow step, the wheel smoke test included, resolves a version that the repository does not fix.
- The pull request's CI run passes.
