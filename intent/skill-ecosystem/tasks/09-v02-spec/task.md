---
kind: task
step: 8
delivers: [R14, R15]
depends: [02-malformed-exit-4, 03-policy-repo-ref, 06-hook-command]
size: 3
---
# Task: Publish the specification as the v0.2 draft

## What to build

Step 8 of the plan in `intent/skill-ecosystem/plan.md`; requirements R14 and R15 of the spec. The paths and names are those of the accepted plans of the earlier intents (trusted-verification, whole-skill-signature, owner-standards, hardened-delivery, trust-policy), which must be on `main` first. If `main` has moved or renamed one, follow the code and keep the behaviour.

In `docs/spec.md`:

- head it v0.2;
- describe exit `4` and the new order across files `1`, `4`, `3`, `2`, `0` (sections 8.3 and 9.3), `signer_repo` and `signer_ref` with the certificate extensions `1.3.6.1.4.1.57264.1.12` and `.1.14` (10.1, 10.4), and the `skillsign hook claude-code` command (section 9);
- remove the section 12 note that exit code granularity is missing, and the promises of NFC normalisation (12) and of a `signatures` array (13);
- say that trust on first use is absent because it would report success for a signer nobody stated;
- add a section listing each breaking change from v0.1 with what to do about it.

Take the breaking changes from the accepted specs of all the intents under `intent/*/spec.md` and check each against the code, at least: `verify` needs stated trust; the SET is verified; a trust root that cannot be refreshed fails; only accepted signer forms can be named; every file named is checked and an argument that yields none exits `10`; sidecar version 2 covers the whole directory and older ones must be signed again with `--force`; only a `SKILL.md` can be signed; `default: allow` is refused; a malformed sidecar exits `4`.

Point `README.md` and `docs/index.md` at "v0.2 draft". The version of the package stays unreleased.

## Done when

- `docs/spec.md` is headed v0.2 and describes exit `4`, `signer_repo`, `signer_ref` and the hook as the code behaves.
- It no longer promises co-signing or NFC normalisation for v0.2, and states why trust on first use is absent.
- A breaking-changes section covers every item listed above, each with what to do about it.
- `README.md` and `docs/index.md` say "v0.2 draft".
- `make build-docs` succeeds.
