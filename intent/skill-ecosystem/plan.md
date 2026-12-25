---
kind: plan
---
# Plan: SkillSign works beyond a single signer

Build this after trusted-verification, whole-skill-signature, owner-standards, hardened-delivery and trust-policy are on `main`, and before truthful-docs. Paths are those of the owner-standards layout. Where the code differs from them, follow the code, keep decisions in `domain`, I/O in `infra` and commands in `presentation`, and pass `scripts/check-architecture`.

No step waits on a concern. The one carried question, Q1, is in C1, and the requirements are written to its proposal.

owner-standards' behaviour test (`tests/integration/test_behaviour.py` with `tests/fixtures/behaviour/expected.json`) stays. Only step 4 changes what it records, and only the `--help` entries that the new command changes or adds; its pull request names them. Integration tests pass a fake `Edges` through the click context.

"The checks" below are `./entrypoint check`, which hardened-delivery adds. Never run `tests/e2e/`: it signs against real Sigstore.

## Files that change

- src/skillsign/domain/policy.py
- src/skillsign/domain/verify.py
- src/skillsign/domain/claude_code.py (new)
- src/skillsign/infra/claude_code.py (new)
- src/skillsign/presentation/cli.py
- src/skillsign/presentation/verify.py
- tests/conftest.py
- tests/unit/material.py
- tests/unit/test_digest.py
- tests/unit/test_policy.py
- tests/unit/test_verify.py
- tests/unit/test_claude_code.py (new)
- tests/integration/conftest.py
- tests/integration/test_verify.py
- tests/integration/test_cli.py
- tests/integration/test_hook.py (new)
- tests/fixtures/behaviour/expected.json
- tests/fixtures/claude_code/skill_event.json (new)
- tests/fixtures/claude_code/expansion_event.json (new)
- tests/fixtures/claude_code/README.md (new)
- README.md
- docs/spec.md
- docs/roadmap.md
- docs/index.md
- docs/registry-spec.md (new)
- mkdocs.yml

## Order of work

### Step 1: pin the signed bytes
- delivers: R14

Before any other change, add to `tests/unit/test_digest.py` a test with a literal expected value: the version 2 digest that `src/skillsign/domain/digest.py` builds for a fixed file list (one plain file, one executable), `skill_id` and `skill_version`. Compute the value from the code on `main` as it is when this step starts. The later steps do not change how the digest is built, how a sidecar is parsed or written, how a signature is made or how a skill directory is walked, so the signed bytes and the sidecar format stay as they were. If this test or an existing sidecar test then needs a new expected value, the step that caused it is wrong.

### Step 2: signer_repo and signer_ref in policy rules
- delivers: R2, R3, R4, R5

In `src/skillsign/domain/policy.py`, `Rule` gains `signer_repo` and `signer_ref`, accepted in `allow` and `deny` rules and checked in `Rule.__post_init__`, so that a rule built in code is held to them too. `signer_repo` matches `[a-z0-9-]+/[a-z0-9._-]+` in full, and its name is not `.` or `..`. `signer_ref` starts with `refs/` and holds none of `*`, `?`, `[`, `\`, `~`, `^`, `:`, `..`, a space or a control character. Anything else exits `10` while the policy is parsed. `decide` gains the keyword arguments `source_repository` (`owner/name` or `None`) and `source_ref` (a string or `None`). A rule naming either field does not match `None`. The repository is compared ignoring case, the ref exactly. Every field of a rule must match. What a rule must name to be valid (trust-policy.R6) does not change.

In `src/skillsign/domain/verify.py`, read extensions `1.3.6.1.4.1.57264.1.12` (source repository URI) and `1.3.6.1.4.1.57264.1.14` (source repository ref) from the verified certificate, each a DER UTF8String, with the decoder already used for the issuer. The repository counts only when the URI is exactly `https://github.com/<owner>/<name>`. An absent or undecodable extension is `None`. Never derive either from the SAN. `src/skillsign/presentation/verify.py` passes both to `decide`.

