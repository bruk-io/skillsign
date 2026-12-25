# SkillSign Specification — v0.1 (Draft)

> A trust and signing standard for Claude Code SKILL.md files

---

## 1. Motivation

Claude Code skills — distributed as `SKILL.md` files — are increasingly being shared via npm, GitHub repositories, and informal channels. These files are not documentation. When loaded by Claude Code, they are executed as instructions with access to the filesystem, shell, network, and any configured tools. The ecosystem currently treats them as inert config files, which is the wrong mental model and an emerging security gap.

The threat model includes:

- **Tampered skills**: a legitimate skill modified after publication to inject malicious instructions
- **Impersonation**: a skill claiming to be from a trusted author or organisation without any verifiable proof
- **Supply chain compromise**: a transitive dependency in an npm skill package that has been taken over
- **Runtime instruction injection**: a skill that pulls remote content at execution time to update its own instructions

This specification defines a signing and verification standard for SKILL.md files that establishes authorship, integrity, and a chain of custody — without requiring authors to manage long-lived private keys.

---

## 2. Scope

**In scope for v0.1:**
- Signing and verification of `SKILL.md` files
- Keyless signing with a GitHub identity or an email identity via OIDC (Sigstore-compatible)
- Detached signature storage via sidecar file
- A canonical serialization format for signing

**Out of scope for v0.1 (reserved for future versions):**
- `CLAUDE.md` agent configs
- MCP server manifests
- Identities other than GitHub URLs and email addresses
- A public registry (specified separately)

---

## 3. Definitions

