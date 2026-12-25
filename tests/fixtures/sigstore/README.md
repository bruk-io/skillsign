# A published production signature

- `cosign-darwin-arm64.sigstore.json` is the Sigstore bundle of
  `cosign-darwin-arm64`, a file of the
  [v3.1.7 release of sigstore/cosign](https://github.com/sigstore/cosign/releases/tag/v3.1.7).
- `trusted_root.json` is the production trust root that sigstore-python 4.6.0
  ships, copied from
  `sigstore/_store/https%3A%2F%2Ftuf-repo-cdn.sigstore.dev/` of the installed
  package.

The bundle is a keyless `hashedrekord` 0.0.1 entry with a signed entry
timestamp, the kind SkillSign makes. It is not a SkillSign sidecar: its digest
is of a binary, so it does not cover how a skill's digest is computed.
