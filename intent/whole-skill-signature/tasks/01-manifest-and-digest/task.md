---
kind: task
step: 1
delivers: []
size: 3
---
# Task: Build the manifest bytes and the version 2 digest

## What to build

This is step 1 of `intent/whole-skill-signature/plan.md`; `spec.md` beside it holds the requirements. It starts from a `main` that has the trusted-verification intent on it (`src/skillsign/files.py` and `src/skillsign/log_entry.py` exist).

Groundwork for step 3, with no I/O. In `src/skillsign/digest.py`, beside `compute_digest`, add:

- a frozen dataclass `FileEntry(path: str, sha256: str, executable: bool)`, with `sha256` as 64 lowercase hex characters;
- `manifest_bytes(entries)`: the RFC 8785 JSON (`rfc8785.dumps`) of the list of `{path, sha256, executable}`, sorted by `path` in code point order;
- `compute_skill_digest(entries, skill_id, skill_version)`: SHA-256 of `b"skillsign:v2" + b"\x00" + manifest + b"\x00" + skill_id + b"\x00" + skill_version`, with the id and version validated and trimmed as `compute_digest` does;
- `compare_entries(signed, found)`: the paths that are changed (content or executable bit), added and removed;
- `is_valid_path(path)`: true for a relative `/` path that encodes as strict UTF-8, has no control character (Unicode category `Cc`) and has no empty, `.` or `..` segment;
- `escape_path(text)`: every character of Unicode category `Cc`, `Cf`, `Zl` or `Zp`, and every lone surrogate, written as a backslash escape. `is_valid_path` does not refuse `Cf`, `Zl` or `Zp`, since emoji names use U+200D.

Add the tests to `tests/unit/test_digest.py`. Leave `compute_digest` and `canonical.py` alone: step 3 removes them. Nothing calls the new functions yet.

## Done when

- `FileEntry`, `manifest_bytes`, `compute_skill_digest`, `compare_entries`, `is_valid_path` and `escape_path` are in `src/skillsign/digest.py` and do no I/O.
- A test in `tests/unit/test_digest.py` pins the exact signed bytes for a two-file list, one file executable, against a literal expected value.
- Tests show that entries are sorted by code point whatever order they are given in.
- Tests cover `compare_entries` for a changed hash, a changed executable bit, an added path and a removed path.
- Tests cover each way `is_valid_path` rejects a path, and `escape_path` on a control character, U+202E, U+2028 and a lone surrogate.
- `uv run ruff check . && uv run ruff format --check . && uv run mypy src/ && uv run pytest tests/` passes.
