---
kind: spec
---
# Spec: Teams can state whom they trust

## Requirements

### R1: verify reports success only against trust the caller has stated, with its issuer
- replaces: trusted-verification.R1

The caller states trust in one of three ways: `--signer` with `--signer-issuer`, `--signer-org`, or `--policy`. With none of them, and with only one of `--signer` and `--signer-issuer`, the command exits `10` with a message naming what is missing and reports no file as VERIFIED. The library entry point `verify_skill` also cannot be called without stated trust. A signer and issuer named by flag are still checked as before: a difference is IDENTITY_MISMATCH.

### R2: --policy reports POLICY_FAIL and exit code 3 for a good signature that the policy does not allow

The policy is applied only after every other check has passed, so a file that is TAMPERED, INVALID_CERT, IDENTITY_MISMATCH or MALFORMED_SIDECAR keeps that result and exit `1`. With several files, `1` outranks `3`, which outranks `2`, which outranks `0`. The output says which rule denied the file, or that no rule matched.

### R3: the first rule that matches decides, and the default applies when none does

Rules are read in the order written. A rule matches when every field in it matches.

### R4: a rule can be limited to one skill by its skill_id

An `allow` rule with `skill_id` matches only a signature whose signed `skill_id` is exactly that value. A `deny` rule compares `skill_id` ignoring case, so a change of case does not slip past it. A rule without it matches every skill. A `skill_id` with a newline is not valid.

### R5: signer and issuer in a rule are matched against the certificate

`signer` and `issuer` are exact and case-sensitive, and are never compared only with what the sidecar says.

### R6: every allow rule names an issuer and either a signer or an organisation

An `allow` rule has `signer` with `issuer`, or `signer_org`. A rule with `signer_org` needs no `issuer`, because it matches only GitHub Actions. A `deny` rule names at least one of `signer`, `signer_org` and `skill_id`. A policy that breaks this exits `10`.

### R7: a rule signer is a GitHub identity or an email identity

The accepted forms are the ones `--signer` accepts. Anything else exits `10`.

### R8: signer_org matches only GitHub Actions workflows of that organisation

The certificate identity is `https://github.com/{org}/{repo}/.github/workflows/...`, its issuer is `https://token.actions.githubusercontent.com`, and `{org}`, percent-decoded and lowercased, equals the value. A person's identity and an email identity never match. A value with an uppercase letter exits `10`.

### R9: a policy file that is not exactly in the format makes verify exit 10 before any file is checked

This covers a file that is missing, unreadable or over 64KB; duplicate keys, anchors, aliases, tags or several documents; a missing or unknown `version`; a missing `default`; a missing or empty `rules`; an unknown field at any level; and a value of the wrong kind.

### R10: a policy cannot allow a skill that no rule names a signer for

`default` accepts only `deny`. `default: allow` exits `10` with a message saying why.

### R11: a policy is read only when --policy names it

A `.skillsign-policy.yaml` lying in the working directory or beside a skill is ignored.

### R12: --policy-digest refuses a policy file whose bytes do not match

The value is `sha256:` and 64 lowercase hex characters. A mismatch, a badly formed value, or `--policy-digest` without `--policy` exits `10`. The bytes that are hashed are the bytes that are parsed.

### R13: --signer-org trusts the GitHub Actions workflows of one organisation

It behaves as a policy with one `allow` rule for that `signer_org` and `default: deny`, so any other signer is POLICY_FAIL. Giving it together with `--policy`, `--signer` or `--signer-issuer` exits `10`.

### R14: an unsigned file exits 3 when --policy or --signer-org is in use

The file is still reported as UNSIGNED.

### R15: max_age_days limits an allow rule to signatures that are young enough

The rule matches only when the current time minus the authenticated Rekor time is at most `max_age_days` times 86400 seconds. The value is a positive integer. In a `deny` rule, or as zero, a negative number or anything else, it exits `10`.

### R16: a policy that uses max_age_days confirms the log entry with Rekor

The run behaves as with `--strict`, whether or not `--strict` was given.

### R17: require_signer_id_match: false turns SKILL_ID_MISMATCH into a warning

The warning appears in text and JSON output, and the policy still has to allow the file. When the field is absent or `true`, a mismatch stays exit `1`.

### R18: --offline verifies with no network request

Cached or bundled trust data is used, and the signed entry timestamp is still verified. With no usable trust data the result is INVALID_CERT. Cached trust data is not checked in this mode, and the output of every offline verification warns of it.

### R19: --offline is refused, with exit 10, where it cannot be honoured

That is with `--strict`, and before `sign` or `auth login`, which then contact nothing and publish nothing.

### R20: --offline with a max_age_days policy exits 10 unless --offline-age-skip is given

With `--offline-age-skip`, the age limit is not evaluated, the rule matches on its other fields, and the output says the age was not checked. `--offline-age-skip` without `--offline` exits `10`.

