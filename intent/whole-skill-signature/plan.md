---
kind: plan
---
# Plan: A signature covers the whole skill

## Files that change

- src/skillsign/skill_tree.py (new)
- src/skillsign/digest.py
- src/skillsign/canonical.py
- src/skillsign/signing.py
- src/skillsign/sidecar.py
- src/skillsign/verify.py
- src/skillsign/errors.py
- src/skillsign/files.py
- src/skillsign/cli.py
- tests/conftest.py
- tests/unit/test_digest.py
- tests/unit/test_canonical.py
- tests/unit/test_skill_tree.py (new)
- tests/unit/test_sidecar.py
- tests/unit/test_verify.py
- tests/unit/test_cli.py
- tests/unit/test_files.py
- tests/unit/test_helpers.py
- tests/integration/conftest.py
- tests/integration/test_skill_tree.py (new)
- tests/integration/test_signing.py
- tests/integration/test_verify.py
- tests/integration/test_cli.py
- tests/integration/test_integration.py
- tests/e2e/conftest.py
- tests/e2e/test_cli_e2e.py
- tests/e2e/test_sigstore_flow.py
- docs/spec.md
- README.md

This plan starts from the code that the trusted-verification intent leaves behind, including `src/skillsign/files.py` and `src/skillsign/log_entry.py`. Start no step until that work is on `main`. Every step ends with `uv run ruff check . && uv run ruff format --check . && uv run mypy src/ && uv run pytest tests/` passing.

## Order of work

### Step 1: build the manifest bytes and the version 2 digest

Groundwork for step 3, with no I/O. In `src/skillsign/digest.py`, beside `compute_digest`, add:

- a frozen dataclass `FileEntry(path: str, sha256: str, executable: bool)`, with `sha256` as 64 lowercase hex characters;
- `manifest_bytes(entries)`: the RFC 8785 JSON (`rfc8785.dumps`) of the list of `{path, sha256, executable}`, sorted by `path` in code point order;
- `compute_skill_digest(entries, skill_id, skill_version)`: SHA-256 of `b"skillsign:v2" + b"\x00" + manifest + b"\x00" + skill_id + b"\x00" + skill_version`, with the id and version validated as `compute_digest` does;
- `compare_entries(signed, found)`: the paths that are changed (content or executable bit), added and removed;
- `is_valid_path(path)`: true for a relative `/` path that encodes as strict UTF-8, has no control character (Unicode category `Cc`) and has no empty, `.` or `..` segment;
- `escape_path(path)`: control characters and lone surrogates written as backslash escapes.

Tests in `tests/unit/test_digest.py`, including one that pins the exact signed bytes for a two-file list.

### Step 2: walk a skill directory

Groundwork for step 3. New `src/skillsign/skill_tree.py`, the only code that walks a skill directory.

- `find_skill_name(names, requested)`: pure. Return the name on disk that `requested` refers to: the exact name if present, else the only one equal to it after `casefold()`. It also reports how many names casefold to `skill.md`, for step 3.
- `read_skill_tree(skill_file)`: walk `skill_file.parent` (which may itself be a link) with `os.scandir` and an explicit stack, never following a link below it. Leave out exactly one entry, the root's `<name on disk>.skillsign`. Return the `FileEntry` list and the refused entries, each with its relative path and reason: a symbolic link of any kind, a FIFO, socket or device, or a path that `is_valid_path` rejects. A sidecar that is there but is not a regular file is refused too.
- Open each file with `O_NOFOLLOW | O_NONBLOCK`, check with `fstat` that it is still a regular file, and hash it in chunks. `executable` is `st_mode & 0o111 != 0`.
- Limits, as module constants: 1,000 covered files and 50 MiB of covered content. Count bytes as they are read, so a file that grows is caught, and stop at the first limit passed with a result that names it.
- A directory or file that cannot be read raises `SkillSignError` with exit `10`.

Tests: the pure parts (name lookup, classification of a `stat` mode, invalid names) in `tests/unit/test_skill_tree.py`. The walk, over real temporary directories, in `tests/integration/test_skill_tree.py`.

### Step 3: sign and verify the whole directory, with sidecar version 2
- delivers: R1, R2, R3, R4, R5, R6, R8, R9, R10, R11, R13

One step, because a signer and a verifier that disagree on the format cannot pass the tests.

