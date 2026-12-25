---
kind: task
step: 8
delivers: [R9]
depends: [01-clean-build]
size: 3
---
# Task: Publish main as latest while its version is unreleased

## What to build

Step 8 of the plan. In `scripts/deploy-pages`, when the version is `main`, and only after the version check that hardened-delivery adds: fetch `gh-pages`, then tags, from `origin` if there is one (failing if that fetch fails), read the version from `pyproject.toml` (`python3` with `tomllib`, so the publishing job installs nothing), and if `git tag -l "v<version>"` is empty also replace `latest/` with the build. After any deploy that writes `latest/`, exactly one entry in `versions.json` holds the `latest` alias. A release deploys as it does today otherwise.

In `.github/workflows/pages.yml`:

- Add `push: branches: [main]`.
- When the version is `main`, job `build` runs `./entrypoint setup` and `./entrypoint check` (which runs `make build`) before uploading `_build`, so nothing is published from a commit that fails them.
- Add `concurrency` with group `pages-${{ github.ref }}` and `cancel-in-progress: false`. A release runs on its tag's ref, so a push to `main` cannot replace a waiting release deploy.
- Because a release and a `main` deploy can then run at once, a rejected push of `gh-pages` is retried: fetch, reset the local `gh-pages` to `origin/gh-pages`, run the script again with `env -u GH_TOKEN`, and push.

The hardened-delivery work splits this workflow into a build job and a deploy job, pins actions, narrows permissions and validates the version in the script; keep all of that, and `fetch-depth: 0` in the deploy job.

Extend `tests/integration/test_deploy_pages.py`, which hardened-delivery creates. Keep its cases for accepted and refused versions, give its throwaway repository a `pyproject.toml`, and add a `main` deploy with and without the tag, starting from a `versions.json` with several `latest` aliases. Nothing is pushed or released.

Publishing on every merge is area of concern C3 of the spec. `main` has no branch protection today: the pull request says both, and asks for `main` to be protected with CI required before the merge. Changing that setting is the owner's.

This is a size 3: the change is small, but it can only be seen working on the live site after merge, so the test has to cover both cases.

This intent is built after the other six, which move code, remove plugins and add commands. Start by reading what is on `main`; paths and names below are those of today, and where something has moved, change it where it now is. No file under `src/` changes.

## Done when

- `tests/integration/test_deploy_pages.py` passes with hardened-delivery's cases still in it, and shows: with no `v<version>` tag, deploying `main` writes `latest/` and leaves `main` the only entry with the `latest` alias; with the tag, `latest/` is unchanged; a release deploy leaves that release the only entry with the alias.
- `pages.yml` runs on a push to `main`, runs `./entrypoint check` before a `main` build is uploaded, has the concurrency group above, and retries a rejected push.
- Only the publishing job can write to the repository, and it installs no third-party tool or package.
- The pull request says `main` is unprotected.
- No version number changed, and nothing was released.
