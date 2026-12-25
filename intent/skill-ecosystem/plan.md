---
kind: plan
---
# Plan: SkillSign works beyond a single signer

Build this after trusted-verification, whole-skill-signature, owner-standards, hardened-delivery and trust-policy are on `main`, and before truthful-docs. Paths and names below are those in the accepted specs and plans. If owner-standards moved or renamed something, follow the code and keep the behaviour.

No step waits on a concern. The one carried question, Q1, is in C1, and the requirements are written to its proposal.

"The checks" below are `./entrypoint check`, which hardened-delivery adds. Never run `tests/e2e/`: it signs against real Sigstore.

## Files that change

- src/skillsign/exit_codes.py
- src/skillsign/errors.py
- src/skillsign/verify.py
- src/skillsign/cli.py
- src/skillsign/policy.py
- src/skillsign/claude_code.py (new)
- tests/conftest.py
- tests/integration/conftest.py
- tests/integration/test_verify.py
- tests/integration/test_cli.py
- tests/integration/test_hook.py (new)
- tests/unit/test_digest.py
- tests/unit/test_sidecar.py
- tests/unit/test_verify.py
- tests/unit/test_cli.py
- tests/unit/test_policy.py
- tests/unit/test_claude_code.py (new)
- tests/fixtures/claude_code/skill_event.json (new)
- tests/fixtures/claude_code/expansion_event.json (new)
- README.md
- docs/spec.md
- docs/roadmap.md
- docs/index.md
- docs/registry-spec.md (new)
- mkdocs.yml

## Order of work

### Step 1: pin the signed bytes
- delivers: R16

Before any other change, add to `tests/unit/test_digest.py` a test with a literal expected value: the version 2 digest that `src/skillsign/digest.py` builds for a fixed file list (one plain file, one executable), `skill_id` and `skill_version`. Compute the value from the code on `main` as it is when this step starts. The later steps do not edit `digest.py`, `sidecar.py`, `signing.py` or `skill_tree.py`, so the signed bytes and the sidecar format stay as they were. If the test or an existing sidecar test then needs a new expected value, the step that caused it is wrong.

### Step 2: exit 4 for a malformed sidecar
- delivers: R2, R3

In `src/skillsign/exit_codes.py` add `EXIT_MALFORMED: int = 4` and take MALFORMED_SIDECAR out of the comment on `EXIT_FAILURE`. In `src/skillsign/errors.py`, `MalformedSidecarError` passes `EXIT_MALFORMED`, which covers `inspect`. In `src/skillsign/verify.py`, map `VerificationResult.MALFORMED_SIDECAR` to it in the table behind `exit_code_for`. In `src/skillsign/cli.py`, the severity order becomes `1`, `4`, `3`, `2`, `0` (`_EXIT_SEVERITY = {0: 0, 2: 1, 3: 2, 4: 3, 1: 4}`). An exit `10` still stops the run at once, and Click usage errors stay `10`.

This changes what two earlier requirements say: whole-skill-signature.R11 gives a version 1 sidecar exit `1`, and trust-policy.R2 lists MALFORMED_SIDECAR under `1`. Both now give `4`. Change the assertions that expect `1` for a malformed sidecar, version 1 included, in `tests/unit/test_sidecar.py`, `tests/unit/test_verify.py`, `tests/unit/test_cli.py`, `tests/integration/test_verify.py` and `tests/integration/test_cli.py`. Change no other assertion.

### Step 3: signer_repo and signer_ref in policy rules
- delivers: R4, R5, R6, R7

In `src/skillsign/policy.py`, accept `signer_repo` and `signer_ref` in `allow` and `deny` rules. `signer_repo` must be `owner/name` with no uppercase letter, and `signer_ref` must start with `refs/`. Anything else exits `10` while the policy is parsed. The facts the evaluator reads gain `source_repository` (`owner/name` or `None`) and `source_ref` (a string or `None`). A rule naming either field does not match `None`. The repository is compared ignoring case, the ref exactly. Every field of a rule must match. What a rule must name to be valid (trust-policy.R6) does not change: the two new fields neither satisfy it nor replace `signer`, `signer_org` or `issuer`.

