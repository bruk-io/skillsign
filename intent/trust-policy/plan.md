---
kind: plan
---
# Plan: Teams can state whom they trust

## Files that change

- src/skillsign/domain/identity.py (new)
- src/skillsign/domain/policy.py (new)
- src/skillsign/domain/verify.py
- src/skillsign/domain/digest.py
- src/skillsign/domain/exit_codes.py
- src/skillsign/infra/policy.py (new)
- src/skillsign/presentation/cli.py
- src/skillsign/presentation/output.py
- src/skillsign/presentation/verify.py
- tests/unit/test_policy.py (new)
- tests/unit/test_digest.py
- tests/unit/test_verify.py
- tests/unit/test_cli.py
- tests/unit/material.py
- tests/integration/conftest.py
- tests/integration/test_verify.py
- tests/integration/test_cli.py
- tests/integration/test_behaviour.py
- tests/integration/test_ci_example.py (new)
- tests/fixtures/behaviour/expected.json
- tests/fixtures/behaviour/material.json
- tests/e2e/test_sigstore_flow.py
- example/ci/verify-skills.yml (new)
- example/ci/.skillsign-policy.yaml (new)
- docs/spec.md
- README.md

## Order of work

Every step starts from a `main` that has the trusted-verification, whole-skill-signature, owner-standards and hardened-delivery work on it. The paths here are those of the owner-standards layout. Where the code differs from them, follow the code, keep decisions in `domain`, I/O in `infra` and commands in `presentation`, and pass `scripts/check-architecture`.

owner-standards' behaviour test (`tests/integration/test_behaviour.py` with `tests/fixtures/behaviour/expected.json`) stays. A step changes only the entries of `expected.json` (and `material.json` if needed) that its requirement deliberately changes, adds no other edit to what the test already checks, and its pull request names them. Click tests pass a fake `Edges` through the click context.

### Step 1: parse and evaluate a policy, with no I/O
- delivers: R3, R4, R6, R7, R8, R10, R15

Move `ExpectedSigner`, `_is_github_identity`, `_is_email_identity` and their patterns from `src/skillsign/domain/verify.py` to a new module `src/skillsign/domain/identity.py`, and import them back into `domain/verify.py`, so that the policy module can use them without importing verification.

In `src/skillsign/domain/digest.py`, `validate_skill_id` matches each segment with `fullmatch`, so that a trailing newline is refused.

New module `src/skillsign/domain/policy.py`:

- Frozen dataclasses `Rule` (action, `signer`, `issuer`, `signer_org`, `skill_id`, `max_age_days`) and `Policy` (rules, `require_signer_id_match`).
- `parse_policy(data: bytes) -> Policy`, raising `SkillSignError` with exit `10`. It refuses more than 64KB, bytes that are not UTF-8, and everything `strictyaml` refuses, with a schema that allows only the fields of the specification plus `issuer` and `skill_id`. `version` must be `1`. `rules` must be present and hold at least one rule. `default` must be present and `deny`, and `allow` gets its own message saying why. Each entry of `rules` has exactly one of `allow` and `deny`. `require_signer_id_match` is `true` or `false` and nothing else. `max_age_days` is ASCII digits, at least 1, and only in `allow`. `skill_id` passes `validate_skill_id` from `domain/digest.py`.
- R6 and R7 in `Rule.__post_init__`, so that a rule built in code is held to them too: an `allow` rule has `signer` with `issuer`, or `signer_org`; a `deny` rule names `signer`, `signer_org` or `skill_id`; a `signer` passes the identity check of `identity.py`; a `signer_org` is a lowercase GitHub owner name.
- `signer_org_policy(org) -> Policy`, one `allow` rule for that organisation, validated the same way.
- `decide(policy, *, signer, issuer, skill_id, signed_at, now, check_age) -> Decision`. The first rule whose every field matches decides, otherwise deny. `signer` and `issuer` are exact and case-sensitive. `skill_id` is exact in an `allow` rule and compared ignoring case in a `deny` rule. `signer_org` needs the issuer `https://token.actions.githubusercontent.com` and an identity of the form `https://github.com/{org}/{repo}/.github/workflows/...`, with `{org}` percent-decoded after the split and lowercased. `max_age_days` matches when `now - signed_at` is at most that many times 86400 seconds; with `check_age` false it is ignored. The decision says whether it allows, names the rule by its position or says none matched, and says whether an age limit was skipped.
- `effective_mode(policy, *, strict, offline, offline_age_skip) -> (strict, check_age)`. A policy with `max_age_days` makes `strict` true unless offline. Offline with `strict`, offline with `max_age_days` and no `offline_age_skip`, and `offline_age_skip` without `offline` each raise with exit `10`.

