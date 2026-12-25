---
kind: spec
---
# Spec: SkillSign works beyond a single signer

This spec is built after the trusted-verification, whole-skill-signature, owner-standards, hardened-delivery and trust-policy intents, and before truthful-docs. It assumes their results exist.

## Requirements

### R1: the roadmap records an outcome for each Phase 4 deliverable

`docs/roadmap.md` marks each of deliverables 38 to 45 as built, specified or dropped, and each dropped one has its reason:

| # | Deliverable | Outcome |
|---|---|---|
| 38 | Co-signing | Dropped: a second signature needs rules for how many signers must match, and nobody has asked for them. The sidecar is versioned, so it can be added later. |
| 39 | Exit code for structural errors | Dropped: `MALFORMED_SIDECAR` stays exit `1`. A separate code would break a script that tests for exit `1`, and the result name already tells the cases apart. |
| 40 | `signer_repo` and `signer_ref` | Built (R2 to R5). |
| 41 | Trust on first use | Dropped: it would report success for a signer nobody stated, which `trust-policy.R1` forbids. A committed policy file is the reviewable pin. |
| 42 | NFC normalisation | Dropped: it would let the bytes of a signed file change while the signature still verifies. |
| 43 | Registry specification | Specified (R11). |
| 44 | Claude Code integration | Built as hooks (R6 to R10). |
| 45 | Non-GitHub identity providers | Dropped: email identities from another provider already work when the signer and issuer are named. Other identity forms are not accepted, under `trusted-verification.R4`. |

### R2: a policy rule with signer_repo matches only a certificate from that source repository

`signer_repo` is `owner/name` in lowercase: the owner is one or more of `a-z`, `0-9` and `-`, the name one or more of `a-z`, `0-9`, `-`, `_` and `.`, and the name is not `.` or `..`. It is compared, ignoring case, with the source repository in the certificate's Fulcio extension. Any other value in a policy exits `10`.

### R3: a policy rule with signer_ref matches only a certificate from that source ref

`signer_ref` is a full ref such as `refs/heads/main` or `refs/tags/v1`, compared exactly and case-sensitively with the source ref in the certificate's Fulcio extension. There are no wildcards. A value that does not start with `refs/`, or that holds `*`, `?`, `[`, `\`, `~`, `^`, `:`, `..`, a space or a control character, exits `10`.

### R4: a certificate without the extension does not match the field

An email signature, or any certificate without the source repository or ref, matches no rule that names `signer_repo` or `signer_ref`. This holds for `deny` rules too.

### R5: signer_repo and signer_ref combine with a rule's other fields

All fields in one rule must match, in `allow` and `deny` rules alike. The two fields do not count towards what `trust-policy.R6` requires a rule to name, so a `deny` rule with only `signer_repo` or `signer_ref` exits `10`.

### R6: the Claude Code hook blocks a skill that does not verify

`skillsign hook claude-code` reads a hook event from standard input. When Claude is about to load a skill through the `Skill` tool, any verification result other than VERIFIED exits `2`, with the skill and result on standard error, control characters escaped. The expected signer comes from `--signer` with `--signer-issuer`, or from `--policy`, which can be pinned with `--policy-digest` under the rules of `trust-policy.R12`.

### R7: the hook also checks a skill or command the user types

A `UserPromptExpansion` event for a slash command is judged the same way. An MCP prompt is let through.

### R8: the hook blocks when it cannot decide

Unreadable input, a missing or invalid policy, a relative `--policy` path, a digest that does not match, no expected signer, an unavailable trust root, a skills directory that cannot be listed or any internal error exits `2`.

### R9: a skill the hook cannot locate by its directory name is blocked unless it is allowed by name

A skill matches a requested name by its directory name or its frontmatter `name`, ignoring case. When any skill in the places the design searches matches, the hook exits `0` only when one of the matches has a directory of exactly the requested name, in the same case, and every match is VERIFIED. When the only matches are by frontmatter `name`, or by a directory name in another case, it exits `2`, even if they all verify, because Claude Code may then load a nested skill that the hook never saw.

A match does not allow the load while a command file in a searched place claims the name, by its path or its frontmatter `name`, or has a `name` that cannot be read, nor while a searched place holds a workflow script. That includes a command file beside the verified skill.

A name that matches no skill, including a plugin or built-in skill, exits `2` unless it was given to the hook with `--allow <name>`. `--allow` does not apply when a skill directory or a `.claude/commands` file in a searched place claims the name, when a searched skill has an unreadable `name`, when a searched place holds a workflow script, or when a typed command's `command_source` is not that of a built-in or plugin command (`builtin`, `bundled` or `plugin`).

### R10: the documented hook settings block when the hook itself fails, and say what they cannot stop