`make_test_cert` in `tests/conftest.py` gains optional source repository URI and ref arguments, and `tests/integration/conftest.py` passes them through. Cover matching in `tests/unit/test_policy.py`, the certificate reading in `tests/unit/test_verify.py` with constants in `tests/unit/material.py`, and the command's exit codes in `tests/integration/test_verify.py` and `tests/integration/test_cli.py`.

### Step 3: capture real hook events and write the hook's decisions

In an empty directory under `~/src/_/`, give Claude Code a temporary settings file whose `PreToolUse` (matcher `Skill`) and `UserPromptExpansion` hooks write standard input to a file. Change no user or repository setting. Capture, through the tool and typed: an ordinary project skill, a skill whose frontmatter `name` differs from its directory, a nested skill whose name clashes with a top-level one, a built-in command or skill, a `.claude/commands` file, a plugin skill, and a skill whose frontmatter `name` (not its directory) is also the name of a `.claude/commands` file, with a different body in each. Save one ordinary event of each kind as `tests/fixtures/claude_code/skill_event.json` and `tests/fixtures/claude_code/expansion_event.json`, with home paths, user names and session ids replaced, since the repository is public. Record in `tests/fixtures/claude_code/README.md` the Claude Code version and, for each case, the name string and `command_source` the event carried, and nothing else from the events; for the collision case, record also which of the two files Claude Code loaded. If an event cannot be captured, stop and tell the owner; do not write a fixture by hand. If a field differs from the spec's design (`tool_input.skill`, `command_name`), follow the event and say so in the pull request.

Then write `src/skillsign/domain/claude_code.py`, pure, using `str` or `PurePosixPath`:

- parse the event text into a skill name and, for a typed command, its `command_source`, or "not a skill load" (a `PreToolUse` for another tool, or an MCP prompt), raising on unreadable input, a missing field or an unknown event;
- list the places to search, given `cwd`, the project directory, the home directory and the config directory: `.claude` under `cwd`, under the project directory and under each parent of both, then the config directory, or `<home>/.claude` without one. Each has `skills/` and `commands/`. A name that is empty, contains a path separator or contains `..` is refused;
- read the frontmatter `name` from the first bytes of a `SKILL.md`: a plain or quoted one-line value, "none", or "unreadable";
- pick the skills whose directory name or frontmatter `name` equals the requested name, ignoring case;
- say whether a command file claims the name (`commands/<a>/<b>.md` claims `a:b`);
- turn the results for the skills found into allow or block, with a message naming the skill and each result, control characters escaped with `escape_path` from the whole-skill-signature work. When any skill is found, allow only when one of them has a directory of exactly the requested name, in the same case, and every one of them is VERIFIED; a block for want of that directory says so and names the directories that matched. When none is found, allow only when `--allow` applies: to a name it lists, when no command file claims it, no searched skill has an unreadable `name` and, for a typed command, `command_source` is `builtin`, `bundled` or `plugin`. A typed built-in skill reports `bundled`, not `builtin`.

Tests with no mocks and no I/O go in `tests/unit/test_claude_code.py`; they take the event text as literals copied from the captured events.

### Step 4: the hook command
- delivers: R6, R7, R8, R9

New `src/skillsign/infra/claude_code.py`: read `CLAUDE_PROJECT_DIR`, `CLAUDE_CONFIG_DIR` and the home directory, list each `skills/` directory for directories holding a `SKILL.md` (name matched ignoring case, links followed), read at most 64 KiB of each for its frontmatter, and list the command files. A directory that does not exist is empty; one that cannot be listed or a file that cannot be read raises `InfraError`. It imports nothing from `domain`.

