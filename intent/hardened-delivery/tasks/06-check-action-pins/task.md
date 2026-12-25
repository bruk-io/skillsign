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

- `pyproject.toml` and `uv.lock`: add `ruamel.yaml` to the `dev` group at an exact version, with `uv add --dev`.
- `scripts/check-pins` (new, bash): load the `repo-architecture:writing-the-entrypoint` skill and copy its `templates/scripts/example`, with its `templates/scripts/lib.sh` as `scripts/lib.sh` unless `main` already has one. It takes a workflow directory, `.github/workflows` by default, and runs `scripts/check_pins.py` on it with `uv run --locked`. It uses no network once the locked dependencies are installed.
- `scripts/check_pins.py` (new): reads each `*.yml` and `*.yaml` file with the parser, never by scanning lines, and checks every `uses` key it finds. Each must be written as `uses: value` on one line, bare or quoted with at most a trailing comment, and that value must be the one the parser read. So a value continued on the next line or starting there, a flow mapping and a quoted key all fail. A local `./` reference is followed, from the current directory: a folder's `action.yml` or `action.yaml`, or the workflow file it names, is checked the same way, and a missing one fails. A `docker://` reference needs `@sha256:` and 64 hex characters at its end, and anything else must end in `@` and exactly 40 hex characters. It fails closed on a file it cannot parse or that is not UTF-8, anything but one document holding a mapping or a list, an alias, a collection used as a key, a multi-line quoted string or flow collection, and a line break other than LF or CRLF. It prints `file:line` for each failure and exits 1. A directory with no workflow files is a failure.
- `tests/integration/test_check_pins.py` (new): run the script on temporary directories holding a tagged action, a branch, a short SHA, a pinned action, a quoted one, a ref with more than 40 characters after `@`, a local action that uses a tagged one, a missing local action, a flow mapping, a quoted key, a value continued on the next line and a file that does not parse.

Wiring it into one command and CI is the step 7 task.

The trusted-verification, whole-skill-signature and owner-standards work is built before this. Read the files as they are on `main` first; names below are those of today.

## Done when

- `scripts/check-pins` exits 0 and prints nothing on the repository's workflows.
- A tag, a branch or a short SHA after `@` exits 1 and prints `file:line`.
- An empty directory exits 1.
- A local action that uses an unpinned one, a missing local action and a `uses` the script cannot read each exit 1.
- A value continued on the next line, and a file that does not parse, each exit 1.
- `tests/integration/test_check_pins.py` passes.
- `shellcheck` reports nothing for `scripts/check-pins`.
