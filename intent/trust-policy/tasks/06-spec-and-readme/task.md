---
kind: task
step: 6
delivers: [R22]
depends: [02-verify-with-policy, 03-skill-id-warning, 04-digest-and-signer-org, 05-offline-options]
size: 3
---
# Task: Describe the policy and options as built

## What to build

Read `intent/trust-policy/spec.md` and step 6 of `intent/trust-policy/plan.md`. Build on `main` as it is when you start: the trusted-verification, whole-skill-signature, owner-standards and hardened-delivery work lands first. The paths below are those of the owner-standards layout. Where the code differs from them, follow the code, keep decisions in `domain`, I/O in `infra` and commands in `presentation`, and pass `scripts/check-architecture`.

Step 6 of the plan: describe what tasks 01 to 05 built. Check each statement against the code. Do not describe `--emit-canonical` or `--allow-id-mismatch` as built.

In `docs/spec.md`:

- 8.1 and 8.2: the three ways to state trust, and the policy step after the owner-path check.
- 8.3: the warning under `require_signer_id_match: false`.
- 9.1 to 9.3: the options, the exit `10` cases, and exit `3` for UNSIGNED under a policy or `--signer-org`.
- 10.1 to 10.5: `skill_id` and `issuer`, `rules` required and not empty, `deny` matching `skill_id` ignoring case, `default: deny` only, both signer forms (a `https://github.com/...` URL or an exact email address) each with its issuer, how `signer_org` matches (GitHub Actions workflows only), and the CI command. Correct the sentence in 10.1 that requires a signer to be a URL.
- 11: state each of these.
  - An organisation means any repository, branch or workflow of it, and a reusable workflow counts for the organisation that owns it. Anyone who can call a public reusable workflow that signs what it is given, including from outside the organisation, can sign as it, under `--signer-org`, an exact `--signer` and the `skill_id` owner check.
  - A `deny` for a `signer` blocks only that exact workflow file and ref. It does not revoke a repository.
  - `skill_id` is what the signer says it is and is not tied to a path, with the pattern of `skill_id` `allow` rules followed by a `deny` for that `skill_id`. An email signer's `skill_id` owner is not checked, whatever `require_signer_id_match` says. `require_signer_id_match: false` applies to every rule, and `--quiet` hides its warning.
  - Offline mode trusts the local Sigstore cache unchecked: whoever can write it can forge any signer, and it must not be restored from an untrusted CI cache.
  - One signature or version cannot be withdrawn, and an older genuine one still verifies.
  - Whoever can change the policy can change the trust.
- 13: the eleven decisions listed under "Decisions taken for the owner" in `intent/trust-policy/spec.md`, as ones the owner can override.

In `README.md`, show `--policy`, `--signer-org` and `--offline` with `verify`.

Section numbers are those of today's specification; earlier intents and truthful-docs may have changed the text around them.

## Done when

- `docs/spec.md` states requirements R1 to R20 of `intent/trust-policy/spec.md` as the code behaves, and records the eleven decisions as ones the owner can override.
- Each limit listed for section 11 is stated there.
- Every `verify` command shown in `README.md` and the changed sections states trust and uses only options that exist.
- `uv run ruff check . && uv run ruff format --check . && uv run mypy src/ && uv run pytest tests/unit tests/integration` passes, or `./entrypoint check` where it exists. Nothing signs against real Sigstore.