The settings in `README.md` register both events, set `"onFailure": "block"`, and name the policy by a path that is absolute or anchored at `${CLAUDE_PROJECT_DIR}`. The README states which Claude Code version that needs, that a user or project install is best effort because a settings file can turn hooks off and only managed settings are a gate, which ways of loading a skill are not covered, and that `--signer` and `--signer-issuer` do not limit the calling repository of a reusable workflow.

### R11: a draft registry specification exists

`docs/registry-spec.md` (new) says how a registry proves who owns a namespace, how it stops an old sidecar being served again, and how it stops a version or format downgrade. It says that nothing in it is implemented.

### R12: the specification is published as the v0.2 draft

`docs/spec.md` is headed v0.2 and describes `signer_repo`, `signer_ref` and the hook. It no longer promises co-signing, NFC normalisation or a separate exit code for structural errors for v0.2, states why trust on first use is absent, and lists as known limitations what areas of concern C2, C3, C5, C6 and C7 of this spec describe.

### R13: the v0.2 draft lists each breaking change from v0.1 with what to do about it

It covers the changes made by the other intents as well, such as the required signer and the new sidecar version.

### R14: a signature that verified before this work still verifies

This work changes neither the signed bytes nor the sidecar format.

## Design

Paths follow the layout the owner-standards intent requires: `domain` is pure, `infra` does I/O and cannot import `domain`, and `presentation` joins them.

### Decisions taken for the owner

The owner can override any of these.

1. `MALFORMED_SIDECAR` stays exit `1`, so deliverable 39 is dropped. The same holds in every intent.
2. `.git` stays covered by the skill signature (`whole-skill-signature.R1`). The hook leaves nothing out, so a skill that is the root of its own repository is blocked where it is cloned.
3. The hook takes `--signer` with `--signer-issuer`, or `--policy` with an optional `--policy-digest`. It does not take `--signer-org`: a policy with `signer_org` does the same.
4. The hook refuses a relative `--policy`, because it runs wherever Claude has moved.
5. `--allow` never covers a name that something on disk claims, or a typed command from a user or project source.
6. A `deny` rule cannot name only `signer_repo` or `signer_ref` (`trust-policy.R6` is unchanged).
7. The behaviour test that owner-standards adds is kept. The only recorded output this work changes is that of `--help`.
8. The hook needs a verified directory of exactly the requested name. A signed skill called by a frontmatter `name` that differs from its directory is blocked, and is loaded by its directory name instead.

### Source repository and ref

The values come from Fulcio extensions `1.3.6.1.4.1.57264.1.12` (source repository URI) and `1.3.6.1.4.1.57264.1.14` (source repository ref), never from parsing the SAN, because a reusable workflow's SAN names the workflow's repository rather than the caller's. A value counts only when the URI is `https://github.com/<owner>/<name>`. The two fields join the policy rules in `src/skillsign/domain/policy.py`, which the trust-policy intent adds. The certificate is read in `src/skillsign/domain/verify.py`.

### Claude Code hook

`src/skillsign/domain/claude_code.py` (new) holds the pure part: read an event into a skill name, list the directories to search, pick the skills whose name matches, and turn results into allow or block. `src/skillsign/infra/claude_code.py` (new) reads the environment and the home directory, lists the skills and command files in those directories, and reads each skill's frontmatter `name` within a size limit. `src/skillsign/presentation/cli.py` gains the `hook claude-code` command, which calls the same verification as `verify` with the same `Edges`, so whole-directory signatures and policy apply unchanged.

The searched places are `.claude/skills` under the event's `cwd`, under `CLAUDE_PROJECT_DIR` and under each parent of both, and `skills` under `CLAUDE_CONFIG_DIR`, or under `~/.claude` when that is not set. Command files are looked for in the `commands` directory beside each. A skill matches a name by its directory name or its frontmatter `name`, ignoring case, but only a directory of exactly the name lets it through (R9). The security review observed why, on Claude Code 2.1.358: with `.claude/skills/dir-name` holding `name: front-name`, and `sub/.claude/skills/front-name`, a `Skill` call for `front-name` after a read under `sub/` loaded the nested skill, with no `sub:` prefix. A typed command carries the directory name of the skill, so `/front-name` for that top-level skill arrives as `dir-name` and is judged by it. A command file that claims the name blocks, whether or not a skill matches, and so does any workflow script, a `.js` file directly in the `workflows` directory beside each. A name containing a path separator or `..` is blocked, so a nested skill whose name has a path in it cannot be allowed. Not searched: nested `.claude/skills`, `.claude/commands` and `.claude/workflows` below `cwd`, `--add-dir` directories, enterprise skills, skills synced from claude.ai and plugin skills. The `Skill` event's name is read from `tool_input.skill` and the typed command's from `command_name`; the task that builds this captures real events first and uses them as test fixtures, because the `Skill` tool's input is not documented.

