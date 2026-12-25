---
kind: task
step: 2
delivers: [R7]
size: 3
---
# Task: Correct the specification and list what still differs

## What to build

Step 2 of the plan. Compare `docs/spec.md` section by section with `src/skillsign/`. Where the code's behaviour is sound, correct the text to it. Where the specification states a safety rule that the code does not follow, keep the rule and add an entry to a new section, "Differences from the reference implementation", saying what each side does.

Recheck at least: the sign output (7.4); exit code `2` for several files (9.3); `--quiet` and `--format` working only before the subcommand, and the 10.5 example that puts `--quiet` last; an existing sidecar blocking `sign` whatever its version (7.2.1 step 3); a wrong algorithm in a sidecar giving MALFORMED_SIDECAR; the individual signer's certificate identity (4.2); and `--emit-canonical` and `--allow-id-mismatch` (9.1, not built). A difference that the trusted-verification, whole-skill-signature or trust-policy work has removed needs no entry. Later tasks take their wording from this one.

This is a size 3: the change is one file, and the work is reading the whole of it against the code.

The 10.5 CI example itself is replaced by a later task (step 4); here only its option order has to be right.

This intent is built after the other six, which move code, remove plugins and add commands. Start by reading what is on `main`; paths and names below are those of today, and where something has moved, change it where it now is. No file under `src/` changes.

## Done when

- `docs/spec.md` has a section "Differences from the reference implementation", and each entry says what the specification requires and what the code does.
- Each item in the list above is either corrected in the text, listed in that section, or shown in the pull request description to be gone from the code.
- No safety rule was removed or weakened to match the code.
- No file under `src/` changed.
