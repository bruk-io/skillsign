---
kind: task
step: 6
delivers: [R6, R10]
depends: [01-clean-build, 03-text-pages]
size: 3
---
# Task: Fix the links and date the retrospective notes

## What to build

Step 6 of the plan. `docs/index.md` links to the diagrams as `../architecture/` and `docs/architecture.md` as `../../architecture/`, because MkDocs serves that page from `docs/architecture/`. At the top of each file in `docs/cycles/` add: "Dated record: this note describes the project at the time it was written." Change nothing else in those files, and leave them published (area of concern C1 of the spec; the owner may later decide otherwise).

Add a link check to `tests/integration/test_docs.py` (built by the step 3 task). For each HTML file under `_build/`, leaving out the LikeC4 app's own files, every relative `href`, `src` and `window.location.href` names a file or directory index that exists in `_build/`, and every link into `https://github.com/bruk-io/skillsign/blob/main/` or `https://skillsign.ai/latest/` names a path in the tree or the build. A root-absolute link under `/latest/` resolves from `_build/`. Check the links in `README.md` too: relative ones against the tree, and the two prefixes as above. Fix every broken link it finds. The check of built pages skips without `_build/`, and fails instead of skipping when `SKILLSIGN_DOCS_BUILT=1`.

In `entrypoint`, which the hardened-delivery work added, `check` runs this test file with that variable after its `make build`, so CI does on each pull request. Keep that work's pins. Check other external links by hand.

This intent is built after the other six, which move code, remove plugins and add commands. Start by reading what is on `main`; paths and names below are those of today, and where something has moved, change it where it now is. No file under `src/` changes.

## Done when

- With `_build/` built, the link check passes, and it fails when a relative link in a built page or in `README.md` is broken.
- With `SKILLSIGN_DOCS_BUILT=1` and no `_build/`, the check fails rather than skips.
- The pull request's CI run builds the site and runs the check.
- `head -5 docs/cycles/*.md` shows the dated-record line in every file, and the diff of those files adds nothing else.
- External links other than the two prefixes were checked by hand, as the pull request says.
