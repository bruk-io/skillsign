---
kind: task
step: 3
delivers: [R4, R5, R6, R7]
size: 3
---
# Task: Match signer_repo and signer_ref in policy rules

## What to build

Step 3 of the plan in `intent/skill-ecosystem/plan.md`; requirements R4 to R7 of the spec. The paths and names are those of the accepted plans of the earlier intents (trusted-verification, whole-skill-signature, owner-standards, hardened-delivery, trust-policy), which must be on `main` first. If `main` has moved or renamed one, follow the code and keep the behaviour.

- `src/skillsign/policy.py` (added by trust-policy): accept `signer_repo` and `signer_ref` in `allow` and `deny` rules. `signer_repo` must be `owner/name` with no uppercase letter, and `signer_ref` must start with `refs/`. Anything else exits `10` while the policy is parsed. The facts the evaluator (`decide`) reads gain `source_repository` (`owner/name` or `None`) and `source_ref` (a string or `None`). A rule naming either field does not match `None`. The repository is compared ignoring case, the ref exactly and case-sensitively. Every field of a rule must match. What a rule must name to be valid (trust-policy.R6) does not change: the two new fields neither satisfy it nor replace `signer`, `signer_org` or `issuer`.
- `src/skillsign/verify.py`: read extensions `1.3.6.1.4.1.57264.1.12` (source repository URI) and `1.3.6.1.4.1.57264.1.14` (source repository ref) from the verified certificate, each a DER UTF8String, with the decoder already used for the issuer (`_der_utf8_content`), and pass them to the evaluator. The repository counts only when the URI is exactly `https://github.com/<owner>/<name>`. An absent or undecodable extension is `None`. Never derive either from the SAN: a reusable workflow's SAN names the workflow's repository, not the caller's.
- `make_test_cert` in `tests/conftest.py` gains optional source repository URI and ref arguments, and `tests/integration/conftest.py` passes them through.

Keep matching pure and certificate reading at the edge. Cover matching in `tests/unit/test_policy.py`, and the certificate reading and the command's exit codes in `tests/integration/test_verify.py` and `tests/integration/test_cli.py`. Do not split the policy fields from the certificate reading across pull requests: a `deny` rule whose field is never filled would silently not apply.

## Done when

- A rule with `signer_repo` matches only a certificate from that repository, ignoring case; a rule with `signer_ref` only that exact ref.
- An uppercase or malformed `signer_repo`, and a `signer_ref` not starting with `refs/`, exit `10`.
- A certificate without the extension, with an undecodable one or with a non-GitHub URI matches no rule that names the field.
- All fields of one rule must match, in `allow` and in `deny` rules.
- A rule with only the new fields is refused as it would be without them.
- A test shows the values come from the certificate extensions when the SAN names a different repository or ref.
- `./entrypoint check` passes, and nothing under `tests/e2e/` was run (it signs against real Sigstore).
