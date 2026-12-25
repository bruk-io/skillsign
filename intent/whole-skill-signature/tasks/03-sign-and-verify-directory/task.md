---
kind: task
step: 3
delivers: [R1, R2, R3, R4, R5, R6, R8, R9, R10, R11, R13, R17, R18, R19]
depends: [01-manifest-and-digest, 02-walk-skill-directory]
size: 8
---
# Task: Sign and verify the whole directory with sidecar version 2

## What to build

This is step 3 of `intent/whole-skill-signature/plan.md`; `spec.md` beside it holds the requirements. It starts from a `main` that has the trusted-verification intent on it (`src/skillsign/files.py` and `src/skillsign/log_entry.py` exist).

Replace what is signed: the whole skill directory, with sidecar version 2. It is an 8 because it changes the signer, the sidecar reader and writer and the verifier together, replaces the signed bytes, and moves most of the existing tests. It cannot be split: a signer and a verifier that disagree on the format cannot pass the tests. The first commit is a plan of its own, started with `asdlc plan new whole-skill-signature/03-sign-and-verify-directory`. The risk it talks through: a fault in the walk, the manifest or the writer's quoting either accepts a changed skill or rejects every genuine one.

It uses `compute_skill_digest`, `FileEntry`, `compare_entries` and `is_valid_path` from `src/skillsign/digest.py`, and `read_skill_tree`, `find_skill_name` and `find_sidecar` from `src/skillsign/skill_tree.py`.

`src/skillsign/signing.py`: `sign_skill` first refuses (exit `10`) a `skill_file` whose name does not casefold to `skill.md`, and a directory with two such names. It then calls `read_skill_tree`, before it reads `skillsign.yaml` or asks for a token, and exits `10` on a refused entry or a limit. It signs `compute_skill_digest`. `_SIDECAR_VERSION` becomes 2 and `_assemble_sidecar` adds `files`. Check for an existing sidecar with `os.lstat` on `find_sidecar(skill_file)`. Set `trust_config.force_tlog_version = 1` before `SigningContext.from_trust_config` (R19).

`src/skillsign/sidecar.py`:

- `read_sidecar` opens with `O_NOFOLLOW | O_NONBLOCK`, checks with `fstat` that it has a regular file, and otherwise raises a new `SidecarNotRegularError` (in `src/skillsign/errors.py`, exit `1`) without reading. This covers `inspect` as well as `verify`.
- The size limit becomes 512 KiB. Read at most one byte more than that, and raise a new `SidecarTooLargeError` past it.
- Before any YAML parsing, read `version` from the one line that is `version: <digits>`, line endings aside. A `1` raises `MalformedSidecarError` with the message of R11, whatever else the file holds. No such line, two of them or any other value than `2` is malformed or an unknown version.
- Still before parsing, check every line against what `_build_yaml` writes: a top-level key it knows, each at most once; under `certificate` and `certificate_chain`, lines indented two spaces, at most 200 each; under `files`, only the `- path:`, `sha256:` and `executable:` lines with the writer's indentation. Anything else is `MalformedSidecarError`. More than 1,000 `- path:` lines is `SidecarTooLargeError`.
- Then parse once with the schema, which gains a required `files` sequence of `{path, sha256, executable}`, with `executable` being `true` or `false`. Reject a path that `is_valid_path` rejects, a repeated path and a bad hash.
- After parsing, rebuild the text with `_build_yaml` from the parsed values, before any trimming, and reject the sidecar unless it equals the bytes read (R18).
- A signer whose port cannot be read (`parsed.port` raises `ValueError`, so it goes inside the `try`) and a certificate that `x509.load_pem_x509_certificate` rejects are `MalformedSidecarError`.
- Every pattern check uses `fullmatch`: `_HEX64_PATTERN`, `_DIGEST_PATTERN` and `_TIMESTAMP_PATTERN` here and `_SEGMENT_PATTERN` in `src/skillsign/digest.py`, so a trailing newline is refused.
- Catch any exception from the YAML load as `MalformedSidecarError`: `strictyaml` raises `AttributeError` on a raw U+FFFE.
- `_build_yaml` writes `files` in block style with each `path` as a double-quoted scalar: `json.dumps(path, ensure_ascii=False)`, then U+2028, U+2029, U+FEFF, U+FFFE and U+FFFF replaced by `\uXXXX`. Do not use `ensure_ascii=True`, which corrupts characters above U+FFFF. `write_sidecar` raises exit `10`, writing nothing, when the result is over 512 KiB.

