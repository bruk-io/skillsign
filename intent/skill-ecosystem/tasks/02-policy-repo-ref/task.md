---
kind: task
step: 2
delivers: [R2, R3, R4, R5]
size: 3
---
# Task: Match signer_repo and signer_ref in policy rules

## What to build

Step 2 of the plan in `intent/skill-ecosystem/plan.md`; requirements R2 to R5 of the spec. The paths are those of the owner-standards layout. The trusted-verification, whole-skill-signature, owner-standards, hardened-delivery and trust-policy intents must be on `main` first; do not start before they are. Where the code differs from the paths below, follow the code, keep decisions in `domain`, I/O in `infra` and commands in `presentation`, and pass `scripts/check-architecture`.

- `src/skillsign/domain/policy.py` (added by trust-policy): `Rule` gains `signer_repo` and `signer_ref`, accepted in `allow` and `deny` rules and checked in `Rule.__post_init__`, so that a rule built in code is held to them too. `signer_repo` matches `[a-z0-9-]+/[a-z0-9._-]+` in full, and its name is not `.` or `..`. `signer_ref` starts with `refs/` and holds none of `*`, `?`, `[`, `\`, `~`, `^`, `:`, `..`, a space or a control character. Anything else exits `10` while the policy is parsed. `decide` gains the keyword arguments `source_repository` (`owner/name` or `None`) and `source_ref` (a string or `None`). A rule naming either field does not match `None`. The repository is compared ignoring case, the ref exactly and case-sensitively. Every field of a rule must match. What a rule must name to be valid (trust-policy.R6) does not change, so the new fields neither satisfy it nor replace `signer`, `signer_org`, `issuer` or `skill_id`.
- `src/skillsign/domain/verify.py`: read extensions `1.3.6.1.4.1.57264.1.12` (source repository URI) and `1.3.6.1.4.1.57264.1.14` (source repository ref) from the verified certificate, each a DER UTF8String, with the decoder already used for the issuer. The repository counts only when the URI is exactly `https://github.com/<owner>/<name>`. An absent or undecodable extension is `None`. Never derive either from the SAN: a reusable workflow's SAN names the workflow's repository, not the caller's.
- `src/skillsign/presentation/verify.py` passes both to `decide`.
- `make_test_cert` in `tests/conftest.py` gains optional source repository URI and ref arguments, and `tests/integration/conftest.py` passes them through.

Cover matching in `tests/unit/test_policy.py`, the certificate reading in `tests/unit/test_verify.py` with constants in `tests/unit/material.py`, and the command's exit codes in `tests/integration/test_verify.py` and `tests/integration/test_cli.py`, passing a fake `Edges` through the click context. Do not split the policy fields from the certificate reading across pull requests: a `deny` rule whose field is never filled would silently not apply.

## Done when

- A rule with `signer_repo` matches only a certificate from that repository, ignoring case; a rule with `signer_ref` only that exact ref.
- An uppercase or malformed `signer_repo`, and a `signer_ref` that does not start with `refs/` or holds a wildcard or another refused character, exit `10`.
- A certificate without the extension, with an undecodable one or with a non-GitHub URI matches no rule that names the field.
- All fields of one rule must match, in `allow` and in `deny` rules.
- A `deny` rule with only the new fields exits `10`.
- A test shows the values come from the certificate extensions when the SAN names a different repository or ref.
- `tests/integration/test_behaviour.py` passes with `tests/fixtures/behaviour/expected.json` unchanged.
- `./entrypoint check` passes, and nothing under `tests/e2e/` was run (it signs against real Sigstore).
