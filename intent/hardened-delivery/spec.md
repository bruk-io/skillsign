---
kind: spec
---
# Spec: CI and releases cannot be quietly subverted

## Requirements

### R1: every action a workflow uses is pinned to a full commit SHA

All files under `.github/workflows/`. A tag or branch name after `@` does not count.

### R2: every build tool and dependency a workflow installs has its version fixed in the repository

This covers the runner image label, uv, Python (to the patch release), Node, LikeC4 and everything it pulls in, the Python dependencies, the docs dependencies and the build backend. This includes the build backend of any dependency that is built from source. No workflow or build step resolves a newer version by itself.

### R3: in the end-to-end workflow, only the job that signs has an OIDC token

End-to-end tests that do not sign run in a job that cannot request one.

### R4: only the docs job that publishes can write to the repository

The job that installs tools and builds the site cannot write. The job that can write installs no third-party tool or package and publishes what was built. It refuses a build that holds anything but plain files and directories, or any `.git` entry, before it copies a file or runs git.

### R5: no workflow job holds a permission it does not use

Each job's token is read-only on contents unless the job writes, and no checkout leaves a credential on disk.

### R6: the docs deploy refuses a version that is not main or a release tag

A release tag is `v` followed by three dot-separated numbers. Anything else fails before a file is written. A manual run from a branch other than `main` publishes nothing.

### R7: the repository has no push hook and no task hook

### R8: the repository no longer offers the scrum or product-management plugin

The security plugin stays. No instruction in the repository names a removed plugin, skill or agent as something to use.

### R9: one command runs every check and fails when any check fails

`./entrypoint check` runs lint, format, types, the tests that need no real Sigstore, architecture validation, a build of the site, docs and architecture, a build of the wheel with a smoke test of it installed outside the source tree, the workflow pin check (R10), and any check the repository has gained by then.

### R10: the check fails when a workflow uses an action that is not pinned

This covers the actions that a local action uses in turn. A `uses` entry that the check cannot read is a failure.

### R11: CI runs its checks only through that command

A pull request that breaks any check in R9 fails CI.

## Design

### Decisions taken for the owner

The owner can override any of these.

1. The scrum and product-management plugins are removed and the security plugin is kept.
2. Both hooks are removed, not repaired. The push hook matches command text, so it is easy to step around, and it runs a script from whatever branch is checked out. CI runs the same checks.
3. Tool versions follow the owner's standards where those name one.

### Pins

`.github/workflows/ci.yml`, `.github/workflows/e2e.yml` and `.github/workflows/pages.yml` move to commit SHAs with the tag in a comment, as `.github/workflows/publish.yml` already does. `ubuntu-latest` becomes a versioned label. `setup-uv` is given an exact uv version, and an exact Python patch release is recorded in `.python-version` (new).

Python dependencies are installed from `uv.lock` with `uv sync --locked`, and every later `uv run` in a workflow or check is locked too. The build backend in `pyproject.toml` is pinned to an exact version, and `[tool.uv] build-constraint-dependencies` pins the build requirements of every dependency that is built from source, such as the pypeeker git dependency that owner-standards adds. Every `setup-uv` step sets `require-checksums: "true"`.

`scripts/smoke-wheel` (new) installs the locked runtime dependencies and a built wheel outside the source tree and imports the app modules. `publish.yml` uploads `dist/` straight after `uv build` and runs the script in a separate job on the downloaded copy, so no dependency code runs between building the package and uploading it, and `publish` needs both jobs. `./entrypoint check` runs the same script.

LikeC4 is declared with an exact version in `package.json` (new) with `package-lock.json` (new), installed with `npm ci --ignore-scripts`, and `architecture/Makefile` calls only the installed copy. Node is pinned to an exact 24 release, which current LikeC4 needs.

### Tokens and write access

Every workflow starts from `contents: read`, and every checkout sets `persist-credentials: false`.

`pages.yml` becomes two jobs. `build` runs `make build` and uploads `_build`. `deploy` has `contents: write`, checks out the repository, downloads `_build`, runs `scripts/deploy-pages` and pushes, passing the token only to the push step. `scripts/deploy-pages` validates the version (R6) and the build directory (R4) and hands the version to its Python snippet as an argument, not as source text. `deploy` runs only for a release or a run on `main`.

`e2e.yml` becomes two jobs. `sign` has `id-token: write` and runs only the tests marked as signing: the CLI sign test and the round trip that creates the shared fixture. It uploads the fixture cache under `tests/e2e/.cache/`, a hidden directory the upload step has to be told to include. The cache holds only public material. `verify` has no token, downloads the cache and runs the rest. In that job `tests/e2e/conftest.py` fails instead of signing when the cache is missing; the decision is a function of its own, tested without signing. `sign`, and the jobs of `publish.yml`, set `enable-cache: false` on `setup-uv`, so no cache written by another job reaches them.