In `src/skillsign/presentation/cli.py` add a `hook` group with `claude-code`, taking `--signer`, `--signer-issuer`, `--policy`, `--policy-digest` and a repeatable `--allow <name>`. It reads standard input and verifies every picked `SKILL.md` through the same stated-trust and policy path as `verify`, with the same `Edges`, including the strict mode a `max_age_days` policy needs. A relative `--policy` is refused. The policy is read once and `--policy-digest` checked as `verify` does. It exits `0` only when the event is not a skill load or the decision of step 3 allows. Otherwise it writes the message to standard error, also under `--quiet`, and exits `2`. When a skill is found, `--allow` never skips it, and a match by frontmatter `name` alone exits `2`.

It must not exit any other way, because Claude Code lets a skill load on most other codes. Catch every exception and interrupt around the whole command. The group class maps usage errors and aborts to `10`, so make it exit `2` when the command line is for `hook`: a mistyped option must block. Check the policy and signer options before looking for the skill.

`tests/integration/test_hook.py` runs the command through Click's test runner with temporary directories, the captured events, a fake `Edges` and the test trust root. Update the `--help` entries of `tests/fixtures/behaviour/expected.json` that the new group changes or adds.

### Step 5: the hook settings in the README
- delivers: R10

In `README.md`, add the settings block that registers `skillsign hook claude-code` for `PreToolUse` with matcher `Skill` and for `UserPromptExpansion`, each with `"onFailure": "block"`. The example states trust with `--signer` and `--signer-issuer`, or with a `--policy` path that is absolute and outside any repository, or anchored at `${CLAUDE_PROJECT_DIR}` with a `--policy-digest`, and says that whoever can edit the policy controls what the hook trusts. Check the block against the current Claude Code hooks documentation and run it in the scratch directory of step 3: once with a skill that must be blocked, from a subdirectory too, and once with `"disableAllHooks": true` in that directory's settings. State the lowest version that honours `onFailure` (the documentation said v2.1.295 when this was planned; check it). State that hooks in managed settings are the only install a settings file cannot turn off, that a user or project install is best effort, and, if the documentation still has them, point to `requiredMinimumVersion` and the managed setting that blocks skills-directory plugins. State what is not covered: each way named in C2; that plugin skills and built-in skills are blocked unless allowed, and that `--allow` does not verify them; that a single-file command is blocked, with or without `--allow`, unless a VERIFIED skill directory of exactly its name is found; that a skill called by a frontmatter `name` that differs from its directory is blocked, and is called by its directory name instead. State that `--signer` and `--signer-issuer` do not limit the repository that calls a reusable workflow, and advise `signer_repo` in a policy for one. State that the hook's exit `2` means blocked, whatever the result.

### Step 6: the draft registry specification
- delivers: R11

Write `docs/registry-spec.md`: how a registry proves who owns a namespace, how it stops an old sidecar being served again, and how it stops a version or format downgrade, with a statement at the top that nothing in it is implemented. Add it to `nav` in `mkdocs.yml`.

### Step 7: the v0.2 specification
- delivers: R12, R13

In `docs/spec.md`: head it v0.2; describe `signer_repo` and `signer_ref` with the certificate extensions, their accepted forms and that a `deny` rule naming them does not apply to a certificate without them (10.1, 10.4), and the hook (9). Replace the section 12 note that exit code granularity is missing with the statement that a structural error stays exit `1`, and remove the promises of NFC normalisation (12) and a `signatures` array (13). Say that trust on first use is absent because it would report success for a signer nobody stated. In section 12, add as known limitations: the ways the hook does not see a skill, that a settings file can switch it off, that an allowed name is not verified, that `--signer` does not limit a reusable workflow's caller, that nothing pins a version or withdraws a signature, and that the `max_age_days` rules are unchanged. Add a section listing each breaking change from v0.1 with what to do about it. Take the list from the accepted specs of all the intents and check each against the code, at least: `verify` needs stated trust, the SET is verified, a trust root that cannot be refreshed fails, only accepted signer forms can be named, every file named is checked and an argument that yields none exits `10`, sidecar version 2 covers the whole directory and older ones must be signed again with `--force`, only a `SKILL.md` can be signed, and `default: allow` is refused. Point `README.md` and `docs/index.md` at "v0.2 draft".

