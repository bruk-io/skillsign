# SkillSign

Cryptographic signing and verification for Claude Code SKILL.md files using Sigstore keyless signing.

## Key Documents

| Document | Location | Purpose |
|---|---|---|
| Specification | `docs/spec.md` | v0.2 draft — the source of truth for all behavior |
| Roadmap | `docs/roadmap.md` | 4 phases, with the outcome of each deliverable |
| Security Plugin | `plugins/security/` | 6 agents + 7 skills for spec security review |
| Architecture | `architecture/` | C4 model in LikeC4 DSL (21 files, 17 views), see `docs/architecture.md` |

## Project Conventions

- **Language:** Python 3.15+
- **Package manager:** UV (required)
- **CLI framework:** Click
- **Formatting:** ruff with black profile
- **Type hints:** Mandatory
- **Layout:** src layout: the package is `src/skillsign/`, with `domain/`, `infra/` and `presentation/`, and `app.py` wiring them
- **Commands:** `./entrypoint setup`, `test`, `check` and `doctor`
- **License:** MIT

## Agent Roster

Agents are defined in their respective plugins. Each has an explicit `model` in its frontmatter.

| Agent | Model | Purpose |
|---|---|---|
| `crypto-reviewer` | Opus | Signing/verification protocols, Sigstore integration |
| `identity-reviewer` | Opus | Signer identity, SAN matching, namespace security |
| `policy-reviewer` | Opus | Policy engine design, rule evaluation, CLI flag interactions |
| `input-surface-reviewer` | Opus | YAML parsing security, canonical form, size limits |
| `attack-researcher` | Opus | Threat modeling, supply chain attacks, TOCTOU |
| `consistency-checker` | Opus | Cross-references, terminology, exit code mappings |

## How Work Gets Done

Work goes through the asdlc plugin (installed with `/plugin marketplace add bruk-io/asdlc`, then `/plugin install asdlc@asdlc`): an intent, then its spec, its plan and its tasks, each accepted as a pull request before the next is written.

Model assignment:
- **Opus** — Judgment, architecture, security review
- **Sonnet** — Implementation, code review
- **Haiku** — Explore-only (codebase search, context gathering)

## Architecture

The C4 model lives in `architecture/` — see `docs/architecture.md` for the full overview.

Validate with: `./entrypoint check`

## Spec Quick Reference

- **Signed content:** Section 5 — every file of the skill's directory, as raw bytes, listed with its hash and executable bit
- **Signing:** Section 7 — file list → digest → OIDC → Fulcio cert → ECDSA sign → Rekor log → sidecar (version 2)
- **Verification:** Section 8 — stated trust → sidecar parse → files and digest → ECDSA → SET → cert chain → signer and issuer → skill_id owner → policy
- **Claude Code hook:** Section 9.4; **trust policies:** Section 10; **where the code differs:** Section 16
- **Exit codes:** 0=VERIFIED, 1=hard failure, 2=UNSIGNED, 3=POLICY_FAIL, 10=CLI error
- **Verification results:** VERIFIED, TAMPERED, INVALID_CERT, IDENTITY_MISMATCH, UNSIGNED, POLICY_FAIL, SKILL_ID_MISMATCH, MALFORMED_SIDECAR
