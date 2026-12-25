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

Recheck these security statements too, and for each one either name the check in the code that backs it or say that it is not provided: 4.3 (revocation), section 12 M2 (an old sidecar beside the current file, and revoking the GitHub account), Appendix B (verification with raw Sigstore tooling), and any threat in section 1 with no control, such as transitive dependencies and remote instructions. Rewrite 4.3 to say that a signature cannot be withdrawn and what a consumer can do: a policy `deny` rule blocks a signer or a `skill_id`, not one signature. Building revocation is the owner's decision (spec C5).

`MALFORMED_SIDECAR` stays exit `1`. Do not write an exit `4`: a dedicated code is recorded as dropped. `.git` stays covered by the skill signature.

This is a size 3: the change is one file, and the work is reading the whole of it against the code.

The 10.5 CI example itself is replaced by a later task (step 4); here only its option order has to be right.

This intent is built after the other six, which move code, remove plugins and add commands. Start by reading what is on `main`; paths and names below are those of today, and where something has moved, change it where it now is. No file under `src/` changes.

## Done when

- `docs/spec.md` has a section "Differences from the reference implementation", and each entry says what the specification requires and what the code does.
- Each item in the list above is either corrected in the text, listed in that section, or shown in the pull request description to be gone from the code.
- No safety rule was removed or weakened to match the code.
- 4.3 says that a signature cannot be withdrawn and what a consumer can do.
- Section 12 M2, Appendix B and the section 1 threats each either name a check in the code or say that the protection is not provided.
- No file under `src/` changed.