`tests/unit/test_policy.py` covers each accepted and refused form, with no mocks and no I/O, including invalid rules built directly and case variants of a denied `skill_id` ahead of a broad `allow`. `tests/unit/test_digest.py` covers the trailing newline.

### Step 2: take stated trust in verify and add --policy
- delivers: R1, R2, R5, R9, R11, R14, R16

In `src/skillsign/domain/verify.py`, add a frozen dataclass `Trust(signer: ExpectedSigner | None, policy: Policy | None)` that raises with exit `10` when both are `None`. `verify_skill` in `presentation/verify.py` (which already takes `edges`) and the checks it calls take it as the required keyword `trust` in place of `expected_signer`. `_verify_san_and_eku` compares with the expected signer and issuer only when there is one; it always compares the certificate's identity with the sidecar's `signer` and checks the EKU. The `issuer` in the result comes from `certificate_issuer(cert)`. `verify_skill` calls `effective_mode` before it reads anything, reads the clock once through `edges` and passes `now` in. After step 11, a new step 12 calls `decide` with the certificate's identity and issuer, the signed `skill_id` and the integrated time that the signed entry timestamp authenticated. A denial is `POLICY_FAIL` with an `error` that names the rule or says no rule matched.

In `src/skillsign/presentation/cli.py`, `--signer` and `--signer-issuer` stop being required by Click, and `verify` gains `--policy <file>`. Before any path is expanded: exit `10`, naming what is missing, for no trust or for only one of `--signer` and `--signer-issuer`; then read the policy file once through `src/skillsign/infra/policy.py` (at most 64KB plus one byte and only if it is a regular file, otherwise `InfraError` with exit `10`), parse it, and call `effective_mode`. No file is looked for unless `--policy` names it. When a policy is in use, an UNSIGNED result counts as exit `3` and keeps its name. `_EXIT_SEVERITY` already ranks `1`, `3`, `2`, `0`. Correct the comment on `EXIT_POLICY_FAIL` in `src/skillsign/domain/exit_codes.py`.

Update every `verify_skill` caller in `tests/` to pass `trust`, including `tests/e2e/test_sigstore_flow.py`, and any caller under `src/` that an earlier intent added.

### Step 3: turn a skill_id owner mismatch into a warning when the policy says so
- delivers: R17

In the verification code (`domain/verify.py` and `presentation/verify.py`), when the policy has `require_signer_id_match` false, step 11 adds its message to a `warnings` list in the result metadata and verification goes on to step 12. In `presentation/cli.py` and `presentation/output.py`, print each warning under the file in text output, whatever the result, and add `warnings` (a list) to each JSON entry. Step 5 uses the same list.

### Step 4: add --policy-digest and --signer-org
- delivers: R1, R12, R13, R14

In `src/skillsign/presentation/cli.py`, `--policy-digest` must be `sha256:` and 64 lowercase hex characters and needs `--policy`; the bytes read once are hashed with SHA-256, compared, and then parsed. `--signer-org <org>` builds the policy with `signer_org_policy` and exits `10` when given with `--policy`, `--signer` or `--signer-issuer`. It is the third way to state trust in R1, and it makes an unsigned file exit `3`.

### Step 5: expose --offline and --offline-age-skip
- delivers: R18, R19, R20

