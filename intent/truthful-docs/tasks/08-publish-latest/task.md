---
kind: task
step: 8
delivers: [R9]
depends: [01-clean-build]
size: 3
---
# Task: Publish main as latest while its version is unreleased

## What to build

Step 8 of the plan. In `scripts/deploy-pages`, when the version being deployed is `main`, read the version from `pyproject.toml` (`python3` with `tomllib`, so the publishing job installs nothing). If `git tag -l "v<version>"` is empty, also replace `latest/` with the build and move the `latest` alias in `versions.json` to the `main` entry. A release deploys as it does today.

`.github/workflows/pages.yml` gains `push: branches: [main]`, a `concurrency` group so two deploys cannot race on `gh-pages`, and a checkout with tags (`fetch-depth: 0`) in the job that runs the script. The hardened-delivery work splits this workflow into a build job and a deploy job, pins actions and validates the version in the script; keep all three.

Add `tests/integration/test_deploy_pages.py`, which runs the script in a throwaway git repository with and without the tag. Nothing is pushed or released. Publishing on every merge is area of concern C3 of the spec, and the pull request says so.

This is a size 3: the change is small, but it can only be seen working on the live site after merge, so the test has to cover both cases.

This intent is built after the other six, which move code, remove plugins and add commands. Start by reading what is on `main`; paths and names below are those of today, and where something has moved, change it where it now is. No file under `src/` changes.

## Done when

- `tests/integration/test_deploy_pages.py` passes and shows: with no `v<version>` tag, deploying `main` writes `latest/` and gives the `main` entry the `latest` alias; with the tag, `latest/` is unchanged; a release deploy behaves as before.
- `pages.yml` runs on a push to `main`, has a `concurrency` group, and the job that runs the script checks out tags.
- Only the publishing job can write to the repository, and it installs no third-party tool or package.
- No version number changed, and nothing was released.
