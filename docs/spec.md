# SkillSign Specification — v0.2 (Draft)

> A trust and signing standard for Claude Code SKILL.md files

---

## 1. Motivation

Claude Code skills — distributed as `SKILL.md` files — are increasingly being shared via npm, GitHub repositories, and informal channels. These files are not documentation. When loaded by Claude Code, they are executed as instructions with access to the filesystem, shell, network, and any configured tools. The ecosystem currently treats them as inert config files, which is the wrong mental model and an emerging security gap.

The threat model includes:

- **Tampered skills**: a legitimate skill modified after publication to inject malicious instructions
- **Impersonation**: a skill claiming to be from a trusted author or organisation without any verifiable proof
- **Supply chain compromise**: a transitive dependency in an npm skill package that has been taken over
- **Runtime instruction injection**: a skill that pulls remote content at execution time to update its own instructions

What this version does about each:

- **Tampered skills**: verification reads the skill directory again and fails when it differs from the signed file list (Section 8.2 steps 3 to 6).
- **Impersonation**: success needs a signer and issuer that the verifier names, or a policy does, matched against the certificate (Sections 8.1 and 8.2 step 9). It does not tie a `skill_id` to its owner for email signers (Section 11).
- **Supply chain compromise**: protection is **not provided** for dependencies. A signature covers the files in one skill directory, and nothing that the skill installs or loads from elsewhere.
- **Runtime instruction injection**: protection is **not provided**. Nothing inspects what a skill does, or covers content that it fetches when it runs.

This specification defines a signing and verification standard for SKILL.md files that establishes authorship, integrity, and a chain of custody — without requiring authors to manage long-lived private keys.

---

## 2. Scope

**In scope for v0.2:**
- Signing and verification of skills: a directory with a `SKILL.md` and everything under it
- Keyless signing with a GitHub identity or an email identity via OIDC (Sigstore-compatible)
- Detached signature storage via sidecar file
- A list of a skill's files, with their hashes, as the signing input
- A Claude Code hook that blocks a skill that does not verify (Section 9.4)

**Out of scope for v0.2 (reserved for future versions):**
- `CLAUDE.md` agent configs
- MCP server manifests
- Identities other than GitHub URLs and email addresses
- A public registry ([drafted separately](registry-spec.md); nothing in it is implemented)

---

## 3. Definitions