In `src/skillsign/presentation/cli.py`, accept `--offline` on the `cli` group and on `verify`, either one turning it on, and `--offline-age-skip` on `verify`. Pass both to `verify_skill`, which gains `offline_age_skip` and hands them to `effective_mode`. `src/skillsign/infra/tuf.py` already passes `offline` to sigstore, which then reads its cache or its bundled data, checks neither and refreshes nothing. Every offline verification adds to `warnings` that the cached trust data was not checked. When a matched rule's age limit was not checked, add that too. `sign` and `auth login` exit `10` when `--offline` was given, before they call any edge.

### Step 6: describe the policy and options as built
- delivers: R22

In `docs/spec.md`: 8.1 and 8.2 (three ways to state trust, step 12), 8.3 (the warning, without `--allow-id-mismatch` being claimed as built), 9.1 to 9.3 (the options, exit `10` cases, exit `3` for UNSIGNED under a policy), 10.1 to 10.5 (`skill_id` and `issuer`, `rules` required, `default: deny` only, `deny` matching `skill_id` ignoring case, both signer forms each with its issuer, R8's matching, the CI command), 11 (an organisation is any repository, branch or workflow of it, and a reusable workflow counts for its owner; so anyone who can call a public reusable workflow that signs what it is given can sign as it, from outside the organisation too; a `deny` for a `signer` blocks only that exact workflow file and ref; `skill_id` is what the signer says it is, with the `allow` then `deny` pattern of C3; an email signer's `skill_id` owner is not checked, whatever `require_signer_id_match` says; `require_signer_id_match: false` applies to every rule, and `--quiet` hides its warning; offline mode trusts the local Sigstore cache unchecked, so whoever can write it can forge any signer and it must not be restored from an untrusted CI cache; one signature or version cannot be withdrawn, and an older genuine one still verifies; whoever changes the policy changes the trust) and 13 (the eleven decisions of this spec as ones the owner can override). In `README.md`, show `--policy`, `--signer-org` and `--offline` with `verify`.

### Step 7: add the CI example
- delivers: R21

Do this after steps 1 to 6 are merged, because it pins a commit of `main` that holds them. New `example/ci/.skillsign-policy.yaml`: `version: 1`, `default: deny`, one `allow` rule with `signer: https://github.com/my-org/my-repo/.github/workflows/sign.yml@refs/heads/main` and `issuer: https://token.actions.githubusercontent.com`, with a comment saying to replace the signer. New `example/ci/verify-skills.yml`: triggers `pull_request` and `push` to `main`, `permissions: contents: read`, `actions/checkout` and `astral-sh/setup-uv` pinned to commit SHAs with their tags in comments, and an exact uv version. It checks out the repository to `repo` and `bruk-io/skillsign` at `<commit>` to `skillsign`, both with `persist-credentials: false`, so that SkillSign's own files are not searched. In `repo` it runs `uv run --frozen --no-dev --python 3.15 --project ../skillsign skillsign verify --policy .skillsign-policy.yaml --policy-digest sha256:<digest of the example policy> '**/SKILL.md'`, without `--quiet`, so the dependencies are those locked at that commit. Comments at its top say where each file goes, how to recompute the digest, that a change to both files changes the trust, so both need review (C4), that anyone able to call a reusable workflow named as signer can sign as it (C2), and that each skill sits below the repository root.

New `tests/integration/test_ci_example.py` reads the `verify` command from the workflow file, runs it through Click in a temporary repository holding the example policy and skills signed with the test trust root, and also checks that the digest in the workflow is that of the policy file, that each `uses:` and the SkillSign ref are pinned to 40 hex characters, that the uv version is exact and that the command uses `--frozen`. It includes an unsigned `.claude/skills/<name>/SKILL.md`, which fails. Link the example from `README.md`.

## Risks

