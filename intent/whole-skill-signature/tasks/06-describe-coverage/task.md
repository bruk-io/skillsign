---
kind: task
step: 6
delivers: [R14]
depends: [03-sign-and-verify-directory, 04-name-differing-files, 05-directory-is-one-skill]
size: 3
---
# Task: Describe what a signature covers

## What to build

This is step 6 of `intent/whole-skill-signature/plan.md`; `spec.md` beside it holds the requirements. It starts from a `main` that has the trusted-verification intent on it (`src/skillsign/files.py` and `src/skillsign/log_entry.py` exist).

The specification and README describe what a signature covers (R14). Write from the built code and `intent/whole-skill-signature/spec.md`.

In `docs/spec.md`, change sections 2, 3, 4.1, 5, 6, 7, 8, 9, 11, 12 (M12), 14 and Appendix B:

- what is covered and the one exception (the skill's own `SKILL.md.skillsign`), the limits and refused entries (R1 to R13 and R15 to R19);
- the exact signed bytes: `"skillsign:v2" \x00 manifest \x00 skill_id \x00 skill_version`, SHA-256, where `manifest` is the RFC 8785 JSON of the `{path, sha256, executable}` list sorted by `path` in code point order;
- sidecar version 2 and the version 1 message naming `skillsign sign --force`;
- remove the canonical form and `--emit-canonical`'s reference to it, describing that unbuilt flag as outputting the verified `SKILL.md` bytes.

Add to section 13, as ones the owner can override, the nine decisions under "Decisions taken for the owner" in the spec. Under section 11, state what concerns C2 and C3 mean for authors: keep a skill in a subdirectory of its repository, and set `* -text` in `.gitattributes` so line endings are not converted. Say that a nested skill is signed before the outer one, that a sidecar's names and hashes are public (C6), that a sidecar must be exactly as written, which characters are escaped, how an `ERROR` result ranks, that a loose `*.md` file is reported on purpose, and that signing uses Rekor version 1.

In `docs/spec.md` and `README.md`, examples that verify by pattern match `SKILL.md`. In `README.md`, also drop `canonical.py` from the project structure, add `skill_tree.py`, and say that the whole directory is signed.

`docs/index.md`, `site/` and `architecture/` are left to the truthful-docs intent.

## Done when

- `docs/spec.md` states R1 to R13 and R15 to R19, and nothing in it still says that only `SKILL.md`, in a canonical form, is signed.
- The pinned digest in `tests/unit/test_digest.py` can be recomputed from the text of `docs/spec.md` alone.
- Section 13 records the nine decisions as ones the owner can override.
- Section 11 gives authors the subdirectory and `.gitattributes` advice, and the document says a nested skill is signed first.
- No pattern example in `docs/spec.md` or `README.md` matches files other than `SKILL.md`.
- `README.md` lists `skill_tree.py`, not `canonical.py`, and says the whole directory is signed.
- `uv run ruff check . && uv run ruff format --check . && uv run mypy src/ && uv run pytest tests/` passes.
