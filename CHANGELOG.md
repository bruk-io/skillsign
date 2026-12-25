# Changelog

## 0.2.1 (unreleased)

Changes since v0.2.0. Read "Breaking changes" before upgrading: skills signed with v0.2.0 must be signed again, and every `verify` must say whom you trust. [The v0.2.0 advisory](docs/advisory-v0.2.0.md) is a draft that describes what the old release accepts.

### Breaking changes to the command line

- `verify` needs stated trust: `--signer` with `--signer-issuer`, `--signer-org`, or `--policy`. Without one it exits `10`.
- A signature covers every file of the skill directory, not only `SKILL.md`. Changing, adding or removing a file, or its executable bit, is `TAMPERED`. Links and special files inside a skill are refused.
- The sidecar is version 2 and lists the signed files. A version 1 sidecar is not accepted (`MALFORMED_SIDECAR`): the author signs again with `sign --force`.
- Only a `SKILL.md` can be signed.
- Files are hashed as they are. The v0.2.0 normalisation of line endings, trailing space and byte order mark is gone, so those changes are now `TAMPERED`.
- A skill may hold at most 1,000 files, 10,000 entries, 50 MiB and 64 directory levels.
- A sidecar must be byte for byte what `sign` writes.
- A directory argument now checks every `SKILL.md` at any depth. Patterns also match hidden directories and ignore case. An argument that matches nothing exits `10`, even when others match.
- A trust root that cannot be refreshed now fails. v0.2.0 fell back to the cache. `--offline` asks for the cache.
- Text output shows the issuer and ends with the number of files checked. JSON rows of `verify` add `issuer` and `warnings`, and `sign` adds `files`.
- `skillsign.yaml` is refused if it holds a control, format or line separator character, or a key or value written over several lines.
- Python 3.15 or later is required. Windows is not supported: commands that read skills exit `10`.

### Verification

- The signed entry timestamp from Rekor is verified, so the time in a sidecar can no longer be made up.
- `--strict` requires the log entry's signature, certificate and digest to be those of the sidecar. v0.2.0 compared the digest only.
- The certificate must name the signer and issuer you expect, or ones a policy allows.
- Characters that could disguise output are escaped.
- A certificate must carry one signed certificate timestamp (SCT) from a certificate transparency log of the trust root.
- The signed entry timestamp is checked only with the Rekor key its log ID names, and Rekor keys and Fulcio authorities are used only for times inside their validity periods.
- The certificate chain is built from the trust root alone. `verify` no longer uses the sidecar's `certificate_chain`.
- `sigstore` is required at exactly 4.6.0.

### Added

- `--policy` and `--policy-digest`: trust policy files with `allow` and `deny` rules on signer, issuer, organisation, `skill_id`, source repository, ref and age. Unsigned files exit `3` under a policy, `--signer-org` included.
- `--signer-org`, `--offline` and `--offline-age-skip`.
- `skillsign hook claude-code`, which blocks Claude Code from loading a skill that does not verify.
- A CI example in [`example/ci`](example/ci/verify-skills.yml).

### Fixed

- A link loop or an unlistable directory inside one signed skill no longer ends a `verify` of several skills.
- A policy value written over several lines is refused. It could take in the rules below it.
- A path with `..` is no longer taken to be inside a signed skill when it leads out of it. An unsearchable directory reached that way was dropped without a message, with exit `0`.

### Library API

The package moved to `src/skillsign` with `domain`, `infra`, `presentation` and `app` parts, and the old modules are gone. The command line entry point is `skillsign.app:cli`.

| v0.2.0 | Now |
|---|---|
| `skillsign.verify.verify_skill(skill_file, *, offline, strict)` returns `(result, dict)` | `skillsign.presentation.verify.verify_skill(skill_file, *, edges, trust, offline, offline_age_skip, strict)` returns `Outcome(result, details)` |
| `skillsign.verify.VerificationResult`, `exit_code_for(result)` | `skillsign.domain.verify.VerificationResult`, `exit_code_for(result, *, under_policy=False)` |
| `skillsign.signing.sign_skill(skill_file, *, force)` returns a `dict` | `skillsign.presentation.sign.sign_skill(skill_file, *, edges, force, on_files)` returns a `Sidecar` |
| `skillsign.sidecar.read_sidecar`, `write_sidecar` with a `dict` | `skillsign.presentation.skills.read_sidecar`, `write_sidecar` with a `skillsign.domain.sidecar.Sidecar` |
| `skillsign.manifest.read_manifest` returns `(skill_id, skill_version)` | `skillsign.presentation.skills.read_manifest` returns a `Manifest` |
| `skillsign.digest.compute_digest(canonical_bytes, skill_id, skill_version)` | `skillsign.domain.digest.compute_skill_digest(entries, skill_id, skill_version)` |
| `skillsign.canonical` | removed |

- Trust must be stated: `Trust(signer, policy)` from `skillsign.domain.verify`, with `ExpectedSigner(identity, issuer)` from `skillsign.domain.identity` or a `Policy` from `skillsign.domain.policy`. A `Trust` with neither raises.
- `edges` says how to reach Sigstore, the network and the clock. `skillsign.app.real_edges()` gives the real ones.
