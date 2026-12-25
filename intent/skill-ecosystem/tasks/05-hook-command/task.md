---
kind: task
step: 4
delivers: [R6, R7, R8, R9]
depends: [04-hook-decisions]
size: 5
---
# Task: Add the skillsign hook claude-code command

## What to build

Step 4 of the plan in `intent/skill-ecosystem/plan.md`; requirements R6 to R9 of the spec. It uses `src/skillsign/domain/claude_code.py`. The paths are those of the owner-standards layout. The trusted-verification, whole-skill-signature, owner-standards, hardened-delivery and trust-policy intents must be on `main` first; do not start before they are. Where the code differs from the paths below, follow the code, keep decisions in `domain`, I/O in `infra` and commands in `presentation`, and pass `scripts/check-architecture`.

It is a 5 because every failure path, including ones Click handles before the command body runs, must end in exit `2`. It is not split: a command that reached `main` with only some failure paths closed would let an unverified skill load without a word.

- `src/skillsign/infra/claude_code.py` (new): read `CLAUDE_PROJECT_DIR`, `CLAUDE_CONFIG_DIR` and the home directory, list each `skills/` directory for directories holding a `SKILL.md` (name matched ignoring case, links followed), read at most 64 KiB of each for its frontmatter, and list the command files. A directory that does not exist is empty; one that cannot be listed, or a file that cannot be read, raises `InfraError`. It imports nothing from `domain`.
- `src/skillsign/presentation/cli.py`: a `hook` group with `claude-code`, taking `--signer`, `--signer-issuer`, `--policy`, `--policy-digest` and a repeatable `--allow <name>`. There is no `--signer-org`. It reads standard input and verifies every picked `SKILL.md` through the same stated-trust and policy path as `verify`, with the same `Edges`, including the strict mode a `max_age_days` policy needs. A relative `--policy` is refused. The policy is read once and `--policy-digest` checked as `verify` does.

It exits `0` only when the event is not a skill load or the decision allows. Otherwise it writes the message to standard error, also under `--quiet`, and exits `2`. When a skill is found, `--allow` never skips it. A VERIFIED result does not by itself allow: only a directory of exactly the requested name does, so pass the decision each picked skill's directory name as listed on disk, and for `--allow` the command files and every searched skill's `name`. It must not exit any other way, because Claude Code lets a skill load on most other codes. Catch every exception and interrupt around the whole command. The group class maps usage errors and aborts to `10`, so make it exit `2` when the command line is for `hook`: a mistyped option must block. Check the policy and signer options before looking for the skill.

`tests/integration/test_hook.py` (new) runs the command through Click's test runner with temporary directories, the captured events, a fake `Edges` and the test trust root.

owner-standards' behaviour test stays. In `tests/fixtures/behaviour/expected.json` change only the `--help` entries that the new group changes or adds, and name them in the pull request.

## Done when

- A signed skill exits `0`; unsigned, changed and wrong-signer skills exit `2` for both events, with the skill and result on standard error, also under `--quiet`.
- An MCP prompt and a `PreToolUse` for another tool exit `0`.
- Each of these exits `2`, with its own test: unreadable input, a missing policy, an invalid policy, a relative `--policy`, a wrong `--policy-digest`, no expected signer, an unknown option, an unavailable trust root, an unlistable skills directory, a raised internal error and an interrupt.
- An unknown name exits `2` and, with `--allow`, `0`; with `--allow` it still exits `2` when a command file claims the name or `command_source` is a project or user one.
- A skill under `CLAUDE_CONFIG_DIR` and one under `CLAUDE_PROJECT_DIR` outside `cwd` are each verified, and a failing one exits `2` even when allowed.
- An integration test builds the case the security review observed (`.claude/skills/dir-name`, signed, with `name: front-name`, and an unsigned `sub/.claude/skills/front-name`, `cwd` at the project root): a `Skill` event for `front-name` exits `2`, with and without `--allow front-name`, and one for `dir-name` exits `0`.
- A failing skill matched by frontmatter `name` beside a VERIFIED directory of the requested name exits `2`.
- Two skills with the same name must both verify.
- Usage errors of the other commands still exit `10`.
- The only entries of `expected.json` that change are `--help` entries, and the pull request names them.
- `./entrypoint check` passes, and nothing under `tests/e2e/` was run (it signs against real Sigstore).