| Term | Definition |
|------|------------|
| **Artifact** | A skill: a directory that holds a `SKILL.md`, with every file under it, intended for distribution and consumption by Claude Code |
| **Signer** | A person or CI workflow, named by a GitHub or email identity, that asserts authorship or endorsement of an artifact |
| **Signature** | A cryptographic assertion that a specific signer produced or endorsed a specific artifact at a specific time |
| **Certificate** | A short-lived X.509 certificate issued by Fulcio (Sigstore's CA) binding a signing key to the signer's identity |
| **Transparency Log** | An append-only, publicly auditable log (Rekor) recording all signatures |
| **Manifest** | The list of a skill's covered files, each with its path, content hash and executable bit, used as signing input. It is not `skillsign.yaml`, the skill manifest of Section 7.3 |
| **Sidecar** | The `SKILL.md.skillsign` file that holds a skill's signature and file list |

---

## 4. Identity and Key Management

SkillSign uses **keyless signing via Sigstore**. Signers never manage long-lived private keys.

### 4.1 Flow

1. The signer authenticates via OIDC: a person signs in through Sigstore's Dex, with GitHub, Google or Microsoft for example, and a GitHub Actions job presents its own token
2. Sigstore's Fulcio CA issues a short-lived certificate (valid ~10 minutes) binding an ephemeral keypair to the identity that was verified (Section 4.2)
3. The signer uses the ephemeral key to sign the digest of the skill's manifest, `skill_id` and `skill_version` (Section 5)
4. The signature and certificate are recorded in Rekor (Sigstore's transparency log)
5. The ephemeral private key is discarded

### 4.2 Identity Claims

The certificate Subject Alternative Name (SAN) encodes the signer's identity. The SAN type depends on the OIDC provider used during signing:

- **Interactive sign-in (via Dex)**: Email SAN (RFC822Name) — the user's email address (e.g., `user@gmail.com`). This includes signing in with GitHub: the certificate carries the account's email address, not a `https://github.com/{username}` URL.
- **GitHub Actions**: URI SAN — `https://github.com/{org}/{repo}/.github/workflows/{workflow}.yml@refs/heads/{branch}`

This means skills can be signed by a human developer (with an email identity) or automatically signed in CI, all with verifiable identity.

The certificate also records the URL of the OIDC issuer that authenticated the signer, in the Fulcio extension `1.3.6.1.4.1.57264.1.8` (a DER UTF8String) or the older `1.3.6.1.4.1.57264.1.1` (the bare string).

A certificate from a CI run also records the repository the run was in, in the extension `1.3.6.1.4.1.57264.1.12` (source repository URI), and its ref, in `1.3.6.1.4.1.57264.1.14` (source repository ref), each a DER UTF8String. For a reusable workflow these are the caller's, while the SAN names the workflow's repository. Only a policy reads them (Section 10.1).

A verifier names who it trusts by **both** values:

- **Identity** (`--signer`): either a GitHub identity, a `https://github.com/...` URL exactly as it appears in the SAN, or an email identity, the exact address. Nothing else can be named. A GitHub identity has the `https` scheme, the host `github.com` and a path of non-empty segments (no `.` or `..`) that starts with an owner name (ASCII letters, digits, `-` and `_`, starting with a letter or digit; GitHub Enterprise Managed User logins contain `_`), with no query or fragment, so a workflow on a branch or tag with `#` in its name cannot be named. An email identity has a local part of dot-separated ASCII atoms without `/`, and a domain of two or more labels whose last is at least two letters (or an `xn--` label). Anything else exits `10`. There are no patterns, prefixes or organisation shorthands, and matching is case-sensitive.
- **Issuer** (`--signer-issuer`): the issuer URL, exactly. No issuer is trusted by default. Examples are `https://github.com/login/oauth` (interactive sign-in with GitHub, where the identity is an email address), `https://accounts.google.com` and `https://token.actions.githubusercontent.com` (GitHub Actions).

### 4.3 Revocation

A signature cannot be withdrawn. A certificate's short life limits when its key can sign, but what was signed during it keeps verifying, and `verify` consults no revocation list or denylist. Revocation is not built.

What a consumer can do:

- Add a `deny` rule to the trust policy (Section 10.1). It blocks a signer or a whole `skill_id`, not one signature.
- Stop naming the signer in `--signer` or in the `allow` rules.
- Remove the copy of the skill, or ask its author for a newly signed one and check its `skill_version`.

The transparency log is an audit trail that a consumer can read directly. No registry that indexes or monitors it exists.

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

SkillSign v0.2 uses the following fixed algorithm suite, matching Sigstore/Fulcio's current issuance:

- **Key type**: ECDSA P-256 (as issued by Fulcio via the ephemeral keypair)
- **Digest algorithm**: SHA-256
- **Signature input**: the 32-byte SHA-256 digest (see Section 5.2). The ECDSA signature is computed directly over these 32 bytes — implementations MUST NOT re-hash the digest before signing (i.e., use a "prehash" or "raw" signing mode, not a "hash-then-sign" mode that would double-hash).
- **Signature format**: DER-encoded ECDSA signature (`SEQUENCE { INTEGER r, INTEGER s }`) as defined by RFC 3279. This is the default output format of most ECDSA libraries and matches Sigstore/Fulcio convention.
- **Signature encoding**: the DER-encoded signature bytes are encoded as standard Base64 as defined in RFC 4648 §4, with no line breaks.

Algorithm agility is not supported in v0.2. A sidecar with a different algorithm suite MUST be rejected with `MALFORMED_SIDECAR` (see Section 16).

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
| `certificate_chain` | No | PEM-encoded Fulcio intermediate certificate(s), as `sign` received them. A verifier MUST NOT use them: it takes intermediates from the trust root only. |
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

- An identity to sign with: an account that Sigstore's Dex can sign in (GitHub, Google or Microsoft, for example), or a GitHub Actions job with the `id-token: write` permission
- The `skillsign` CLI (see Section 9)
- A `skillsign.yaml` manifest in the same directory as the SKILL.md file (see Section 7.3)

### 7.2 Steps

```bash
# Optional: check that signing in works (opens a browser outside CI)
skillsign auth login

# Sign a skill file (reads skill_id and skill_version from skillsign.yaml)
skillsign sign ./SKILL.md
```

No session is kept. `auth login` shows the identity it was given and discards the token, and `sign` asks for its own. In GitHub Actions both use the ambient credential of the job instead of a browser.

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

**YAML parsing restrictions**: The `skillsign.yaml` manifest MUST be parsed with the same YAML restrictions as the sidecar file (Section 6.1): no duplicate keys, no anchors/aliases, no tags, no multi-document streams, and a maximum file size of 64KB. Violations MUST cause signing to fail with exit code `10`. The manifest MUST also be rejected, before it is parsed, for any character that Section 10.1 refuses in a policy file. As in a policy file, every key and value is on one line: a manifest with a key or value that does not end on the line it starts on, block scalars (`|`, `>`) included, MUST be rejected with exit code `10`.

`skillsign.yaml` is an ordinary file of the skill, so it is covered: changing it after signing makes verification fail. `skill_id` and `skill_version` are also signed as fields of their own (Section 5.2), and the sidecar is the record of what they were.

**Nested skills.** A skill may sit inside another skill's directory. Sign the inner one first: its sidecar is a file of the outer skill.

If the skill already has a sidecar, the CLI exits with code `10` and requires an explicit `--force` flag to overwrite it. The check does not read the sidecar, so it applies whatever `skill_version` that sidecar holds. It prevents accidental re-signing, which would produce a confusingly different but valid sidecar.

### 7.4 Signing Output

Before it asks for a token, `sign` lists every covered path and their count on stderr, and warns about hidden ones (a part of the path starts with `.`). `--quiet` suppresses this. `--format json` output has the paths as `files`.

On success, the CLI outputs on stdout:

```
Signed: SKILL.md
Sidecar: SKILL.md.skillsign
Signer: user@example.com
```

`--format json` prints an object with `file`, `sidecar`, `signer` and `files`. `inspect` shows the `skill_id`, `skill_version` and Rekor log ID and time that were written.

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

# Trust the GitHub Actions workflows of one organisation
skillsign verify --signer-org my-company ./SKILL.md

# Let a trust policy decide (Section 10)
skillsign verify --policy .skillsign-policy.yaml ./SKILL.md
```

Verification reports success only against trust that the caller has stated, with its issuer. There are three ways to state it:

1. `--signer <identity>` with `--signer-issuer <url>`;
2. `--signer-org <org>`, which stands for the GitHub Actions workflows of one organisation and so carries the Actions issuer itself;
3. `--policy <file>`, whose `allow` rules each pin who signed (Section 10).

`--policy` may be given with `--signer` and `--signer-issuer`, and then both must pass. `--signer-org` takes none of the other three. With no stated trust, with only one of `--signer` and `--signer-issuer` (also beside `--policy`), or with a `--signer` that is neither a GitHub URL nor an email address (Section 4.2), the CLI exits `10` and reports no file as `VERIFIED`, and it names the problem unless `--quiet` is given (Section 9.2). The library entry point `verify_skill` cannot be called without stated trust either.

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

   `rekor_set` MUST be Rekor's signature over the canonical JSON of `{"body": <Base64 of that body>, "integratedTime": <rekor_timestamp in Unix seconds>, "logID": <rekor_log_id>, "logIndex": <rekor_log_index>}`, verified with the Rekor public key of the Sigstore trust root that `rekor_log_id` names, and with no other. That key's validity period MUST contain the integrated time (`rekor_timestamp`). A validity period includes both its ends, and one with no end is open-ended. A key with no validity period, or no start, is not used. Otherwise, and when `rekor_log_id` names no key of the trust root, fail with `INVALID_CERT`.
8. Verify the certificate was issued by Fulcio by validating its chain to the Fulcio certificates of the trust root, and that the certificate is within its `notBefore`/`notAfter` window. Both are judged **at the integrated time that step 7 authenticated**. No unauthenticated time in the sidecar is used for either. Only the Fulcio certificate authorities whose validity period (as in step 7) contains that time are used; an authority with no validity period, or no start, is not used. The chain is built from the certificates of those authorities alone, and the sidecar's `certificate_chain` is not used: an intermediate of an ended authority could otherwise complete a chain to a root that a valid one shares. The certificate MUST also carry exactly one embedded signed certificate timestamp (SCT, RFC 6962) that a certificate transparency log key of the trust root verifies, with the issuer's key taken from the chain just validated. Fail with `INVALID_CERT` otherwise.
9. Verify the signer. Extract the SAN value from the certificate (URI SAN first, then email SAN). It MUST equal the `signer` field in the sidecar. With an expected signer it MUST also equal that signer, compared with the certificate itself and never only with the sidecar, and the certificate's OIDC issuer (Section 4.2) MUST equal the expected issuer; a certificate without an issuer extension matches no expected issuer. A policy's `signer`, `issuer` and `signer_org` are matched in step 12, against the certificate. All matching is case-sensitive and exact. Any difference is `IDENTITY_MISMATCH` (exit code `1`). The certificate MUST also carry the Extended Key Usage `id-kp-codeSigning` (OID 1.3.6.1.5.5.7.3.3), else `INVALID_CERT`.
10. In `--strict` mode: fetch the entry at `rekor_log_index` from Rekor and require it to be the entry for this signature. Its body (re-canonicalised), and therefore its certificate, signature and digest, its log index, its log ID and its integrated time MUST all equal those of step 7. Any difference, or a failed query, is `INVALID_CERT`.
11. Perform owner-path consistency check: compare the `skill_id` owner path against the `signer` owner path using the `SKILL_ID_MISMATCH` algorithm (Section 8.3). By default, a mismatch is a hard failure (exit code `1`). `require_signer_id_match: false` in a policy file downgrades it to a warning.
12. Apply the trust policy, if there is one (Section 10): the file given by `--policy`, or the one `--signer-org` stands for. Its rules are matched against the certificate's identity and issuer, the signed `skill_id` and the integrated time that step 7 authenticated. A signature that the policy does not allow is `POLICY_FAIL`, and the output names the rule that denied it or says that none matched. A file that failed an earlier step keeps that result.

**Naming the files.** A failed verification names every file that differs, each as `changed`, `added` or `removed` with its path inside the skill, in text output and in the `error` field of JSON output. A refused entry is listed once, as `changed` if the file list has its path and `added` if not, with the reason. The names come from comparing the disk with the sidecar's `files`, and that list is used only once it is authenticated: it produces the signed `digest`, and the signature (step 6), SET (step 7), certificate (step 8) and signer (step 9) checks pass over it. Otherwise the result is still `TAMPERED` and the message says that the changed files cannot be named. Past a limit of Section 5.1 the message names the limit instead.

A successful result shows the issuer beside the signer, in text output and as `issuer` in JSON output.

**The trust root** comes from the [Sigstore TUF repository](https://tuf-repo-cdn.sigstore.dev), which handles key rotations without CLI updates. When it cannot be refreshed, a signed file is `INVALID_CERT` with a message saying the trust root is unavailable. Cached or bundled trust data is used only when offline verification is asked for with `--offline` (`verify_skill(offline=True)` in the library). An offline run makes no network request, does not check the cached data and warns of that (Section 11). With no usable trust data a signed file is `INVALID_CERT`. Offline verification may not reflect recent Sigstore key rotations.

**Verification is not mandatory** by default — the CLI exits `UNSIGNED` (code `2`) when no sidecar is present, rather than failing hard. Consumers who require verification MUST enforce it via policy (`default: deny`) or by treating exit code `2` as a failure in their pipelines.

### 8.3 Verification Results

| Result | Meaning |
|--------|---------|
| `VERIFIED` | Signature is valid, logged by Rekor while the certificate was valid, made by the expected signer and issuer, content unmodified |
| `TAMPERED` | The skill differs from what was signed: a file changed, added or removed, an execute bit changed, a refused entry, a limit passed, a sidecar that is not a regular file or is too large, or a signature that does not verify |
| `INVALID_CERT` | The SET does not verify with the key its log ID names, or that key was not valid at the authenticated time, the certificate cannot be verified against a Fulcio authority valid at that time, its signed certificate timestamp (SCT) is missing or does not verify, the trust root is unavailable, or in strict mode Rekor does not hold this entry |
| `IDENTITY_MISMATCH` | Certificate SAN or issuer does not match the expected signer and issuer (when they are given), or the SAN does not match the signer the sidecar claims |
| `UNSIGNED` | No sidecar file found |
| `POLICY_FAIL` | Every other check passed, but the trust policy does not allow the signature |
| `SKILL_ID_MISMATCH` | Hard failure (exit code `1`) by default: `skill_id` owner path does not match `signer` owner path. The comparison algorithm is: (1) from `skill_id`, extract the first two segments as `{host}/{owner}`; (2) from `signer`, parse as URL, extract `{host}/{first-path-segment}` (percent-decoding the path first); (3) compare case-insensitively after lowercasing both owner segments. **Email signers** (RFC822Name SANs) skip this check entirely — there is no URL to extract an owner path from, whatever `require_signer_id_match` says; the policy engine's `signer` rule handles email identity matching. This check is always performed during verification (step 11 in Section 8.2) for URI signers, regardless of whether a policy file is provided. Setting `require_signer_id_match: false` in a policy file downgrades it to a warning: the file goes on to the policy rules, which still have to allow it, and the warning is printed under the file in text output, whatever the result, and listed in `warnings` in its JSON entry. The planned `--allow-id-mismatch` flag (Section 9.1) is not built. |
| `MALFORMED_SIDECAR` | Sidecar file is present but cannot be parsed (invalid YAML, missing required fields, or unknown version value). This is a hard verification failure, not a best-effort parse. This includes a version 1 sidecar (Section 6.3), one that `sign` could not have written (Section 6.1) and one beside a file that is not a `SKILL.md` |

---

## 9. CLI Specification

**Platforms.** Windows is not supported. `sign`, `verify`, `inspect` and `unsign` open files without following a link or blocking on a special file (`O_NOFOLLOW` and `O_NONBLOCK`). Where the platform lacks either flag, they exit `10` with a message and do nothing, and `hook claude-code` exits `2`.

### 9.1 Commands

| Command | Description |
|---------|-------------|
| `skillsign auth login` | Sign in via OIDC and show the identity and issuer. No session is kept (Section 7.2) |
| `skillsign auth status` | Show the ambient CI credential, if there is one. It does not remember an `auth login`, so outside CI it reports `Not authenticated.` |
| `skillsign sign <file>` | Sign the skill of a `SKILL.md`, writing a sidecar |
| `skillsign verify <stated trust> <file> [<file>...]` | Verify, against the trust stated as in Section 8.1, one or more SKILL.md files (directories and glob patterns accepted) against their sidecars |
| `skillsign inspect <file>` | Show signature metadata and the signed file list without verifying. The timestamp is marked as unsigned. JSON output has the paths as `files` |
| `skillsign unsign <file>` | Delete the sidecar file for a given SKILL.md |
| `skillsign hook claude-code <stated trust>` | Answer a Claude Code hook event, blocking a skill that does not verify (Section 9.4) |

**Per-command flags:**

`skillsign sign`:

| Flag | Description |
|------|-------------|
| `--force` | Overwrite an existing sidecar. Without this flag, signing fails with code `10` if the skill already has a sidecar. |

`skillsign verify`:

| Flag | Description |
|------|-------------|
| `--signer <identity>` | The GitHub URL or email address you expect to have signed (Section 4.2). Needs `--signer-issuer`. |
| `--signer-issuer <url>` | The OIDC issuer you expect for that identity. Needs `--signer`. |
| `--strict` | Also require the live Rekor entry to be the one for this signature (Section 8.2 step 10). Without this flag, verification relies on the `rekor_set` SET alone, unless the policy uses `max_age_days`. |
| `--policy <file>` | A trust policy file (Section 10), evaluated after every other check. It is read only when this flag names it: a `.skillsign-policy.yaml` lying in the working directory or beside a skill is ignored. It must be a regular file of at most 64KB, and is read and checked before any skill file; anything wrong with it exits `10`. |
| `--signer-org <org>` | Trust the GitHub Actions workflows of one organisation (Section 10.2). It is a policy with one `allow` rule for `signer_org: <org>` and `default: deny`, so any other signer is `POLICY_FAIL`. It cannot be given with `--policy`, `--signer` or `--signer-issuer` (exit `10`). The name is written in lowercase. |
| `--policy-digest <sha256:hex>` | Refuse the policy file unless its bytes have this SHA-256 digest: `sha256:` and 64 lowercase hex characters. The file is read once, so the bytes hashed are the bytes parsed. A mismatch, a badly formed value or no `--policy` exits `10`. |
| `--offline` | As the global flag (Section 9.2). |
| `--offline-age-skip` | With `--offline`, leave the `max_age_days` of the policy unchecked (Section 9.2). |
| `--emit-canonical` | **Planned, not built.** After successful verification, output the verified `SKILL.md` bytes to stdout. This would let callers pipe verified content directly to a loader without a filesystem re-read, mitigating TOCTOU attacks where the file is swapped between verification and use (see Section 11). When this flag is active, all other output (verification status, warnings) is written to stderr. |
| `--allow-id-mismatch` | **Planned, not built** (`require_signer_id_match: false` covers it for policy users). It would downgrade `SKILL_ID_MISMATCH` from a hard failure (exit code `1`) to an advisory warning. By default, the CLI fails when the `skill_id` owner path does not match the `signer` owner path. The flag is meant for cases where cross-owner signing is intentional (e.g., a third-party auditor signing another org's skill). |

**Files named** (`verify`). Every argument must yield at least one file, so nothing named goes unchecked without an error. Each argument is taken in this order:

1. A path that exists is checked as that path. A file called `deploy[1]/SKILL.md` is verified itself, not treated as a pattern. If it contains `*`, `?` or `[` and, read as a pattern, also matches other files (a directory literally called `skills/*` beside `skills/a`, or `deploy[1]` beside `deploy1`), the argument has two readings and exits `10`. Writing `[[]`, `[*]` or `[?]` for the literal character names the existing path alone.
2. A directory gives every file named `SKILL.md` at any depth, ignoring case and including hidden and symlinked directories. A directory with a `SKILL.md` of its own is one skill: its other files are covered by that signature. Only when it holds no `SKILL.md` are the other `*.md` files directly in it checked too, as files of their own. Such a file cannot be signed, so it is reported and the command does not succeed; this is deliberate. Each real directory is searched once, and a symlink loop ends.
3. Anything else containing `*`, `?` or `[` is a glob pattern, with `**` for any depth. It matches hidden directories and ignores case in every part from the first one with a wildcard: `**/skill.md` finds `.claude/skills/x/SKILL.MD`. A leading directory that exists as typed is searched as that directory, so `proj[1]/skills/**/SKILL.md` looks in `proj[1]`. If its name, read as a pattern, also matches another directory beside it, such as `proj1`, the argument has two readings and exits `10`; writing `[[]` for a literal `[` (`[*]` for `*`, `[?]` for `?`) names the one directory. `**` is always a pattern. A matched directory is treated as in rule 2; one with no skill file is not an error only when it is inside another matched directory that has one, as with `skills/**/*`. Every path the pattern matches is checked, including a symlinked one that leads to files also reached another way, so one file may be checked under two paths. Under `**`, a link back to a directory already on the path is not entered. A pattern whose links lead back to the same directories too many times exits `10`.

A path that cannot be followed, such as a link that leads nowhere, exits `10` and is never read as a pattern.

An argument that matches no file, and a directory that cannot be listed or that holds no such file, make the command exit `10`, even when other arguments match. The exception is what cannot be searched inside the directory of a `SKILL.md` that has a sidecar and is being checked: a directory that cannot be listed, or a link that cannot be followed. Verifying that skill reads everything below it, so it fails on it, and the other files are still checked. Text output ends with the number of files checked.

A file name can look like an option, and a wildcard expanded by the shell (or by the CLI's argument parser on Windows) can yield one. `sign`, `verify`, `inspect` and `unsign` therefore exit `10` when an argument before `--` starts with `-` and names an existing path, and `verify` exits `10` when `--signer`, `--signer-issuer`, `--signer-org`, `--policy` or `--policy-digest` is given more than once. The first `--` is the separator, so where a path called `--` exists, they also exit `10` unless a second `--` follows to name it: otherwise a wildcard such as `*` would drop it unchecked. Put `--` before file names that come from a wildcard or a list, or write them as `./NAME`. Beside a path called `--`, write `./NAME` or quote the pattern.

**Escaping.** No file name or signed value can add or disguise a line of output. Every file name, and every string taken from a sidecar or certificate, is printed escaped in text output and error messages: control characters, format characters (which include the direction overrides), line and paragraph separators, and lone surrogates appear as backslash escapes. JSON values other than `error` are left to JSON's own escaping.

**A file that cannot be checked** does not lose the other results. It gets an `ERROR` entry with the exit code of its failure (`10` for one that was not expected), the other files are still checked, and all results are printed, the JSON array included. The run never exits `0`. An error in the arguments still ends the command before any file is checked.

### 9.2 Global Flags

A global flag goes before the command, as in `skillsign --format json verify ...`. After the command it is a usage error (exit `10`). `--offline` is the exception: `verify` also accepts it.

| Flag | Description |
|------|-------------|
| `--format json` | Output machine-readable JSON |
| `--quiet` | Suppress what a command prints, so that only the exit code is left. It hides the warnings in results too. It does not hide an error found in reading the command line itself (an unknown or misplaced option or command, a missing argument, a value the argument parser rejects such as a `sign` path that does not exist, a repeated option of `verify`, or a path written like an option), a log line of the library such as an unavailable trust root, or why `hook claude-code` blocks. It does hide an error that a command reports itself, such as missing stated trust, an unusable policy file or an argument of `verify` that matches no file: only the exit code is left |
| `--offline` | Verify with no network request: the cached or bundled trust data is used without being checked, and Rekor is not queried. The signed entry timestamp is still verified. Every offline verification warns that the cached trust data was not checked. It is accepted before and after `verify`. It exits `10` with `--strict`, and before `sign` or `auth login`, which then contact nothing and publish nothing. With a policy that uses `max_age_days` it exits `10` unless `--offline-age-skip` is given |
| `--offline-age-skip` | A flag of `verify`, used with `--offline`. The age limits of the policy are not evaluated, so a rule matches on its other fields, and the output warns that the age was not checked. Without `--offline` it exits `10` |

### 9.3 Exit Codes

| Code | Meaning |
|------|---------|
| `0` | Success / VERIFIED (all files verified when multiple files provided) |
| `1` | Verification failed (TAMPERED, INVALID_CERT, IDENTITY_MISMATCH, SKILL_ID_MISMATCH, or MALFORMED_SIDECAR on any file) |
| `2` | UNSIGNED — no sidecar file found, and neither `--policy` nor `--signer-org` is in use |
| `3` | POLICY_FAIL — signature valid but trust policy not satisfied, or, with `--policy` or `--signer-org`, a file that is UNSIGNED |
| `10` | CLI error or precondition failure (bad arguments, missing or unusable stated trust, an unusable policy file or a digest that does not match it, argument that matches no file, file not found, sidecar already exists without `--force`, incompatible flag combinations, an unsupported platform, etc.) |

These are the codes of every command but `hook`, whose codes are those of Section 9.4.

**Multi-file verification**: When verifying multiple files (via glob or multiple arguments), the CLI reports per-file results and exits with the highest severity code across all files. Exit code `1` takes precedence over `10` (a file that could not be checked), which takes precedence over `3`, then `2`, then `0`. This means a single failed file causes the overall exit code to reflect that failure.

**`--offline` + `--strict` conflict**: These flags are mutually exclusive. Using both together exits with code `10` and an explanatory message. `--strict` requires a live Rekor query, which is incompatible with `--offline`.

---

### 9.4 The Claude Code Hook

`skillsign hook claude-code` reads one Claude Code hook event, a JSON object, from standard input and says whether Claude Code may load what it announces. It is meant to be registered for `PreToolUse` with matcher `Skill` and for `UserPromptExpansion`, each with `"onFailure": "block"`, which needs Claude Code v2.1.295 or later. The settings are in the README.

**Exit codes.** `0` means the load may go ahead. `2` means **blocked**, whatever the reason, with a message on standard error that names the skill and each result, control characters escaped. It is not the `2` of `verify`. There is no other code: unreadable input, a mistyped option, `--version`, an interrupt and an internal error all exit `2`, also when nothing is left to read standard error. Only `--help`, which judges nothing, exits `0` without an event. Shell completion is off for a hook command line, so the variable that asks for it (`_SKILLSIGN_COMPLETE`) does not stop the event from being judged.

**Stated trust.** `--signer` with `--signer-issuer`, or `--policy` with an optional `--policy-digest`, as for `verify` (Section 8.1); both may be given, and then both must pass. There is no `--signer-org`: a policy with `signer_org` does the same. `--policy` must be an absolute path, because the hook runs wherever Claude has moved. Trust is checked before the event is read. The global `--offline` applies as in Section 9.2.

**Events.** The name is `tool_input.skill` of a `PreToolUse` for the `Skill` tool, and `command_name` of a `UserPromptExpansion` whose `expansion_type` is `slash_command`. A `PreToolUse` for another tool and an `mcp_prompt` expansion are let through. Any other event, a missing field, and a name that is empty, holds `/`, `\` or `..`, or starts or ends with whitespace or U+FEFF are blocked.

**Where it looks.** `.claude/skills`, `.claude/commands` and `.claude/workflows` under the event's `cwd`, under `CLAUDE_PROJECT_DIR` and under each parent of both, and `skills`, `commands` and `workflows` under `CLAUDE_CONFIG_DIR`, or under `~/.claude` when that is not set. A workflow script is a `.js` file, in any case, directly in a `workflows` directory; it is listed and not read. A directory that is not there holds nothing; one that cannot be listed, or a skill or command file that cannot be read, blocks.

**Linked git worktrees.** Claude Code loads the main checkout's project skills and commands in a linked worktree that has none of its own, so the hook also searches `.claude/skills`, `.claude/commands` and `.claude/workflows` under the main checkout of each linked worktree that holds `cwd` or `CLAUDE_PROJECT_DIR`, as written or with links followed. A linked worktree is a directory whose `.git` is a file naming a git directory that has a `commondir`; its main checkout is the parent of that common directory. A skill of a main checkout is judged like any other. While every such worktree has a `.claude/skills` of its own, it does not count as the directory of the requested name (below), unless its `.claude` directory is searched in any case. The hook exits `2`, whatever the event names, when the main checkout cannot be told: the common directory is not named `.git` (a bare repository, a submodule, `--separate-git-dir`), the repository does not name the worktree (it was moved or copied by hand), or a `.git` file cannot be followed.

**Which skills are judged.** A skill matches the name by its directory name or by the frontmatter `name` in the first 64 KiB of its `SKILL.md`, ignoring case. Each match is verified as `verify` would verify it, with the whole-directory signature and the policy.

- With one or more matches, the hook exits `0` only when one of them has a directory of exactly the requested name, in the same case (of a main checkout only as above), and **every** match is `VERIFIED`. A match by frontmatter `name` alone, or by a directory in another case, is blocked even when it verifies, because Claude Code may then load a nested skill the hook never saw.
- Even then it exits `2` while a searched skill that is not among the matches has a frontmatter `name` that cannot be read, since that skill may go by the requested name. It also exits `2` while a command file claims the name, by its path or its frontmatter `name`, or has a `name` that cannot be read, and while there is any workflow script, wherever the file lies, also in the `.claude` directory of the verified skill. Neither can be verified, and Claude Code does not always prefer a skill to them: 2.1.358 passes over a skill with `disable-model-invocation: true`, or with `paths` that nothing has matched, and loads the command or the workflow of that name. A workflow's name is its `meta.name`, stated in JavaScript, which the hook does not read, so any script may have any name.
- With no match, the hook exits `2` unless the name was given with `--allow <name>`, exactly. `--allow` does not apply when a command file in a searched place claims the name, by its frontmatter `name` or by its path (`commands/a/b.md` claims `a:b`; a `SKILL.md`, in any case, below `commands/` also claims its directory's name, so `commands/a/b/SKILL.md` claims `b` and `a:b`), when a searched skill or command file has a frontmatter `name` that cannot be read, when there is a workflow script, or when a typed command's `command_source` is not `builtin`, `bundled` or `plugin`. An allowed name is not verified.

Only a frontmatter `name` written on one line, plain or quoted, is read. Anything that could state a name in another way, or as another text, counts as unreadable: a value continued or listed on the next line, a block scalar, an escape, a tag, an anchor or an alias, a quoted or repeated `name` key, `---` inside the block, a plain value that YAML may take for a number or a YAML 1.1 boolean, a value with space around it or with a character that does not print, and a file that starts with a UTF-16 byte order mark.

**Names of nested skills.** A `.claude/skills` below `cwd` and the project directory is not searched, so a skill in one is blocked even when it is signed, unless its name is given with `--allow`, and it is then not verified. That includes the `dir:name` form of a name. A name that holds `/`, such as `apps/web:deploy`, is blocked before `--allow` is looked at, so it cannot be allowed.

**Other hooks.** The exit code judges the name in the event and no more. Another `PreToolUse` hook on `Skill`, including one from the repository's own settings, can return `updatedInput` and change which skill loads after the check (reproduced on Claude Code 2.1.358 by a security review). Review the `hooks` block of a repository's settings, as well as its `env` block, before starting Claude Code in it.

---

## 10. Trust Policies

Consumers can define trust policies that go beyond binary verified/unverified decisions.

### 10.1 Policy File Format

```yaml
# .skillsign-policy.yaml
version: 1
default: deny  # REQUIRED, and "deny" is the only value
rules:
  - deny:
      signer: untrusted-person@example.com
  - allow:
      signer_org: my-company
      max_age_days: 90
  - allow:
      signer: trusted-person@example.com
      issuer: https://github.com/login/oauth
  - allow:
      signer: https://github.com/example-org/tools/.github/workflows/sign.yml@refs/heads/main
      issuer: https://token.actions.githubusercontent.com
      skill_id: github.com/example-org/python-linter
  - allow:
      signer: https://github.com/example-org/workflows/.github/workflows/sign.yml@refs/heads/main
      issuer: https://token.actions.githubusercontent.com
      signer_repo: example-org/sql-reviewer
      signer_ref: refs/heads/main
require_signer_id_match: true
```

**YAML parsing restrictions**: The policy file MUST be parsed with the same YAML restrictions as the sidecar file (Section 6.1): no duplicate keys, no anchors/aliases, no tags, no multi-document streams, and a maximum file size of 64KB. A file that is not exactly in this format makes `verify` exit `10` before any file is checked, and so does a file that is missing or unreadable.

**Every key and value is on one line.** YAML joins the lines of a quoted or plain value, so a line that reads as a rule, a `deny` rule among them, could be part of the value above it. A policy with a key or value that does not end on the line it starts on, block scalars (`|`, `>`) included, MUST be rejected with exit code `10`.

**No hidden characters.** A YAML parser ends a line, and so a comment, at a bare carriage return, U+0085, U+2028 and U+2029, while git and many editors do not, so what reads as a comment could be a live rule. Before the YAML is parsed, the file MUST be rejected with exit code `10` if it holds any control, format, line separator or paragraph separator character (Unicode categories `Cc`, `Cf`, `Zl`, `Zp`). The exceptions are line feed, a carriage return directly before a line feed, tab, and one byte order mark at the start of the file. The message names the character and the line, counted by line feeds. This also refuses such a character inside a comment, including the zero width joiner of a joined emoji.

**`version` is required** and is `1`. A policy file with an unknown or missing `version` MUST be rejected. A v0.2 CLI MUST NOT attempt to evaluate a policy with `version: 2` or higher.

**`default` is required and is `deny`.** A missing `default` is rejected, so that a truncated file cannot fail open. `default: allow` is rejected with a message saying why: it would pass a signer that no rule names, and success needs a stated signer.

**`rules` is required** and holds at least one rule. Each entry has exactly one of `allow` and `deny`.

**Strict field validation**: Unknown top-level fields and unknown fields within rules MUST be rejected, so that a typo (`signer_og` for `signer_org`) does not weaken the policy. The top-level fields are `version`, `default`, `rules` and `require_signer_id_match` (`true` or `false`, and `true` when absent). The fields of a rule are `signer`, `issuer`, `signer_org`, `skill_id`, `max_age_days`, `signer_repo` and `signer_ref`. A value of the wrong kind is rejected.

**Who a rule names.** An `allow` rule has `signer` with `issuer`, or `signer_org`. A rule with `signer_org` needs no `issuer`, because it matches only GitHub Actions. A `deny` rule has at least one of `signer`, `signer_org` and `skill_id`. `signer_repo` and `signer_ref` narrow a rule and do not count towards either requirement, so a rule with only these exits `10`.

**`signer` and `issuer`**: A `signer` takes the same two forms as `--signer` (Section 4.2): a `https://github.com/...` URL exactly as in the SAN, or an exact email address. Anything else, including a path without the scheme (`github.com/example-org`), is rejected. `signer` and `issuer` are exact and case-sensitive, and are matched against the certificate, never only against what the sidecar says.

**`skill_id`** limits a rule to one skill (Section 5.2 gives the format); a rule without it matches every skill. An `allow` rule matches only a signature whose signed `skill_id` is exactly that value. A `deny` rule compares ignoring case, so a change of case does not slip past it.

**`signer_repo`** is the source repository as `owner/name` in lowercase: the owner is one or more of `a-z`, `0-9` and `-`, the name one or more of `a-z`, `0-9`, `-`, `_` and `.`, and the name is not `.` or `..`. It is compared, ignoring case, with the certificate's source repository URI (Section 4.2), which counts only when it is exactly `https://github.com/<owner>/<name>`. It is never read from the SAN.

**`signer_ref`** is a full ref such as `refs/heads/main` or `refs/tags/v1`, compared exactly and case-sensitively with the certificate's source repository ref. There are no wildcards. A value that does not start with `refs/`, or that holds `*`, `?`, `[`, `\`, `~`, `^`, `:`, `..`, a space or a control character, exits `10`.

**A certificate without the extension**, such as that of an email signature, matches no rule that names `signer_repo` or `signer_ref`, `allow` or `deny`. So a `deny` rule that names one does **not** apply to it: deny by `signer` to refuse such a certificate.

**Multiple fields in one rule**: All fields MUST match for the rule to apply (AND semantics). Use several rules for OR.

**No wildcards**: No glob or prefix matching is performed, on any field. The only partial match is `signer_org`.

**`max_age_days`** is allowed in an `allow` rule only, as a positive integer of at most nine digits. The rule matches only when the current time minus the authenticated Rekor time is at most `max_age_days` × 86400 seconds; a signature that is too old is judged by the rules that follow. A policy that uses it also confirms the log entry with Rekor, as `--strict` does, whether or not `--strict` was given. With `--offline` it exits `10` unless `--offline-age-skip` is given (Section 9.2).

### 10.2 signer_org Matching

`signer_org` matches only GitHub Actions workflows of one organisation. All of these hold:

1. The certificate's issuer is `https://token.actions.githubusercontent.com`
2. The certificate's identity has the form `https://github.com/{org}/{repo}/.github/workflows/...`
3. `{org}`, split from the path first and then percent-decoded and lowercased, equals the rule's value. Splitting first means that `anthropic%2Ffoo` cannot move the boundary. A decoded value outside ASCII matches nothing

A person's identity, such as `https://github.com/name`, and an email identity never match. A value with an uppercase letter is rejected with exit code `10`.

```yaml
# Matches github.com/anthropic/* Actions signers only, NOT individual users
- allow:
    signer_org: anthropic
```

### 10.3 Policy Rule Evaluation Order

Rules are read in the order written, and the first rule that matches decides. When none matches, the default applies, which is deny.

### 10.4 Known Policy Limitations

`SKILL_ID_MISMATCH` is a hard failure (exit code `1`) by default, with or without a policy, so that a bare `skillsign verify` detects namespace squatting. `require_signer_id_match: false` downgrades it to a warning (Section 8.3); it applies to every rule of the file. The check runs before the `rules` list, and its failure is exit code `1`, not `3`.

Matching the source repository is opt-in: `--signer`, `--signer-org` and a rule without `signer_repo` trust the SAN alone (Section 11). A `deny` rule that names `signer_repo` or `signer_ref` does not apply to a certificate without that extension.

No rule names a digest or a version (Section 11).

### 10.5 CI Integration

A complete GitHub Actions workflow and its policy file are in [`example/ci`](https://github.com/bruk-io/skillsign/tree/main/example/ci). The workflow installs SkillSign outside the repository being checked, and runs this in that repository, naming the verifier by its path:

```bash
../skillsign/.venv/bin/skillsign verify \
  --policy .skillsign-policy.yaml \
  --policy-digest sha256:ce52cc5d23f3fa6f2351b995bd94c932e43b3b96e1576d763a672ad391058dd8 \
  '**/SKILL.md'
```

The workflow pins a SkillSign commit that predates `signer_repo` and `signer_ref`. A policy that names either makes its job fail with exit code `10`, until `ref:` names a later commit.

Note: the CLI performs its own glob expansion and does not rely on shell globbing. The pattern is evaluated by the CLI using standard doublestar matching, consistent across shells and operating systems. Quote it to keep the shell from expanding it first. Leave `--quiet` off, so that a failure says why.

---

## 11. Security Considerations

**Signature freshness**: Certificates are short-lived but signatures are permanent. A signature made with a now-expired certificate is still valid — the certificate was valid at signing time, and Rekor proves this via the `rekor_timestamp`. Consumers who require recent signatures should use `max_age_days` in their policy, evaluated against the authenticated `rekor_timestamp`.

**Validity periods**: Fulcio certificate authorities and Rekor keys are used only for times inside their validity periods (Section 8.2 steps 7 and 8). The periods of certificate transparency log keys are **not** applied, so an SCT from a retired log is still accepted. An offline run judges by the periods in the cached trust data, so a key or authority retired after the cache was written still verifies.

**Key compromise**: A captured ephemeral key is useless once its certificate has expired, because verification requires a Rekor SET that places the signature inside the certificate's window (Section 8.2 steps 7 and 8). While the certificate is still valid, about ten minutes, whoever holds the key and certificate can log a new signature that verifies; nothing a verifier can see tells this apart from the signer. Rekor monitoring is the way to notice it. Compromise of the signer's GitHub or email account is the other relevant threat, and it is addressed by the identity provider's security model.

**Substitution attacks**: The `skill_id` and `skill_version` are included in the signed digest (Section 5.2), preventing a valid signature for one skill from being reused for another skill with identical content. It does not prevent one whole signed skill from being put in the place of another (Section 12, M2).

**skill_id ownership**: The `skill_id` field is self-asserted by the signer. The signing layer alone cannot prevent a malicious actor at `github.com/bad-actor` from claiming `skill_id: github.com/anthropic/python-linter`. The cryptographic signature guarantees that the file was signed by the claimed GitHub identity — it does not guarantee that the claimed GitHub identity is the legitimate owner of that `skill_id`. Enforcement of `skill_id` ownership is the responsibility of a registry, which can associate skill namespaces with verified owners and reject claims from non-owners. Consumers relying solely on the CLI without a registry should treat `skill_id` as informational and evaluate trust based on the `signer` identity directly.

As a mitigation, the CLI performs an owner-path consistency check at verify time: if the `skill_id` owner path (the `{host}/{owner}` prefix, e.g., `github.com/anthropic`) does not match the signer owner path (e.g., `github.com/random-org`), the CLI fails with `SKILL_ID_MISMATCH` (exit code `1`). This is a hard failure by default — `require_signer_id_match: false` in a policy file downgrades it to a warning, for every rule of that file, and `--quiet` hides the warning. An email signer's `skill_id` owner is not checked, whatever that field says. The CLI cannot determine GitHub org membership, so this heuristic is intentionally conservative.

**A `skill_id` rule does not tie a name to a path.** `skill_id` is what the signer says it is. A rule for one `skill_id` limits who may sign that name, but a signer whom a broader rule allows can sign another name, and a genuine other or older skill can be put at the same path. A team that wants one signer per skill writes the `allow` rules for that `skill_id`, then a `deny` for that `skill_id`, then its broader rules.

**An organisation is wider than a signer.** `--signer-org` and `signer_org` let any repository, branch or workflow of an organisation sign any skill that the rule covers, and a reusable workflow counts for the organisation that owns it, not for its caller. So when a public reusable workflow signs content that its caller supplies, anyone who can call it, from any account outside the organisation too, gets a signature that passes `--signer-org`, an exact `--signer` naming that workflow and the `skill_id` owner check. An honest caller from another organisation gets `SKILL_ID_MISMATCH`. A policy rule with `signer_repo` limits which repository's run counts.

**A `deny` for a `signer` is narrow.** It blocks only that exact workflow file and ref. It does not revoke a repository.

**One release cannot be withdrawn.** No rule names a digest or a version, so refusing one bad signature or version means denying its signer or its whole `skill_id`, and an older genuine signature that is put back still verifies.

**What breaks a signature by accident.** Everything in a skill directory is covered and nothing is ignored. A skill that is the root of its own git repository has a `.git` directory that differs in every clone, so it cannot be verified where it is cloned: **keep a skill in a subdirectory of its repository**. `.DS_Store`, `__pycache__` written by running a bundled script and a cache the skill writes into its own folder break verification too.

**Copies that alter files in transit fail.** Git line ending conversion (of the files and of the sidecar), archives that drop the executable bit, filesystems without one and filesystems that rewrite non-ASCII file names all make an honest copy `TAMPERED` or `MALFORMED_SIDECAR`. To stop line ending conversion, set this in the repository's `.gitattributes`:

```
* -text
```

**A sidecar is public.** It names every covered path with an unsalted SHA-256 of its content and is meant to be published. A stray file such as `.env` is named there, and a short secret in it can be guessed offline. Read the list that `sign` shows before you sign in.

**Offline verification**: In offline mode, Rekor is not queried and the trust data in the local Sigstore cache, or the bundled copy, is used **unchecked**: no TUF check is made. Whoever can write that cache can plant a certificate authority and a Rekor key, and so forge any signer. Protect the cache, and never restore it from a CI cache that untrusted runs can write. Every offline verification warns of this. The SET, certificate chain, identity and policy checks still apply, against whatever the cache holds. `max_age_days` is not enforced offline, and cached data may not reflect recent Sigstore key rotations.

**Non-strict verification**: In default (non-strict) mode, Rekor is not queried. The SET still proves that the Rekor log accepted this signature at the stated time, because it covers the log ID, log index, integrated time and the whole entry. It does not prove that the entry is still in the log; use `--strict` for that.

**TOCTOU (time-of-check to time-of-use)**: Verification happens at check time, but the files are loaded and executed at a later point. An attacker with write access to the filesystem could swap a file, or a directory on its path, between verification and load. This is a general filesystem security concern not specific to SkillSign. Mitigations include verifying immediately before loading (not in a separate pipeline step), running the CLI in a trusted execution environment, and using filesystem integrity tools. SkillSign does not attempt to hold an exclusive lock between verify and load. The `--emit-canonical` flag (Section 9.1), not yet built, would let a caller pipe the verified `SKILL.md` to a loader without a re-read; it would not cover the skill's other files.

**Skill composition**: A verified SKILL.md may reference or load other skill files. SkillSign makes no claims about the trust status of transitively loaded skills. Consumers should verify all skills in a composition, not just the entry point. A future version may introduce a composition manifest that extends signing to skill dependency trees.

**Policy file is unsigned**: The policy file is consumed by the verifier but is not itself signed. Whoever can change it can change whom is trusted, and `--policy-digest` helps only while the digest is kept somewhere the same change cannot edit. Policy files should be stored in version control, treated as security-sensitive configuration, and protected with the same access controls as other security policy artifacts. As a concrete mitigation, the `--policy-digest <sha256:hex>` flag (Section 9.1) allows callers to pin the expected policy file hash. The CLI computes the policy file's SHA-256 digest before parsing and rejects it with exit code `10` if the digest does not match. CI pipelines SHOULD use `--policy-digest` to prevent runtime policy tampering. Where the workflow and the policy sit in one repository, a pull request can change both, so both need review.

---

## 12. Known Limitations and Future Work

The following are acknowledged design gaps that are acceptable for v0.2 and flagged for future revision.

**Structural errors have no exit code of their own**: `MALFORMED_SIDECAR` stays exit `1`, the same as a cryptographic failure. A separate code would break a script that tests for exit `1`, and the result name in the output already tells the cases apart.

**Verification results table mixing concerns**: Section 8.3 mixes result codes, warnings, and error conditions. A future revision should split into "Verification Results" and "Diagnostics."

**Version downgrade attacks (M1)**: There is no mechanism to declare a minimum acceptable signer format version. A registry-level "current version" metadata field is the appropriate solution and is deferred to the registry spec.

**Replacement and rollback (M2)**: `verify` checks that a directory holds what an expected signer signed, not that it holds the skill or release the consumer meant to have there. If a whole signed skill directory, sidecar included, is replaced by another skill or by an older release from the same signer, `verify` reports `VERIFIED` and exits `0`: it takes no expected `skill_id` or `skill_version`, and keeps no record of what it saw before. An old sidecar beside newer files does not do this, since the files differ from its list, which `verify` checks against the disk (`TAMPERED`, Section 8.2 step 3). Nothing in v0.2 supersedes or withdraws a signature (Section 4.3). Both values are signed and reported (`skill_id` and `skill_version` in JSON output), so a consumer can compare them with the ones it expects; the exit code alone does not. The hook does not compare them: it exits `0` for an older release or another skill from the same signer. A registry could publish the current release of a skill and reject older ones.

**No trust on first use (M3)**: This is deliberate. Trusting whoever signed the first copy seen would report success for a signer nobody stated, which Section 8.1 forbids. A policy file committed to the repository is the pin, and a change to it can be reviewed.

**Enforcement before load (M4)**: Nothing makes a tool verify a skill, however it was distributed. The Claude Code hook (Section 9.4) is the one enforcement point provided, and it has the limits below.

**The hook does not see every way a skill is read**: Claude can read a `SKILL.md` or run a bundled script without the `Skill` tool, and a skill preloaded into a subagent raises no event. A file can change between the check and the load. A skill's description is in context without any call. A skill folder with `.claude-plugin/plugin.json` can load as a plugin with its own agents, hooks and MCP servers, with no event for it. Which skills a linked worktree loads from its main checkout is Claude Code's rule, taken from its documentation; a desktop app worktree session reads them even when the worktree has its own. Nested `.claude/skills`, `.claude/commands` and `.claude/workflows` below `cwd`, `--add-dir` directories, enterprise skills, skills synced from claude.ai and plugin skills are not searched, and one of them can share a name with a signed skill that is. Requiring a directory of exactly the name relies on Claude Code giving a bare name to the directory of that name that the hook found. It may pass that skill over, as it does one with `disable-model-invocation` or unmatched `paths`, and then load something of that name from a place that is not searched. Command files and workflow scripts are the other files of these directories seen to take such a name, on 2.1.358; Claude Code does not document the whole set. The hook reads frontmatter with its own rules, not with Claude Code's YAML parser: it counts what it cannot read as a possible match, which blocks every load until the file is fixed or removed. Only removing an unsigned skill directory closes the gap.

**A settings file can switch the hook off**: `disableAllHooks` in a settings file stops user and project hooks, and a repository can carry it. Claude Code also reads project settings only from the session's primary working directory, so a session started in a subdirectory runs no project hook while it can still load the project's skills. Only hooks in managed settings cannot be turned off this way; any other install is best effort.

**A repository's settings set the hook's environment**: the `env` block of a repository's settings also reaches a hook registered outside it, so a managed install is not by itself a gate against a hostile repository. A module on `PYTHONPATH` can end the hook with exit `0` before any of its code runs. Running an absolute interpreter path with `-I` ignores the `PYTHON*` variables, and an absolute command avoids `PATH`. It does not cover what the dynamic loader or OpenSSL reads (`LD_PRELOAD`, `DYLD_INSERT_LIBRARIES`, `OPENSSL_CONF`), `HOME` and `XDG_*`, which move the cached trust root that `--offline` uses unchecked, or `CLAUDE_CONFIG_DIR`, which changes where user skills are searched.

**The hook depends on Claude Code**: the event fields, the `command_source` values and `onFailure` belong to Claude Code and can change. Without `onFailure`, a hook that times out or fails to start lets the skill load.

**An allowed name is not verified**: Every plugin and built-in skill in use needs `--allow`. For the `Skill` tool, whose event names no source, a skill from a place the hook does not search can use an allowed name. A signed skill whose frontmatter `name` differs from its directory is blocked when it is called by that `name`.

**`--signer` does not limit the caller of a reusable workflow**: `--signer`, `--signer-org` and a rule without `signer_repo` trust the SAN, which names the workflow's repository. Where outsiders can call a shared signing workflow, their run gets a matching certificate. Use `signer_repo` for a reusable workflow. Output does not show the source repository, and the `skill_id` owner is not compared with it.

**Nothing pins a version or withdraws a signature**: No rule names a version or a digest, so one bad release cannot be withdrawn, and an older genuine one can be put back. The `max_age_days` rules are unchanged.

**GitHub account rename and transfer (M5)**: If a GitHub account is renamed or transferred, historical signatures remain valid (they reference the identity at signing time), but the identity claim may no longer point to the original author. The `rekor_timestamp` bounds the signing event, which partially mitigates this.

**ASCII lookalike homoglyphs (M11)**: The ASCII-only restriction on `skill_id` prevents Unicode homoglyphs but does not prevent ASCII lookalikes (e.g., `l` vs `1`, `O` vs `0`). This is an inherent limitation of any text-based namespace.

**Unicode normalization (M12)**: This is deliberate: normalising would let the bytes of a signed file change while the signature still verifies. File content and file names are signed as they are. The same text in different Unicode normalization forms (NFC and NFD) has different digests. Authors and tooling should use one form consistently, and a filesystem that rewrites names breaks verification (Section 11).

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

For trust policies:

14. **Policy rules have `skill_id` and `issuer`.** Without them a policy cannot say which signers are trusted for which skills, or meet the need for an expected issuer.
15. **An `allow` rule, `--signer` or `--signer-org` must pin who signed.** `default: allow` is refused.
16. **`signer_org` means GitHub Actions**, so it carries the Actions issuer itself.
17. **A rule signer is a GitHub identity or an explicitly named email identity.**
18. **The policy format stays `version: 1`**, because no earlier implementation read it.
19. **`max_age_days` is refused in a `deny` rule.**
20. **A `deny` rule compares `skill_id` ignoring case.** An `allow` rule stays exact.
21. **`rules` is required and holds at least one rule.**
22. **Offline verification trusts the local Sigstore cache and warns that it did**, rather than refusing the cache.
23. **`--offline` before `sign` or `auth login` is refused** rather than ignored.
24. **`MALFORMED_SIDECAR` stays exit `1`** under a policy too, so no exit code `4` is added.

For v0.2:

25. **`.git` stays covered**, and the hook leaves nothing out, so a skill that is the root of its own repository is blocked where it is cloned.
26. **The hook takes no `--signer-org`**: a policy with `signer_org` does the same.
27. **The hook refuses a relative `--policy`**, because it runs wherever Claude has moved.
28. **`--allow` never covers a name that something on disk claims or may claim**, or a typed command from a user or project source.
29. **A `deny` rule cannot name only `signer_repo` or `signer_ref`.**
30. **The hook needs a verified directory of exactly the requested name.** A signed skill called by a frontmatter `name` that differs from its directory is blocked, and is loaded by its directory name instead. A skill that was not verified and whose name cannot be read blocks every load.
31. **Co-signing, NFC normalisation, trust on first use, a separate exit code for structural errors and other identity providers are not built** (see the [roadmap](roadmap.md)). NFC normalisation would let the bytes of a signed file change while the signature still verifies.

For the trust root:

32. **A Rekor key or Fulcio authority with no validity period, or no start, is not used**, rather than treated as always valid.
33. **sigstore-python is pinned to one exact version**, because these checks read its private interfaces. SkillSign cannot be installed beside another version of it, and an upgrade is a deliberate change.

---

## 14. Versioning

This document is v0.2. The `version: 2` field in signature blocks refers to the SkillSign signature format version, not the spec document version. Breaking changes to the signature format will increment the format version.

A version 2 sidecar holds exactly one signature. v0.2 does not have co-signing.

---

## 15. Breaking Changes from v0.1

v0.2 changes neither the version 2 signed bytes nor the version 2 sidecar format: a version 2 signature that verified still verifies against the same stated trust. Against the v0.1 draft, these changed.

| Change | What to do |
|--------|------------|
| `verify` needs stated trust, and exits `10` without it. | Give `--signer` with `--signer-issuer`, `--signer-org` or `--policy` in every call. |
| The library's `verify_skill` needs the same stated trust, and the modules have moved into `domain`, `infra` and `presentation`. | Call the CLI, or update the imports and pass the trust. |
| The signed entry timestamp (SET) is verified, and no other time in a sidecar is trusted. A signature whose SET does not verify is `INVALID_CERT`. | Have the author sign the skill again. |
| A trust root that cannot be refreshed fails verification. Cached data is no longer used silently. | Allow the request to the Sigstore TUF repository, or give `--offline` and accept what Section 11 says about it. |
| Only a GitHub URL or an email address can be named as a signer, matched exactly. Bare paths and prefixes exit `10`. | Name the certificate's identity in full, as `inspect` shows it. |
| Every file named is checked: an argument that yields no file, or a path that also matches other files as a pattern, exits `10`, and so does a file name written like an option. | Fix the path, escape the literal characters, or put `--` before the names (Section 9.1). |
| Sidecar version 2 covers the whole skill directory, byte for byte. Version 1 is `MALFORMED_SIDECAR` and is not verified. | The author reviews every file of the skill and signs it again with `skillsign sign --force`. A consumer gets the new copy. |
| Files are signed as raw bytes, `.git` included. Symbolic links and special files are refused, and there are size limits (Section 5.1). | Keep a skill in a subdirectory of its repository, set `* -text` in `.gitattributes`, and remove links. |
| A policy file or `skillsign.yaml` that holds a hidden character, such as a bare carriage return or a zero width space, even in a comment, is refused with exit `10`. | Remove the character that the message names. |
| A `skillsign.yaml` with a key or value written over several lines is refused with exit `10`. | Write each key and value on one line. |
| Only a `SKILL.md` can be signed. | Remove other sidecars with `skillsign unsign`, and keep what must be covered inside a skill directory. |
| `default: allow` is refused, an `allow` rule must say who signed, and a policy needs at least one rule. | Use `default: deny` with `allow` rules that pin `signer` with `issuer`, or `signer_org`. |
| `signer_org` matches only GitHub Actions workflows, and `max_age_days` is refused in a `deny` rule. | Name a person by `signer` and `issuer`, and put age limits in `allow` rules. |
| With `--policy` or `--signer-org`, an unsigned file exits `3`, not `2`. | Treat every code but `0` as failure. |
| A file that could not be checked exits `10` and outranks `3` and `2` across several files. | Treat every code but `0` as failure. |
| `--offline` before `sign` or `auth login` is refused. | Drop the flag from those commands. |
| Windows is not supported: `sign`, `verify`, `inspect` and `unsign` exit `10` there. | Run them on macOS or Linux. |

---

## 16. Differences from the reference implementation

The reference implementation is the `skillsign` package. Where it does not follow a rule of this document, the rule stays and the difference is listed here.

| Section | The specification requires | The code does |
|---------|----------------------------|---------------|
| 5.3 | A sidecar with a different algorithm suite is rejected with `MALFORMED_SIDECAR`. | A sidecar has no field that names an algorithm, so the suite is judged by what it holds. A certificate key that is not ECDSA P-256 is `INVALID_CERT`, and a signature that does not verify over the SHA-256 digest is `TAMPERED`. Both exit `1`, and neither is accepted. |

---

## Appendix A: Why Not PGP/GPG?

PGP is the obvious prior art but has well-documented usability failures. Key distribution requires a web of trust or keyserver infrastructure. Key revocation is unreliable. Expired keys cause confusion. The burden on signers to manage long-lived private keys results in poor key hygiene in practice. Sigstore's keyless model ties identity to an existing, well-maintained IdP and eliminates long-lived keys, which removes key distribution and expired keys as problems. It does not give SkillSign revocation (Section 4.3).

## Appendix B: Relationship to Sigstore

SkillSign is not a fork of Sigstore — it uses Sigstore's public infrastructure (Fulcio CA, Rekor log) as its trust backbone. The SkillSign-specific contribution is the manifest of a skill's files, the detached sidecar signature format, and the skill-specific CLI and tooling. The transparency log is not controlled by SkillSign, and the signature, certificate and log entry of a sidecar are standard Sigstore material. Verifying a sidecar with raw Sigstore tooling is **not provided**: a sidecar is not a Sigstore bundle, the signed digest is that of Section 5.2, and no tool or procedure outside SkillSign is supplied to rebuild either.

---

*SkillSign is an open specification. Feedback and contributions welcome.*