**Changed on 2026-12-25, after this spec was accepted.** The design said that a command file needs no rule of its own when a skill matches, since the directory of exactly the name must be there and verify. That rested on Claude Code preferring a skill to a command of the same directory, which is false. On Claude Code 2.1.358, a signed skill with `disable-model-invocation: true`, or with `paths` that nothing had matched, was passed over for an unsigned `.claude/commands/<name>.md`, and also for an unsigned `.claude/workflows` script of that `meta.name`, while the hook exited `0`. A workflow's name is stated in JavaScript, where escapes, template literals and a repeated key all count, so it is not read and any script blocks.

### Documents

The registry draft is added to the navigation in `mkdocs.yml`. `docs/spec.md`, `docs/roadmap.md` and `README.md` change with the behaviour.

### Tests

The matching and hook decisions have unit tests with no mocks and no I/O. Integration tests run the commands with a fake `Edges` and the test trust root, with certificates carrying the repository and ref extensions. In `tests/fixtures/behaviour/expected.json` only the `--help` entries that the new command changes or adds are updated.

## How each constraint in the intent is met

| Constraint | Met by |
|---|---|
| Existing signatures keep verifying, or fail with a clear message. | This work leaves signed bytes and the sidecar format alone (R14). The message for older sidecar versions, and the exit code of a malformed sidecar, stay as the whole-skill-signature intent has them. |

## Open questions from intent

### Q1: Which Phase 4 items still make sense after the security findings?
- answer: carried

Carried to C1, with the proposal the requirements are written to.

## Areas of concern

### C1: the choice of which Phase 4 items to build is a proposal
- owner: Bruk Habtu

The intent does not say which items survive. The proposal is the table in R1: build 40 and 44, specify 43, drop 38, 39, 41, 42 and 45. It follows the security review, which asks for repository and ref matching and an enforcing hook and puts co-signing last. It stands unless the owner overrides it.

### C2: the hook does not see every way a skill is read
- owner: Bruk Habtu

Claude can read a `SKILL.md` or run a bundled script without the `Skill` tool, and a skill preloaded into a subagent raises no event. A file can also change between the check and the load. A skill's description is put into context without any call. A skill folder with `.claude-plugin/plugin.json` can load as a plugin with its own agents, hooks and MCP servers, with no event for it. A skill in a place the hook does not search can share a name with a signed one that it does search. The hook narrows the gap and cannot close it; only removing an unsigned skill directory does. Requiring a directory of exactly the name closes the case where a frontmatter `name` led to a nested skill. It relies on Claude Code giving a bare name to the directory of that name that the hook found: which file loads when a nested skill has the same directory name is not recorded, and the hook searches every parent, which may include places Claude Code does not load from. The documents say so (R10, R12).

### C3: a settings file can switch the hook off
- owner: Bruk Habtu

`disableAllHooks` in a settings file stops user and project hooks, so a repository can carry it, and `onFailure` does not help when the hook never runs. Only hooks set in managed settings cannot be turned off that way. The proposal is to say so and to call any other install best effort (R10).

### C4: the hook depends on Claude Code behaviour
- owner: Bruk Habtu

The event fields, `command_source` values and `onFailure` belong to Claude Code and can change. Without `onFailure`, a hook that times out or fails to start lets the skill load. The input fields of the `Skill` tool are not in the hooks documentation.

### C5: blocking what cannot be located is noisy, and an allowed name is not verified
- owner: Bruk Habtu

A signed skill whose frontmatter `name` differs from its directory is blocked when Claude calls it by that `name`. Every plugin and built-in skill a person uses needs `--allow`. An allowed name is not verified, and for the `Skill` tool, whose event has no documented source, a skill from a place the hook does not search can use an allowed name. The proposal is to stay closed and add plugin lookup later if the list proves a burden.

### C6: repository matching is opt-in
- owner: Bruk Habtu

`--signer`, `--signer-org` and a rule without `signer_repo` trust the SAN, which for a reusable workflow names the workflow's repository. Where outsiders can call a shared signing workflow, their run gets a matching certificate. The proposal is to advise `signer_repo` for reusable workflows and record the limit. Showing the source repository in output, or comparing the `skill_id` owner with it, is not built; the second could make existing signatures fail.

### C7: nothing pins a skill's version or withdraws a signature
- owner: Bruk Habtu

Someone who can write to a skill directory can put back an older genuine release, or another skill from the same signer, and the hook exits `0`. No rule names a version or digest, so one bad release cannot be withdrawn. The registry draft only describes a remedy for a registry. The `max_age_days` rules also stay as trust-policy has them; this work does not take up the revisit its C5 proposes. The proposal is to record all three as limitations (R12) and leave a version pin and a denylist for a later intent.
