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
- Signing and verification of skills: a directory with a `SKILL.md` and everything under it
- Keyless signing with a GitHub identity or an email identity via OIDC (Sigstore-compatible)
- Detached signature storage via sidecar file
- A list of a skill's files, with their hashes, as the signing input

**Out of scope for v0.1 (reserved for future versions):**
- `CLAUDE.md` agent configs
- MCP server manifests
- Identities other than GitHub URLs and email addresses
- A public registry (specified separately)

---

## 3. Definitions

| Term | Definition |
|------|------------|
| **Artifact** | A skill: a directory that holds a `SKILL.md`, with every file under it, intended for distribution and consumption by Claude Code |
| **Signer** | A GitHub user or organization that asserts authorship or endorsement of an artifact |
| **Signature** | A cryptographic assertion that a specific signer produced or endorsed a specific artifact at a specific time |
| **Certificate** | A short-lived X.509 certificate issued by Fulcio (Sigstore's CA) binding a signing key to a GitHub identity |
| **Transparency Log** | An append-only, publicly auditable log (Rekor) recording all signatures |
| **Manifest** | The list of a skill's covered files, each with its path, content hash and executable bit, used as signing input. It is not `skillsign.yaml`, the skill manifest of Section 7.3 |
| **Sidecar** | The `SKILL.md.skillsign` file that holds a skill's signature and file list |

---

## 4. Identity and Key Management

SkillSign uses **keyless signing via Sigstore**. Signers never manage long-lived private keys.

### 4.1 Flow

1. The signer authenticates with GitHub via OIDC
2. Sigstore's Fulcio CA issues a short-lived certificate (valid ~10 minutes) binding an ephemeral keypair to the signer's verified GitHub identity
3. The signer uses the ephemeral key to sign the digest of the skill's manifest, `skill_id` and `skill_version` (Section 5)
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

## 5. Signed Content

A signature covers a whole skill directory. Files are signed as their raw bytes: nothing is normalised, so a change to line endings, trailing whitespace or a byte order mark is a change to the skill.

### 5.1 What Is Covered

**Every file** at any depth under the directory of the signed `SKILL.md` is covered, including hidden files and `.git`. The one exception is that skill's own sidecar: the file beside `SKILL.md` whose name is `SKILL.md.skillsign`, ignoring case. Two files there that match are refused. Nothing else is left out by name or by an ignore file. Another skill's sidecar, deeper in the directory, is an ordinary file. Empty directories are not files and are not covered.

For each covered file the signature holds its path, the SHA-256 of its content and whether it is executable (any execute bit set). No other permission, owner or time is signed. So verification fails when the content of a file changes, when a file is added or removed (a rename or move is both), and when an execute bit is set or cleared.

**Refused entries.** A symbolic link (to a file, a directory or nothing), a FIFO, a socket or a device inside a skill is never accepted, even a link that stays inside the skill. None is followed or opened. A path that is not valid UTF-8 or that holds a control character is refused too. The skill directory itself may be reached through a link. `sign` exits `10` and writes no sidecar; `verify` reports `TAMPERED`. A sidecar that is itself a link or a special file is not opened by `verify` or `inspect`, and `inspect` exits `1`.

**Limits.** A skill has at most:

- 1,000 covered files
- 50 MiB (52,428,800 bytes) of covered content
- 10,000 entries of every kind (files, directories, links and special files) seen by the walk
- 64 directories of depth below the skill
- a sidecar of 512 KiB (524,288 bytes)

Past any of these, `sign` exits `10` and writes nothing, and `verify` reports `TAMPERED` without reading past the limits.

**Only a `SKILL.md` can be signed.** The name is matched ignoring case. `sign` on any other file exits `10`, and so does `sign` in a directory that holds two files whose names match. A version 2 sidecar beside any other file is `MALFORMED_SIDECAR`.

### 5.2 Signed Input

The manifest is the list of the covered files as `{path, sha256, executable}` objects:

- `path` is relative to the skill directory, with `/` between its parts, and has no empty, `.` or `..` part
- `sha256` is the SHA-256 of the file's content, as 64 lowercase hex characters
- `executable` is `true` or `false`

The list is sorted by `path` in Unicode code point order. `manifest` is its [RFC 8785](https://www.rfc-editor.org/rfc/rfc8785) canonical JSON, in UTF-8. The digest is SHA-256 over this exact byte sequence:

```
"skillsign:v2" \x00 manifest \x00 skill_id \x00 skill_version
```

Where:
- `"skillsign:v2"` is a fixed ASCII domain separator (12 bytes), prefixed to prevent cross-protocol confusion
- `\x00` is a single null byte, and there is no trailing separator
- `skill_id` and `skill_version` are the UTF-8 encoded values of those fields, trimmed of leading and trailing space (`\x20`) and horizontal tab (`\x09`)

For example, the manifest of a skill with a `SKILL.md` and one executable script, whose hashes are written here as 64 `a`s and 64 `b`s, is this, on one line:

```
[{"executable":false,"path":"SKILL.md","sha256":"<64 a>"},{"executable":true,"path":"scripts/run.sh","sha256":"<64 b>"}]
```

SHA-256 is applied to the concatenated byte sequence to produce a 32-byte digest. **The cryptographic signature is computed over the 32-byte SHA-256 digest, not the raw concatenated byte sequence.** This follows Sigstore convention. The signature, certificate, Rekor entry and SET are all over this digest.

The `skill_id` and `skill_version` values MUST NOT contain null bytes (`\x00`). If either field contains a null byte after trimming, signing MUST fail with exit code `10`.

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

### 5.4 The File List Is Signed

The signature is made over the manifest, `skill_id` and `skill_version`. Editing the file list in a sidecar so that it agrees with altered files does not give `VERIFIED`, because the edited list no longer has the signed digest.

---

## 6. Signature Storage

Signatures are stored exclusively in detached sidecar files. No file of the skill is modified by the signing process, keeping the artifact clean for model consumption and making git history readable.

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
- Reject files larger than 512 KiB

**Exact layout**: The bytes of a sidecar are not signed, so a reader MUST accept only the bytes that `sign` writes for the same values: the fields in the order below, plain single-line scalars, `certificate` and `certificate_chain` as literal blocks indented two spaces (at most 200 lines each), each `path` in `files` as a JSON string (a double-quoted scalar, with U+2028, U+2029, U+FEFF, U+FFFE and U+FFFF written as `\uXXXX`), and `\n` line endings. The only control character in it is `\n`: a carriage return or any other, and a raw U+2028, U+2029, U+FEFF, U+FFFE or U+FFFF, is refused. The three lines of each entry in `files` come in order. `rekor_set` and `signature` are canonical Base64 (unused bits are zero), `certificate` is the PEM serialisation of exactly one certificate, and `certificate_chain` that of one or more, with no other text. An added comment or blank line, converted line endings, a value with a trailing newline, a list that is out of order or names a path twice, a signer URL with a bad port and a certificate that cannot be parsed are each `MALFORMED_SIDECAR`, and none ends in a traceback. The characters, the layout and the number of files are checked before the YAML is parsed, which bounds what a crafted sidecar can cost.

```yaml
version: 2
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
files:
  - path: "SKILL.md"
    sha256: 9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08
    executable: false
  - path: "scripts/run.sh"
    sha256: 60303ae22b998861bce3b28f33eec1be758a213c86c93c076dbe9f558c11c752
    executable: true
```

Values above are illustrative. See Section 6.2 for field definitions.

### 6.2 Fields

| Field | Required | Description |
|-------|----------|-------------|
| `version` | Yes | SkillSign format version. Must be `2` for this spec. |
| `skill_id` | Yes | Canonical identifier for this skill. ASCII only, format: `{host}/{owner}/{name}`. Case-sensitive. Exactly 3 slash-separated segments. |
| `skill_version` | Yes | Opaque version string. Non-empty, max 255 chars, printable ASCII only (U+0020–U+007E). Case-sensitive exact match. See Section 6.5. |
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
| `files` | Yes | The manifest of Section 5.2: `path`, `sha256` and `executable` for each covered file, sorted by `path`. At most 1,000. |

### 6.3 Version 1 Sidecars

Version 1 signed only `SKILL.md` and is no longer verified, with or without `rekor_log_index`. `verify` and `inspect` report it as `MALFORMED_SIDECAR` (exit code `1`), before judging anything else in the file. The message says that nothing was verified, that a consumer should get a newly signed copy from the author, and that an author should review every file of the skill and then run `skillsign sign --force`. Beside a file that is not a `SKILL.md`, which cannot be signed, the message says so and names `skillsign unsign` instead.

### 6.4 skill_id Format

The `skill_id` is a stable, globally unique identifier for a skill that is independent of where the file lives on disk. It must be included in the signed payload (the digest is computed over manifest + skill_id + skill_version as a concatenated input — see Section 5.2) so that a signature cannot be relabelled: changing either field in a sidecar breaks the signature. This does not tie a signature to a place on disk. Replacing a whole signed skill directory, sidecar included, with another one from the same signer still verifies (Section 12, M2).

```
skill_id format: {host}/{owner}/{name}
examples:
  github.com/anthropic/python-linter
  github.com/my-org/sql-reviewer
```

### 6.5 skill_version Format

`skill_version` is an opaque string. No specific versioning scheme is enforced by SkillSign — authors may use semver (`1.2.0`), calver (`2025.03.01`), build hashes, or any other convention. The value is treated as an exact string for the purposes of the signed digest; two version strings are equal only if they are byte-for-byte identical. Consumers should not attempt to parse or compare version strings for ordering.

**Validation rules**: `skill_version` MUST be a non-empty UTF-8 string after trimming leading and trailing whitespace. It MUST NOT exceed 255 characters. It MUST contain only printable ASCII characters (U+0020–U+007E). Null bytes (`\x00`), newlines, and control characters are not permitted. An empty or invalid `skill_version` MUST be rejected at signing time with exit code `10`. The sidecar holds the value as a plain YAML scalar, so a value that would not read back unchanged from one (such as `1.0 # beta`, `1.0: x` or `[1]`) is rejected the same way, before anything is logged.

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

1. Require the file to be a `SKILL.md`, ignoring case, in a directory with no second file of that name. Fail with exit code `10` otherwise.
2. Walk the skill directory and hash every covered file (Section 5.1). Fail with exit code `10` on a refused entry or a limit. This happens before anything else is read or asked for.
3. Read the `skillsign.yaml` manifest from the same directory. Parse it with the YAML restrictions defined in Section 7.3. Extract and validate `skill_id` (Section 5.2) and `skill_version` (Section 6.5). Fail with exit code `10` if the manifest is missing or invalid.
4. If a sidecar, or anything else, is already where the sidecar goes and `--force` was not passed, fail with exit code `10`.
5. Compute the SHA-256 digest over the signed input byte sequence (Section 5.2).
6. Show the covered files (Section 7.4), then authenticate via OIDC and obtain an identity token. Fail with exit code `10` if authentication fails.
7. Submit the OIDC token to Fulcio to obtain a short-lived certificate binding an ephemeral keypair to the signer's identity. Fail with exit code `10` if certificate issuance fails.
8. Sign the 32-byte SHA-256 digest from step 5 using the ephemeral private key (ECDSA P-256). The signature is computed directly over the digest bytes without re-hashing (see Section 5.3).
9. Submit the signature, certificate, and digest to **Rekor version 1** as a `hashedrekord/v0.0.1` entry, whatever newer log the Sigstore configuration offers: verification depends on the signed entry timestamp that version 1 returns. Fail with exit code `10` if Rekor submission fails. The sidecar MUST NOT be written until Rekor confirms the log entry.
10. Assemble the sidecar with all fields defined in Section 6.2. The `signer` field MUST be set to the exact SAN value from the Fulcio certificate. The `rekor_log_id`, `rekor_log_index`, `rekor_timestamp`, and `rekor_set` fields MUST be populated from the Rekor response.
11. Write the sidecar beside the `SKILL.md`, unless it would be over 512 KiB, which fails with exit code `10` and writes nothing. Discard the ephemeral private key.

### 7.3 Skill Manifest

The `skillsign.yaml` manifest declares the stable identity of the skill. It must be present in the same directory as the SKILL.md file and is read by the CLI at signing time to populate `skill_id` and `skill_version` in the sidecar.

```yaml
# skillsign.yaml
skill_id: github.com/example-org/python-linter
skill_version: 1.2.0
```

`skill_version` is an opaque string — any versioning convention is acceptable (see Section 6.5). Authors must update `skill_version` before each re-signing to distinguish releases.

**YAML parsing restrictions**: The `skillsign.yaml` manifest MUST be parsed with the same YAML restrictions as the sidecar file (Section 6.1): no duplicate keys, no anchors/aliases, no tags, no multi-document streams, and a maximum file size of 64KB. Violations MUST cause signing to fail with exit code `10`.

`skillsign.yaml` is an ordinary file of the skill, so it is covered: changing it after signing makes verification fail. `skill_id` and `skill_version` are also signed as fields of their own (Section 5.2), and the sidecar is the record of what they were.

**Nested skills.** A skill may sit inside another skill's directory. Sign the inner one first: its sidecar is a file of the outer skill.

If the skill already has a sidecar, the CLI exits with code `10` and requires an explicit `--force` flag to overwrite it. This prevents accidental re-signing of the same version with a different key, which would produce a confusingly different but valid sidecar.

### 7.4 Signing Output

Before it asks for a token, `sign` lists every covered path and their count on stderr, and warns about hidden ones (a part of the path starts with `.`). `--quiet` suppresses this. `--format json` output has the paths as `files`.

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

1. Locate the sidecar adjacent to the SKILL.md file: the entry whose name is the file's name plus `.skillsign`, ignoring case. With none, the result is `UNSIGNED`. A link to nothing is an entry, not an absence.
2. Read the sidecar, without following a link or opening a special file (Section 5.1). A sidecar that is not a regular file, is over 512 KiB or lists more than 1,000 files is `TAMPERED`. Read `version` before anything else (Section 6.3), then parse the sidecar as YAML 1.2 with the restrictions of Section 6.1. Fail with `MALFORMED_SIDECAR` if parsing fails, required fields are missing, `rekor_timestamp` has a fraction, `version` is not `2`, the bytes are not exactly what `sign` writes, or the file is not a `SKILL.md`. A CLI encountering an unknown `version` value MUST fail with `MALFORMED_SIDECAR` and MUST NOT attempt partial verification.
3. Read the skill directory and build the manifest from disk (Section 5). A refused entry or a limit, or any difference between this manifest and `files`, means the result is `TAMPERED` (see "Naming the files" below). The sidecar's list alone is never trusted.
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

**Naming the files.** A failed verification names every file that differs, each as `changed`, `added` or `removed` with its path inside the skill, in text output and in the `error` field of JSON output. A refused entry is listed once, as `changed` if the file list has its path and `added` if not, with the reason. The names come from comparing the disk with the sidecar's `files`, and that list is used only once it is authenticated: it produces the signed `digest`, and the signature (step 6), SET (step 7), certificate (step 8) and signer (step 9) checks pass over it. Otherwise the result is still `TAMPERED` and the message says that the changed files cannot be named. Past a limit of Section 5.1 the message names the limit instead.

A successful result shows the issuer beside the signer, in text output and as `issuer` in JSON output.

**The trust root** comes from the [Sigstore TUF repository](https://tuf-repo-cdn.sigstore.dev), which handles key rotations without CLI updates. When it cannot be refreshed, a signed file is `INVALID_CERT` with a message saying the trust root is unavailable. Cached or bundled trust data is used only when offline verification is asked for explicitly. In this version only the library offers that (`verify_skill(offline=True)`); no command line option exposes it yet. Offline verification may not reflect recent Sigstore key rotations.

**Verification is not mandatory** by default — the CLI exits `UNSIGNED` (code `2`) when no sidecar is present, rather than failing hard. Consumers who require verification MUST enforce it via policy (`default: deny`) or by treating exit code `2` as a failure in their pipelines.

### 8.3 Verification Results

| Result | Meaning |
|--------|---------|
| `VERIFIED` | Signature is valid, logged by Rekor while the certificate was valid, made by the expected signer and issuer, content unmodified |
| `TAMPERED` | The skill differs from what was signed: a file changed, added or removed, an execute bit changed, a refused entry, a limit passed, a sidecar that is not a regular file or is too large, or a signature that does not verify |
| `INVALID_CERT` | The SET does not verify, the certificate cannot be verified against the Fulcio root at the authenticated time, the trust root is unavailable, or in strict mode Rekor does not hold this entry |
| `IDENTITY_MISMATCH` | Certificate SAN or issuer does not match the expected signer and issuer, or the SAN does not match the signer the sidecar claims |
| `UNSIGNED` | No sidecar file found |
| `POLICY_FAIL` | Signature is valid but does not meet caller's trust policy |
| `SKILL_ID_MISMATCH` | Hard failure (exit code `1`) by default: `skill_id` owner path does not match `signer` owner path. The comparison algorithm is: (1) from `skill_id`, extract the first two segments as `{host}/{owner}`; (2) from `signer`, parse as URL, extract `{host}/{first-path-segment}` (percent-decoding the path first); (3) compare case-insensitively after lowercasing both owner segments. **Email signers** (RFC822Name SANs) skip this check entirely — there is no URL to extract an owner path from; the policy engine's `signer` rule handles email identity matching. This check is always performed during verification (step 11 in Section 8.2) for URI signers, regardless of whether a policy file is provided. It can be downgraded to an advisory warning by passing `--allow-id-mismatch` or by setting `require_signer_id_match: false` in a policy file. |
| `MALFORMED_SIDECAR` | Sidecar file is present but cannot be parsed (invalid YAML, missing required fields, or unknown version value). This is a hard verification failure, not a best-effort parse. This includes a version 1 sidecar (Section 6.3), one that `sign` could not have written (Section 6.1) and one beside a file that is not a `SKILL.md` |

---

## 9. CLI Specification

**Platforms.** Windows is not supported. `sign`, `verify`, `inspect` and `unsign` open files without following a link or blocking on a special file (`O_NOFOLLOW` and `O_NONBLOCK`). Where the platform lacks either flag, they exit `10` with a message and do nothing.

### 9.1 Commands

| Command | Description |
|---------|-------------|
| `skillsign auth login` | Authenticate with GitHub via OIDC |
| `skillsign auth status` | Show current authentication state |
| `skillsign sign <file>` | Sign the skill of a `SKILL.md`, writing a sidecar |
| `skillsign verify --signer <identity> --signer-issuer <url> <file> [<file>...]` | Verify one or more SKILL.md files (directories and glob patterns accepted) against their sidecars |
| `skillsign inspect <file>` | Show signature metadata and the signed file list without verifying. The timestamp is marked as unsigned. JSON output has the paths as `files` |
| `skillsign unsign <file>` | Delete the sidecar file for a given SKILL.md |

**Per-command flags:**

`skillsign sign`:

| Flag | Description |
|------|-------------|
| `--force` | Overwrite an existing sidecar. Without this flag, signing fails with code `10` if the skill already has a sidecar. |

`skillsign verify`:

| Flag | Description |
|------|-------------|
| `--signer <identity>` | **Required.** The GitHub URL or email address you expect to have signed (Section 4.2). |
| `--signer-issuer <url>` | **Required.** The OIDC issuer you expect for that identity. |
| `--strict` | Also require the live Rekor entry to be the one for this signature (Section 8.2 step 10). Without this flag, verification relies on the `rekor_set` SET alone. |
| `--policy <file>` | Path to a `.skillsign-policy.yaml` trust policy file to evaluate after cryptographic verification. |
| `--signer-org <org>` | Shorthand for a single-rule policy: only accept skills signed by GitHub Actions workflows in the specified org. Equivalent to a policy with `signer_org: <org>` and `default: deny`. |
| `--policy-digest <sha256:hex>` | Pin the expected SHA-256 digest of the policy file. Before parsing, the CLI computes the policy file's SHA-256 digest and compares it to the provided value. If they do not match, verification fails with exit code `10`. This mitigates the risk of an attacker modifying the unsigned policy file (see Section 11). The digest format is `sha256:` followed by lowercase hex. |
| `--emit-canonical` | Not yet built. After successful verification, output the verified `SKILL.md` bytes to stdout. This would let callers pipe verified content directly to a loader without a filesystem re-read, mitigating TOCTOU attacks where the file is swapped between verification and use (see Section 11). When this flag is active, all other output (verification status, warnings) is written to stderr. |
| `--allow-id-mismatch` | Downgrade `SKILL_ID_MISMATCH` from a hard failure (exit code `1`) to an advisory warning. By default, the CLI fails when the `skill_id` owner path does not match the `signer` owner path. This flag is for cases where cross-owner signing is intentional (e.g., a third-party auditor signing another org's skill). |

**Files named** (`verify`). Every argument must yield at least one file, so nothing named goes unchecked without an error. Each argument is taken in this order:

1. A path that exists is checked as that path. A file called `deploy[1]/SKILL.md` is verified itself, not treated as a pattern. If it contains `*`, `?` or `[` and, read as a pattern, also matches other files (a directory literally called `skills/*` beside `skills/a`, or `deploy[1]` beside `deploy1`), the argument has two readings and exits `10`. Writing `[[]`, `[*]` or `[?]` for the literal character names the existing path alone.
2. A directory gives every file named `SKILL.md` at any depth, ignoring case and including hidden and symlinked directories. A directory with a `SKILL.md` of its own is one skill: its other files are covered by that signature. Only when it holds no `SKILL.md` are the other `*.md` files directly in it checked too, as files of their own. Such a file cannot be signed, so it is reported and the command does not succeed; this is deliberate. Each real directory is searched once, and a symlink loop ends.
3. Anything else containing `*`, `?` or `[` is a glob pattern, with `**` for any depth. It matches hidden directories and ignores case in every part from the first one with a wildcard: `**/skill.md` finds `.claude/skills/x/SKILL.MD`. A leading directory that exists as typed is searched as that directory, so `proj[1]/skills/**/SKILL.md` looks in `proj[1]`. If its name, read as a pattern, also matches another directory beside it, such as `proj1`, the argument has two readings and exits `10`; writing `[[]` for a literal `[` (`[*]` for `*`, `[?]` for `?`) names the one directory. `**` is always a pattern. A matched directory is treated as in rule 2; one with no skill file is not an error only when it is inside another matched directory that has one, as with `skills/**/*`. Every path the pattern matches is checked, including a symlinked one that leads to files also reached another way, so one file may be checked under two paths. Under `**`, a link back to a directory already on the path is not entered. A pattern whose links lead back to the same directories too many times exits `10`.

A path that cannot be followed, such as a link that leads nowhere, exits `10` and is never read as a pattern.

An argument that matches no file, and a directory that cannot be listed or that holds no such file, make the command exit `10`, even when other arguments match. Text output ends with the number of files checked.

A file name can look like an option, and a wildcard expanded by the shell (or by the CLI's argument parser on Windows) can yield one. `sign`, `verify`, `inspect` and `unsign` therefore exit `10` when an argument before `--` starts with `-` and names an existing path, and `verify` exits `10` when `--signer` or `--signer-issuer` is given more than once. The first `--` is the separator, so where a path called `--` exists, they also exit `10` unless a second `--` follows to name it: otherwise a wildcard such as `*` would drop it unchecked. Put `--` before file names that come from a wildcard or a list, or write them as `./NAME`. Beside a path called `--`, write `./NAME` or quote the pattern.

**Escaping.** No file name or signed value can add or disguise a line of output. Every file name, and every string taken from a sidecar or certificate, is printed escaped in text output and error messages: control characters, format characters (which include the direction overrides), line and paragraph separators, and lone surrogates appear as backslash escapes. JSON values other than `error` are left to JSON's own escaping.

**A file that cannot be checked** does not lose the other results. It gets an `ERROR` entry with the exit code of its failure (`10` for one that was not expected), the other files are still checked, and all results are printed, the JSON array included. The run never exits `0`. An error in the arguments still ends the command before any file is checked.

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
| `10` | CLI error or precondition failure (bad arguments, missing or unusable expected signer or issuer, argument that matches no file, file not found, sidecar already exists without `--force`, incompatible flag combinations, an unsupported platform, etc.) |

**Multi-file verification**: When verifying multiple files (via glob or multiple arguments), the CLI reports per-file results and exits with the highest severity code across all files. Exit code `1` takes precedence over `10` (a file that could not be checked), which takes precedence over `3`, then `2`, then `0`. This means a single failed file causes the overall exit code to reflect that failure.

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
      './skills/**/SKILL.md'
```

Note: the CLI performs its own glob expansion and does not rely on shell globbing. The pattern `./skills/**/SKILL.md` is evaluated by the CLI using standard doublestar matching, consistent across shells and operating systems. Shell quoting of glob patterns is recommended to prevent the shell from pre-expanding them.

---

## 11. Security Considerations

**Signature freshness**: Certificates are short-lived but signatures are permanent. A signature made with a now-expired certificate is still valid — the certificate was valid at signing time, and Rekor proves this via the `rekor_timestamp`. Consumers who require recent signatures should use `max_age_days` in their policy, evaluated against `rekor_timestamp`.

**Key compromise**: A captured ephemeral key is useless once its certificate has expired, because verification requires a Rekor SET that places the signature inside the certificate's window (Section 8.2 steps 7 and 8). While the certificate is still valid, about ten minutes, whoever holds the key and certificate can log a new signature that verifies; nothing a verifier can see tells this apart from the signer. Rekor monitoring is the way to notice it. Compromise of the signer's GitHub or email account is the other relevant threat, and it is addressed by the identity provider's security model.

**Substitution attacks**: The `skill_id` and `skill_version` are included in the signed digest (Section 5.2), preventing a valid signature for one skill from being reused for another skill with identical content. It does not prevent one whole signed skill from being put in the place of another (Section 12, M2).

**skill_id ownership**: The `skill_id` field is self-asserted by the signer. The signing layer alone cannot prevent a malicious actor at `github.com/bad-actor` from claiming `skill_id: github.com/anthropic/python-linter`. The cryptographic signature guarantees that the file was signed by the claimed GitHub identity — it does not guarantee that the claimed GitHub identity is the legitimate owner of that `skill_id`. Enforcement of `skill_id` ownership is the responsibility of a registry, which can associate skill namespaces with verified owners and reject claims from non-owners. Consumers relying solely on the CLI without a registry should treat `skill_id` as informational and evaluate trust based on the `signer` identity directly.

As a mitigation, the CLI performs an owner-path consistency check at verify time: if the `skill_id` owner path (the `{host}/{owner}` prefix, e.g., `github.com/anthropic`) does not match the signer owner path (e.g., `github.com/random-org`), the CLI fails with `SKILL_ID_MISMATCH` (exit code `1`). This is a hard failure by default — it can be downgraded to a warning via `--allow-id-mismatch` or `require_signer_id_match: false` in a policy file. The CLI cannot determine GitHub org membership, so this heuristic is intentionally conservative.

**What breaks a signature by accident.** Everything in a skill directory is covered and nothing is ignored. A skill that is the root of its own git repository has a `.git` directory that differs in every clone, so it cannot be verified where it is cloned: **keep a skill in a subdirectory of its repository**. `.DS_Store`, `__pycache__` written by running a bundled script and a cache the skill writes into its own folder break verification too.

**Copies that alter files in transit fail.** Git line ending conversion (of the files and of the sidecar), archives that drop the executable bit, filesystems without one and filesystems that rewrite non-ASCII file names all make an honest copy `TAMPERED` or `MALFORMED_SIDECAR`. To stop line ending conversion, set this in the repository's `.gitattributes`:

```
* -text
```

**A sidecar is public.** It names every covered path with an unsalted SHA-256 of its content and is meant to be published. A stray file such as `.env` is named there, and a short secret in it can be guessed offline. Read the list that `sign` shows before you sign in.

**Offline verification**: In offline mode, Rekor is not queried and the cached trust root is used without refreshing it. The SET, certificate chain and identity checks still apply. Note that `max_age_days` policy enforcement is unavailable in offline mode, and cached TUF metadata may not reflect recent Sigstore key rotations.

**Non-strict verification**: In default (non-strict) mode, Rekor is not queried. The SET still proves that the Rekor log accepted this signature at the stated time, because it covers the log ID, log index, integrated time and the whole entry. It does not prove that the entry is still in the log; use `--strict` for that.

**TOCTOU (time-of-check to time-of-use)**: Verification happens at check time, but the files are loaded and executed at a later point. An attacker with write access to the filesystem could swap a file, or a directory on its path, between verification and load. This is a general filesystem security concern not specific to SkillSign. Mitigations include verifying immediately before loading (not in a separate pipeline step), running the CLI in a trusted execution environment, and using filesystem integrity tools. SkillSign does not attempt to hold an exclusive lock between verify and load. The `--emit-canonical` flag (Section 9.1), not yet built, would let a caller pipe the verified `SKILL.md` to a loader without a re-read; it would not cover the skill's other files.

**Skill composition**: A verified SKILL.md may reference or load other skill files. SkillSign makes no claims about the trust status of transitively loaded skills. Consumers should verify all skills in a composition, not just the entry point. A future version may introduce a composition manifest that extends signing to skill dependency trees.

**Policy file is unsigned**: The `.skillsign-policy.yaml` file is consumed by the verifier but is not itself signed. An attacker with write access to the policy file can weaken or remove trust constraints. Policy files should be stored in version control, treated as security-sensitive configuration, and protected with the same access controls as other security policy artifacts. As a concrete mitigation, the `--policy-digest <sha256:hex>` flag (Section 9.1) allows callers to pin the expected policy file hash. The CLI computes the policy file's SHA-256 digest before parsing and rejects it with exit code `10` if the digest does not match. CI pipelines SHOULD use `--policy-digest` to prevent runtime policy tampering.

---

## 12. Known Limitations and Future Work

The following are acknowledged design gaps that are acceptable for v0.1 and flagged for future revision.

**Exit code granularity**: `MALFORMED_SIDECAR` maps to exit code `1`, the same as cryptographic failures. Scripts cannot distinguish parse failures from cryptographic failures. A future version should introduce a dedicated exit code for structural errors.

**Verification results table mixing concerns**: Section 8.3 mixes result codes, warnings, and error conditions. A future revision should split into "Verification Results" and "Diagnostics."

**Version downgrade attacks (M1)**: There is no mechanism to declare a minimum acceptable signer format version. A registry-level "current version" metadata field is the appropriate solution and is deferred to the registry spec.

**Replacement and rollback (M2)**: `verify` checks that a directory holds what an expected signer signed, not that it holds the skill or release the consumer meant to have there. If a whole signed skill directory, sidecar included, is replaced by another skill or by an older release from the same signer, `verify` reports `VERIFIED` and exits `0`: it takes no expected `skill_id` or `skill_version`, and keeps no record of what it saw before. An old sidecar beside newer files does not do this, since the files differ from its list (`TAMPERED`). Nothing in v0.1 supersedes or withdraws a signature (Section 4.3). Both values are signed and reported (`skill_id` and `skill_version` in JSON output), so a consumer can compare them with the ones it expects; the exit code alone does not. A registry could publish the current release of a skill and reject older ones.

**Signer pinning / TOFU (M3)**: There is no trust-on-first-use mechanism. Consumers who want to pin a specific signer for a skill must express this via policy. Automated TOFU is deferred to a future version.

**npm distribution (M4)**: Skills distributed via npm have no verify-before-load requirement enforced by SkillSign. Tool integrations (Claude Code, etc.) are responsible for invoking verification before loading. This spec does not mandate enforcement points.

**GitHub account rename and transfer (M5)**: If a GitHub account is renamed or transferred, historical signatures remain valid (they reference the identity at signing time), but the identity claim may no longer point to the original author. The `rekor_timestamp` bounds the signing event, which partially mitigates this.

**ASCII lookalike homoglyphs (M11)**: The ASCII-only restriction on `skill_id` prevents Unicode homoglyphs but does not prevent ASCII lookalikes (e.g., `l` vs `1`, `O` vs `0`). This is an inherent limitation of any text-based namespace.

**Unicode normalization (M12)**: File content and file names are signed as they are. The same text in different Unicode normalization forms (NFC and NFD) has different digests. Authors and tooling should use one form consistently, and a filesystem that rewrites names breaks verification (Section 11).

---

## 13. Decisions Taken for the Owner

These were decided while building this version so that work could continue. The owner can override any of them.

1. **The default mode verifies the SET** and trusts only its authenticated time, rather than a time window check on the sidecar's own timestamp.
2. **Success requires an expected signer and an expected issuer**, from flags or a trust policy. This breaks every `verify` call that names neither.
3. **GitHub identities and email identities are accepted, and only when named explicitly** with their issuer. No issuer is trusted by default.
4. **An existing path that also matches other files as a pattern is refused** (exit `10`), rather than one reading being picked (Section 9.1).
5. **A new sidecar format version covers the whole skill directory** and includes `rekor_log_index`. Version 1 is not verified at all.
6. **Every file is signed as raw bytes.** The canonical form of earlier drafts is dropped.
7. **There is no ignore list**, so `.git` is covered too.
8. **Symbolic links inside a skill are refused**, including ones that stay inside it.
9. **The executable bit is signed.** No other permission, owner or time is.
10. **The limits are those of Section 5.1.**
11. **`MALFORMED_SIDECAR` exits `1`**, as before. It gets no exit code of its own.
12. **A loose `*.md` file in a directory without a `SKILL.md` is still checked**, though it cannot be signed (Section 9.1).
13. **A file that cannot be checked ranks below a hard failure and above the other results** (Section 9.3).

---

## 14. Versioning

This document is v0.1. The `version: 2` field in signature blocks refers to the SkillSign signature format version, not the spec document version. Breaking changes to the signature format will increment the format version.

**Forward compatibility note**: The sidecar format in v0.1 supports exactly one signature per file. Future format versions may extend the `signature` and `certificate` fields to support co-signing (e.g., author + CI pipeline). Implementations should not make assumptions that preclude this extension. A planned v0.2 change will introduce a `signatures` array to support these workflows.

---

## Appendix A: Why Not PGP/GPG?

PGP is the obvious prior art but has well-documented usability failures. Key distribution requires a web of trust or keyserver infrastructure. Key revocation is unreliable. Expired keys cause confusion. The burden on signers to manage long-lived private keys results in poor key hygiene in practice. Sigstore's keyless model solves all of these by tying identity to an existing, well-maintained IdP (GitHub) and eliminating long-lived keys entirely.

## Appendix B: Relationship to Sigstore

SkillSign is not a fork of Sigstore — it uses Sigstore's public infrastructure (Fulcio CA, Rekor log) as its trust backbone. The SkillSign-specific contribution is the manifest of a skill's files, the detached sidecar signature format, and the skill-specific CLI and tooling. This means SkillSign signatures can be independently verified by anyone using raw Sigstore tooling, and the transparency log is not controlled by SkillSign.

---

*SkillSign is an open specification. Feedback and contributions welcome.*