| Term | Definition |
|------|------------|
| **Artifact** | A `SKILL.md` file intended for distribution and consumption by Claude Code |
| **Signer** | A GitHub user or organization that asserts authorship or endorsement of an artifact |
| **Signature** | A cryptographic assertion that a specific signer produced or endorsed a specific artifact at a specific time |
| **Certificate** | A short-lived X.509 certificate issued by Fulcio (Sigstore's CA) binding a signing key to a GitHub identity |
| **Transparency Log** | An append-only, publicly auditable log (Rekor) recording all signatures |
| **Canonical Form** | The normalized byte representation of a SKILL.md file used as signing input |

---

## 4. Identity and Key Management

SkillSign uses **keyless signing via Sigstore**. Signers never manage long-lived private keys.

### 4.1 Flow

1. The signer authenticates with GitHub via OIDC
2. Sigstore's Fulcio CA issues a short-lived certificate (valid ~10 minutes) binding an ephemeral keypair to the signer's verified GitHub identity
3. The signer uses the ephemeral key to sign the artifact's canonical form
4. The signature and certificate are recorded in Rekor (Sigstore's transparency log)
5. The ephemeral private key is discarded

### 4.2 Identity Claims

The certificate Subject Alternative Name (SAN) encodes the signer's identity. The SAN type depends on the OIDC provider used during signing:

- **Interactive sign-in (via Dex)**: Email SAN (RFC822Name) — the user's email address (e.g., `user@gmail.com`). This includes signing in with GitHub: the certificate carries the account's email address, not a `https://github.com/{username}` URL.
- **GitHub Actions**: URI SAN — `https://github.com/{org}/{repo}/.github/workflows/{workflow}.yml@refs/heads/{branch}`

This means skills can be signed by a human developer (with an email identity) or automatically signed in CI, all with verifiable identity.

The certificate also records the URL of the OIDC issuer that authenticated the signer, in the Fulcio extension `1.3.6.1.4.1.57264.1.8` (a DER UTF8String) or the older `1.3.6.1.4.1.57264.1.1` (the bare string).

A verifier names who it trusts by **both** values:

- **Identity** (`--signer`): either a GitHub identity, a `https://github.com/...` URL exactly as it appears in the SAN, or an email identity, the exact address. Nothing else can be named. A GitHub identity has the `https` scheme, the host `github.com` and a path of non-empty segments (no `.` or `..`) that starts with an owner name (ASCII letters, digits, `-` and `_`, starting with a letter or digit; GitHub Enterprise Managed User logins contain `_`), with no query or fragment, so a workflow on a branch or tag with `#` in its name cannot be named. An email identity has a local part of dot-separated ASCII atoms without `/`, and a domain of two or more labels whose last is at least two letters (or an `xn--` label). Anything else exits `10`. There are no patterns, prefixes or organisation shorthands, and matching is case-sensitive.
- **Issuer** (`--signer-issuer`): the issuer URL, exactly. No issuer is trusted by default. Examples are `https://github.com/login/oauth` (interactive sign-in with GitHub, where the identity is an email address), `https://accounts.google.com` and `https://token.actions.githubusercontent.com` (GitHub Actions).

### 4.3 Revocation

A signature cannot be withdrawn: a certificate's short life limits when its key can sign, but what was signed during it keeps verifying, and `verify` consults no revocation list or denylist. The transparency log provides an audit trail. Consumers can check Rekor directly or rely on a registry that indexes and monitors the log.

---

## 5. Canonical Form

Signatures are computed over a deterministic, normalized representation of the skill file — not raw bytes. This prevents signature breakage from trivial formatting differences (trailing newlines, line endings, editor whitespace) while ensuring meaningful changes invalidate the signature.

### 5.1 Normalization Rules

1. Verify the SKILL.md file does not exceed 1MB (1,048,576 bytes). If the file exceeds this limit, signing and verification MUST fail with exit code `10`. This prevents denial-of-service via oversized input.
2. Parse the SKILL.md file as UTF-8. If the file contains invalid UTF-8 byte sequences, signing MUST fail with exit code `10`.
3. If a UTF-8 BOM (`\xEF\xBB\xBF`) is present at the start of the file, it MUST be stripped before further processing.
4. Normalize line endings: replace all `\r\n` (CRLF) sequences with `\n`, then replace any remaining bare `\r` (CR) with `\n`.
5. Strip trailing whitespace from each line. "Whitespace" for this purpose means ASCII space (`\x20`) and horizontal tab (`\x09`) only. Unicode whitespace characters are not stripped.
6. Strip all trailing `\n` characters from the end of the file, then append exactly one `\n`.
7. Encode as UTF-8 bytes.
8. If the resulting canonical form contains any null byte (`\x00`), signing MUST fail with exit code `10`.

An empty SKILL.md file (zero bytes, or containing only whitespace/newlines) normalizes to a single `\n` byte. This is valid and may be signed.

The canonical form is what is hashed and signed. Because signatures are stored in a detached sidecar file, no stripping or exclusion logic is required — the SKILL.md file is signed exactly as-is after normalization.

### 5.2 Signed Input

The digest is computed over the following exact byte sequence:

```
"skillsign:v1" + \x00 + canonical_bytes + \x00 + skill_id_bytes + \x00 + skill_version_bytes
```

Where:
- `"skillsign:v1"` is a fixed ASCII domain separator (12 bytes), prefixed to prevent cross-protocol confusion and aid future version migration
- `canonical_bytes` is the UTF-8 encoded canonical form of the SKILL.md file (Section 5.1)
- `skill_id_bytes` is the UTF-8 encoded value of the `skill_id` field, trimmed of leading and trailing ASCII whitespace (space `\x20` and horizontal tab `\x09` only, matching Section 5.1 step 5)
- `skill_version_bytes` is the UTF-8 encoded value of the `skill_version` field, trimmed of leading and trailing ASCII whitespace (space `\x20` and horizontal tab `\x09` only, matching Section 5.1 step 5)
- `\x00` is a single null byte separator
- There is no trailing separator after `skill_version_bytes`

SHA-256 is applied to this concatenated byte sequence to produce a 32-byte digest. **The cryptographic signature is computed over the 32-byte SHA-256 digest, not the raw concatenated byte sequence.** This follows Sigstore convention.

The `skill_id` and `skill_version` values MUST NOT contain null bytes (`\x00`). If either field contains a null byte after trimming, signing MUST fail with exit code `10`. Similarly, the canonical form MUST NOT contain null bytes after normalization — if null bytes are present, signing MUST fail with exit code `10`.

`skill_id` is case-sensitive — `github.com/Anthropic/foo` and `github.com/anthropic/foo` produce different digests. However, because GitHub usernames and org names are case-insensitive, signers SHOULD use lowercase for the owner segment to avoid identity confusion. `skill_id` MUST contain only ASCII characters in the range U+0001–U+007F (printable ASCII, null excluded). Non-ASCII characters in `skill_id` are rejected at signing time to prevent Unicode homoglyph attacks.

`skill_id` MUST conform to the format `{host}/{owner}/{name}` with exactly three slash-separated segments. Validation rules:
- Each segment MUST match the pattern `[a-zA-Z0-9._-]+` (one or more alphanumeric, dot, underscore, or hyphen characters)
- No segment may be `..` or `.`
- `host` MUST contain at least one `.` (e.g., `github.com`)
- The total length of `skill_id` MUST NOT exceed 255 characters

Skills with `skill_id` values that fail validation MUST be rejected at signing time with exit code `10`.

This ensures a valid signature for `github.com/org/skill-a` cannot be reused for `github.com/org/skill-b` even if the file contents are identical.

### 5.3 Cryptographic Algorithm

SkillSign v0.1 uses the following fixed algorithm suite, matching Sigstore/Fulcio's current issuance:

- **Key type**: ECDSA P-256 (as issued by Fulcio via the ephemeral keypair)
- **Digest algorithm**: SHA-256
- **Signature input**: the 32-byte SHA-256 digest (see Section 5.2). The ECDSA signature is computed directly over these 32 bytes — implementations MUST NOT re-hash the digest before signing (i.e., use a "prehash" or "raw" signing mode, not a "hash-then-sign" mode that would double-hash).
- **Signature format**: DER-encoded ECDSA signature (`SEQUENCE { INTEGER r, INTEGER s }`) as defined by RFC 3279. This is the default output format of most ECDSA libraries and matches Sigstore/Fulcio convention.
- **Signature encoding**: the DER-encoded signature bytes are encoded as standard Base64 as defined in RFC 4648 §4, with no line breaks.

Algorithm agility is not supported in v0.1. A sidecar with a different algorithm suite MUST be rejected with `MALFORMED_SIDECAR`.

### 5.4 What Is Not Normalized

Content, structure, and ordering of the markdown body are preserved exactly. Only whitespace and line endings are normalized. A change to any instruction, section heading, or code block produces a different digest and invalidates all existing signatures.

---

## 6. Signature Storage

Signatures are stored exclusively in detached sidecar files. The SKILL.md file itself is never modified by the signing process, keeping the artifact clean for model consumption and making git history readable.

### 6.1 Sidecar File

The signature is stored in a file with the `.skillsign` extension, co-located with the skill file:

```
SKILL.md
SKILL.md.skillsign
```

The `.skillsign` file is YAML 1.2. Parsers MUST use YAML 1.2 semantics — notably, bare `yes`/`no`/`on`/`off` are plain strings in YAML 1.2, not booleans. The `certificate` and `signature` values below are truncated for illustration — real values will be significantly longer:

**YAML parsing restrictions**: To prevent parsing ambiguities from being used to bypass verification, parsers MUST:
- Reject files with duplicate keys (fail with `MALFORMED_SIDECAR`)
- Reject YAML anchors and aliases (`&anchor`, `*alias`)
- Reject YAML tags (e.g., `!!str`, `!!map`)
- Reject multi-document streams (files containing `---` document separators after the first document)
- Reject files larger than 64KB

```yaml
version: 1
skill_id: github.com/example-org/python-linter
skill_version: 1.2.0
signer: https://github.com/example-org/python-linter/.github/workflows/sign.yml@refs/heads/main
timestamp: 2025-03-01T14:22:00Z
digest: sha256:e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
rekor_log_id: c0d23d6ad406973f9559f3ba2d1ca01f84147d8ffc5b8445c224f98b9591801d
rekor_log_index: 12345678
rekor_timestamp: 2025-03-01T14:22:03Z
rekor_set: <base64-encoded Rekor Signed Entry Timestamp>
certificate: |
  -----BEGIN CERTIFICATE-----
  MIIBxTCCAWqgAwIBAgIRAK...
  -----END CERTIFICATE-----
certificate_chain: |
  -----BEGIN CERTIFICATE-----
  MIIBxTCCAWqgAwIBAgIRAK... (Fulcio intermediate)
  -----END CERTIFICATE-----
signature: MEQCIBn9...
```

Values above are illustrative. See Section 6.2 for field definitions.

### 6.2 Fields

| Field | Required | Description |
|-------|----------|-------------|
| `version` | Yes | SkillSign format version. Must be `1` for this spec. |
| `skill_id` | Yes | Canonical identifier for this skill. ASCII only, format: `{host}/{owner}/{name}`. Case-sensitive. Exactly 3 slash-separated segments. |
| `skill_version` | Yes | Opaque version string. Non-empty, max 255 chars, printable ASCII only (U+0020–U+007E). Case-sensitive exact match. See Section 6.4. |
| `signer` | Yes | The exact SAN value from the Fulcio certificate. For URI SANs (GitHub Actions OIDC): full HTTPS URL (e.g., `https://github.com/example-org/python-linter/.github/workflows/sign.yml@refs/heads/main`), MUST use `https` scheme, MUST have host `github.com`, MUST NOT contain query params, fragments, userinfo, or port. For email SANs (personal OAuth via Dex): the raw email address (e.g., `user@gmail.com`). Case-sensitive. Must match SAN exactly. MUST NOT exceed 2048 characters. |
| `timestamp` | Yes | ISO 8601 UTC timestamp of signing operation with mandatory `Z` suffix: `YYYY-MM-DDTHH:MM:SS[.fff]Z`. Fractional seconds MAY be present. Sourced from the signer's local system clock. Informational only — not used for policy evaluation (see `rekor_timestamp`). |
| `digest` | Yes | SHA-256 digest of the signed input (as defined in Section 5.2), prefixed with `sha256:`. Hex characters MUST be lowercase. |
| `rekor_log_id` | Yes | The key ID of the Rekor log that holds the entry: the SHA-256 of the log's public key, as a lowercase hex string of exactly 64 characters. |
| `rekor_log_index` | Yes | The index of the entry in that log. A non-negative integer. |
| `rekor_timestamp` | Yes | The entry's integrated time from Rekor, in ISO 8601 UTC format with mandatory `Z` suffix and whole seconds: `YYYY-MM-DDTHH:MM:SSZ`. Rekor signs whole seconds, so a value with a fraction is `MALFORMED_SIDECAR`. It is trusted only after the SET authenticates it. Used for `max_age_days` policy evaluation (evaluated as: current UTC time minus `rekor_timestamp` <= `max_age_days` * 86400 seconds, no clock skew tolerance). |
| `rekor_set` | Yes | Rekor Signed Entry Timestamp (SET), encoded as standard Base64 (RFC 4648 §4) with no line breaks. Rekor's signature over the log entry (Section 8.2 step 7), verifiable against Rekor's public key distributed via TUF. |
| `certificate` | Yes | PEM-encoded short-lived leaf certificate issued by Fulcio |
| `certificate_chain` | No | PEM-encoded Fulcio intermediate certificate(s). If absent, the verifier must fetch the chain from the TUF root. Recommended for offline verification. |
| `signature` | Yes | ECDSA P-256 signature over the SHA-256 digest, encoded as standard Base64 (RFC 4648 §4) with no line breaks |

### 6.3 skill_id Format

The `skill_id` is a stable, globally unique identifier for a skill that is independent of where the file lives on disk. It must be included in the signed payload (the digest is computed over canonical form + skill_id + skill_version as a concatenated input — see Section 5.2) to prevent substitution attacks where a valid signature for one skill is served under a different skill's name.

```
skill_id format: {host}/{owner}/{name}
examples:
  github.com/anthropic/python-linter
  github.com/my-org/sql-reviewer
```

### 6.4 skill_version Format

`skill_version` is an opaque string. No specific versioning scheme is enforced by SkillSign — authors may use semver (`1.2.0`), calver (`2025.03.01`), build hashes, or any other convention. The value is treated as an exact string for the purposes of the signed digest; two version strings are equal only if they are byte-for-byte identical. Consumers should not attempt to parse or compare version strings for ordering.

**Validation rules**: `skill_version` MUST be a non-empty UTF-8 string after trimming leading and trailing whitespace. It MUST NOT exceed 255 characters. It MUST contain only printable ASCII characters (U+0020–U+007E). Null bytes (`\x00`), newlines, and control characters are not permitted. An empty or invalid `skill_version` MUST be rejected at signing time with exit code `10`.

---

## 7. Signing Protocol

### 7.1 Prerequisites

- A GitHub account
- The `skillsign` CLI (see Section 9)
- A `skillsign.yaml` manifest in the same directory as the SKILL.md file (see Section 7.3)

### 7.2 Steps

```bash
# Authenticate with GitHub (opens browser for OIDC flow)
skillsign auth login

# Sign a skill file (reads skill_id and skill_version from skillsign.yaml)
skillsign sign ./SKILL.md
```

### 7.2.1 Signing Algorithm

1. Read the `skillsign.yaml` manifest from the same directory as the SKILL.md file. Parse it with the YAML restrictions defined in Section 7.3. Fail with exit code `10` if the manifest is missing or invalid.
2. Extract `skill_id` and `skill_version` from the manifest. Validate `skill_id` per Section 5.2 format rules. Validate `skill_version` per Section 6.4 constraints. Fail with exit code `10` if either field is invalid.
3. If a sidecar already exists for the current `skill_id` and `skill_version` and `--force` was not passed, fail with exit code `10`.
4. Compute the canonical form of the SKILL.md file (Section 5.1). This includes the file size check (step 1 of Section 5.1).
5. Compute the SHA-256 digest over the signed input byte sequence (Section 5.2).
6. Authenticate with GitHub via OIDC. Obtain an OIDC identity token. Fail with exit code `10` if authentication fails.
7. Submit the OIDC token to Fulcio to obtain a short-lived certificate binding an ephemeral keypair to the signer's GitHub identity. Fail with exit code `10` if certificate issuance fails.
8. Sign the 32-byte SHA-256 digest from step 5 using the ephemeral private key (ECDSA P-256). The signature is computed directly over the digest bytes without re-hashing (see Section 5.3).
9. Submit the signature, certificate, and digest to Rekor as a `hashedrekord/v0.0.1` entry. Fail with exit code `10` if Rekor submission fails. The sidecar MUST NOT be written until Rekor confirms the log entry.
10. Assemble the sidecar file with all fields defined in Section 6.2. The `signer` field MUST be set to the exact SAN value from the Fulcio certificate. The `rekor_log_id`, `rekor_timestamp`, and `rekor_set` fields MUST be populated from the Rekor response.
11. Write the sidecar to `<filename>.md.skillsign`. Discard the ephemeral private key.

### 7.3 Skill Manifest

The `skillsign.yaml` manifest declares the stable identity of the skill. It must be present in the same directory as the SKILL.md file and is read by the CLI at signing time to populate `skill_id` and `skill_version` in the sidecar.

```yaml
# skillsign.yaml
skill_id: github.com/example-org/python-linter
skill_version: 1.2.0
```

`skill_version` is an opaque string — any versioning convention is acceptable (see Section 6.4). Authors must update `skill_version` before each re-signing to distinguish releases.

**YAML parsing restrictions**: The `skillsign.yaml` manifest MUST be parsed with the same YAML restrictions as the sidecar file (Section 6.1): no duplicate keys, no anchors/aliases, no tags, no multi-document streams, and a maximum file size of 64KB. Violations MUST cause signing to fail with exit code `10`.

The manifest is not signed itself — only the SKILL.md content and the identity fields extracted from the manifest are included in the signed digest. The sidecar is the authoritative record of what was signed; the manifest is just the input source for `skill_id` and `skill_version` at signing time. Modifying the manifest after signing does not invalidate the existing sidecar, but running `skillsign sign` again with updated manifest values will produce a new sidecar with a different digest. Authors must keep `skill_version` updated before each re-signing.

If a sidecar already exists for the current `skill_id` and `skill_version`, the CLI will exit with code `10` and require an explicit `--force` flag to overwrite. This prevents accidental re-signing of the same version with a different key, which would produce a confusingly different but valid sidecar.

### 7.4 Signing Output

On success, the CLI outputs:

```
✓ Signed by: user@example.com
✓ Skill: github.com/example-org/python-linter@1.2.0
✓ Certificate issued: 2025-03-01T14:22:00Z (expires 2025-03-01T14:32:00Z)
✓ Rekor log entry: https://rekor.sigstore.dev/api/v1/log/entries/24296fb2...
✓ Signature written to: SKILL.md.skillsign
```

---

## 8. Verification Protocol

### 8.1 Steps

```bash
# Verify a skill file, stating who you expect to have signed it
skillsign verify --signer you@example.com \
  --signer-issuer https://github.com/login/oauth ./SKILL.md

# Also require the log entry to be live in Rekor
skillsign verify --strict --signer user@example.com \
  --signer-issuer https://accounts.google.com ./SKILL.md
```

Verification reports success only when an expected signer and an expected issuer are stated. Without both `--signer` and `--signer-issuer` (a trust policy may supply them once one exists), or with a `--signer` that is neither a GitHub URL nor an email address (Section 4.2), the CLI exits `10`, names the problem and reports no file as `VERIFIED`. The library entry point `verify_skill` cannot be called without them either.

### 8.2 Verification Algorithm

1. Locate the sidecar file (`<filename>.md.skillsign`) adjacent to the SKILL.md file
2. Parse the sidecar as YAML 1.2 with the restrictions defined in Section 6.1. Fail with `MALFORMED_SIDECAR` if parsing fails, required fields are missing, `rekor_timestamp` has a fraction, or `version` is not `1`. A CLI encountering an unknown `version` value MUST fail with `MALFORMED_SIDECAR` and MUST NOT attempt partial verification.
3. Compute the canonical form of the SKILL.md file (Section 5.1)
4. Compute SHA-256 digest over the signed input byte sequence (Section 5.2)
5. Verify digest matches the `digest` field in the sidecar (lowercase hex comparison)
6. Verify the cryptographic signature (ECDSA P-256) against the certificate's public key, over the freshly-computed 32-byte SHA-256 digest from step 4 (not the `digest` field from the sidecar)
7. **Verify the signed entry timestamp**, in default and strict mode alike. Rebuild the log entry from the sidecar. Its body is the RFC 8785 canonical JSON of a `hashedrekord` 0.0.1 entry:

   ```json
   {"apiVersion": "0.0.1", "kind": "hashedrekord", "spec": {
     "data": {"hash": {"algorithm": "sha256", "value": "<hex of digest>"}},
     "signature": {"content": "<signature>", "publicKey": {"content": "<Base64 of the certificate PEM text>"}}}}
   ```

   `rekor_set` MUST be Rekor's signature over the canonical JSON of `{"body": <Base64 of that body>, "integratedTime": <rekor_timestamp in Unix seconds>, "logID": <rekor_log_id>, "logIndex": <rekor_log_index>}`, verified against a Rekor public key from the Sigstore trust root. Otherwise fail with `INVALID_CERT`.
8. Verify the certificate was issued by Fulcio by validating its chain to the Fulcio certificates of the trust root, and that the certificate is within its `notBefore`/`notAfter` window. Both are judged **at the integrated time that step 7 authenticated**. No unauthenticated time in the sidecar is used for either. Fail with `INVALID_CERT` otherwise.
9. Verify the signer. Extract the SAN value from the certificate (URI SAN first, then email SAN). It MUST equal the expected signer, compared with the certificate itself and never only with the sidecar, and it MUST equal the `signer` field in the sidecar. The certificate's OIDC issuer (Section 4.2) MUST equal the expected issuer; a certificate without an issuer extension matches no expected issuer. All matching is case-sensitive and exact. Any difference is `IDENTITY_MISMATCH` (exit code `1`). The certificate MUST also carry the Extended Key Usage `id-kp-codeSigning` (OID 1.3.6.1.5.5.7.3.3), else `INVALID_CERT`.
10. In `--strict` mode: fetch the entry at `rekor_log_index` from Rekor and require it to be the entry for this signature. Its body (re-canonicalised), and therefore its certificate, signature and digest, its log index, its log ID and its integrated time MUST all equal those of step 7. Any difference, or a failed query, is `INVALID_CERT`.
11. Perform owner-path consistency check: compare the `skill_id` owner path against the `signer` owner path using the `SKILL_ID_MISMATCH` algorithm (Section 8.3). By default, a mismatch is a hard failure (exit code `1`). This can be downgraded to a warning via `--allow-id-mismatch` or `require_signer_id_match: false` in a policy file.
12. Apply trust policy if provided (Section 10)

A successful result shows the issuer beside the signer, in text output and as `issuer` in JSON output.

**The trust root** comes from the [Sigstore TUF repository](https://tuf-repo-cdn.sigstore.dev), which handles key rotations without CLI updates. When it cannot be refreshed, a signed file is `INVALID_CERT` with a message saying the trust root is unavailable. Cached or bundled trust data is used only when offline verification is asked for explicitly. In this version only the library offers that (`verify_skill(offline=True)`); no command line option exposes it yet. Offline verification may not reflect recent Sigstore key rotations.

**Verification is not mandatory** by default — the CLI exits `UNSIGNED` (code `2`) when no sidecar is present, rather than failing hard. Consumers who require verification MUST enforce it via policy (`default: deny`) or by treating exit code `2` as a failure in their pipelines.

### 8.3 Verification Results

| Result | Meaning |
|--------|---------|
| `VERIFIED` | Signature is valid, logged by Rekor while the certificate was valid, made by the expected signer and issuer, content unmodified |
| `TAMPERED` | Digest mismatch — file has been modified after signing |
| `INVALID_CERT` | The SET does not verify, the certificate cannot be verified against the Fulcio root at the authenticated time, the trust root is unavailable, or in strict mode Rekor does not hold this entry |
| `IDENTITY_MISMATCH` | Certificate SAN or issuer does not match the expected signer and issuer, or the SAN does not match the signer the sidecar claims |
| `UNSIGNED` | No sidecar file found |
| `POLICY_FAIL` | Signature is valid but does not meet caller's trust policy |
| `SKILL_ID_MISMATCH` | Hard failure (exit code `1`) by default: `skill_id` owner path does not match `signer` owner path. The comparison algorithm is: (1) from `skill_id`, extract the first two segments as `{host}/{owner}`; (2) from `signer`, parse as URL, extract `{host}/{first-path-segment}` (percent-decoding the path first); (3) compare case-insensitively after lowercasing both owner segments. **Email signers** (RFC822Name SANs) skip this check entirely — there is no URL to extract an owner path from; the policy engine's `signer` rule handles email identity matching. This check is always performed during verification (step 11 in Section 8.2) for URI signers, regardless of whether a policy file is provided. It can be downgraded to an advisory warning by passing `--allow-id-mismatch` or by setting `require_signer_id_match: false` in a policy file. |
| `MALFORMED_SIDECAR` | Sidecar file is present but cannot be parsed (invalid YAML, missing required fields, or unknown version value). This is a hard verification failure, not a best-effort parse. A v1 CLI encountering `version: 2` must fail with this result rather than attempt partial verification |

---

## 9. CLI Specification

### 9.1 Commands

| Command | Description |
|---------|-------------|
| `skillsign auth login` | Authenticate with GitHub via OIDC |
| `skillsign auth status` | Show current authentication state |
| `skillsign sign <file>` | Sign a SKILL.md file, writing a sidecar |
| `skillsign verify --signer <identity> --signer-issuer <url> <file> [<file>...]` | Verify one or more SKILL.md files (directories and glob patterns accepted) against their sidecars |
| `skillsign inspect <file>` | Show signature metadata without verifying |
| `skillsign unsign <file>` | Delete the sidecar file for a given SKILL.md |

**Per-command flags:**

`skillsign sign`:

| Flag | Description |
|------|-------------|
| `--force` | Overwrite an existing sidecar. Without this flag, signing fails with code `10` if a sidecar already exists for the current `skill_id` and `skill_version`. |

`skillsign verify`:

| Flag | Description |
|------|-------------|
| `--signer <identity>` | **Required.** The GitHub URL or email address you expect to have signed (Section 4.2). |
| `--signer-issuer <url>` | **Required.** The OIDC issuer you expect for that identity. |
| `--strict` | Also require the live Rekor entry to be the one for this signature (Section 8.2 step 10). Without this flag, verification relies on the `rekor_set` SET alone. |
| `--policy <file>` | Path to a `.skillsign-policy.yaml` trust policy file to evaluate after cryptographic verification. |
| `--signer-org <org>` | Shorthand for a single-rule policy: only accept skills signed by GitHub Actions workflows in the specified org. Equivalent to a policy with `signer_org: <org>` and `default: deny`. |
| `--policy-digest <sha256:hex>` | Pin the expected SHA-256 digest of the policy file. Before parsing, the CLI computes the policy file's SHA-256 digest and compares it to the provided value. If they do not match, verification fails with exit code `10`. This mitigates the risk of an attacker modifying the unsigned policy file (see Section 11). The digest format is `sha256:` followed by lowercase hex. |
| `--emit-canonical` | After successful verification, output the verified canonical bytes (Section 5.1) to stdout. This enables callers to pipe verified content directly to a loader without a filesystem re-read, mitigating TOCTOU attacks where the file is swapped between verification and use (see Section 11). When this flag is active, all other output (verification status, warnings) is written to stderr. |
| `--allow-id-mismatch` | Downgrade `SKILL_ID_MISMATCH` from a hard failure (exit code `1`) to an advisory warning. By default, the CLI fails when the `skill_id` owner path does not match the `signer` owner path. This flag is for cases where cross-owner signing is intentional (e.g., a third-party auditor signing another org's skill). |

**Files named** (`verify`). Every argument must yield at least one file, so nothing named goes unchecked without an error. Each argument is taken in this order:

1. A path that exists is checked as that path. A file called `deploy[1]/SKILL.md` is verified itself, not treated as a pattern. If it contains `*`, `?` or `[` and, read as a pattern, also matches other files (a file literally called `skills/*.md` beside `skills/a.md`, or `deploy[1]` beside `deploy1`), the argument has two readings and exits `10`. Writing `[[]`, `[*]` or `[?]` for the literal character names the existing path alone.
2. A directory gives every `*.md` file directly in it and every file named `SKILL.md` at any depth, ignoring case and including hidden and symlinked directories. Each real directory is searched once, and a symlink loop ends.
3. Anything else containing `*`, `?` or `[` is a glob pattern, with `**` for any depth. It matches hidden directories and ignores case in every part from the first one with a wildcard: `**/*.md` finds `.claude/skills/x/SKILL.MD`. A leading directory that exists as typed is searched as that directory, so `proj[1]/skills/**/*.md` looks in `proj[1]`. If its name, read as a pattern, also matches another directory beside it, such as `proj1`, the argument has two readings and exits `10`; writing `[[]` for a literal `[` (`[*]` for `*`, `[?]` for `?`) names the one directory. `**` is always a pattern. A matched directory is treated as in rule 2; one with no skill file is not an error only when it is inside another matched directory that has one, as with `skills/**/*`. Every path the pattern matches is checked, including a symlinked one that leads to files also reached another way, so one file may be checked under two paths. Under `**`, a link back to a directory already on the path is not entered. A pattern whose links lead back to the same directories too many times exits `10`.

A path that cannot be followed, such as a link that leads nowhere, exits `10` and is never read as a pattern.

An argument that matches no file, and a directory that cannot be listed or that holds no such file, make the command exit `10`, even when other arguments match. Text output ends with the number of files checked.

A file name can look like an option, and a wildcard expanded by the shell (or by the CLI's argument parser on Windows) can yield one. `sign`, `verify`, `inspect` and `unsign` therefore exit `10` when an argument before `--` starts with `-` and names an existing path, and `verify` exits `10` when `--signer` or `--signer-issuer` is given more than once. The first `--` is the separator, so where a path called `--` exists, they also exit `10` unless a second `--` follows to name it: otherwise a wildcard such as `*` would drop it unchecked. Put `--` before file names that come from a wildcard or a list, or write them as `./NAME`. Beside a path called `--`, write `./NAME` or quote the pattern.

Text output and error messages show unprintable characters, such as newlines in a file name or a sidecar field, as backslash escapes.

### 9.2 Global Flags

| Flag | Description |
|------|-------------|
| `--format json` | Output machine-readable JSON |
| `--quiet` | Suppress output, use exit codes only |
| `--offline` | Use the cached trust root and make no live Rekor query (no network required). The signed entry timestamp is still verified. When a policy contains `max_age_days`, the CLI will exit with code `10` and an explanatory message, since `max_age_days` requires network access to confirm `rekor_timestamp`. Pass `--offline-age-skip` alongside `--offline` to explicitly acknowledge this degraded check and proceed. Not yet exposed by the CLI (Section 8.2) |
| `--offline-age-skip` | Used alongside `--offline`. Acknowledges that `max_age_days` policy rules cannot be verified without network access and proceeds without evaluating them. Without this flag, `--offline` with a `max_age_days` policy exits with code `10` |

### 9.3 Exit Codes

| Code | Meaning |
|------|---------|
| `0` | Success / VERIFIED (all files verified when multiple files provided) |
| `1` | Verification failed (TAMPERED, INVALID_CERT, IDENTITY_MISMATCH, SKILL_ID_MISMATCH, or MALFORMED_SIDECAR on any file) |
| `2` | UNSIGNED — no sidecar file found (only returned when a single file is verified and no policy is active) |
| `3` | POLICY_FAIL — signature valid but trust policy not satisfied |
| `10` | CLI error or precondition failure (bad arguments, missing or unusable expected signer or issuer, argument that matches no file, file not found, sidecar already exists without `--force`, incompatible flag combinations, etc.) |

**Multi-file verification**: When verifying multiple files (via glob or multiple arguments), the CLI reports per-file results and exits with the highest severity code across all files. Exit code `1` takes precedence over `3`, which takes precedence over `2`, which takes precedence over `0`. This means a single failed file causes the overall exit code to reflect that failure.

**`--offline` + `--strict` conflict**: These flags are mutually exclusive. Using both together exits with code `10` and an explanatory message. `--strict` requires a live Rekor query, which is incompatible with `--offline`.

---

## 10. Trust Policies

Consumers can define trust policies that go beyond binary verified/unverified decisions.

### 10.1 Policy File Format

```yaml
# .skillsign-policy.yaml
version: 1
default: deny  # REQUIRED. "deny" or "allow". Missing default is a parse error — fail closed.
rules:
  - allow:
      signer_org: my-company
  - allow:
      signer: trusted-person@example.com
  - allow:
      signer_org: anthropic
      max_age_days: 90
  - deny:
      signer: untrusted-person@example.com
require_signer_id_match: true
```

**YAML parsing restrictions**: The `.skillsign-policy.yaml` file MUST be parsed with the same YAML restrictions as the sidecar file (Section 6.1): no duplicate keys, no anchors/aliases, no tags, no multi-document streams, and a maximum file size of 64KB. Violations MUST cause policy evaluation to fail with exit code `10`.

**`default` is required.** A policy file missing the `default` field MUST be rejected with exit code `10`. This prevents silent fail-open behaviour from a missing or truncated policy file.

**`version` is required.** A policy file with an unknown or missing `version` MUST be rejected with exit code `10`. A v0.1 CLI MUST NOT attempt to evaluate a policy with `version: 2` or higher.

**Strict field validation**: Unknown top-level fields in the policy file and unknown fields within rule objects MUST be rejected with exit code `10`. This prevents silent typos (e.g., `signer_og` instead of `signer_org`) from being ignored and inadvertently weakening the policy. The recognized top-level fields for `version: 1` are: `version`, `default`, `rules`, and `require_signer_id_match`. The recognized fields within a rule's `allow` or `deny` object are: `signer`, `signer_org`, and `max_age_days`.

**`signer` field format**: The `signer` field in policy rules takes the same two forms as `--signer` (Section 4.2): a `https://github.com/...` URL exactly as in the SAN (e.g., `https://github.com/example-org/python-linter/.github/workflows/sign.yml@refs/heads/main`), or an exact email address. Anything else, including a path without the scheme (`github.com/example-org`), MUST be rejected at policy parse time with exit code `10`. Matching is case-sensitive and exact against the sidecar's `signer` value.

**Multiple fields in one rule**: When a rule specifies multiple match fields (e.g., `signer_org` and `max_age_days`), all fields MUST match for the rule to apply (AND semantics). There is no OR semantics within a single rule — use multiple rules for OR behaviour.

**Wildcard/glob matching**: Policy `signer` and `signer_org` fields are exact string matches. No wildcard or glob expansion is performed. Prefix matching is not supported. The only partial-match mechanism is `signer_org`, which matches any signer URL whose first path segment equals the specified org value.

`max_age_days` requires that `rekor_timestamp` be independently confirmed — it MUST NOT be evaluated against the self-asserted `rekor_timestamp` field in the sidecar without Rekor verification. When a policy rule contains `max_age_days`, the CLI automatically enables strict Rekor verification for that check, equivalent to `--strict`, regardless of whether `--strict` was explicitly passed. Using `max_age_days` with `--offline` exits with code `10` unless `--offline-age-skip` is also passed. `max_age_days` MUST be a positive integer. A value of `0` or a negative value MUST be rejected at policy parse time with exit code `10`.

### 10.2 signer_org Matching

The `signer_org` policy field matches against the GitHub organization extracted from the `signer` field in the sidecar using the following algorithm:

1. Parse the `signer` value as a URL
2. Percent-decode the path component (to prevent `anthropic%2Ffoo` from bypassing org extraction)
3. Split the decoded path on `/`, discarding empty segments
4. The first non-empty path segment is the owner segment

Matching rules:
- For **email signers** (RFC822Name SAN, e.g., `user@gmail.com`): `signer_org` rules CANNOT match. Email signers have no URL to extract an org from and must be matched using the `signer` rule with their exact email address.
- For **individual signers**: interactive sign-in gives an email identity (Section 4.2), so the email rule above applies. A URL with a single path segment names no workflow, and `signer_org` rules CANNOT match it. This is intentional — `signer_org` is designed for CI/org-level trust, not individuals.
- For **GitHub Actions signers** (SAN format: `https://github.com/{org}/{repo}/.github/workflows/...`, multiple path segments): `signer_org` matches if the extracted first path segment (after lowercase normalization) equals the rule's `signer_org` value.

```yaml
# Matches github.com/anthropic/* Actions signers only, NOT individual users
- allow:
    signer_org: anthropic
```

**Case normalization**: GitHub usernames and org names are case-insensitive on the platform. To prevent case-sensitivity mismatches, implementations MUST lowercase the owner segment during `signer_org` extraction (step 4 above) before comparing against the policy rule value. Policy authors MUST write `signer_org` values in lowercase. A policy rule with an uppercase `signer_org` value (e.g., `signer_org: Anthropic`) MUST be rejected at policy parse time with exit code `10`. The same lowercase normalization applies to `SKILL_ID_MISMATCH` owner-path comparison (Section 8.3, Section 11).

### 10.3 Policy Rule Evaluation Order

Rules are evaluated in the order they appear in the `rules` list. The first matching rule wins. If no rule matches, the `default` action applies. `deny` rules are evaluated alongside `allow` rules in declaration order — a `deny` rule appearing before an `allow` rule will match first.

### 10.4 Known Policy Limitations

`SKILL_ID_MISMATCH` is a hard failure (exit code `1`) by default, regardless of whether a policy file is provided. This ensures that even bare `skillsign verify` calls detect namespace squatting. The check can be downgraded to an advisory warning in two ways: (1) passing `--allow-id-mismatch` on the CLI, or (2) setting `require_signer_id_match: false` in a policy file. `require_signer_id_match` defaults to `true` when not explicitly set. When active, the check is evaluated after all other verification steps and before the `rules` list. A `SKILL_ID_MISMATCH` failure results in exit code `1`, not `3` (POLICY_FAIL).

No `signer_repo` or `signer_ref` fields are supported in v0.1 for granular CI trust (e.g., "only trust signatures from the `main` branch of `org/repo`"). These are deferred to v0.2.

### 10.5 CI Integration

```yaml
# .github/workflows/verify-skills.yml
- name: Verify skills
  run: |
    skillsign --quiet verify \
      --signer https://github.com/my-org/my-repo/.github/workflows/sign.yml@refs/heads/main \
      --signer-issuer https://token.actions.githubusercontent.com \
      './skills/**/*.md'
```

Note: the CLI performs its own glob expansion and does not rely on shell globbing. The pattern `./skills/**/*.md` is evaluated by the CLI using standard doublestar matching, consistent across shells and operating systems. Shell quoting of glob patterns is recommended to prevent the shell from pre-expanding them.

---

## 11. Security Considerations

**Signature freshness**: Certificates are short-lived but signatures are permanent. A signature made with a now-expired certificate is still valid — the certificate was valid at signing time, and Rekor proves this via the `rekor_timestamp`. Consumers who require recent signatures should use `max_age_days` in their policy, evaluated against `rekor_timestamp`.

**Key compromise**: A captured ephemeral key is useless once its certificate has expired, because verification requires a Rekor SET that places the signature inside the certificate's window (Section 8.2 steps 7 and 8). While the certificate is still valid, about ten minutes, whoever holds the key and certificate can log a new signature that verifies; nothing a verifier can see tells this apart from the signer. Rekor monitoring is the way to notice it. Compromise of the signer's GitHub or email account is the other relevant threat, and it is addressed by the identity provider's security model.

**Substitution attacks**: The `skill_id` and `skill_version` are included in the signed digest (Section 5.2), preventing a valid signature for one skill from being reused for another skill with identical content.

**skill_id ownership**: The `skill_id` field is self-asserted by the signer. The signing layer alone cannot prevent a malicious actor at `github.com/bad-actor` from claiming `skill_id: github.com/anthropic/python-linter`. The cryptographic signature guarantees that the file was signed by the claimed GitHub identity — it does not guarantee that the claimed GitHub identity is the legitimate owner of that `skill_id`. Enforcement of `skill_id` ownership is the responsibility of a registry, which can associate skill namespaces with verified owners and reject claims from non-owners. Consumers relying solely on the CLI without a registry should treat `skill_id` as informational and evaluate trust based on the `signer` identity directly.

As a mitigation, the CLI performs an owner-path consistency check at verify time: if the `skill_id` owner path (the `{host}/{owner}` prefix, e.g., `github.com/anthropic`) does not match the signer owner path (e.g., `github.com/random-org`), the CLI fails with `SKILL_ID_MISMATCH` (exit code `1`). This is a hard failure by default — it can be downgraded to a warning via `--allow-id-mismatch` or `require_signer_id_match: false` in a policy file. The CLI cannot determine GitHub org membership, so this heuristic is intentionally conservative.

**Canonical form attacks**: The normalization rules are intentionally minimal to reduce the attack surface. Future versions should consider whether more aggressive canonicalization (e.g., normalizing Unicode) is warranted.

**Offline verification**: In offline mode, Rekor is not queried and the cached trust root is used without refreshing it. The SET, certificate chain and identity checks still apply. Note that `max_age_days` policy enforcement is unavailable in offline mode, and cached TUF metadata may not reflect recent Sigstore key rotations.

**Non-strict verification**: In default (non-strict) mode, Rekor is not queried. The SET still proves that the Rekor log accepted this signature at the stated time, because it covers the log ID, log index, integrated time and the whole entry. It does not prove that the entry is still in the log; use `--strict` for that.

**TOCTOU (time-of-check to time-of-use)**: Verification happens at check time, but the file is loaded and executed at a later point. An attacker with write access to the filesystem could swap the SKILL.md between verification and load. This is a general filesystem security concern not specific to SkillSign. Mitigations include verifying immediately before loading (not in a separate pipeline step), running the CLI in a trusted execution environment, and using filesystem integrity tools. SkillSign does not attempt to hold an exclusive lock between verify and load. As a concrete mitigation, the `--emit-canonical` flag (Section 9.1) outputs verified canonical bytes to stdout, enabling callers to pipe verified content directly to the loader without a filesystem re-read: `skillsign verify --emit-canonical ./SKILL.md | loader`.

**Skill composition**: A verified SKILL.md may reference or load other skill files. SkillSign makes no claims about the trust status of transitively loaded skills. Consumers should verify all skills in a composition, not just the entry point. A future version may introduce a composition manifest that extends signing to skill dependency trees.

**Policy file is unsigned**: The `.skillsign-policy.yaml` file is consumed by the verifier but is not itself signed. An attacker with write access to the policy file can weaken or remove trust constraints. Policy files should be stored in version control, treated as security-sensitive configuration, and protected with the same access controls as other security policy artifacts. As a concrete mitigation, the `--policy-digest <sha256:hex>` flag (Section 9.1) allows callers to pin the expected policy file hash. The CLI computes the policy file's SHA-256 digest before parsing and rejects it with exit code `10` if the digest does not match. CI pipelines SHOULD use `--policy-digest` to prevent runtime policy tampering.

---

## 12. Known Limitations and Future Work

The following are acknowledged design gaps that are acceptable for v0.1 and flagged for future revision.

**Exit code granularity**: `MALFORMED_SIDECAR` maps to exit code `1`, the same as cryptographic failures. Scripts cannot distinguish parse failures from cryptographic failures. A future version should introduce a dedicated exit code for structural errors.

**Verification results table mixing concerns**: Section 8.3 mixes result codes, warnings, and error conditions. A future revision should split into "Verification Results" and "Diagnostics."

**Version downgrade attacks (M1)**: There is no mechanism to declare a minimum acceptable signer format version. A registry-level "current version" metadata field is the appropriate solution and is deferred to the registry spec.

**Sidecar rollback (M2)**: An attacker who retains an old valid sidecar for a skill can serve it alongside the current SKILL.md. There is no mechanism in v0.1 to supersede or invalidate old sidecars short of revoking the signer's GitHub account. The registry can address this by publishing a canonical "latest sidecar" and rejecting older ones.

**Signer pinning / TOFU (M3)**: There is no trust-on-first-use mechanism. Consumers who want to pin a specific signer for a skill must express this via policy. Automated TOFU is deferred to a future version.

**npm distribution (M4)**: Skills distributed via npm have no verify-before-load requirement enforced by SkillSign. Tool integrations (Claude Code, etc.) are responsible for invoking verification before loading. This spec does not mandate enforcement points.

**GitHub account rename and transfer (M5)**: If a GitHub account is renamed or transferred, historical signatures remain valid (they reference the identity at signing time), but the identity claim may no longer point to the original author. The `rekor_timestamp` bounds the signing event, which partially mitigates this.

**ASCII lookalike homoglyphs (M11)**: The ASCII-only restriction on `skill_id` prevents Unicode homoglyphs but does not prevent ASCII lookalikes (e.g., `l` vs `1`, `O` vs `0`). This is an inherent limitation of any text-based namespace.

**Unicode normalization in content (M12)**: SKILL.md content is signed as-is after whitespace normalization. If the same logical content is represented in different Unicode normalization forms (NFC vs NFD), the digests will differ. Authors and tooling should use consistent Unicode normalization. NFC normalization as a preprocessing step is under consideration for v0.2.

---

## 13. Decisions Taken for the Owner

These were decided while building this version so that work could continue. The owner can override any of them.

1. **The default mode verifies the SET** and trusts only its authenticated time, rather than a time window check on the sidecar's own timestamp.
2. **Success requires an expected signer and an expected issuer**, from flags or a trust policy. This breaks every `verify` call that names neither.
3. **GitHub identities and email identities are accepted, and only when named explicitly** with their issuer. No issuer is trusted by default.
4. **An existing path that also matches other files as a pattern is refused** (exit `10`), rather than one reading being picked (Section 9.1).

---

## 14. Versioning

This document is v0.1. The `version: 1` field in signature blocks refers to the SkillSign signature format version, not the spec document version. Breaking changes to the signature format will increment the format version.

**Forward compatibility note**: The sidecar format in v0.1 supports exactly one signature per file. Future format versions (v2+) may extend the `signature` and `certificate` fields to support co-signing (e.g., author + CI pipeline). Implementations should not make assumptions that preclude this extension. A planned v0.2 change will introduce a `signatures` array to support these workflows.

---

## Appendix A: Why Not PGP/GPG?

PGP is the obvious prior art but has well-documented usability failures. Key distribution requires a web of trust or keyserver infrastructure. Key revocation is unreliable. Expired keys cause confusion. The burden on signers to manage long-lived private keys results in poor key hygiene in practice. Sigstore's keyless model solves all of these by tying identity to an existing, well-maintained IdP (GitHub) and eliminating long-lived keys entirely.

## Appendix B: Relationship to Sigstore

SkillSign is not a fork of Sigstore — it uses Sigstore's public infrastructure (Fulcio CA, Rekor log) as its trust backbone. The SkillSign-specific contribution is the canonical form definition, the detached sidecar signature format, and the skill-specific CLI and tooling. This means SkillSign signatures can be independently verified by anyone using raw Sigstore tooling, and the transparency log is not controlled by SkillSign.

---

*SkillSign is an open specification. Feedback and contributions welcome.*