`src/skillsign/signing.py`: `sign_skill` first refuses (exit `10`) a `skill_file` whose name does not casefold to `skill.md`, and a directory with two such names. It then calls `read_skill_tree`, before it reads `skillsign.yaml` or asks for a token, and exits `10` on a refused entry or a limit. It signs `compute_skill_digest`. `_SIDECAR_VERSION` becomes 2 and `_assemble_sidecar` adds `files`. Check for an existing sidecar with `os.lstat`.

`src/skillsign/sidecar.py`:

- The size limit becomes 512 KiB. Read at most one byte more than that, and raise a new `SidecarTooLargeError` (in `src/skillsign/errors.py`) past it. Raise the same, without parsing, when the text has more than 1,000 lines that start `- path:`.
- Parse first without a schema and look only at `version`. A `1` raises `MalformedSidecarError` with a message naming `skillsign sign --force`, whatever other fields it has. Any other value than `2` is an unknown version. Only then validate against the schema, which gains a required `files` sequence of `{path, sha256, executable}`, with `executable` being `true` or `false`. Reject a path that `is_valid_path` rejects, a repeated path and a bad hash.
- Catch any exception from the YAML load as `MalformedSidecarError`: `strictyaml` raises `AttributeError` on a raw U+FFFE.
- `_build_yaml` writes `files` in block style with each `path` as a double-quoted scalar: `json.dumps(path, ensure_ascii=False)`, then U+2028, U+2029, U+FEFF, U+FFFE and U+FFFF replaced by `\uXXXX`. Do not use `ensure_ascii=True`, which corrupts characters above U+FFFF. `write_sidecar` raises exit `10`, writing nothing, when the result is over 512 KiB.

`src/skillsign/verify.py`: `verify_skill` looks for the sidecar with `os.lstat`, so a dangling link is not UNSIGNED. A sidecar that is not a regular file is TAMPERED and is not opened. `SidecarTooLargeError` is TAMPERED. After parsing, a `skill_file` whose name is not `SKILL.md` (casefold) is MALFORMED_SIDECAR. Then call `read_skill_tree`: a refused entry or a limit is TAMPERED, and so is any difference from `files`. `_verify_parsed_inputs` takes the entries found on disk in place of `canonical_bytes`, and compares `compute_skill_digest` of them with `digest`. The signature, SET, chain, identity, strict and owner-path steps do not change. Delete the call to `canonicalize`.

Delete `src/skillsign/canonical.py`, `tests/unit/test_canonical.py` and `compute_digest` with its tests.

Test support: `make_signed_sidecar` in `tests/conftest.py` signs a list of entries, and `write_sidecar_yaml` writes `files`. Tests that sign `a.md`, `b.md` and the like give each its own directory with a `SKILL.md`. In `tests/e2e/conftest.py`, `setup_signed_copy` also writes `skillsign.yaml`, which is now covered, and `_load_cached` drops a cached version 1 sidecar. Update the other `tests/e2e/` files to match.

### Step 4: name the files that differ
- delivers: R7

In `src/skillsign/verify.py`, build the TAMPERED message from `compare_entries` and the refused entries: one `changed:`, `added:` or `removed:` line for every path, each passed through `escape_path`, with no truncation. A refused entry is `changed` if its path is in `files` and `added` otherwise, followed by its reason. A replaced entry is not also listed as removed. The same string is the `error` field of JSON output. Past a limit of R13 the walk has stopped, so the message names the limit instead. In `src/skillsign/cli.py`, `inspect` shows the number of covered files, as `Files:` in text and `files` in JSON.

### Step 5: a directory with a SKILL.md is one skill
- delivers: R12

In `_skill_files` in `src/skillsign/files.py`, yield the other direct `*.md` files only when no direct name of that directory casefolds to `skill.md`. Every `SKILL.md` below is still yielded, and the exit `10` for a directory that cannot be listed or yields nothing stays. A directory matched by a pattern goes through the same function. Update the `verify` docstring in `src/skillsign/cli.py`, which is its help text. Tests in `tests/unit/test_files.py` and `tests/integration/test_cli.py`.

### Step 6: describe what is covered
- delivers: R14

