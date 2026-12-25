---
kind: spec
---
# Spec: A signature covers the whole skill

A skill here is a directory that holds a `SKILL.md`, with everything under it. This spec assumes the trusted-verification intent is built.

## Requirements

### R1: a signature covers every file in the skill directory

Every file at any depth under the directory of the signed `SKILL.md` is covered, including hidden files. The one exception is that skill's own sidecar, `SKILL.md.skillsign`. Nothing is left out by name or by an ignore file. Empty directories are not files and are not covered.

### R2: changing the content of any covered file makes verification fail

The result is TAMPERED, exit `1`. Content is compared byte for byte, `SKILL.md` included, so a change to line endings or trailing whitespace also fails.

### R3: adding a file to a signed skill makes verification fail

The result is TAMPERED. Renaming or moving a file inside the skill is a removal and an addition.

### R4: removing a file from a signed skill makes verification fail

The result is TAMPERED.

### R5: changing whether a covered file is executable makes verification fail

The result is TAMPERED.

### R6: a symbolic link or special file inside a skill is never accepted

`sign` exits `10` and writes no sidecar. `verify` reports TAMPERED. This applies to links to files, to directories and to nothing, and to FIFOs, sockets and devices, which are not opened. The skill directory itself may be reached through a link.

### R7: a failed verification names every file that differs

Each is listed as changed, added or removed, by its path inside the skill, in text output and in the `error` field of JSON output. A control character in a path is printed escaped.

### R8: the signature is made over the file list, the skill_id and the skill_version

Editing the file list in the sidecar, so that it agrees with altered files, does not give VERIFIED.

### R9: only a SKILL.md can be signed

The name is matched ignoring case. `sign` on any other file exits `10`. So does `sign` in a directory that holds two files whose names match. A new sidecar beside any other file is MALFORMED_SIDECAR.

### R10: the sidecar format version is 2, and it includes rekor_log_index

`sign` writes only version 2.

### R11: a version 1 sidecar fails with a message saying to sign again

The result is MALFORMED_SIDECAR, exit `1`, and the message names `skillsign sign --force`. This holds for a version 1 sidecar with or without `rekor_log_index`, and for `inspect` as well as `verify`.

### R12: a directory argument treats a directory with a SKILL.md as one skill
- replaces: trusted-verification.R12

Every file named `SKILL.md` at any depth is checked, ignoring case and including hidden and symlinked directories. Other `*.md` files directly in the named directory are checked as files of their own only when that directory holds no `SKILL.md`. A directory that cannot be listed, or that yields no file to check, exits `10`.

### R13: sign refuses a skill that is too large to verify

A skill has at most 1,000 covered files and 50 MiB of covered content, and its sidecar is at most 512 KiB. Past any of these, `sign` exits `10` and writes nothing. `verify` reports TAMPERED without reading past the limits.

### R14: the specification describes what is covered

`docs/spec.md` states R1 to R13, gives the exact bytes that are signed, and records the decisions below as ones the owner can override.

## Design

### Decisions taken for the owner

The owner can override any of these.

1. A new sidecar format version covers the whole skill directory and includes `rekor_log_index`. Version 1 is not verified at all.
2. Every file is signed as raw bytes. The canonical form of specification section 5.1 is dropped.
3. There is no ignore list.
4. Symbolic links inside a skill are refused, including ones that stay inside it.
5. The executable bit is signed. No other permission, owner or time is.
6. The limits are those of R13.

### The manifest and the digest

The manifest is a list of `{path, sha256, executable}`, one for each covered file. `path` is relative to the skill directory, uses `/`, and is valid UTF-8 without control characters; `sign` refuses other names. The list is sorted by `path`. `executable` is true when any execute bit is set.

The signed digest is SHA-256 over:

```
"skillsign:v2" \x00 manifest \x00 skill_id \x00 skill_version
```

`manifest` is the RFC 8785 canonical JSON of the list, built with the `rfc8785` package that trusted-verification already uses. The signature, certificate, Rekor entry and SET work as they do now, over this digest, so the guarantees of trusted-verification need no change.

### Sidecar version 2

The sidecar stays a YAML file at `SKILL.md.skillsign`, under the same parsing restrictions. It has the version 1 fields, `version: 2`, and a required `files` list with the manifest's entries. `rekor_log_index` stays required. The size limit rises from 64 KiB to 512 KiB.

