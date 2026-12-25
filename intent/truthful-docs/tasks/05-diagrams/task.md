---
kind: task
step: 5
delivers: [R1, R2]
depends: [03-text-pages]
size: 5
---
# Task: Correct the diagrams

## What to build

Step 5 of the plan. In the models and views under `architecture/` (`models/skillsign/context.likec4`, `models/skillsign/containers/cli/container.likec4` and `components.likec4`, `views/components/cli.likec4`, and the files in `views/dynamic/`), match the code. What is built loses "Phase 2, not yet implemented"; what is not built says "planned"; component names, notes and flow steps follow the modules then in `src/skillsign/` (the directory signature, sidecar version 2, the SET check and the required signer replace the current text). Every `Runs: skillsign ...` string gets a command that parses, and each `verify` among them names its trust (`--policy`, `--signer-org`, or `--signer` with `--signer-issuer`). Keep the view ids `signingFlow` and `verificationFlow`, which `site/how-it-works.html` uses.

Then correct the counts of components and flows in `docs/architecture.md`, run `make -C architecture validate`, and rebuild the vendored viewer that no Makefile regenerates, with the pinned LikeC4. Run `npm ci --ignore-scripts`, then:

`cd architecture && ../node_modules/.bin/likec4 gen webcomponent -w likec4 -o ../site/vendor/likec4/likec4-views.js`

This is a size 5: many files, checked mostly by reading, plus a large generated file that a different LikeC4 version would change widely. It is not split because the vendored viewer and the counts can only be produced once all the model and view changes are in.

This intent is built after the other six, which move code, remove plugins and add commands. Start by reading what is on `main`; paths and names below are those of today, and where something has moved, change it where it now is. No file under `src/` changes.

## Done when

- `make -C architecture validate` exits 0.
- `uv run pytest tests/integration/test_docs.py` passes with the `Runs:` strings included.
- No model or view calls a built feature unimplemented, and each unbuilt one says "planned".
- Each component and flow step names something that exists in `src/skillsign/` or is marked "planned".
- The component and flow counts in `docs/architecture.md` match the model.
- `site/vendor/likec4/likec4-views.js` was regenerated with the pinned LikeC4, and `site/how-it-works.html` shows both flows.