In `src/skillsign/verify.py`, read extensions `1.3.6.1.4.1.57264.1.12` (source repository URI) and `1.3.6.1.4.1.57264.1.14` (source repository ref) from the verified certificate, each a DER UTF8String, with the decoder already used for the issuer (`_der_utf8_content`). The repository counts only when the URI is exactly `https://github.com/<owner>/<name>`. An absent or undecodable extension is `None`. Never derive either from the SAN.

`make_test_cert` in `tests/conftest.py` gains optional source repository URI and ref arguments, and `tests/integration/conftest.py` passes them through. Cover matching in `tests/unit/test_policy.py`, and the certificate reading and the command's exit codes in `tests/integration/test_verify.py` and `tests/integration/test_cli.py`.

### Step 4: capture real hook events and write the hook's decisions

In an empty directory under `~/src/_/`, give Claude Code a temporary settings file whose `PreToolUse` (matcher `Skill`) and `UserPromptExpansion` hooks write standard input to a file, then use one skill through the tool and type one slash command. Save both events as `tests/fixtures/claude_code/skill_event.json` and `tests/fixtures/claude_code/expansion_event.json`, with home paths, user names and session ids replaced, since the repository is public. Record the Claude Code version. If either event cannot be captured, stop and tell the owner; do not write a fixture by hand. If a field differs from the spec's design (`tool_input.skill`, `command_name`), follow the event and say so in the pull request.

Then write `src/skillsign/claude_code.py`, pure, with no file, environment or clock access:

- parse the event text into a skill name, or "not a skill load" (a `PreToolUse` for another tool, or an MCP prompt), raising on unreadable input, a missing field or an unknown event;
- list the candidate directories for a name, given `cwd` and the home directory: `.claude/skills/<name>` under `cwd` and each parent, then `~/.claude/skills/<name>`; a name that is empty, contains a path separator or contains `..` is refused;
- turn the results for the directories found, and the `--allow` names, into allow or block with a message naming the skill and result.

Add it to the pure side of whatever import check owner-standards set up. Tests with no mocks and no I/O go in `tests/unit/test_claude_code.py`; they take the event text as literals copied from the captured events.

### Step 5: the hook command
- delivers: R8, R9, R10, R11

In `src/skillsign/cli.py` add a `hook` group with `claude-code`, taking `--signer`, `--signer-issuer`, `--policy` and a repeatable `--allow <name>`. It reads standard input, builds the candidates, keeps the directories that hold a `SKILL.md` (name matched ignoring case), and verifies every such file through the same stated-trust and policy path as `verify`, including the strict mode a `max_age_days` policy needs. It exits `0` only when the event is not a skill load, or every file found is VERIFIED, or none is found and the name is in `--allow`. `--allow` never skips a skill that is on disk. Otherwise it writes the skill and each result to standard error, also under `--quiet`, and exits `2`.

It must not exit any other way, because Claude Code lets a skill load on most other codes. Catch every exception and interrupt around the whole command. `_SkillSignGroup` maps usage errors and aborts to `10`, so make it exit `2` when the command line is for `hook`: a mistyped option must block. Check the policy and signer options before looking for the skill.

`tests/integration/test_hook.py` runs the command through Click's test runner with temporary directories, the captured events and the test trust root.

### Step 6: the hook settings in the README
- delivers: R12

In `README.md`, add the settings block that registers `skillsign hook claude-code` for `PreToolUse` with matcher `Skill` and for `UserPromptExpansion`, each with `"onFailure": "block"`. Check the block against the current Claude Code hooks documentation and run it once in the scratch directory of step 4 with a skill that must be blocked. State the lowest Claude Code version that honours `onFailure`, taken from its documentation or changelog, not guessed. State what is not covered: reading a `SKILL.md` or running a bundled script without the `Skill` tool, skills preloaded into a subagent, a file changed between check and load, and that plugin skills, built-in skills and single-file commands are blocked unless named with `--allow`, which does not verify them. Add exit `4` to the exit code table.

### Step 7: the draft registry specification
- delivers: R13

