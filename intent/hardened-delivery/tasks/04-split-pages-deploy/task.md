---
kind: task
step: 4
delivers: [R4, R6]
depends: [02-pin-workflows]
size: 5
---
# Task: Separate building the site from publishing it

## What to build

Step 4 of the plan; requirements R4 and R6. It is a 5 because the script, its tests and a two-job workflow with a push credential change together, and the deploy cannot be tried before merge (area of concern C4 of the spec). It is not split: both halves are small, and the live risk sits in the workflow half either way.

- `scripts/deploy-pages`: before `mktemp` or any git command, exit non-zero unless the version is `main` or matches `^v[0-9]+\.[0-9]+\.[0-9]+$`. Run the Python snippet as `python3 - "$WORK_DIR" "$VERSION" <<'PY'`, reading `sys.argv`, so no value is pasted into source.
- `tests/integration/test_deploy_pages.py` (new): run the script in a temporary git repository with no remote. `main` and `v1.2.3` commit to `gh-pages`. `1.2.3`, `v1.2`, `v1.2.3-rc1` and `../x` fail, leaving no `gh-pages` branch and no new file.
- `.github/workflows/pages.yml`: top-level `permissions: contents: read`. Job `build` installs the pinned tools, runs `make build VERSION="$DEPLOY_VERSION"` and uploads `_build` with `include-hidden-files: true`. Job `deploy` has `needs: build` and `contents: write`, and only checks out (keeping `fetch-depth: 0`), downloads `_build`, sets the git identity, runs `scripts/deploy-pages` and pushes. The push step alone has `GH_TOKEN`: `gh auth setup-git && git push origin gh-pages`, which keeps the token off the command line.

Do not run the workflow or push `gh-pages`.

The trusted-verification, whole-skill-signature and owner-standards work is built before this. Read the files as they are on `main` first; names below are those of today.

## Done when

- `tests/integration/test_deploy_pages.py` passes and covers the two accepted and four refused versions.
- A refused version leaves no `gh-pages` branch and no new file.
- The Python snippet in `deploy-pages` takes the directory and version from `sys.argv`.
- `pages.yml` gives `contents: write` to `deploy` only, and `deploy` has no step that installs anything.
- Only the push step has `GH_TOKEN`.
- Every action added is pinned to a commit SHA.
