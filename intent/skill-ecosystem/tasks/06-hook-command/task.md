---
kind: task
step: 5
delivers: [R8, R9, R10, R11]
depends: [05-hook-decisions]
size: 5
---
# Task: Add the skillsign hook claude-code command

## What to build

Step 5 of the plan in `intent/skill-ecosystem/plan.md`; requirements R8 to R11 of the spec. It uses `src/skillsign/claude_code.py`. The paths and names are those of the accepted plans of the earlier intents (trusted-verification, whole-skill-signature, owner-standards, hardened-delivery, trust-policy), which must be on `main` first. If `main` has moved or renamed one, follow the code and keep the behaviour.

In `src/skillsign/cli.py` add a `hook` group with a `claude-code` command taking `--signer`, `--signer-issuer`, `--policy` and a repeatable `--allow <name>`. It reads standard input, builds the candidate directories (from the event's `cwd` and the home directory), keeps those that hold a `SKILL.md` (name matched ignoring case), and verifies every such file through the same stated-trust and policy path as `verify`, including the strict mode a `max_age_days` policy needs. It exits `0` only when the event is not a skill load, or every file found is VERIFIED, or none is found and the name is in `--allow`. `--allow` never skips a skill that is on disk. Otherwise it writes the skill and each result to standard error, also under `--quiet`, and exits `2`.

It must not exit any other way, because Claude Code lets a skill load on most other codes. Catch every exception and interrupt around the whole command. `_SkillSignGroup` maps usage errors and aborts to `10`, so make it exit `2` when the command line is for `hook`: a mistyped option must block. Check the policy and signer options before looking for the skill.

`tests/integration/test_hook.py` (new) runs the command through Click's test runner with temporary directories, the captured events and the test trust root.

This is a 5 because every failure path, including ones Click handles before the command body runs, must end in exit `2`. It is not split: a command that reached `main` with only some failure paths closed would let an unverified skill load without a word.

## Done when

- A signed skill exits `0`; unsigned, changed and wrong-signer skills exit `2` for both events, with the skill and result on standard error, also under `--quiet`.
- An MCP prompt and a `PreToolUse` for another tool exit `0`.
- Each of these exits `2`, with its own test: unreadable input, a missing policy, an invalid policy, no expected signer, an unknown option, an unavailable trust root, a raised internal error and an interrupt.
- An unknown name exits `2` and, with `--allow`, `0`; a failing skill on disk exits `2` even when allowed.
- Two directories with the same name must both verify.
- Usage errors of the other commands still exit `10`.
- `./entrypoint check` passes, and nothing under `tests/e2e/` was run (it signs against real Sigstore).
