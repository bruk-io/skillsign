---
kind: task
step: 1
delivers: [R11, R6]
size: 2
---
# Task: Build everything from a clean checkout with diagrams that work under any path

## What to build

Step 1 of the plan. The hardened-delivery work, built earlier, already runs `mkdocs` with `uv run --locked --group docs` and has `architecture/Makefile` call the pinned `../node_modules/.bin/likec4`, which `./entrypoint setup` installs. Change neither.

In `architecture/Makefile`, build with `--base ./ --use-hash-history` instead of `--base "$(BASE_URL)"`. In the root `Makefile`, drop `BASE_PREFIX` and the `BASE_URL` it passes down, and check that no workflow or script still passes either. Today the base names one version (`/main/architecture/`), so the copy under `latest/` points back into another directory; a relative base makes one build right under every path. Keep the pinned LikeC4 call.

This intent is built after the other six, which move code, remove plugins and add commands. Start by reading what is on `main`; paths and names below are those of today, and where something has moved, change it where it now is. No file under `src/` changes.

## Done when

- From a fresh clone, `./entrypoint setup` and then `make build` both exit 0.
- The diagrams built into `_build/architecture/` load their assets and open a view when served from two different sub-paths, without rebuilding.
- No Makefile, script or workflow refers to `BASE_PREFIX` or `BASE_URL`.