Write `docs/registry-spec.md`: how a registry proves who owns a namespace, how it stops an old sidecar being served again, and how it stops a version or format downgrade, with a statement at the top that nothing in it is implemented. Add it to `nav` in `mkdocs.yml`.

### Step 8: the v0.2 specification
- delivers: R14, R15

In `docs/spec.md`: head it v0.2; describe exit `4` and the new order (sections 8.3 and 9.3), `signer_repo` and `signer_ref` with the certificate extensions (10.1, 10.4) and the hook (9). Remove the section 12 notes that exit code granularity is missing and the promises of NFC normalisation (12) and a `signatures` array (13). Say that trust on first use is absent because it would report success for a signer nobody stated. Add a section listing each breaking change from v0.1 with what to do about it. Take the list from the accepted specs of all the intents and check each against the code, at least: `verify` needs stated trust, the SET is verified, a trust root that cannot be refreshed fails, only accepted signer forms can be named, every file named is checked and an argument that yields none exits `10`, sidecar version 2 covers the whole directory and older ones must be signed again with `--force`, only a `SKILL.md` can be signed, `default: allow` is refused, and a malformed sidecar exits `4`. Point `README.md` and `docs/index.md` at "v0.2 draft".

### Step 9: record each Phase 4 outcome
- delivers: R1

In `docs/roadmap.md`, mark deliverables 38 to 45 as the table in spec R1 says, with the reason for each dropped one (38, 41, 42, 45). Update the Phase 4 row of the roadmap table in `README.md` to match, without co-signing or other identity providers.

## Risks

Step 5 is the riskiest: any path that ends in an exit other than `2` lets an unverified skill load without a word. Test bad input, a missing policy, an unknown option, an unavailable trust root and a raised internal error one by one.

- C1: the owner may overrule what is built or dropped, which changes steps 7 to 9 and possibly adds work.
- C2: scripts that test for exit `1` miss a malformed sidecar; step 8 lists it.
- C3 and C4: the hook does not cover every load, and depends on event fields and `onFailure` that Claude Code can change. Step 4 needs a working Claude Code session.
- C5: every plugin and built-in skill needs `--allow`.

The five earlier intents are not all on `main` as this is written, so `policy.py`, the stated-trust argument of `verify_skill`, the version 2 digest and `./entrypoint` may differ from what is assumed here. Read them before starting a step. The diagram `architecture/views/dynamic/error-malformed-sidecar.likec4` still says exit `1` after this work; truthful-docs, built next, corrects the diagrams.

## Proof

- R1: read the Phase 4 table of `docs/roadmap.md` against the table in spec R1.
- R2: `tests/integration/test_cli.py`: a malformed and a version 1 sidecar exit `4` from `verify` and `inspect` in text, JSON and quiet modes. `tests/unit/test_verify.py`: no other result maps to `4`.
- R3: `tests/unit/test_cli.py`: the severity order; `tests/integration/test_cli.py`: mixed files give `1` over `4` and `4` over `3`.
- R4, R5: `tests/unit/test_policy.py`: match, mismatch, case, and each malformed value exiting `10`; `tests/integration/test_verify.py`: values read from the certificate extensions, not the SAN.
- R6, R7: `tests/unit/test_policy.py`: absent values match no such rule; combinations in `allow` and `deny` rules.
- R8, R9: `tests/integration/test_hook.py`: signed skill exits `0`; unsigned, changed and wrong-signer skills exit `2` for both events; an MCP prompt exits `0`.
- R10: `tests/integration/test_hook.py`: each case in the risks exits `2`, and so does no expected signer.
- R11: `tests/unit/test_claude_code.py` and `tests/integration/test_hook.py`: unknown name blocked, allowed with `--allow`, two directories of one name both verified, `..` and separators blocked.
- R12: read the README block; run it once in Claude Code and see a skill blocked.
- R13: read `docs/registry-spec.md` for the three subjects and the not-implemented statement; `make build-docs` succeeds.
- R14, R15: read `docs/spec.md` against R2 to R12 and against each earlier spec's requirements.
- R16: the digest test of step 1 passes unchanged at the end.
- All: `./entrypoint check` passes.
