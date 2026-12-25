---
kind: task
step: 5
delivers: [R12]
depends: [03-sign-and-verify-directory]
size: 2
---
# Task: Treat a directory with a SKILL.md as one skill

## What to build

This is step 5 of `intent/whole-skill-signature/plan.md`; `spec.md` beside it holds the requirements. It starts from a `main` that has the trusted-verification intent on it (`src/skillsign/files.py` and `src/skillsign/log_entry.py` exist).

A directory argument to `verify` treats a directory with a `SKILL.md` as one skill (R12, which replaces trusted-verification.R12). It builds on task 03 and must not reach `main` before it: until the signature covers sibling files, skipping them would turn an unsigned `reference.md` from exit `2` into exit `0`. A loose `*.md` file in a directory with no `SKILL.md` is still checked although it cannot be signed; that is deliberate (R12).

In `_skill_files` in `src/skillsign/files.py`, yield the other direct `*.md` files of the named directory only when no direct name of that directory casefolds to `skill.md`. Every `SKILL.md` at any depth is still yielded, including in hidden and symlinked directories, and the exit `10` for a directory that cannot be listed or yields nothing stays. A directory matched by a pattern goes through the same function. Update the docstring of `expand_paths` and the `verify` docstring in `src/skillsign/cli.py`, which is its help text. Tests go in `tests/unit/test_files.py` and `tests/integration/test_cli.py`.

## Done when

- A directory holding a `SKILL.md` and other `*.md` files checks only the `SKILL.md` files.
- A signed skill with an altered sibling `.md`, checked through its directory, fails.
- A directory with no `SKILL.md` of its own still checks its direct `*.md` files and every `SKILL.md` below it.
- A lower-case `skill.md` counts as a `SKILL.md`, and nested ones in hidden and symlinked directories are still checked.
- A directory that cannot be listed, or that yields nothing to check, exits `10`.
- A directory matched by a pattern behaves the same way.
- `verify --help` describes the rule.
- `uv run ruff check . && uv run ruff format --check . && uv run mypy src/ && uv run pytest tests/` passes.
