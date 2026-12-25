var e=e=>{switch(e){case`cliComponents`:return`direction: down

"SkillAuthor": {
  label: "Skill Author"
  shape: c4-person
}
"SkillConsumer": {
  label: "Skill Consumer"
  shape: c4-person
}
"ClaudeCode": {
  label: "Claude Code"
}
"SkillsignCli": {
  label: "SkillSign CLI"

  "SigningEngine": {
    label: "Signing Engine"
  }
  "Hook": {
    label: "Claude Code Hook"
  }
  "AuthHandler": {
    label: "Auth Handler"
  }
  "SigstoreSigner": {
    label: "Sigstore Signer"
  }
  "ManifestReader": {
    label: "Manifest Reader"
  }
  "VerificationEngine": {
    label: "Verification Engine"
  }
  "SkillTree": {
    label: "Skill Tree and Digest"
  }
  "PolicyEngine": {
    label: "Policy Engine"
  }
  "SidecarManager": {
    label: "Sidecar Manager"
  }
  "TufClient": {
    label: "TUF Client"
  }
  "RekorClient": {
    label: "Rekor Client"
  }
}
"Github": {
  label: "GitHub Actions OIDC"
}
"SigstoreDex": {
  label: "Sigstore Dex (OAuth)"
}
"Fulcio": {
  label: "Fulcio CA"
}
"SkillsignSkillFiles": {
  label: "Skill File Store"
  shape: stored_data
}
"Tuf": {
  label: "TUF Root"
}
"SkillsignTufCache": {
  label: "TUF Root Cache"
  shape: stored_data
}
"Rekor": {
  label: "Rekor Transparency Log"
}

"SkillAuthor" -> "SkillsignCli"."SigningEngine": "Signs skills via the CLI"
"SkillConsumer" -> "SkillsignCli"."VerificationEngine": "Verifies skills via the CLI"
"ClaudeCode" -> "SkillsignCli"."Hook": "Sends a hook event before loading a skill"
"SkillsignCli"."SigningEngine" -> "SkillsignCli"."AuthHandler": "Gets an OIDC identity token from"
"SkillsignCli"."SigningEngine" -> "SkillsignCli"."SkillTree": "Gets the file list and digest from"
"SkillsignCli"."VerificationEngine" -> "SkillsignCli"."SkillTree": "Reads the files and recomputes the digest with"
"SkillsignCli"."SigningEngine" -> "SkillsignCli"."SigstoreSigner": "Has the digest signed and logged by"
"SkillsignCli"."SigningEngine" -> "SkillsignCli"."ManifestReader": "Gets skill_id and skill_version from"
"SkillsignCli"."VerificationEngine" -> "SkillsignCli"."PolicyEngine": "Applies the policy with"
"SkillsignCli"."VerificationEngine" -> "SkillsignCli"."SidecarManager": "Reads sidecar fields with"
"SkillsignCli"."VerificationEngine" -> "SkillsignCli"."TufClient": "Gets the trust root from"
"SkillsignCli"."VerificationEngine" -> "SkillsignCli"."RekorClient": "Checks the SET with, and queries in strict mode"
"SkillsignCli"."Hook" -> "SkillsignCli"."VerificationEngine": "Verifies each matching skill with"
"SkillsignCli"."AuthHandler" -> "Github": "Gets the ambient OIDC token of a GitHub Actions job"
"SkillsignCli"."AuthHandler" -> "SigstoreDex": "Opens a browser for OAuth sign-in via Dex"
"SkillsignCli"."SkillTree" -> "SkillsignSkillFiles": "Reads skill directories"
"SkillsignCli"."SigstoreSigner" -> "Fulcio": "Gets a short-lived X.509 certificate"
"SkillsignCli"."SigstoreSigner" -> "Rekor": "Submits a hashedrekord/v0.0.1 entry"
"SkillsignCli"."PolicyEngine" -> "SkillsignSkillFiles": "Reads the policy file that --policy names"
"SkillsignCli"."SidecarManager" -> "SkillsignSkillFiles": "Reads and writes .skillsign sidecars"
"SkillsignCli"."ManifestReader" -> "SkillsignSkillFiles": "Reads skillsign.yaml"
"SkillsignCli"."TufClient" -> "Tuf": "Refreshes TUF metadata"
"SkillsignCli"."TufClient" -> "SkillsignTufCache": "Uses cached trust data through the sigstore library"
"SkillsignCli"."RekorClient" -> "Rekor": "Fetches a log entry in strict mode"
"SkillsignCli"."Hook" -> "SkillsignSkillFiles": "Searches skill, command and workflow directories"
`;case`skillsignContainers`:return`direction: down

"SkillAuthor": {
  label: "Skill Author"
  shape: c4-person
}
"SkillConsumer": {
  label: "Skill Consumer"
  shape: c4-person
}
"ClaudeCode": {
  label: "Claude Code"
}
"Skillsign": {
  label: "SkillSign"

  "Cli": {
    label: "SkillSign CLI"
  }
  "SkillFiles": {
    label: "Skill File Store"
    shape: stored_data
  }
  "TufCache": {
    label: "TUF Root Cache"
    shape: stored_data
  }
}
"Github": {
  label: "GitHub Actions OIDC"
}
"SigstoreDex": {
  label: "Sigstore Dex (OAuth)"
}
"Fulcio": {
  label: "Fulcio CA"
}
"Rekor": {
  label: "Rekor Transparency Log"
}
"Tuf": {
  label: "TUF Root"
}

"Skillsign"."Cli" -> "Skillsign"."SkillFiles": "Reads skills, manifests and policies, and writes sidecars"
"Skillsign"."Cli" -> "Skillsign"."TufCache": "Reads and writes cached TUF metadata"
"SkillAuthor" -> "Skillsign"."Cli": "Signs SKILL.md files via CLI"
"SkillConsumer" -> "Skillsign"."Cli": "Verifies skill signatures via CLI"
"ClaudeCode" -> "Skillsign"."Cli": "Runs the hook before loading a skill, when configured"
"Skillsign"."Cli" -> "Github": "Authenticates CI workflows via OIDC/HTTPS"
"Skillsign"."Cli" -> "SigstoreDex": "Authenticates developers via browser-based OAuth/HTTPS"
"Skillsign"."Cli" -> "Fulcio": "Obtains short-lived signing certificates via HTTPS"
"Skillsign"."Cli" -> "Rekor": "Submits and queries transparency log entries via HTTPS"
"Skillsign"."Cli" -> "Tuf": "Fetches TUF root metadata via HTTPS"
`;case`index`:return`direction: down

"SkillAuthor": {
  label: "Skill Author"
  shape: c4-person
}
"SkillConsumer": {
  label: "Skill Consumer"
  shape: c4-person
}
"ClaudeCode": {
  label: "Claude Code"
}
"Skillsign": {
  label: "SkillSign"
}
"Github": {
  label: "GitHub Actions OIDC"
}
"SigstoreDex": {
  label: "Sigstore Dex (OAuth)"
}
"Fulcio": {
  label: "Fulcio CA"
}
"Rekor": {
  label: "Rekor Transparency Log"
}
"Tuf": {
  label: "TUF Root"
}

"SkillAuthor" -> "Skillsign": "Signs skill files for distribution"
"SkillConsumer" -> "Skillsign": "Verifies skill file authenticity"
"ClaudeCode" -> "Skillsign": "Asks whether a skill may load, when the hook is configured"
"Skillsign" -> "Github": "Authenticates CI workflows via OIDC tokens"
"Skillsign" -> "SigstoreDex": "Authenticates developers via browser-based OAuth"
"Skillsign" -> "Fulcio": "Obtains signing certificates"
"Skillsign" -> "Rekor": "Records and queries signed artifacts"
"Skillsign" -> "Tuf": "Retrieves trusted signing keys"
`;case`errorInvalidManifest`:return`direction: right

"SkillAuthor": {
  label: "Skill Author"
  shape: c4-person
}
"SkillsignCliSigningEngine": {
  label: "Signing Engine"
}
"SkillsignCliSkillTree": {
  label: "Skill Tree and Digest"
}
"SkillsignCliManifestReader": {
  label: "Manifest Reader"
}
"SkillsignSkillFiles": {
  label: "Skill File Store"
  shape: stored_data
}

"SkillAuthor" -> "SkillsignCliSigningEngine": "Runs: skillsign sign ./SKILL.md"
"SkillsignCliSigningEngine" -> "SkillsignCliSkillTree": "Reads and hashes the files"
"SkillsignCliSigningEngine" -> "SkillsignCliManifestReader": "Reads and validates the manifest"
"SkillsignCliManifestReader" -> "SkillsignSkillFiles": "Reads skillsign.yaml, which fails"
"SkillsignCliSigningEngine" -> "SkillAuthor": "CLI error, exit code 10"
`;case`errorInvalidSkillFile`:return`direction: right

"SkillAuthor": {
  label: "Skill Author"
  shape: c4-person
}
"SkillsignCliSigningEngine": {
  label: "Signing Engine"
}
"SkillsignCliSkillTree": {
  label: "Skill Tree and Digest"
}
"SkillsignSkillFiles": {
  label: "Skill File Store"
  shape: stored_data
}

"SkillAuthor" -> "SkillsignCliSigningEngine": "Runs: skillsign sign ./SKILL.md"
"SkillsignCliSigningEngine" -> "SkillsignCliSkillTree": "Reads and hashes the files"
"SkillsignCliSkillTree" -> "SkillsignSkillFiles": "Walks the skill directory"
"SkillsignCliSigningEngine" -> "SkillAuthor": "CLI error, exit code 10"
`;case`errorSidecarExists`:return`direction: right

"SkillAuthor": {
  label: "Skill Author"
  shape: c4-person
}
"SkillsignCliSigningEngine": {
  label: "Signing Engine"
}
"SkillsignCliSkillTree": {
  label: "Skill Tree and Digest"
}
"SkillsignCliManifestReader": {
  label: "Manifest Reader"
}
"SkillsignCliSidecarManager": {
  label: "Sidecar Manager"
}

"SkillAuthor" -> "SkillsignCliSigningEngine": "Runs: skillsign sign ./SKILL.md"
"SkillsignCliSigningEngine" -> "SkillsignCliSkillTree": "Reads and hashes the files"
"SkillsignCliSigningEngine" -> "SkillsignCliManifestReader": "Reads and validates the manifest"
"SkillsignCliSigningEngine" -> "SkillsignCliSidecarManager": "Looks for a sidecar"
"SkillsignCliSigningEngine" -> "SkillAuthor": "CLI error, exit code 10"
`;case`errorSigningInfra`:return`direction: right

"SkillAuthor": {
  label: "Skill Author"
  shape: c4-person
}
"SkillsignCliSigningEngine": {
  label: "Signing Engine"
}
"SkillsignCliAuthHandler": {
  label: "Auth Handler"
}
"SigstoreDex": {
  label: "Sigstore Dex (OAuth)"
}
"SkillsignCliSigstoreSigner": {
  label: "Sigstore Signer"
}
"Fulcio": {
  label: "Fulcio CA"
}
"Rekor": {
  label: "Rekor Transparency Log"
}

"SkillAuthor" -> "SkillsignCliSigningEngine": "Runs: skillsign sign ./SKILL.md"
"SkillsignCliSigningEngine" -> "SkillsignCliAuthHandler": "Requests an identity token"
"SkillsignCliAuthHandler" -> "SigstoreDex": "Sign-in may fail"
"SkillsignCliSigningEngine" -> "SkillsignCliSigstoreSigner": "Has the digest signed and logged"
"SkillsignCliSigstoreSigner" -> "Fulcio": "Certificate issuance may fail"
"SkillsignCliSigstoreSigner" -> "Rekor": "The log entry may fail"
"SkillsignCliSigningEngine" -> "SkillAuthor": "CLI error, exit code 10"
`;case`signingFlow`:return`direction: right

"SkillAuthor": {
  label: "Skill Author"
  shape: c4-person
}
"SkillsignCliSigningEngine": {
  label: "Signing Engine"
}
"SkillsignCliSkillTree": {
  label: "Skill Tree and Digest"
}
"SkillsignSkillFiles": {
  label: "Skill File Store"
  shape: stored_data
}
"SkillsignCliManifestReader": {
  label: "Manifest Reader"
}
"SkillsignCliSidecarManager": {
  label: "Sidecar Manager"
}
"SkillsignCliAuthHandler": {
  label: "Auth Handler"
}
"Github": {
  label: "GitHub Actions OIDC"
}
"SigstoreDex": {
  label: "Sigstore Dex (OAuth)"
}
"SkillsignCliSigstoreSigner": {
  label: "Sigstore Signer"
}
"Fulcio": {
  label: "Fulcio CA"
}
"Rekor": {
  label: "Rekor Transparency Log"
}

"SkillAuthor" -> "SkillsignCliSigningEngine": "Runs: skillsign sign ./SKILL.md"
"SkillsignCliSigningEngine" -> "SkillsignCliSkillTree": "Reads and hashes every file of the skill (steps 1-2)"
"SkillsignCliSkillTree" -> "SkillsignSkillFiles": "Reads the skill directory"
"SkillsignCliSigningEngine" -> "SkillsignCliManifestReader": "Reads skill_id and skill_version (step 3)"
"SkillsignCliManifestReader" -> "SkillsignSkillFiles": "Reads skillsign.yaml"
"SkillsignCliSigningEngine" -> "SkillsignCliSidecarManager": "Refuses to replace a sidecar without --force (step 4)"
"SkillsignCliSigningEngine" -> "SkillsignCliSkillTree": "Computes the digest (step 5)"
"SkillsignCliSigningEngine" -> "SkillsignCliAuthHandler": "Requests an identity token (step 6)"
"SkillsignCliAuthHandler" -> "Github": "CI: ambient OIDC token from GitHub Actions"
"SkillsignCliAuthHandler" -> "SigstoreDex": "Otherwise: browser sign-in through Sigstore Dex"
"SkillsignCliSigningEngine" -> "SkillsignCliSigstoreSigner": "Has the digest signed and logged (steps 7-9)"
"SkillsignCliSigstoreSigner" -> "Fulcio": "Gets a short-lived certificate for an ephemeral key"
"SkillsignCliSigstoreSigner" -> "Rekor": "Logs the signature in Rekor version 1"
"SkillsignCliSigningEngine" -> "SkillsignCliSidecarManager": "Assembles the sidecar fields (step 10)"
"SkillsignCliSidecarManager" -> "SkillsignSkillFiles": "Writes SKILL.md.skillsign atomically (step 11)"
"SkillsignCliSigningEngine" -> "SkillAuthor": "Signed, exit code 0"
`;case`errorIdentityMismatch`:return`direction: right

"SkillConsumer": {
  label: "Skill Consumer"
  shape: c4-person
}
"SkillsignCliVerificationEngine": {
  label: "Verification Engine"
}
"SkillsignCliSidecarManager": {
  label: "Sidecar Manager"
}
"SkillsignSkillFiles": {
  label: "Skill File Store"
  shape: stored_data
}
"SkillsignCliSkillTree": {
  label: "Skill Tree and Digest"
}

"SkillConsumer" -> "SkillsignCliVerificationEngine": "Runs: skillsign verify --signer you@example.com --signer-issuer https://github.com/login/oauth ./SKILL.md"
"SkillsignCliVerificationEngine" -> "SkillsignCliSidecarManager": "Reads and parses the sidecar"
"SkillsignCliSidecarManager" -> "SkillsignSkillFiles": "Reads SKILL.md.skillsign"
"SkillsignCliVerificationEngine" -> "SkillsignCliSkillTree": "Reads and hashes the files"
"SkillsignCliSkillTree" -> "SkillsignSkillFiles": "Reads the skill directory"
"SkillsignCliVerificationEngine" -> "SkillsignCliVerificationEngine": "Compares the certificate with the signer (step 9)"
"SkillsignCliVerificationEngine" -> "SkillConsumer": "IDENTITY_MISMATCH, exit code 1"
`;case`errorInvalidCert`:return`direction: right

"SkillConsumer": {
  label: "Skill Consumer"
  shape: c4-person
}
"SkillsignCliVerificationEngine": {
  label: "Verification Engine"
}
"SkillsignCliSidecarManager": {
  label: "Sidecar Manager"
}
"SkillsignSkillFiles": {
  label: "Skill File Store"
  shape: stored_data
}
"SkillsignCliSkillTree": {
  label: "Skill Tree and Digest"
}
"SkillsignCliTufClient": {
  label: "TUF Client"
}
"SkillsignCliRekorClient": {
  label: "Rekor Client"
}

"SkillConsumer" -> "SkillsignCliVerificationEngine": "Runs: skillsign verify --signer you@example.com --signer-issuer https://github.com/login/oauth ./SKILL.md"
"SkillsignCliVerificationEngine" -> "SkillsignCliSidecarManager": "Reads and parses the sidecar"
"SkillsignCliSidecarManager" -> "SkillsignSkillFiles": "Reads SKILL.md.skillsign"
"SkillsignCliVerificationEngine" -> "SkillsignCliSkillTree": "Reads and hashes the files"
"SkillsignCliSkillTree" -> "SkillsignSkillFiles": "Reads the skill directory"
"SkillsignCliVerificationEngine" -> "SkillsignCliTufClient": "Gets the Sigstore trust root"
"SkillsignCliVerificationEngine" -> "SkillsignCliRekorClient": "Checks the signed entry timestamp"
"SkillsignCliVerificationEngine" -> "SkillConsumer": "INVALID_CERT, exit code 1"
`;case`errorMalformedSidecar`:return`direction: right

"SkillConsumer": {
  label: "Skill Consumer"
  shape: c4-person
}
"SkillsignCliVerificationEngine": {
  label: "Verification Engine"
}
"SkillsignCliSidecarManager": {
  label: "Sidecar Manager"
}
"SkillsignSkillFiles": {
  label: "Skill File Store"
  shape: stored_data
}

"SkillConsumer" -> "SkillsignCliVerificationEngine": "Runs: skillsign verify --signer you@example.com --signer-issuer https://github.com/login/oauth ./SKILL.md"
"SkillsignCliVerificationEngine" -> "SkillsignCliSidecarManager": "Reads and parses the sidecar"
"SkillsignCliSidecarManager" -> "SkillsignSkillFiles": "Reads SKILL.md.skillsign"
"SkillsignCliVerificationEngine" -> "SkillConsumer": "MALFORMED_SIDECAR, exit code 1"
`;case`errorPolicyFail`:return`direction: right

"SkillConsumer": {
  label: "Skill Consumer"
  shape: c4-person
}
"SkillsignCliVerificationEngine": {
  label: "Verification Engine"
}
"SkillsignCliPolicyEngine": {
  label: "Policy Engine"
}

"SkillConsumer" -> "SkillsignCliVerificationEngine": "Runs: skillsign verify --policy .skillsign-policy.yaml ./SKILL.md"
"SkillsignCliVerificationEngine" -> "SkillsignCliPolicyEngine": "Applies the rules (step 12)"
"SkillsignCliPolicyEngine" -> "SkillsignCliVerificationEngine": "Returns a deny"
"SkillsignCliVerificationEngine" -> "SkillConsumer": "POLICY_FAIL, exit code 3"
`;case`errorSkillIdMismatch`:return`direction: right

"SkillConsumer": {
  label: "Skill Consumer"
  shape: c4-person
}
"SkillsignCliVerificationEngine": {
  label: "Verification Engine"
}
"SkillsignCliSidecarManager": {
  label: "Sidecar Manager"
}
"SkillsignSkillFiles": {
  label: "Skill File Store"
  shape: stored_data
}
"SkillsignCliSkillTree": {
  label: "Skill Tree and Digest"
}

"SkillConsumer" -> "SkillsignCliVerificationEngine": "Runs: skillsign verify --signer https://github.com/acme/tools/.github/workflows/sign.yml@refs/heads/main --signer-issuer https://token.actions.githubusercontent.com ./SKILL.md"
"SkillsignCliVerificationEngine" -> "SkillsignCliSidecarManager": "Reads and parses the sidecar"
"SkillsignCliSidecarManager" -> "SkillsignSkillFiles": "Reads SKILL.md.skillsign"
"SkillsignCliVerificationEngine" -> "SkillsignCliSkillTree": "Reads and hashes the files"
"SkillsignCliSkillTree" -> "SkillsignSkillFiles": "Reads the skill directory"
"SkillsignCliVerificationEngine" -> "SkillsignCliVerificationEngine": "Compares the owners"
"SkillsignCliVerificationEngine" -> "SkillConsumer": "SKILL_ID_MISMATCH, exit code 1"
`;case`errorTampered`:return`direction: right

"SkillConsumer": {
  label: "Skill Consumer"
  shape: c4-person
}
"SkillsignCliVerificationEngine": {
  label: "Verification Engine"
}
"SkillsignCliSidecarManager": {
  label: "Sidecar Manager"
}
"SkillsignSkillFiles": {
  label: "Skill File Store"
  shape: stored_data
}
"SkillsignCliSkillTree": {
  label: "Skill Tree and Digest"
}

"SkillConsumer" -> "SkillsignCliVerificationEngine": "Runs: skillsign verify --signer you@example.com --signer-issuer https://github.com/login/oauth ./SKILL.md"
"SkillsignCliVerificationEngine" -> "SkillsignCliSidecarManager": "Reads and parses the sidecar"
"SkillsignCliSidecarManager" -> "SkillsignSkillFiles": "Reads SKILL.md.skillsign"
"SkillsignCliVerificationEngine" -> "SkillsignCliSkillTree": "Reads and hashes the files"
"SkillsignCliSkillTree" -> "SkillsignSkillFiles": "Reads the skill directory"
"SkillsignCliVerificationEngine" -> "SkillConsumer": "TAMPERED, exit code 1"
`;case`errorUnsigned`:return`direction: right

"SkillConsumer": {
  label: "Skill Consumer"
  shape: c4-person
}
"SkillsignCliVerificationEngine": {
  label: "Verification Engine"
}
"SkillsignCliSidecarManager": {
  label: "Sidecar Manager"
}
"SkillsignSkillFiles": {
  label: "Skill File Store"
  shape: stored_data
}

"SkillConsumer" -> "SkillsignCliVerificationEngine": "Runs: skillsign verify --signer you@example.com --signer-issuer https://github.com/login/oauth ./SKILL.md"
"SkillsignCliVerificationEngine" -> "SkillsignCliSidecarManager": "Looks for the sidecar"
"SkillsignCliSidecarManager" -> "SkillsignSkillFiles": "Finds no SKILL.md.skillsign"
"SkillsignCliVerificationEngine" -> "SkillConsumer": "UNSIGNED, exit code 2"
`;case`policyVerificationFlow`:return`direction: right

"SkillConsumer": {
  label: "Skill Consumer"
  shape: c4-person
}
"SkillsignCliVerificationEngine": {
  label: "Verification Engine"
}
"SkillsignCliPolicyEngine": {
  label: "Policy Engine"
}
"SkillsignSkillFiles": {
  label: "Skill File Store"
  shape: stored_data
}
"SkillsignCliRekorClient": {
  label: "Rekor Client"
}
"Rekor": {
  label: "Rekor Transparency Log"
}

"SkillConsumer" -> "SkillsignCliVerificationEngine": "Runs: skillsign verify --policy .skillsign-policy.yaml --strict ./SKILL.md"
"SkillsignCliVerificationEngine" -> "SkillsignCliPolicyEngine": "Reads the policy before any skill file"
"SkillsignCliPolicyEngine" -> "SkillsignSkillFiles": "Reads the file that --policy names"
"SkillsignCliVerificationEngine" -> "SkillsignCliVerificationEngine": "Runs the checks of the base flow"
"SkillsignCliVerificationEngine" -> "SkillsignCliRekorClient": "Fetches the log entry (step 10)"
"SkillsignCliRekorClient" -> "Rekor": "Gets the entry at the log index"
"SkillsignCliVerificationEngine" -> "SkillsignCliPolicyEngine": "Applies the rules (step 12)"
"SkillsignCliVerificationEngine" -> "SkillConsumer": "VERIFIED (0), POLICY_FAIL (3) or a verification failure (1)"
`;case`verificationFlow`:return`direction: right

"SkillConsumer": {
  label: "Skill Consumer"
  shape: c4-person
}
"SkillsignCliVerificationEngine": {
  label: "Verification Engine"
}
"SkillsignCliSidecarManager": {
  label: "Sidecar Manager"
}
"SkillsignSkillFiles": {
  label: "Skill File Store"
  shape: stored_data
}
"SkillsignCliSkillTree": {
  label: "Skill Tree and Digest"
}
"SkillsignCliTufClient": {
  label: "TUF Client"
}
"Tuf": {
  label: "TUF Root"
}
"SkillsignTufCache": {
  label: "TUF Root Cache"
  shape: stored_data
}
"SkillsignCliRekorClient": {
  label: "Rekor Client"
}

"SkillConsumer" -> "SkillsignCliVerificationEngine": "Runs: skillsign verify --signer you@example.com --signer-issuer https://github.com/login/oauth ./SKILL.md"
"SkillsignCliVerificationEngine" -> "SkillsignCliSidecarManager": "Finds and parses the sidecar (steps 1-2)"
"SkillsignCliSidecarManager" -> "SkillsignSkillFiles": "Reads SKILL.md.skillsign"
"SkillsignCliVerificationEngine" -> "SkillsignCliSkillTree": "Reads and hashes every file of the skill (step 3)"
"SkillsignCliSkillTree" -> "SkillsignSkillFiles": "Reads the skill directory"
"SkillsignCliVerificationEngine" -> "SkillsignCliTufClient": "Gets the Sigstore trust root"
"SkillsignCliTufClient" -> "Tuf": "Refreshes TUF metadata"
"SkillsignCliTufClient" -> "SkillsignTufCache": "Keeps the trust data"
"SkillsignCliVerificationEngine" -> "SkillsignCliVerificationEngine": "Digest and signature (steps 4-6)"
"SkillsignCliVerificationEngine" -> "SkillsignCliRekorClient": "Checks the signed entry timestamp (step 7)"
"SkillsignCliVerificationEngine" -> "SkillsignCliVerificationEngine": "Certificate and signer (steps 8-9)"
"SkillsignCliVerificationEngine" -> "SkillsignCliVerificationEngine": "skill_id owner (step 11)"
"SkillsignCliVerificationEngine" -> "SkillConsumer": "VERIFIED (exit 0) or a failure with its exit code"
`;default:throw Error(`Unknown viewId: `+e)}};export{e as d2Source};