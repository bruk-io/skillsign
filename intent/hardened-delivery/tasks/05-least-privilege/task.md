---
kind: task
step: 5
delivers: [R5]
depends: [03-split-e2e-signing, 04-split-pages-deploy]
size: 1
---
# Task: Take away the permissions no job uses

## What to build

Step 5 of the plan; requirement R5. In every file under `.github/workflows/`:

- Each workflow starts from `permissions: contents: read`.
- Every `actions/checkout` sets `persist-credentials: false`.
- Only the `deploy` job of `pages.yml` has `contents: write`. The `publish` job of `publish.yml` keeps `id-token: write` alone. The `sign` job of `e2e.yml` keeps `contents: read` with `id-token: write`.

Much of this arrives with the step 3 and step 4 tasks; this one finishes the rest and checks all four files. The `deploy` job pushes with a token given to its push step, so it does not need the checkout's saved credential.

The trusted-verification, whole-skill-signature and owner-standards work is built before this. Read the files as they are on `main` first; names below are those of today.

## Done when

- Every workflow has top-level `contents: read`.
- Every `actions/checkout` step has `persist-credentials: false`.
- No job holds a write or `id-token` permission other than `deploy` (`contents: write`), `sign` and `publish` (`id-token: write`).
- The pull request's CI run passes.
