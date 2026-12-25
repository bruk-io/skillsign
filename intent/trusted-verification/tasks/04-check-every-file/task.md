---
kind: task
step: 4
delivers: [R10, R11, R12, R13, R14]
size: 3
---
# Task: Check every file named

## What to build

Step 4 of the plan. New `src/skillsign/files.py` with `expand_paths(args)` replaces `_expand_paths` in `src/skillsign/cli.py`, and `verify` turns its `SkillSignError` into exit 10. For each argument, in this order:

- an existing file is taken as it is named, even with `*?[` in it;
- an existing directory gives its direct `*.md` files (case ignored) and every file named `SKILL.md` below it, case ignored, hidden directories included, walked with `os.walk(followlinks=True)` skipping real paths already visited, and raising on `onerror`;
- anything else is a pattern, `**` recursive, matching hidden entries and ignoring case; a matched directory is expanded as a directory.

An argument that yields nothing raises, even when others match. Results keep a stable sorted order without duplicates. Text output of `verify` ends with the number of files checked; JSON output keeps its shape. Move the `_expand_paths` cases from `tests/unit/test_cli.py` to `tests/unit/test_files.py`; tests that use real directories are marked integration.

## Done when

- verify 'deploy[1]/SKILL.md' checks that file and not deploy1/SKILL.md.
- An argument that matches nothing exits 10 even when another argument matches.
- A directory argument checks nested, hidden, symlinked and differently-cased SKILL.md files; an unlistable or empty one exits 10.
- **/*.md finds .claude/skills/x/SKILL.MD.
- Text output states how many files were checked.
- ruff check, ruff format --check, mypy src/ and pytest tests/ pass.