`src/skillsign/verify.py`: `verify_skill` looks for the sidecar with `find_sidecar` and `os.lstat`, so a dangling link is not UNSIGNED. `SidecarNotRegularError` and `SidecarTooLargeError` are TAMPERED. After parsing, a `skill_file` whose name is not `SKILL.md` (casefold) is MALFORMED_SIDECAR. Then call `read_skill_tree`: a refused entry or a limit is TAMPERED, and so is any difference from `files`. `_verify_parsed_inputs` takes the entries found on disk in place of `canonical_bytes`, and compares `compute_skill_digest` of them with `digest`. The signature, SET, chain, identity, strict and owner-path steps do not change. Delete the call to `canonicalize`. A plain TAMPERED message is enough here: step 4 makes it name the files.

`src/skillsign/cli.py`: `sign`, `inspect` and `unsign` find a `SKILL.md`'s sidecar with `find_sidecar`, and test for it with `os.lstat`, so `unsign` removes a dangling link. `sign --force` writes over the entry found. In the `verify` loop, any exception from one file, exit `10` included, becomes an `ERROR` entry and the loop goes on (R17). An exception that is not a `SkillSignError` counts as exit `10`. `_EXIT_SEVERITY` ranks `1`, `10`, `3`, `2`, `0`. Errors in the options or in `expand_paths` still exit at once.

Delete `src/skillsign/canonical.py`, `tests/unit/test_canonical.py` and `compute_digest` with its tests.

Test support: `make_signed_sidecar` in `tests/conftest.py` signs a list of entries, and `write_sidecar_yaml` writes `files`. Tests that sign `a.md`, `b.md` and the like give each its own directory with a `SKILL.md`. In `tests/e2e/conftest.py`, `setup_signed_copy` also writes `skillsign.yaml`, which is now covered, and `_load_cached` drops a cached version 1 sidecar. Update the other `tests/e2e/` files to match, and do not run them: they sign against real Sigstore.

## Done when

- The task's own plan is the first commit of the branch.
- `sign` writes only version 2, with `rekor_log_index` and `files`; `sign` on any file other than a `SKILL.md`, or in a directory with two matching names, exits `10`.
- A changed byte in `SKILL.md` or a script, a CRLF conversion, added trailing space, an added, removed or renamed file and a set or cleared execute bit each give TAMPERED, exit `1`.
- A link or special file in a skill makes `sign` exit `10` with no sidecar and `verify` report TAMPERED, without blocking. A skill reached through a linked directory verifies.
- Altering a file and editing `files`, with and without `digest`, gives TAMPERED, as does editing `skill_id` or `skill_version`.
- A version 2 sidecar beside `other.md` is MALFORMED_SIDECAR, and `skill.md` in lower case verifies.
- A version 1 sidecar, with and without `rekor_log_index`, fails `verify` and `inspect` with exit `1` and a message naming `skillsign sign --force` that says nothing was verified, tells a consumer to get a new signed copy and tells an author to review the files first. Beside `other.md` it names `skillsign unsign` instead.
- Names with quotes, `: `, `#`, leading and trailing spaces, U+2028, U+FFFE and an emoji read back unchanged from a written sidecar.
- Past the file, content, entry, depth or 512 KiB sidecar limit, `sign` exits `10` and writes nothing and `verify` reports TAMPERED.
- A skill signed as `./skill.md` for a file named `SKILL.md` verifies as `SKILL.md`.
- `inspect` on a FIFO, a link and a dangling link as sidecar exits `1` without blocking.
- A TAMPERED skill beside one with an unreadable file prints both, in text and in the JSON array, and exits `1`. The unreadable one alone exits `10`.
- An added comment in a sidecar, a trailing newline in a value, `:99999` in the signer and a certificate that does not parse are each MALFORMED_SIDECAR, with no traceback.
- A sidecar of many `- x` items under `files` is refused before the YAML parser is called, and an honest one is parsed once.
- With the Sigstore edge faked and a signing configuration that lists Rekor versions 1 and 2, `sign` uses the version 1 log.
- A test that expected a different message only because the layout check now answers first is updated and named in the pull request; its expected result does not change.
- `src/skillsign/canonical.py`, `tests/unit/test_canonical.py` and `compute_digest` are gone.
- No end-to-end test was run against real Sigstore.
- `uv run ruff check . && uv run ruff format --check . && uv run mypy src/ && uv run pytest tests/` passes.
