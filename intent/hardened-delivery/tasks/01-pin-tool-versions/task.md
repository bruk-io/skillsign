---
kind: task
step: 1
delivers: []
size: 2
---
# Task: Fix the version of every tool the repository installs

## What to build

Step 1 of `intent/hardened-delivery/plan.md`, groundwork for requirement R2 of the spec. It fixes the versions; the workflows start using them in the step 2 task.

- `package.json` (new): private, with `likec4` in `devDependencies` at an exact version (`npm install --save-dev --save-exact --ignore-scripts likec4@<version>`; 1.62.0 validates and builds the current models). Commit `package-lock.json`.
- `.node-version` (new): an exact Node 24 release. `.python-version` (new): an exact patch release, `3.15.0` as of the plan.
- `pyproject.toml`: the build backend becomes `requires = ["setuptools==<latest release>"]`. Leave `requires-python` and the dependency ranges, since `uv.lock` fixes what is installed.
- `pyproject.toml`: `[tool.uv] build-constraint-dependencies` pins, with `==`, the build requirements of every locked package that the runners build from source, and their own dependencies. The pypeeker git dependency that owner-standards adds is one: it needs `hatchling` and what `hatchling` depends on. Find any others (a package with no wheel for the pinned Python) with `uv sync --locked --group docs -v --no-cache`. Then run `uv lock`.
- `architecture/Makefile`: `build` and `validate` call `../node_modules/.bin/likec4`, not `npx likec4`, so a missing install fails instead of downloading.
- `docs/Makefile`: `uv run --locked --group docs mkdocs ...` in `build` and `serve`.
- `.gitignore`: add `node_modules/`.

The Pages workflow still installs no LikeC4 with `npm ci` until the step 2 task is merged, so its architecture build would fail if run by hand in between. Say so in the pull request.

The trusted-verification, whole-skill-signature and owner-standards work is built before this. Read the files as they are on `main` first; names below are those of today.

## Done when

- `package.json` names an exact `likec4` version and `package-lock.json` is committed.
- `.node-version` holds an exact Node 24 release and `.python-version` an exact Python patch release.
- `pyproject.toml` requires an exact `setuptools` version, and `uv lock --check` passes.
- Every package built from source has its build requirements pinned in `build-constraint-dependencies`, and the pull request lists the packages found.
- `grep -n npx architecture/Makefile` prints nothing.
- `npm ci --ignore-scripts && make build` and `uv build` succeed.