In `docs/spec.md`, change sections 2, 3, 5, 6, 7, 8, 9, 11 and 14: what is covered and the one exception, the limits, refused entries, the exact signed bytes of step 1 (with code point order), sidecar version 2 and the version 1 message. Remove the canonical form and `--emit-canonical`'s reference to it, describing that unbuilt flag as outputting the verified `SKILL.md` bytes. Add the six decisions of the spec to section 13 as ones the owner can override. Under section 11, state what C2 and C3 mean for authors: keep a skill in a subdirectory of its repository, and set `* -text` in `.gitattributes` so line endings are not converted. Say that a nested skill is signed before the outer one. In `docs/spec.md` and `README.md`, examples that verify by pattern match `SKILL.md`. In `README.md`, also drop `canonical.py` from the project structure, add `skill_tree.py`, and say that the whole directory is signed.

## Risks

Step 3 is the riskiest: it replaces what is signed, so a fault in the walk or the manifest either accepts a changed skill or rejects every genuine one. The pinned-bytes test and the round-trip cases below are the guard.

- **Slow parsing.** `strictyaml` took about 9 seconds to load a 1,000-entry file list on the owner's Mac. A skill near the limit is slow to verify, and the line count in step 3 bounds what a crafted sidecar can cost. If this is too slow, a faster parser with the same restrictions is a separate piece of work.
- **File names.** A name the writer quotes wrongly makes an honest skill fail. Step 3 tests round trips of awkward names.
- **Limits.** 1,000 long paths can pass 512 KiB, so `sign` can refuse a skill that is within the other two limits (R13 allows this).
- **Signing again** (C1, C4): every version 1 sidecar stops verifying, and a later move to a Sigstore bundle would repeat that.
- **Honest copies that fail** (C2, C3): `.git`, `.DS_Store`, `__pycache__`, line ending conversion, a lost executable bit and rewritten file names all give TAMPERED.
- **Change after checking** (C5): a file, or a directory on its path, can be swapped after it is read. This stays as specification section 11 states it.
- **Not run.** The end-to-end tests sign against real Sigstore and are only updated.
- **Other documents.** `docs/index.md`, `site/` and `architecture/` still speak of the canonical form. They are left to the truthful-docs intent.

## Proof

- R1: `tests/integration/test_skill_tree.py`: hidden files, nested files and another skill's sidecar are listed, and only the root's own sidecar is left out. Empty directories are not.
- R2: `tests/integration/test_verify.py`: a changed byte in `SKILL.md` and in a script, a CRLF conversion and added trailing space each give TAMPERED, exit 1.
- R3, R4: `tests/integration/test_verify.py`: an added, a removed and a renamed file each give TAMPERED.
- R5: `tests/integration/test_verify.py`: setting and clearing an execute bit gives TAMPERED.
- R6: `tests/integration/test_signing.py` and `test_verify.py`: links to a file, a directory and nothing, a FIFO and a socket each make `sign` exit 10 with no sidecar and `verify` report TAMPERED, without blocking. A skill reached through a linked directory verifies. A device is covered by the mode test in `tests/unit/test_skill_tree.py`.
- R7: `tests/integration/test_cli.py`: one run with a changed, an added and a removed file lists all three in text and in the JSON `error`, and a newline in a name is printed escaped.
- R8: `tests/integration/test_verify.py`: altering a file and editing `files`, with and without `digest`, gives TAMPERED, as does editing `skill_id` or `skill_version`.
- R9: `tests/integration/test_signing.py`: `sign` on `other.md` exits 10. Two names that match are tested on `find_skill_name` in `tests/unit/test_skill_tree.py`, because macOS cannot hold both. `tests/integration/test_verify.py`: a version 2 sidecar beside `other.md` is MALFORMED_SIDECAR, and `skill.md` in lower case works.
- R10: `tests/unit/test_sidecar.py`: the written sidecar has `version: 2`, `rekor_log_index` and `files`, and every awkward name (quotes, `: `, `#`, leading and trailing spaces, U+2028, U+FFFE, an emoji) reads back unchanged.
- R11: `tests/integration/test_cli.py`: a version 1 sidecar with and without `rekor_log_index` fails `verify` and `inspect` with exit 1 and a message naming `skillsign sign --force`.
- R12: `tests/unit/test_files.py` and `tests/integration/test_cli.py`: each case named in the requirement.
- R13: `tests/integration/test_skill_tree.py`, with the limits lowered: each of the three limits makes `sign` exit 10 and write nothing and `verify` report TAMPERED. One test counts the bytes read to show it stops at the limit.
- R14: read `docs/spec.md` against R1 to R13 and the six decisions, and recompute the pinned digest of `tests/unit/test_digest.py` from its text.
