---
kind: task
step: 3
delivers: [R1, R2, R3, R4, R5, R6, R8, R9, R10, R11, R13]
depends: [01-manifest-and-digest, 02-walk-skill-directory]
size: 8
---
# Task: Sign and verify the whole directory with sidecar version 2

## What to build

This is step 3 of `intent/whole-skill-signature/plan.md`; `spec.md` beside it holds the requirements. It starts from a `main` that has the trusted-verification intent on it (`src/skillsign/files.py` and `src/skillsign/log_entry.py` exist).

Replace what is signed: the whole skill directory, with sidecar version 2. It is an 8 because it changes the signer, the sidecar reader and writer and the verifier together, replaces the signed bytes, and moves most of the existing tests. It cannot be split: a signer and a verifier that disagree on the format cannot pass the tests. The first commit is a plan of its own, started with `asdlc plan new whole-skill-signature/03-sign-and-verify-directory`. The risk it talks through: a fault in the walk, the manifest or the writer's quoting either accepts a changed skill or rejects every genuine one.

It uses `compute_skill_digest`, `FileEntry`, `compare_entries` and `is_valid_path` from `src/skillsign/digest.py`, and `read_skill_tree` and `find_skill_name` from `src/skillsign/skill_tree.py`.

`src/skillsign/signing.py`: `sign_skill` first refuses (exit `10`) a `skill_file` whose name does not casefold to `skill.md`, and a directory with two such names. It then calls `read_skill_tree`, before it reads `skillsign.yaml` or asks for a token, and exits `10` on a refused entry or a limit. It signs `compute_skill_digest`. `_SIDECAR_VERSION` becomes 2 and `_assemble_sidecar` adds `files`. Check for an existing sidecar with `os.lstat`.

`src/skillsign/sidecar.py`:

- The size limit becomes 512 KiB. Read at most one byte more than that, and raise a new `SidecarTooLargeError` (in `src/skillsign/errors.py`) past it. Raise the same, without parsing, when the text has more than 1,000 lines that start `- path:`.
- Parse first without a schema and look only at `version`. A `1` raises `MalformedSidecarError` with a message naming `skillsign sign --force`, whatever other fields it has, with or without `rekor_log_index`. Any other value than `2` is an unknown version. Only then validate against the schema, which gains a required `files` sequence of `{path, sha256, executable}`, with `executable` being `true` or `false`. `rekor_log_index` stays required. Reject a path that `is_valid_path` rejects, a repeated path and a bad hash.
- Catch any exception from the YAML load as `MalformedSidecarError`: `strictyaml` raises `AttributeError` on a raw U+FFFE.
- `_build_yaml` writes `files` in block style with each `path` as a double-quoted scalar: `json.dumps(path, ensure_ascii=False)`, then U+2028, U+2029, U+FEFF, U+FFFE and U+FFFF replaced by `\uXXXX`. Do not use `ensure_ascii=True`, which corrupts characters above U+FFFF. `write_sidecar` raises exit `10`, writing nothing, when the result is over 512 KiB.

`src/skillsign/verify.py`: `verify_skill` looks for the sidecar with `os.lstat`, so a dangling link is not UNSIGNED. A sidecar that is not a regular file is TAMPERED and is not opened. `SidecarTooLargeError` is TAMPERED. After parsing, a `skill_file` whose name is not `SKILL.md` (casefold) is MALFORMED_SIDECAR. Then call `read_skill_tree`: a refused entry or a limit is TAMPERED, and so is any difference from `files`. `_verify_parsed_inputs` takes the entries found on disk in place of `canonical_bytes`, and compares `compute_skill_digest` of them with `digest`. The signature, SET, chain, identity, strict and owner-path steps do not change. Delete the call to `canonicalize`. A plain TAMPERED message is enough here: step 4 makes it name the files.

Delete `src/skillsign/canonical.py`, `tests/unit/test_canonical.py` and `compute_digest` with its tests.

Test support: `make_signed_sidecar` in `tests/conftest.py` signs a list of entries, and `write_sidecar_yaml` writes `files`. Tests that sign `a.md`, `b.md` and the like give each its own directory with a `SKILL.md`. In `tests/e2e/conftest.py`, `setup_signed_copy` also writes `skillsign.yaml`, which is now covered, and `_load_cached` drops a cached version 1 sidecar. Update the other `tests/e2e/` files to match, and do not run them: they sign against real Sigstore.

## Done when

- The task's own plan is the first commit of the branch.
- `sign` writes only version 2, with `rekor_log_index` and `files`; `sign` on any file other than a `SKILL.md`, or in a directory with two matching names, exits `10`.
- A changed byte in `SKILL.md` or a script, a CRLF conversion, added trailing space, an added, removed or renamed file and a set or cleared execute bit each give TAMPERED, exit `1`.
- A link or special file in a skill makes `sign` exit `10` with no sidecar and `verify` report TAMPERED, without blocking. A skill reached through a linked directory verifies.
- Altering a file and editing `files`, with and without `digest`, gives TAMPERED, as does editing `skill_id` or `skill_version`.
- A version 2 sidecar beside `other.md` is MALFORMED_SIDECAR, and `skill.md` in lower case verifies.
- A version 1 sidecar, with and without `rekor_log_index`, fails `verify` and `inspect` with exit `1` and a message naming `skillsign sign --force`.
- Names with quotes, `: `, `#`, leading and trailing spaces, U+2028, U+FFFE and an emoji read back unchanged from a written sidecar.
- Past the file, content or 512 KiB sidecar limit, `sign` exits `10` and writes nothing and `verify` reports TAMPERED.
- `src/skillsign/canonical.py`, `tests/unit/test_canonical.py` and `compute_digest` are gone.
- No end-to-end test was run against real Sigstore.
- `uv run ruff check . && uv run ruff format --check . && uv run mypy src/ && uv run pytest tests/` passes.