- Step 2 is the riskiest. It makes the expected signer optional inside verification, so a mistake there gives VERIFIED with nothing trusted. `Trust` refusing to be empty, and keeping the certificate-to-sidecar and EKU checks unconditional, are what prevent it.
- Four intents land first, two of which rewrite `verify.py` and `cli.py`. Tasks must be built on the code as it is then, not as quoted here.
- skill-ecosystem adds repository and ref fields to the rules; `domain/policy.py` is where they go. MALFORMED_SIDECAR stays exit `1`.
- C1: a team wanting a deny list cannot write one.
- C2: `signer_org` trusts every workflow of an organisation, whoever calls it.
- C3: a `skill_id` rule does not tie a name to a path.
- C4: the CI example keeps the policy and its digest in one repository.
- C5: the age rules follow the specification although the signed time would allow an offline check.
- C6: the example is proved only with a test trust root.
- C7: `--emit-canonical` and `--allow-id-mismatch` stay unbuilt.
- C8: offline verification trusts the local cache unchecked.
- C9: one bad or older release cannot be refused.

## Proof

- R1: `tests/integration/test_cli.py`: no trust, `--signer` alone and `--signer-issuer` alone (also beside `--policy`) exit `10` with no VERIFIED; each of the three ways verifies. `tests/unit/test_verify.py`: an empty `Trust` raises.
- R2: `tests/integration/test_cli.py`: a denied good signature is POLICY_FAIL, exit `3`, naming the rule; a tampered, wrong-signer or malformed file under the same policy keeps its result and exit `1`; mixed files exit `1`, then `3`.
- R3, R4, R6, R7, R10: `tests/unit/test_policy.py`: first match, default, `skill_id` rules including case variants under `deny`, each refused rule shape (parsed and built in code) and `default: allow`. `tests/unit/test_digest.py`: a `skill_id` with a trailing newline is refused.
- R5: `tests/unit/test_policy.py` for case; `tests/integration/test_verify.py`: a sidecar naming an allowed signer over another certificate is not VERIFIED.
- R8: `tests/unit/test_policy.py`: Actions identity and issuer match; a person's URL, an email, another issuer and a percent-encoded slash do not; an uppercase value exits `10`.
- R9: `tests/unit/test_policy.py` for each malformed text; `tests/integration/test_cli.py`: a missing file, a directory and a file over 64KB exit `10` with no file result.
- R11: `tests/integration/test_cli.py`: without `--policy`, the outcome is the same with and without a permissive `.skillsign-policy.yaml` in the working directory, in a parent of the skill and beside `SKILL.md`; the one beside it is there before signing.
- R12: `tests/integration/test_cli.py`: right digest, wrong digest, bad form and digest without policy.
- R13: `tests/integration/test_cli.py`: the organisation verifies, another is POLICY_FAIL, and each conflicting option exits `10`.
- R14: `tests/integration/test_cli.py`: an unsigned file is UNSIGNED with exit `3` under `--policy` and `--signer-org`, and `2` with `--signer`.
- R15: `tests/unit/test_policy.py`: the boundary second, one past it, and each refused value.
- R16: `tests/integration/test_verify.py`: with `max_age_days` and no `--strict`, the fake Rekor query is made and a differing entry is INVALID_CERT.
- R17: `tests/integration/test_cli.py`: a mismatch is a warning in text and JSON under `false`, exit `1` when absent or `true`, and still POLICY_FAIL when no rule allows it.
- R18: `tests/integration/test_verify.py`: offline asks only for cached trust data, never queries Rekor, still rejects a bad signed entry timestamp, and is INVALID_CERT with no trust data.
- R19, R20: `tests/integration/test_cli.py`: each exit `10` case, `--offline sign` and `--offline auth login` calling no edge, the offline trust warning, and the age warning with `--offline-age-skip`.
- R21: `tests/integration/test_ci_example.py`: exit `0` when all are signed, non-zero for unsigned (also under `.claude/skills`), changed and another signer. By hand: in a checkout of `<commit>`, `uv run --frozen --no-dev --python 3.15 skillsign verify --help` lists the options.
- R22: read `docs/spec.md` against R1 to R20 and C2, C3, C8 and C9.
- All: `uv run ruff check . && uv run ruff format --check . && uv run mypy src/ && uv run pytest tests/unit tests/integration` passes, or `./entrypoint check` once hardened-delivery has added it.
