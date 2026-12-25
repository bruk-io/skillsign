---
kind: task
step: 2
delivers: []
depends: [01-manifest-and-digest]
size: 5
---
# Task: Walk a skill directory

## What to build

This is step 2 of `intent/whole-skill-signature/plan.md`; `spec.md` beside it holds the requirements. It starts from a `main` that has the trusted-verification intent on it (`src/skillsign/files.py` and `src/skillsign/log_entry.py` exist).

Groundwork for step 3. It is a 5 because several things interact: walking without following links, special files that must not block, files that change while read, and limits, all over a real filesystem. It is not split: the pure helpers have no use apart from the walk, and both are one new module.

Add `src/skillsign/skill_tree.py`, which is to be the only code that walks a skill directory. It uses `FileEntry` and `is_valid_path` from `src/skillsign/digest.py`.

- `find_skill_name(names, requested)`: pure. Return the name on disk that `requested` refers to: the exact name if present, else the only one equal to it after `casefold()`. It also reports how many names casefold to `skill.md`, which step 3 uses to refuse a directory with two.
- `find_sidecar(skill_file)`: the path of the skill's sidecar, which is the one entry of `skill_file.parent` that casefolds to the on-disk skill name plus `.skillsign`, or `<on-disk skill name>.skillsign` when there is none. It reports two or more matches, which only a case-sensitive filesystem can hold.
- `read_skill_tree(skill_file)`: walk `skill_file.parent` (which may itself be a link) with `os.scandir` and an explicit stack, never following a link below it. Cover every file at any depth, hidden ones included; there is no ignore list, and empty directories are not files. Leave out exactly one entry, the root's sidecar as `find_sidecar` gives it. Return the `FileEntry` list, with `/`-separated paths relative to the root, and the refused entries, each with its relative path and reason: a symbolic link of any kind, a FIFO, socket or device, or a path that `is_valid_path` rejects. A sidecar that is there but is not a regular file is refused too, and so are two entries that both match the sidecar's name.
- Open each file with `O_NOFOLLOW | O_NONBLOCK`, check with `fstat` that it is still a regular file, and hash it in chunks. `executable` is `st_mode & 0o111 != 0`.
- Limits, as module constants: 1,000 covered files, 50 MiB of covered content, 10,000 entries seen of every kind (empty directories and refused entries included) and 64 directories of depth below the root. Count bytes as they are read, so a file that grows is caught, and stop at the first limit passed with a result that names it. (The 512 KiB sidecar limit belongs to step 3.)
- A directory or file that cannot be read raises `SkillSignError` with exit `10`.

Tests: the pure parts (name lookup, classification of a `stat` mode, invalid names) in `tests/unit/test_skill_tree.py` (new). The walk, over real temporary directories, in `tests/integration/test_skill_tree.py` (new). Nothing calls the module yet.

## Done when

- `src/skillsign/skill_tree.py` has `find_skill_name`, `find_sidecar` and `read_skill_tree` as described.
- Tests show hidden files, nested files and another skill's sidecar are listed, only the root's own sidecar is left out, and empty directories are not listed.
- Tests show links to a file, to a directory and to nothing, a FIFO and a socket are each refused without the walk blocking; a device is covered by the `stat` mode test.
- A test shows a sidecar whose name differs only in case is left out of the entries.
- A test shows a skill reached through a linked directory is walked.
- Tests with the limits lowered show each of the four limits stops the walk and is named, with many empty directories and many links among them, and one counts the bytes read to show it stops at the limit.
- A test shows an unreadable file or directory raises with exit `10`.
- `find_skill_name` is tested with two names that both match, as a unit test, because macOS cannot hold both.
- `uv run ruff check . && uv run ruff format --check . && uv run mypy src/ && uv run pytest tests/` passes.