The reader looks at `version` before it validates anything else, so that any version 1 sidecar gets the R11 message and not a complaint about a field.

### Verification

`verify` reads the skill directory and builds the manifest from disk. It gives VERIFIED only if that list equals `files` exactly and the digest built from it equals `digest` and carries the signature. The sidecar's list alone is never trusted. It is what lets the message name the files that differ. All later steps are unchanged.

### Where the code goes

- `src/skillsign/manifest.py` reads `skillsign.yaml` today and keeps doing so.
- `src/skillsign/skill_tree.py` (new) is the only code that walks a skill directory: it lists entries without following links, refuses what R6 refuses, enforces R13 and hashes files.
- `src/skillsign/digest.py` builds the manifest bytes and the version 2 digest from plain values, with no I/O, and compares two lists for R7.
- `src/skillsign/canonical.py` is deleted.
- `src/skillsign/signing.py`, `src/skillsign/sidecar.py` and `src/skillsign/verify.py` use the above.
- `src/skillsign/files.py`, which trusted-verification adds, applies R12.
- `src/skillsign/cli.py` shows the number of covered files in `inspect`.

`skillsign.yaml` is an ordinary file of the skill, so it is covered. Sign a skill nested inside another before the outer one, since its sidecar is a file of the outer skill. A nested `SKILL.md` is still checked on its own by R12, and is UNSIGNED if it has no sidecar.

### Tests and documents

Digest and comparison logic has unit tests with no I/O. Integration tests use real temporary directories and the test trust root from trusted-verification. The end-to-end tests are updated. `docs/spec.md` changes in sections 2, 3, 5, 6, 7, 8, 9, 11, 14 and in its list of decisions. In `README.md` and `docs/spec.md`, examples that verify by pattern match `SKILL.md`, because a pattern such as `**/*.md` also names a skill's reference files, which have no sidecar of their own.

## How each constraint in the intent is met

| Constraint | Met by |
|---|---|
| The guarantees of the trusted-verification intent still hold. | The expected signer and issuer, SET, certificate, strict mode and trust root checks are unchanged and now cover a digest over the whole skill (R8). Every skill named is still checked or the command fails (R12). |

## Open questions from intent

### Q1: Is rekor_log_index, added without a version change, settled as part of the new format version?
- answer: answered

Yes. Version 2 requires it (R10), and a version 1 sidecar is told to sign again whether or not it has it (R11). Decided for the owner, who can override it.

### Q2: Should the sidecar become a standard Sigstore bundle?
- answer: carried

Carried to C1. This spec keeps the YAML sidecar.

## Areas of concern

### C1: keeping the YAML sidecar may mean signing again a second time
- owner: Bruk Habtu

A standard Sigstore bundle would let other tools check a signature, and the security review recommends one with a directory manifest. A later move to it changes the format again. The proposal is to keep the YAML sidecar now: the decision taken was for a new sidecar version, and a bundle also needs a statement format, a new verification path and its own tests. If the owner wants the bundle, it should replace R10 before this is built.

### C2: skills with files that change on their own will not verify
- owner: Bruk Habtu

R1 covers every file. A skill that is the root of its own git repository has a `.git` directory that differs in every clone, so it cannot be verified where it is cloned. `.DS_Store`, `__pycache__` written by running a bundled script, and a cache a skill writes into its own folder also break it. Excluding them would contradict the outcome that any added file fails. The proposal is to stay strict, have R7 name the files, and tell authors to keep the skill in a subdirectory. Loosening later, such as leaving out a root `.git`, needs no re-signing of skills signed without one.

### C3: copies that alter files in transit will fail
- owner: Bruk Habtu

Git line ending conversion, archives that drop the executable bit, filesystems without one, and filesystems that rewrite non-ASCII file names all give TAMPERED on an honest copy. The proposal is to accept this and document it, with a `.gitattributes` setting for line endings.

### C4: every existing signature stops verifying, and some commands change
- owner: Bruk Habtu

This is intended. Authors sign again once with `--force`, and only a `SKILL.md` can now be signed. The end-to-end tests are updated but not run, because they sign against real Sigstore.

### C5: files can change between verification and use
- owner: Bruk Habtu

More files are now involved, and `verify` cannot stop one being swapped after it is read. This is the limitation specification section 11 already states. The proposal is to leave it, and to take load-time enforcement up in the skill-ecosystem intent.