### Step 8: record each Phase 4 outcome
- delivers: R1

In `docs/roadmap.md`, mark deliverables 38 to 45 as the table in spec R1 says, with the reason for each dropped one (38, 39, 41, 42, 45). Update the Phase 4 row of the roadmap table in `README.md` to match, without co-signing, an exit code for structural errors or other identity providers.

## Risks

Step 4 is the riskiest: any path that ends in an exit other than `2` lets an unverified skill load without a word. Test bad input, a missing policy, an unknown option, an unavailable trust root and a raised internal error one by one.

- C1: the owner may overrule what is built or dropped, which changes steps 6 to 8 and possibly adds work.
- C2 and C3: the hook does not cover every load, and a settings file can switch it off.
- Claude Code can load a skill other than the one the hook verified; it was seen to reach a nested skill by a top-level skill's frontmatter `name`. Step 4 must keep the integration test for that case.
- C4: it depends on event fields, `command_source` values and `onFailure` that Claude Code can change. Step 3 needs a working Claude Code session.
- C5: every plugin and built-in skill needs `--allow`, and for the `Skill` tool an allowed name can be taken by a skill in a place the hook does not search.
- C6: repository matching applies only to policies that ask for it.
- C7: an older genuine release still verifies.

The earlier intents are not all on `main` as this is written, so `domain/policy.py`, `decide`, the `Edges` and `./entrypoint` may differ from what is assumed here. Read them before starting a step.

## Proof

- R1: read the Phase 4 table of `docs/roadmap.md` against the table in spec R1.
- R2, R3: `tests/unit/test_policy.py`: match, mismatch, case, and each malformed value, wildcards included, exiting `10`; `tests/unit/test_verify.py` and `tests/integration/test_verify.py`: values read from the certificate extensions, not the SAN.
- R4, R5: `tests/unit/test_policy.py`: absent values match no such rule; combinations in `allow` and `deny` rules; a `deny` rule with only a new field exits `10`.
- R6, R7: `tests/integration/test_hook.py`: a signed skill exits `0`; unsigned, changed and wrong-signer skills exit `2` for both events; a right and a wrong `--policy-digest`; an MCP prompt exits `0`.
- R8: `tests/integration/test_hook.py`: each case in the risks exits `2`, and so do no expected signer, a relative `--policy` and an unlistable skills directory.
- R9, unit and integration, both required: `tests/unit/test_claude_code.py` and `tests/integration/test_hook.py`. Unknown name blocked, allowed with `--allow`; a VERIFIED match by frontmatter `name` only blocked, with and without `--allow`, including the case the security review observed (`.claude/skills/dir-name` with `name: front-name`, a nested `sub/.claude/skills/front-name`, event name `front-name`); a VERIFIED directory match in another case blocked; a VERIFIED directory of exactly the name allowed, and blocked beside a command file that claims it or any workflow script (changed on 2026-12-25 from "allowed, beside a command file that claims it too": Claude Code loads the command in place of a skill with `disable-model-invocation` or unmatched `paths`; see the design in `spec.md`, corrected on branch `spec/skill-ecosystem`); blocked with `--allow` when a command file claims the name, a searched `name` is unreadable or `command_source` is a project or user one; `bundled` allowed with `--allow`; a skill under `CLAUDE_CONFIG_DIR` and one under `CLAUDE_PROJECT_DIR` outside `cwd` verified; every match verified when there are several; `..` and separators blocked.
- R10: read the README block; the runs of step 5 reported in the pull request.
- R11: read `docs/registry-spec.md` for the three subjects and the not-implemented statement; `make build-docs` succeeds.
- R12, R13: read `docs/spec.md` against R2 to R10, the concerns and each earlier spec's requirements.
- R14: the digest test of step 1 passes unchanged at the end.
- All: `./entrypoint check` passes.
