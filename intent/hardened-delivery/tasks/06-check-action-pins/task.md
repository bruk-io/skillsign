---
kind: task
step: 6
delivers: [R10]
depends: [02-pin-workflows]
size: 3
---
# Task: Check that actions stay pinned

## What to build

Step 6 of the plan; requirement R10.

- `scripts/check-pins` (new, bash): load the `repo-architecture:writing-the-entrypoint` skill and copy its `templates/scripts/example`, with its `templates/scripts/lib.sh` as `scripts/lib.sh` unless `main` already has one. It takes a workflow directory, `.github/workflows` by default, and reads every `uses:` line in its `*.yml` and `*.yaml` files. A local `./` reference is followed, from the current directory: a folder's `action.yml` or `action.yaml`, or the workflow file it names, is checked the same way, and a missing one fails. A `docker://` reference needs `@sha256:` and 64 hex characters at its end, and anything else must end in `@` and exactly 40 hex characters. Quotes and trailing comments are handled. A line outside a comment that has a `uses` key in any other form, such as a flow mapping, a quoted key or a value on the next line, fails. It prints `file:line` for each failure and exits 1. A directory with no workflow files is a failure. It uses no network.
- `tests/integration/test_check_pins.py` (new): run the script on temporary directories holding a tagged action, a branch, a short SHA, a pinned action, a quoted one, a ref with more than 40 characters after `@`, a local action that uses a tagged one, a missing local action, a flow mapping and a quoted key.

Wiring it into one command and CI is the step 7 task.

The trusted-verification, whole-skill-signature and owner-standards work is built before this. Read the files as they are on `main` first; names below are those of today.

## Done when

- `scripts/check-pins` exits 0 and prints nothing on the repository's workflows.
- A tag, a branch or a short SHA after `@` exits 1 and prints `file:line`.
- An empty directory exits 1.
- A local action that uses an unpinned one, a missing local action and a `uses` the script cannot read each exit 1.
- `tests/integration/test_check_pins.py` passes.
- `shellcheck` reports nothing for `scripts/check-pins`.
