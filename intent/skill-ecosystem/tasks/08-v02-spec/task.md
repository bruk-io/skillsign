---
kind: task
step: 7
delivers: [R12, R13]
depends: [02-policy-repo-ref, 05-hook-command]
size: 3
---
# Task: Publish the specification as the v0.2 draft

## What to build

Step 7 of the plan in `intent/skill-ecosystem/plan.md`; requirements R12 and R13 of the spec. The paths are those of the owner-standards layout. The trusted-verification, whole-skill-signature, owner-standards, hardened-delivery and trust-policy intents must be on `main` first; do not start before they are. Where the code differs from the paths below, follow the code, keep decisions in `domain`, I/O in `infra` and commands in `presentation`, and pass `scripts/check-architecture`.

In `docs/spec.md`:

- head it v0.2;
- describe `signer_repo` and `signer_ref` with the certificate extensions `1.3.6.1.4.1.57264.1.12` and `.1.14`, their accepted forms, and that a `deny` rule naming them does not apply to a certificate without them (10.1, 10.4), and the `skillsign hook claude-code` command (section 9);
- replace the section 12 note that exit code granularity is missing with the statement that a structural error stays exit `1`, and remove the promises of NFC normalisation (12) and of a `signatures` array (13);
- say that trust on first use is absent because it would report success for a signer nobody stated;
- add to the known limitations in section 12: the ways the hook does not see a skill (C2), that a settings file can switch it off (C3), that an allowed name is not verified (C5), that `--signer` does not limit a reusable workflow's caller (C6), and that nothing pins a version or withdraws a signature and the `max_age_days` rules are unchanged (C7);
- add a section listing each breaking change from v0.1 with what to do about it.

Take the breaking changes from the accepted specs of all the intents under `intent/*/spec.md` and check each against the code, at least: `verify` needs stated trust; the SET is verified; a trust root that cannot be refreshed fails; only accepted signer forms can be named; every file named is checked and an argument that yields none exits `10`; sidecar version 2 covers the whole directory and older ones must be signed again with `--force`; only a `SKILL.md` can be signed; `default: allow` is refused.

Point `README.md` and `docs/index.md` at "v0.2 draft". The version of the package stays unreleased.

## Done when

- `docs/spec.md` is headed v0.2 and describes `signer_repo`, `signer_ref` and the hook as the code behaves.
- It adds no exit code `4`, no longer promises co-signing or NFC normalisation for v0.2, and states why trust on first use is absent.
- Section 12 lists each limitation named above.
- A breaking-changes section covers every item listed above, each with what to do about it.
- `README.md` and `docs/index.md` say "v0.2 draft".
- `make build-docs` succeeds.
