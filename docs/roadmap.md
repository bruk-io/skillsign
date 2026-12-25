# SkillSign Roadmap

This roadmap organizes SkillSign development into phases based on what unblocks users at each stage.

Prioritization criteria:
- **Who's blocked without this?** Everyone → P0, some users → P1, edge cases → P2
- **Can we add it later without breaking changes?** If yes, defer
- **What's the blast radius of getting it wrong?** Crypto/identity decisions are hard to change later

---

## Phase 1: MVP — "Can anyone sign and verify a skill?"

**Built.**

| # | Deliverable | Outcome |
|---|-------------|---------|
| 1 | Project scaffolding (pyproject, CI, test harness) | Built |
| 2 | Canonical form processor | Built, then replaced: every file of the skill is signed as raw bytes (Section 5) |
| 3 | Signed input digest (Section 5.2) | Built |
| 4 | Manifest reader (Section 7.3) | Built |
| 5 | OIDC sign-in (Section 4.1) | Built |
| 6 | Signing engine (Section 7.2.1) | Built |
| 7 | Sidecar writer (Section 6) | Built |
| 8 | Sidecar reader | Built |
| 9 | Verification engine (Section 8.2) | Built |
| 10 | TUF client | Built |
| 11 | `skillsign sign` command | Built |
| 12 | `skillsign verify` command | Built |
| 13 | `skillsign auth login` / `auth status` | Built. No session is kept |
| 14 | Exit codes (Section 9.3) | Built |
| 15 | Unit and integration tests | Built |

---

## Phase 2: Hardening — "Can we trust it?"

**Built.**

| # | Deliverable | Outcome |
|---|-------------|---------|
| 16 | `SKILL_ID_MISMATCH` check (Section 8.3) | Built |
| 17 | `--strict` mode (Section 8.2 step 10) | Built |
| 18 | Sidecar-exists guard and `--force` (Section 7.2.1) | Built |
| 19 | Error results with their exit codes | Built |
| 20 | `skillsign inspect` command | Built |
| 21 | `skillsign unsign` command | Built |
| 22 | `--format json` output | Built |
| 23 | `--quiet` flag | Built |
| 24 | Multi-file verification | Built |

---

## Phase 3: Adoption — "Can teams use it in CI?"

| # | Deliverable | Outcome |
|---|-------------|---------|
| 27 | Policy engine (Section 10) | Built |
| 28 | `signer_org` matching (Section 10.2) | Built |
| 29 | `max_age_days` (Section 10.1) | Built |
| 30 | `--policy` and `--signer-org` flags | Built |
| 31 | `--policy-digest` pinning | Built |
| 32 | `--offline-age-skip` flag | Built |
| 33 | `--emit-canonical` flag (Section 9.1) | Planned |
| 34 | `require_signer_id_match` policy field | Built, for a whole policy file |
| 35 | GitHub Actions example workflow | Built: [`example/ci`](https://github.com/bruk-io/skillsign/tree/main/example/ci) |
| 36 | PyPI package | Planned |
| 37 | Homebrew tap | Planned |

---

## Phase 4: Ecosystem — "Can the community build on it?"

Features from Section 12 (Known Limitations) of the specification that required a decision.

| # | Deliverable | Spec ref | Outcome |
|---|-------------|----------|---------|
| 38 | Co-signing support (signatures array) | Section 14 | **Dropped:** a second signature needs rules for how many signers must match, and nobody has asked for them. The sidecar is versioned, so it can be added later. |
| 39 | Dedicated exit code for structural errors | Section 12 | **Dropped:** `MALFORMED_SIDECAR` stays exit `1`. A separate code would break a script that tests for exit `1`, and the result name already tells the cases apart. |
| 40 | `signer_repo` / `signer_ref` policy fields | Section 10.1 | **Built.** |
| 41 | TOFU / signer pinning (M3) | Section 12 | **Dropped:** it would report success for a signer nobody stated, which `trust-policy.R1` forbids. A committed policy file is the reviewable pin. |
| 42 | NFC Unicode normalization (M12) | Section 12 | **Dropped:** it would let the bytes of a signed file change while the signature still verifies. |
| 43 | Registry specification | Section 12 M1, M2 | **Specified:** [the registry draft](registry-spec.md). Nothing in it is implemented. |
| 44 | Claude Code native integration | Section 9.4 | **Built** as hooks. |
| 45 | Non-GitHub identity providers | Section 4.2 | **Dropped:** email identities from another provider already work when the signer and issuer are named. Other identity forms are not accepted, under `trusted-verification.R4`. |

**Exit criteria:** v0.2 spec draft published. Breaking changes (if any) documented with migration path.

---

## Deferred

- **`--allow-id-mismatch`**: planned, not built. A policy with `require_signer_id_match: false` does this today.

## Not Planned

- **PGP/GPG support**: the Sigstore keyless model is the deliberate choice (Appendix A)
- **In-band signatures**: sidecar only, by design (Section 6)
- **Custom CA support**: Fulcio only, which keeps the trust model simple

## Not Built

- **Signature revocation**: a signature cannot be withdrawn (Section 4.3). A policy can refuse a signer or a `skill_id`, not one signature.

---

## How to Contribute

Open work is in the [issue tracker](https://github.com/bruk-io/skillsign/issues). Comment that you are working on an issue, and submit a pull request.