### Hooks and plugins

Delete `.claude/hooks/pre-push-checks.sh` and `.claude/settings.json`, which holds nothing but that hook. Delete `plugins/scrum/` (with the task hooks) and `plugins/product-management/`, drop both from `.claude-plugin/marketplace.json`, and replace the roster entry and the scrum cycle in `CLAUDE.md` with a pointer to asdlc. The records under `docs/cycles/` are history and stay.

### One command

`./entrypoint` follows the repository-architecture entrypoint contract. If the owner-standards work has already added it, only the missing checks are added to `check`; otherwise it is created from that contract's template. `Makefile` stays for building and deploying. The pin check reads each `uses:` line in `.github/workflows/` and in the local actions they name, fails on any form of `uses` it cannot read, and needs no network. `./entrypoint test` never sets `SKILLSIGN_E2E`, so no test signs unless the caller asks. `ci.yml` installs the pinned tools and calls `./entrypoint check`, with no checks listed of its own.

### Proof

The pin check gets tests with a tagged action, a pinned one, a local action and a form it cannot read. The version and build directory checks in `deploy-pages` are tested with good and bad input, and the cache-only guard without signing. `./entrypoint check` passing in CI on the pull request shows CI and the docs build work. Nothing is published or signed to prove this work.

## How each constraint in the intent is met

| Constraint | Met by |
|---|---|
| CI, docs deployment and end-to-end tests keep working. | CI runs the one command (R9, R11); the docs build runs in that command, and publishing keeps the same script (R4); every end-to-end test still runs, split by whether it signs (R3). The live deploy and end-to-end run can only be seen after merge; see C4. |

## Open questions from intent

### Q1: Should the in-repo scrum and product-management plugins be removed, now that asdlc carries the work loop?
- answer: answered

Yes, both are removed and the security plugin stays (R8). Decided for the owner, who can override it.

## Areas of concern

### C1: GitHub grants tokens per job, not per step
- owner: Bruk Habtu

The intent asks that only the step needing a token or write access has it. GitHub Actions cannot do that: every step in a job with `id-token: write` can request a token, and every action in a job with `contents: write` can read the repository token. R3 and R4 come as close as the platform allows, with a job for each. All the code the signing job runs can request the token, not only its setup steps: the dev dependencies, pytest, the tests and SkillSign itself. The setup steps in the publishing jobs hold their access too. The proposal is to accept that, with that code pinned (R1, R2).

### C2: the publishing job trusts what the build job made
- owner: Bruk Habtu

A compromised but pinned build dependency could still change the published pages, including the install instructions. It could not use the publishing job to write anything else to the repository: that job refuses links, special files and `.git` entries before it runs git over the build (R4). The proposal is to accept the rest.

### C3: an unprotected main and mutable releases get round all of this
- owner: Bruk Habtu

`main` has no branch protection, so anyone who can push can change the workflows and pins, and no check stops them. Release tags and assets can be replaced, and the `pypi` environment that `publish.yml` names does not exist yet. GitHub creates a missing environment with no protection rules when a job names it. The review also found the `skillsign` name unregistered on PyPI, so anyone can claim it until the owner does. These are repository and PyPI settings, which this work does not change. The proposal is that the owner protects `main` with CI required, protects `v*` tags, turns on immutable releases and the require-SHA-pinning setting for actions, and, before the first release, creates the `pypi` environment with a required reviewer and a `v*` tag rule and only then configures a PyPI trusted publisher that names that environment.

### C4: the deploy and the end-to-end run cannot be tried before merge
- owner: Bruk Habtu

One publishes the site and the other signs against real Sigstore. A mistake in either workflow shows on the first run after merge. The E2E Tests workflow is also disabled now. The proposal is that, once the job split and the pins are on `main`, the owner enables the E2E Tests workflow and then dispatches it, starts Deploy Pages by hand once, and reports a failure as a fix.

### C5: pinned versions go stale
- owner: Bruk Habtu

Pins stop silent updates, including security fixes. The intent does not ask for an update routine. The proposal is to add Dependabot version updates for actions, uv and npm as later work.

### C6: removing the push hook leaves no check before a push
- owner: Bruk Habtu

With `main` unprotected, a direct push lands before CI has run. C3's branch protection closes this. Deleting `.claude/settings.json` also changes agent configuration, which a session's permissions may refuse; the owner would then delete it.

### C7: the signing job has no protected environment
- owner: Bruk Habtu

The review asked for the signing job to run in a protected environment, ideally in a throwaway organisation. This work only splits the jobs (R3), so anyone who can push can still give a workflow on a branch `id-token: write` and sign as this repository. A protected environment would not stop that, and it is a repository setting. The proposal is to accept the remainder for that reason, and not to treat the identity of `e2e.yml`, or any signer rule as wide as the whole `bruk-io` organisation, as trusted.
