---
kind: task
step: 1
delivers: [R3, R4, R6, R7, R8, R10, R15]
size: 5
---
# Task: Parse and evaluate a trust policy with no I/O

## What to build

Read `intent/trust-policy/spec.md` and step 1 of `intent/trust-policy/plan.md`. Build on `main` as it is when you start: the trusted-verification, whole-skill-signature, owner-standards and hardened-delivery work lands first. The paths below are those of the owner-standards layout. Where the code differs from them, follow the code, keep decisions in `domain`, I/O in `infra` and commands in `presentation`, and pass `scripts/check-architecture`.

Step 1 of the plan: the pure policy module. It is a 5 because it has several moving parts (moving the identity checks, a strict parser, the rule shapes, matching and mode selection) and every one decides who is trusted. It is not split: the parser and the evaluator share the same dataclasses, and neither is usable without the other.

1. Move `ExpectedSigner`, `_is_github_identity`, `_is_email_identity` and their patterns from `src/skillsign/domain/verify.py` to a new module `src/skillsign/domain/identity.py`, and import them back where they are used. In `src/skillsign/domain/digest.py`, make `validate_skill_id` match each segment with `fullmatch`, so that a trailing newline is refused.
2. New module `src/skillsign/domain/policy.py`:
   - Frozen dataclasses `Rule` (action, `signer`, `issuer`, `signer_org`, `skill_id`, `max_age_days`) and `Policy` (rules, `require_signer_id_match`).
   - `parse_policy(data: bytes) -> Policy`, raising `SkillSignError` with exit `10`. Parse with `strictyaml`, as `domain/manifest.py` does. Refuse: more than 64KB, bytes that are not UTF-8, everything `strictyaml` refuses (duplicate keys, anchors, aliases, tags, several documents), an unknown field at any level and a value of the wrong kind. The fields allowed are those of the policy format in `docs/spec.md` section 10 plus `issuer` and `skill_id`. `version` must be `1`. `rules` must be present and hold at least one rule. `default` must be present and `deny`; `allow` gets its own message saying why (a policy cannot allow a skill that no rule names a signer for). Each entry of `rules` has exactly one of `allow` and `deny`. `require_signer_id_match` is `true` or `false` and nothing else. `max_age_days` is ASCII digits, at least 1, and only in an `allow` rule. `skill_id` passes `validate_skill_id` from `domain/digest.py`.
   - In `Rule.__post_init__`, so that a rule built in code is held to them too: an `allow` rule has `signer` with `issuer`, or `signer_org`; a `deny` rule names at least one of `signer`, `signer_org` and `skill_id`; a `signer` passes the identity check of `domain/identity.py`; a `signer_org` is a lowercase GitHub owner name.
   - `signer_org_policy(org) -> Policy`: one `allow` rule for that organisation and default deny, validated the same way.
   - `decide(policy, *, signer, issuer, skill_id, signed_at, now, check_age) -> Decision`. The first rule whose every field matches decides, otherwise deny. `signer` and `issuer` are exact and case-sensitive. `skill_id` is exact in an `allow` rule and compared ignoring case in a `deny` rule. `signer_org` needs the issuer `https://token.actions.githubusercontent.com` and an identity of the form `https://github.com/{org}/{repo}/.github/workflows/...`, with `{org}` percent-decoded after splitting the path and then lowercased. `max_age_days` matches when `now - signed_at` is at most that many times 86400 seconds; with `check_age` false it is ignored. The decision says whether it allows, names the rule by its position or says none matched, and says whether an age limit was skipped.
   - `effective_mode(policy, *, strict, offline, offline_age_skip) -> (strict, check_age)`. A policy with `max_age_days` makes `strict` true unless offline. Each of these raises with exit `10`: offline with `strict`; offline with `max_age_days` and no `offline_age_skip`; `offline_age_skip` without `offline`. `policy` may be `None` (trust stated by signer only), and the two offline rules that do not depend on a policy still apply.
3. New `tests/unit/test_policy.py`.

Nothing calls the policy module yet: verification and the command line do not change.

## Done when

- `parse_policy`, `signer_org_policy`, `decide` and `effective_mode` exist in a module that reads no file, no clock and no network.
- The identity checks live in one pure module that both verification and the policy module use, and the policy module does not import verification.
- Unit tests with no mocks and no I/O cover: every refused policy text listed above including `default: allow`, first match and default deny, `skill_id` rules, a missing and an empty `rules`, invalid rules built directly, case variants of a denied `skill_id` ahead of a broad `allow`, a `skill_id` with a trailing newline, case sensitivity, `signer_org` against an Actions identity, a person's URL, an email, another issuer, a percent-encoded slash and an uppercase value, the exact `max_age_days` boundary second and one past it, and each `effective_mode` error.
- `--signer` verification behaves as before and its existing tests pass unchanged apart from import paths.
- `tests/integration/test_behaviour.py` passes with `tests/fixtures/behaviour/expected.json` unchanged.
- `uv run ruff check . && uv run ruff format --check . && uv run mypy src/ && uv run pytest tests/unit tests/integration` passes, or `./entrypoint check` where it exists. Nothing signs against real Sigstore.
