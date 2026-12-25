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
| 39 | Exit code for structural errors | Built (R2, R3). |
| 40 | `signer_repo` and `signer_ref` | Built (R4 to R7). |
| 41 | Trust on first use | Dropped: it would report success for a signer nobody stated, which `trusted-verification.R1` forbids. A committed policy file is the reviewable pin. |
| 42 | NFC normalisation | Dropped: it would let the bytes of a signed file change while the signature still verifies. |
| 43 | Registry specification | Specified (R13). |
| 44 | Claude Code integration | Built as hooks (R8 to R12). |
| 45 | Non-GitHub identity providers | Dropped: email identities from another provider already work when the signer and issuer are named. Other identity forms are not accepted, under `trusted-verification.R4`. |

### R2: a MALFORMED_SIDECAR result exits 4

This holds for `verify` and `inspect`, in text, JSON and quiet modes. No other result exits `4`.

### R3: across several files, exit 4 ranks below 1 and above 3

The order is `1`, then `4`, then `3`, then `2`, then `0`. An error that exits `10` behaves as before.

### R4: a policy rule with signer_repo matches only a certificate from that source repository

`signer_repo` is `owner/name` in lowercase. It is compared, ignoring case, with the source repository in the certificate's Fulcio extension. An uppercase or otherwise malformed value in a policy exits `10`.

### R5: a policy rule with signer_ref matches only a certificate from that source ref

`signer_ref` is a full ref such as `refs/heads/main` or `refs/tags/v1`, compared exactly and case-sensitively with the source ref in the certificate's Fulcio extension. A value that does not start with `refs/` exits `10`.

### R6: a certificate without the extension does not match the field

An email signature, or any certificate without the source repository or ref, matches no rule that names `signer_repo` or `signer_ref`.

### R7: signer_repo and signer_ref combine with a rule's other fields

All fields in one rule must match, in `allow` and `deny` rules alike.

### R8: the Claude Code hook blocks a skill that does not verify

`skillsign hook claude-code` reads a hook event from standard input. When Claude is about to load a skill through the `Skill` tool, any verification result other than VERIFIED exits `2`, with the skill and result on standard error. The expected signer comes from a policy file or from `--signer` and `--signer-issuer`.

### R9: the hook also checks a skill or command the user types

A `UserPromptExpansion` event for a slash command is judged the same way. An MCP prompt is let through.

### R10: the hook blocks when it cannot decide

Unreadable input, a missing or invalid policy, no expected signer, an unavailable trust root or any internal error exits `2`.

### R11: a skill the hook cannot locate is blocked unless it is allowed by name

A name with no skill directory on disk, including a plugin or built-in skill, exits `2` unless it was given to the hook with `--allow <name>`. When a name matches several directories, each one must verify.

### R12: the documented hook settings block when the hook itself fails

The settings in `README.md` register both events and set `"onFailure": "block"`, and the README states which Claude Code version that needs and which ways of loading a skill are not covered.

### R13: a draft registry specification exists

`docs/registry-spec.md` (new) says how a registry proves who owns a namespace, how it stops an old sidecar being served again, and how it stops a version or format downgrade. It says that nothing in it is implemented.

### R14: the specification is published as the v0.2 draft

`docs/spec.md` is headed v0.2 and describes exit `4`, `signer_repo`, `signer_ref` and the hook. It no longer promises co-signing or NFC normalisation for v0.2, and states why trust on first use is absent.

### R15: the v0.2 draft lists each breaking change from v0.1 with what to do about it

It covers the changes made by the other intents as well, such as the required signer, the new sidecar version and exit `4`.

### R16: a signature that verified before this work still verifies

This work changes neither the signed bytes nor the sidecar format.

## Design

### Exit code

`src/skillsign/exit_codes.py` gains `EXIT_MALFORMED = 4`. The mappings in `src/skillsign/verify.py`, the severity order in `src/skillsign/cli.py` and the error class for malformed sidecars in `src/skillsign/errors.py` use it. The owner-standards work may have moved these by then; the change follows them. Click's own usage errors stay `10`.

### Source repository and ref

The values come from Fulcio extensions `1.3.6.1.4.1.57264.1.12` (source repository URI) and `1.3.6.1.4.1.57264.1.14` (source repository ref), never from parsing the SAN, because a reusable workflow's SAN names the workflow's repository rather than the caller's. A value counts only when the URI is `https://github.com/<owner>/<name>`. The two fields join the policy rules in the policy module the trust-policy intent adds, with matching kept pure and certificate reading at the edge.

### Claude Code hook

`src/skillsign/claude_code.py` (new) holds the pure part: read an event into a skill name, list the directories that name could mean, and turn results into allow or block. `src/skillsign/cli.py` gains the `hook claude-code` command, which checks which directories exist and calls the same verification as `verify`, so whole-directory signatures and policy apply unchanged.

A skill name is looked up as `.claude/skills/<name>` under the event's `cwd` and each of its parents, and under `~/.claude/skills/<name>`. A name containing a path separator or `..` is blocked. Plugin skills, built-in skills and single-file commands are not looked up in this version, so they need `--allow`. The `Skill` event's name is read from `tool_input.skill` and the typed command's from `command_name`; the task that builds this captures a real event of each first and uses those as test fixtures.

### Documents

The registry draft is added to the navigation in `mkdocs.yml`. `docs/spec.md`, `docs/roadmap.md` and `README.md` change with the behaviour.

### Tests

The matching and hook decisions have unit tests with no mocks and no I/O. Integration tests run the commands against the test trust root, with certificates carrying the repository and ref extensions.

## How each constraint in the intent is met

| Constraint | Met by |
|---|---|
| Existing signatures keep verifying, or fail with a clear message. | This work leaves signed bytes and the sidecar format alone (R16). The message for older sidecar versions belongs to the whole-skill-signature intent. A malformed one still says MALFORMED_SIDECAR (R2). |

## Open questions from intent

### Q1: Which Phase 4 items still make sense after the security findings?
- answer: carried

Carried to C1, with the proposal the requirements are written to.

## Areas of concern

### C1: the choice of which Phase 4 items to build is a proposal
- owner: Bruk Habtu

The intent does not say which items survive. The proposal is the table in R1: build 39, 40 and 44, specify 43, drop 38, 41, 42 and 45. It follows the security review, which asks for repository and ref matching and an enforcing hook and puts co-signing last. It stands unless the owner overrides it.

### C2: exit 4 changes what a script sees
- owner: Bruk Habtu

A script that tests for exit `1` exactly will no longer catch a malformed sidecar. A script that tests for non-zero is unaffected. The proposal is to accept this in v0.2 and list it as a breaking change (R15).

### C3: the hook does not enforce every way a skill is read
- owner: Bruk Habtu

Claude can read a `SKILL.md` or run a bundled script without the `Skill` tool, and a skill preloaded into a subagent raises no event. A file can also change between the check and the load. The hook narrows the gap and cannot close it; the documents say so (R12).

### C4: the hook depends on Claude Code behaviour
- owner: Bruk Habtu

The event fields and `onFailure` belong to Claude Code and can change. Without `onFailure`, a hook that times out or fails to start lets the skill load. The input fields of the `Skill` tool are not in the hooks documentation.

### C5: blocking what cannot be located is noisy
- owner: Bruk Habtu

Every plugin and built-in skill a person uses needs `--allow`, and an allowed name is not verified. The proposal is to stay closed and add plugin lookup later if the list proves a burden.
