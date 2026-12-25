---
kind: spec
---
# Spec: Verify succeeds only for the right signer and file

## Requirements

### R1: verify reports success only when an expected signer and an expected issuer are stated

`skillsign verify` takes `--signer <identity>` and `--signer-issuer <url>`. Without both, it exits `10` with a message naming the missing option and reports no file as VERIFIED. A trust policy may supply them once one exists. The library entry point `verify_skill` also cannot be called without them.

### R2: a certificate whose identity differs from the expected signer is IDENTITY_MISMATCH

The expected signer is compared with the SAN in the certificate, exactly and case-sensitively, never only with the `signer` field of the sidecar. The exit code is `1`.

### R3: a certificate whose OIDC issuer differs from the expected issuer is IDENTITY_MISMATCH

The issuer is read from the certificate's Fulcio issuer extension. A certificate without one does not match any expected issuer.

### R4: only a GitHub identity or an email identity can be named as the expected signer

A GitHub identity is an `https://github.com/...` URL as it appears in the SAN. An email identity is accepted only as the exact address. Anything else given to `--signer` exits `10`.

### R5: a successful verification shows the issuer beside the signer

In text output and as `issuer` in JSON output.

### R6: VERIFIED requires a signed entry timestamp that Rekor signed over this signature

In default and strict mode, the SET must verify against a Rekor key from the trust root, over a log entry rebuilt from the sidecar's digest, signature and certificate with its log ID, log index and Rekor timestamp. Otherwise the result is INVALID_CERT.

### R7: certificate validity is judged only at the time the SET authenticates

The certificate chain and the certificate's validity window are checked at the integrated time that passed R6. No unauthenticated time in the sidecar is used for either.

### R8: strict mode accepts only the log entry for the signature being checked

The entry fetched from Rekor must have the same certificate, signature, digest, log index, log ID and integrated time as the sidecar. Any difference is INVALID_CERT.

### R9: a failed trust root refresh fails verification

When the trust root cannot be refreshed, each signed file is INVALID_CERT with a message saying the trust root is unavailable. Cached or bundled trust data is not used unless offline verification was explicitly asked for.

### R10: an argument that names an existing path is checked as that path

A file called `deploy[1]/SKILL.md` is verified itself, not treated as a pattern. If the argument, read as a pattern, matches other files as well (a file literally called `skills/*.md` beside `skills/a.md`), it has two readings: the command exits `10` with a message saying how to escape it.

### R11: an argument that matches no file makes the command exit 10

This holds even when other arguments match.

### R12: a directory argument checks every skill file under it

Every `*.md` file directly in it, and every file named `SKILL.md` at any depth, ignoring case and including hidden and symlinked directories. A directory that cannot be listed, or that holds no such file, exits `10`.

### R13: a glob pattern matches hidden directories and ignores case

`**/*.md` finds `.claude/skills/x/SKILL.MD`.

### R14: text output states how many files were checked

### R15: the specification describes this behaviour and lists the decisions taken for the owner

`docs/spec.md` states R1 to R13 where it describes identity, verification and the CLI, and records the decisions below as ones the owner can override.

## Design

### Decisions taken for the owner

The owner can override any of these.

1. The default mode verifies the SET and trusts only its authenticated time.
2. Success requires an expected signer and an expected issuer, from flags or policy.
3. GitHub identities and email identities are accepted, and only when named explicitly.
4. An argument that names an existing path and also matches other files as a pattern exits `10`, rather than one reading being picked.

### Expected signer

`src/skillsign/cli.py` gains the two options. A missing or badly formed one is a precondition failure (exit `10`), which keeps the exit codes' meanings and means no file is checked without one. `src/skillsign/verify.py` takes the expected signer and issuer as required arguments and checks them in step 8 against the certificate. The issuer comes from extension `1.3.6.1.4.1.57264.1.8`, falling back to `1.3.6.1.4.1.57264.1.1`. The owner-path check of step 11 stays as it is.

### Signed entry timestamp

The sidecar format does not change. A `hashedrekord` 0.0.1 entry is fully determined by the digest, signature and certificate, so the bytes Rekor signed can be rebuilt as RFC 8785 JSON of `body`, `integratedTime`, `logID` and `logIndex`. This was tried on a real signature made by this tool: the SET verified against the production Rekor key. `rekor_log_id` holds the log's key ID, which is what the code already writes, and the specification is corrected to say so. A `rekor_timestamp` with a fraction cannot be what Rekor signed and is MALFORMED_SIDECAR.

The pure construction of the entry goes in `src/skillsign/log_entry.py` (new). The signature check against the Rekor keys goes in `src/skillsign/infra/rekor.py`, which is the only place that touches sigstore's internal key types. Strict mode compares the fetched entry with the rebuilt one field by field.

### Trust root

`src/skillsign/verify.py` drops both retries with `offline=True`. The `offline` argument of `verify_skill` stays as the explicit way to use cached data; no command line option exposes it yet. `src/skillsign/infra/tuf.py` already returns nothing when a refresh fails.

### Files named

Expansion moves from `src/skillsign/cli.py` to `src/skillsign/files.py` (new): existing path first, then directory, then pattern. A directory matched by a pattern is expanded as a directory. Symlinked directories are visited once by real path, so a loop ends.

### Tests and documents

New logic has unit tests with no mocks and no I/O. Integration tests sign entries with a test Rekor key and a test trust root, faking only those and the Rekor HTTP call. The end-to-end tests under `tests/e2e/` are updated to name a signer and issuer. `docs/spec.md` and the usage in `README.md` change with the behaviour.

## How each constraint in the intent is met

| Constraint | Met by |
|---|---|
| Exit codes keep the meanings the specification gives them. | A missing expected signer is exit `10` (R1); a wrong signer or issuer is `1` as IDENTITY_MISMATCH (R2, R3); a bad SET or missing trust root is `1` as INVALID_CERT (R6, R9). |
| A genuine signature from the expected signer still verifies. | The sidecar format is unchanged and the SET rebuild was checked on a real signature (R6). Sidecars without `rekor_log_index` are already rejected today and stay so; see C3. |

## Open questions from intent

### Q1: Must the default mode verify the signed entry timestamp, as spec 8.2 step 9 says, or is a time window check enough?
- answer: answered

It must verify it. Decided for the owner, who can override it (R6, R7).

### Q2: Which signer identities and issuers are accepted: GitHub only, or wider?
- answer: answered

GitHub identities and email identities, each only when named explicitly with its issuer. No issuer is trusted by default. Decided for the owner, who can override it (R1, R4).

## Areas of concern

### C1: a key captured while its certificate is still valid can still sign
- owner: Bruk Habtu

For about ten minutes, someone holding the ephemeral key and certificate can log a new signature and it verifies. The intent says a captured key cannot produce a signature that verifies, and nothing the verifier sees can tell this case from the signer. R6 and R7 close every later use. The proposal is to accept the window and rely on Rekor monitoring.

### C2: every existing verify command without a signer now fails
- owner: Bruk Habtu

This is intended, and it breaks callers once, with exit `10` and a message naming the options. The end-to-end tests are updated but not run, because they sign against real Sigstore.

### C3: sidecars written without rekor_log_index do not verify
- owner: Bruk Habtu

This is today's behaviour. The versioned format change belongs to the whole-skill-signature intent.

### C4: this depends on Rekor version 1 and on sigstore internals
- owner: Bruk Habtu

Rekor version 2 entries carry no SET, and signing already fails on them. The key lookup uses types sigstore does not publish, so an upgrade can break it; the tests would show it. The proposal is to keep both until a move to the standard Sigstore bundle.
