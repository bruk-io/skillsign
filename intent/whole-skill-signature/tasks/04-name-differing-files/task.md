---
kind: task
step: 4
delivers: [R7]
depends: [03-sign-and-verify-directory]
size: 2
---
# Task: Name the files that differ

## What to build

This is step 4 of `intent/whole-skill-signature/plan.md`; `spec.md` beside it holds the requirements. It starts from a `main` that has the trusted-verification intent on it (`src/skillsign/files.py` and `src/skillsign/log_entry.py` exist).

A failed verification says which files differ (R7). It builds on step 3, where `src/skillsign/verify.py` compares the walk of `src/skillsign/skill_tree.py` with the sidecar's `files`.

In `src/skillsign/verify.py`, build the TAMPERED message from `compare_entries` (in `src/skillsign/digest.py`) and the refused entries: one `changed:`, `added:` or `removed:` line for every path, each passed through `escape_path`, with no truncation. A refused entry is `changed` if its path is in `files` and `added` otherwise, followed by its reason. A replaced entry is not also listed as removed. The same string is the `error` field of JSON output. Past a limit of R13 the walk has stopped, so the message names the limit instead.

In `src/skillsign/cli.py`, `inspect` shows the number of covered files, as `Files:` in text and `files` in JSON.

## Done when

- One run with a changed, an added and a removed file lists all three in the text output and in the JSON `error` (test in `tests/integration/test_cli.py`).
- A newline in a file name is printed escaped.
- A refused entry is listed once, as `changed` or `added`, with its reason.
- Past a limit, the message names the limit.
- `inspect` shows the count of covered files in text (`Files:`) and JSON (`files`).
- `uv run ruff check . && uv run ruff format --check . && uv run mypy src/ && uv run pytest tests/` passes.
