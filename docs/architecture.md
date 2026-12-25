# Architecture

SkillSign's architecture is modeled using the [C4 methodology](https://c4model.com/) and built with [LikeC4](https://likec4.dev/).

The interactive architecture site is available at [architecture/](../../architecture/).

## Overview

The model covers four levels:

- **System Context** — Actors (skill author, skill consumer), the SkillSign system, and external systems (Claude Code, GitHub Actions OIDC, Sigstore Dex, Fulcio, Rekor, TUF root)
- **Containers** — CLI tool, skill files, TUF cache
- **Components** — 11 components inside the CLI (auth handler, skill tree and digest, signing engine, Sigstore signer, verification engine, policy engine, sidecar manager, manifest reader, TUF client, Rekor client, Claude Code hook)
- **Dynamic Views** — 14 flows covering signing, verification, policy evaluation and the error paths

## Verification Results

The dynamic views show how each of the 8 verification results comes about:

| Result | Exit Code | Meaning |
|--------|-----------|---------|
| `VERIFIED` | 0 | Signature valid, identity confirmed |
| `TAMPERED` | 1 | A file changed, added or removed after signing |
| `INVALID_CERT` | 1 | Signed timestamp, certificate chain or trust root failure |
| `IDENTITY_MISMATCH` | 1 | Certificate does not match the expected signer and issuer, or the sidecar |
| `SKILL_ID_MISMATCH` | 1 | The `skill_id` owner is not the signer's owner |
| `MALFORMED_SIDECAR` | 1 | Sidecar file is unparseable or missing fields |
| `UNSIGNED` | 2 | No sidecar file found (3 under a policy) |
| `POLICY_FAIL` | 3 | Signature valid but policy rejects it |