### R21: the CI example verifies a repository's skills as it is written

The example is a workflow file and a policy file that can be copied into a repository. It runs on pull requests and pushes. Its `verify` command exits `0` when every `SKILL.md` in the repository, hidden directories included, is signed as the policy names, and fails when one is unsigned, changed or signed by someone else. It installs SkillSign from a pinned commit with the dependencies locked at that commit, pins the uv version, pins its actions to commits and passes `--policy-digest`.

### R22: the specification describes the policy and options as built

`docs/spec.md` states R1 to R20, states the limits in C2, C3, C8 and C9, and records the decisions below as ones the owner can override.

## Design

This assumes the intents delivered before this one (trusted-verification, whole-skill-signature, owner-standards, hardened-delivery) are merged as planned. The paths are those of the owner-standards layout: `domain/`, `infra/`, `presentation/` and `app.py` under `src/skillsign/`.

### Decisions taken for the owner

The owner can override any of these.

1. Policy rules gain `skill_id` and `issuer`. Without them a policy cannot say which signers are trusted for which skills, or meet the need for an expected issuer.
2. An `allow` rule, `--signer` or `--signer-org` must pin who signed. `default: allow` is refused.
3. `signer_org` means GitHub Actions, so it carries the Actions issuer itself.
4. A rule signer is a GitHub identity or an explicitly named email identity.
5. The policy format stays `version: 1`, because no earlier implementation read it.
6. `max_age_days` is refused in a `deny` rule.
7. A `deny` rule compares `skill_id` ignoring case. An `allow` rule stays exact.
8. `rules` is required and holds at least one rule.
9. Offline verification trusts the local Sigstore cache and warns that it did, rather than refusing the cache (C8).
10. `--offline` before `sign` or `auth login` is refused rather than ignored.
11. MALFORMED_SIDECAR stays exit `1` (R2). The same holds across intents, so no exit code `4` is added.

### Policy

`src/skillsign/domain/policy.py` (new) is pure. It turns the policy text into frozen dataclasses, rejecting everything R6 to R10 and R15 refuse, and decides from the verified facts: certificate identity, issuer, `skill_id`, authenticated signing time and the current time, which is passed in. It reuses the identity check of `ExpectedSigner`, which moves to `src/skillsign/domain/identity.py` (new), so that the policy module does not import verification. A rule built in code is held to the same shape as a parsed one. YAML is parsed with `strictyaml`, as `src/skillsign/domain/manifest.py` does. The bounded read of the policy file is in `src/skillsign/infra/policy.py` (new), which raises `InfraError`; the clock is read through the edges; hashing is done in presentation on the bytes read.

`--signer-org` builds the same one-rule policy in memory, so there is one evaluator.

### Verification

`src/skillsign/presentation/verify.py` and `src/skillsign/domain/verify.py` take the stated trust in place of the required expected signer: an expected signer, a policy, or both. It applies the policy as step 12, after the owner-path check, and returns POLICY_FAIL, whose exit code already exists in `src/skillsign/domain/exit_codes.py`. With `--signer` and `--policy` together both must pass.

### Command line

`src/skillsign/presentation/cli.py` gains `--policy`, `--policy-digest`, `--signer-org`, `--offline` and `--offline-age-skip`, and `--signer` and `--signer-issuer` stop being required by Click. The specification lists `--offline` as a global flag, so it is accepted before and after `verify`. All option conflicts and policy errors are found before the first file is read. `sign` and `auth login` refuse `--offline`.

### Offline

`verify_skill` already takes `offline`, and `src/skillsign/infra/tuf.py` already passes it to sigstore. Neither the trust root nor Rekor is contacted. Sigstore then reads `trusted_root.json` from the user's cache with no TUF check, which is why the output warns (R18, C8).

### CI example

`example/ci/verify-skills.yml` (new) and `example/ci/.skillsign-policy.yaml` (new). It runs on `pull_request` and on pushes to `main`, checks `'**/SKILL.md'` and does not use `--quiet`, so a failure says why. It checks out the repository and SkillSign side by side and runs SkillSign with `uv run --frozen`, because `uvx` ignores `uv.lock`. A signature covers `.git` too, so each skill sits below the repository root. The commit it installs is one that already holds this intent's code, so it is written last. An integration test takes the `verify` command from the workflow file and runs it on a repository signed with the test trust root.

### Tests and documents

`tests/unit/test_policy.py` (new) covers parsing and evaluation with no I/O. Integration tests in `tests/integration/test_verify.py` and `tests/integration/test_cli.py` cover the options and exit codes with a test trust root, passing a fake `Edges` through the click context. owner-standards' behaviour test stays; this intent changes only the entries of `tests/fixtures/behaviour/expected.json` (and `material.json` if needed) that a requirement deliberately changes, and each pull request names them. Nothing signs against real Sigstore. `docs/spec.md` sections 8, 9 and 10 and `README.md` change with the behaviour.

## How each constraint in the intent is met

| Constraint | Met by |
|---|---|
| Verification without a policy keeps the guarantees of the trusted-verification intent. | Without `--policy` or `--signer-org`, `--signer` and `--signer-issuer` are both required and checked as before (R1), and every cryptographic check runs before any policy (R2). Cached trust data is used only with `--offline` (R18). |

## Open questions from intent

### Q1: The specification requires a policy signer to be an HTTPS URL but also matches email signers: which holds?
- answer: answered

Both forms are accepted: a GitHub `https://github.com/...` URL or an exact email address, each with its issuer. This is the owner's direction for this work (GitHub identities, and email identities only when named) and matches trusted-verification.R4. The owner can override it (R6, R7). The sentence in `docs/spec.md` 10.1 that requires a URL is corrected.

## Areas of concern

### C1: the specification's default: allow cannot hold with the need for a stated signer
- owner: Bruk Habtu

`docs/spec.md` 10.1 lets `default` be `allow`, which passes any signer that no rule names. A success needs an expected signer and issuer. Both cannot hold. The proposal, written as R10, is to refuse `allow`. The cost is that a deny-list policy cannot be written.

### C2: an organisation is wider than a signer
- owner: Bruk Habtu

`--signer-org` and `signer_org` let any repository, branch or workflow of an organisation sign any skill the rule covers, and a reusable workflow is credited to the organisation that owns it, not the caller. So when a public reusable workflow signs content its caller supplies, anyone who can call it, from any account, gets a signature that passes `--signer-org`, an exact `--signer` naming that workflow, and the `skill_id` owner check. This repository's own end-to-end signing job is such an organisation workflow, though not a callable one: `signer_org: bruk-io` accepts what it signs. An honest caller from another organisation gets SKILL_ID_MISMATCH. The intent asks for organisation matching. The proposal is to ship it as specified, say this in the specification and beside the CI example, and leave repository and ref matching to skill-ecosystem. Also requiring the certificate's Source Repository Owner extension (`1.3.6.1.4.1.57264.1.16`) to be the organisation is not proposed, because it would reject a signing workflow shared between organisations; the owner can choose it instead.

### C3: skill_id is what the signer says it is
- owner: Bruk Habtu

A rule for one `skill_id` limits who may sign that name. It does not tie the name to a path: a signer whom a broader rule allows can sign another name, and a genuine other or older skill can be put at the same path. The proposal is that a team wanting one signer per skill writes `skill_id` rules followed by a `deny` for that `skill_id`, and that pinning paths stays out of this intent.

### C4: whoever can change the policy can change the trust
- owner: Bruk Habtu

`--policy-digest` helps only while the digest is kept somewhere the same change cannot edit. In the CI example both sit in one repository, and a pull request can change the workflow too. The proposal is to say so beside the example and rely on review of those two files.

### C5: the max_age_days rules in the specification are now stricter than they need to be
- owner: Bruk Habtu

The specification requires live Rekor for `max_age_days` and lets `--offline-age-skip` drop the limit offline, because the sidecar time was not authenticated. The signed entry timestamp now authenticates it in every mode, so the age could be checked offline. R15, R16 and R20 follow the specification as written. The proposal is to revisit it in the next specification draft.

### C6: the CI example cannot be proved against real signatures here
- owner: Bruk Habtu

The repository holds no signed skill and nothing may be signed against real Sigstore for this work, so the workflow is proved only with a test trust root. Teams also install from a commit until a release exists. The proposal is that the owner signs a skill and runs the example once before a release.

### C7: two options in the specification stay unbuilt
- owner: Bruk Habtu

`--emit-canonical` and `--allow-id-mismatch` are listed in `docs/spec.md` 9.1. The intent asks for the policy, organisation, digest and offline options, so neither is built here; `require_signer_id_match` covers the second for policy users. No other intent takes `--emit-canonical`, and whole-skill-signature drops the canonical form it would print. The proposal is to drop it for that reason, and to leave `--allow-id-mismatch` marked as planned.

### C8: offline verification trusts the local Sigstore cache unchecked
- owner: Bruk Habtu

In offline mode sigstore reads `trusted_root.json` from the user's cache with no TUF check. Whoever can write that cache can plant a certificate authority and a Rekor key, and forge any signer. The intent asks for offline verification. The proposal is to warn in the output (R18) and say in the specification that the cache must be protected and never restored from an untrusted CI cache. Using only the bundled trust root, or checking the cache against its TUF metadata, is the stricter choice the owner can make.

### C9: a bad or older signed release cannot be refused
- owner: Bruk Habtu

No rule names a digest or a version, so withdrawing one release means denying its signer or its whole `skill_id`, and an older genuine signature put back still verifies. No version pin, lockfile or signing date in the output is built here: the intent asks for the policy, organisation, digest and offline options. The proposal is to drop it from this intent, say so in the specification, and take printing the signed time and accepting an expected skill version up later.
