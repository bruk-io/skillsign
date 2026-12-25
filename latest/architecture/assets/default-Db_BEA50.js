var e=e=>{switch(e){case`cliComponents`:return`---
title: "CLI Internals"
---
graph TB
  SkillAuthor@{ icon: "fa:user", shape: rounded, label: "Skill Author" }
  SkillConsumer@{ icon: "fa:user", shape: rounded, label: "Skill Consumer" }
  ClaudeCode@{ shape: rectangle, label: "Claude Code" }
  subgraph SkillsignCli["\`SkillSign CLI\`"]
    SkillsignCli.SigningEngine@{ shape: rectangle, label: "Signing Engine" }
    SkillsignCli.Hook@{ shape: rectangle, label: "Claude Code Hook" }
    SkillsignCli.AuthHandler@{ shape: rectangle, label: "Auth Handler" }
    SkillsignCli.SigstoreSigner@{ shape: rectangle, label: "Sigstore Signer" }
    SkillsignCli.ManifestReader@{ shape: rectangle, label: "Manifest Reader" }
    SkillsignCli.VerificationEngine@{ shape: rectangle, label: "Verification Engine" }
    SkillsignCli.SkillTree@{ shape: rectangle, label: "Skill Tree and Digest" }
    SkillsignCli.PolicyEngine@{ shape: rectangle, label: "Policy Engine" }
    SkillsignCli.SidecarManager@{ shape: rectangle, label: "Sidecar Manager" }
    SkillsignCli.TufClient@{ shape: rectangle, label: "TUF Client" }
    SkillsignCli.RekorClient@{ shape: rectangle, label: "Rekor Client" }
  end
  Github@{ shape: rectangle, label: "GitHub Actions OIDC" }
  SigstoreDex@{ shape: rectangle, label: "Sigstore Dex (OAuth)" }
  Fulcio@{ shape: rectangle, label: "Fulcio CA" }
  SkillsignSkillFiles@{ shape: disk, label: "Skill File Store" }
  Tuf@{ shape: rectangle, label: "TUF Root" }
  SkillsignTufCache@{ shape: disk, label: "TUF Root Cache" }
  Rekor@{ shape: rectangle, label: "Rekor Transparency Log" }
  SkillAuthor -. "\`Signs skills via the CLI\`" .-> SkillsignCli.SigningEngine
  SkillConsumer -. "\`Verifies skills via the CLI\`" .-> SkillsignCli.VerificationEngine
  ClaudeCode -. "\`Sends a hook event before loading a skill\`" .-> SkillsignCli.Hook
  SkillsignCli.SigningEngine -. "\`Gets an OIDC identity token from\`" .-> SkillsignCli.AuthHandler
  SkillsignCli.SigningEngine -. "\`Gets the file list and digest from\`" .-> SkillsignCli.SkillTree
  SkillsignCli.VerificationEngine -. "\`Reads the files and recomputes the digest with\`" .-> SkillsignCli.SkillTree
  SkillsignCli.SigningEngine -. "\`Has the digest signed and logged by\`" .-> SkillsignCli.SigstoreSigner
  SkillsignCli.SigningEngine -. "\`Gets skill_id and skill_version from\`" .-> SkillsignCli.ManifestReader
  SkillsignCli.VerificationEngine -. "\`Applies the policy with\`" .-> SkillsignCli.PolicyEngine
  SkillsignCli.VerificationEngine -. "\`Reads sidecar fields with\`" .-> SkillsignCli.SidecarManager
  SkillsignCli.VerificationEngine -. "\`Gets the trust root from\`" .-> SkillsignCli.TufClient
  SkillsignCli.VerificationEngine -. "\`Checks the SET with, and queries in strict mode\`" .-> SkillsignCli.RekorClient
  SkillsignCli.Hook -. "\`Verifies each matching skill with\`" .-> SkillsignCli.VerificationEngine
  SkillsignCli.AuthHandler -. "\`Gets the ambient OIDC token of a GitHub Actions job\`" .-> Github
  SkillsignCli.AuthHandler -. "\`Opens a browser for OAuth sign-in via Dex\`" .-> SigstoreDex
  SkillsignCli.SkillTree -. "\`Reads skill directories\`" .-> SkillsignSkillFiles
  SkillsignCli.SigstoreSigner -. "\`Gets a short-lived X.509 certificate\`" .-> Fulcio
  SkillsignCli.SigstoreSigner -. "\`Submits a hashedrekord/v0.0.1 entry\`" .-> Rekor
  SkillsignCli.PolicyEngine -. "\`Reads the policy file that --policy names\`" .-> SkillsignSkillFiles
  SkillsignCli.SidecarManager -. "\`Reads and writes .skillsign sidecars\`" .-> SkillsignSkillFiles
  SkillsignCli.ManifestReader -. "\`Reads skillsign.yaml\`" .-> SkillsignSkillFiles
  SkillsignCli.TufClient -. "\`Refreshes TUF metadata\`" .-> Tuf
  SkillsignCli.TufClient -. "\`Uses cached trust data through the sigstore library\`" .-> SkillsignTufCache
  SkillsignCli.RekorClient -. "\`Fetches a log entry in strict mode\`" .-> Rekor
  SkillsignCli.Hook -. "\`Searches skill, command and workflow directories\`" .-> SkillsignSkillFiles
  classDef slate fill:#64748b,stroke:#475569,color:#f8fafc
  class ClaudeCode,Github,SigstoreDex,Fulcio,Tuf,Rekor slate
  classDef indigo fill:#6366f1,stroke:#4f46e5,color:#eef2ff
  class SkillsignCli.SigningEngine,SkillsignCli.Hook,SkillsignCli.AuthHandler,SkillsignCli.SigstoreSigner,SkillsignCli.ManifestReader,SkillsignCli.VerificationEngine,SkillsignCli.SkillTree,SkillsignCli.PolicyEngine,SkillsignCli.SidecarManager,SkillsignCli.TufClient,SkillsignCli.RekorClient indigo
  classDef blue fill:#3b82f6,stroke:#2563eb,color:#eff6ff
  class SkillsignSkillFiles,SkillsignTufCache blue
  linkStyle 0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24 stroke:#8D8D8D,stroke-dasharray:8 4
`;case`skillsignContainers`:return`---
title: "SkillSign Containers"
---
graph TB
  SkillAuthor@{ icon: "fa:user", shape: rounded, label: "Skill Author" }
  SkillConsumer@{ icon: "fa:user", shape: rounded, label: "Skill Consumer" }
  ClaudeCode@{ shape: rectangle, label: "Claude Code" }
  subgraph Skillsign["\`SkillSign\`"]
    Skillsign.Cli@{ shape: rectangle, label: "SkillSign CLI" }
    Skillsign.SkillFiles@{ shape: disk, label: "Skill File Store" }
    Skillsign.TufCache@{ shape: disk, label: "TUF Root Cache" }
  end
  Github@{ shape: rectangle, label: "GitHub Actions OIDC" }
  SigstoreDex@{ shape: rectangle, label: "Sigstore Dex (OAuth)" }
  Fulcio@{ shape: rectangle, label: "Fulcio CA" }
  Rekor@{ shape: rectangle, label: "Rekor Transparency Log" }
  Tuf@{ shape: rectangle, label: "TUF Root" }
  Skillsign.Cli -. "\`Reads skills, manifests and policies, and writes sidecars\`" .-> Skillsign.SkillFiles
  Skillsign.Cli -. "\`Reads and writes cached TUF metadata\`" .-> Skillsign.TufCache
  SkillAuthor -. "\`Signs SKILL.md files via CLI\`" .-> Skillsign.Cli
  SkillConsumer -. "\`Verifies skill signatures via CLI\`" .-> Skillsign.Cli
  ClaudeCode -. "\`Runs the hook before loading a skill, when configured\`" .-> Skillsign.Cli
  Skillsign.Cli -. "\`Authenticates CI workflows via OIDC/HTTPS\`" .-> Github
  Skillsign.Cli -. "\`Authenticates developers via browser-based OAuth/HTTPS\`" .-> SigstoreDex
  Skillsign.Cli -. "\`Obtains short-lived signing certificates via HTTPS\`" .-> Fulcio
  Skillsign.Cli -. "\`Submits and queries transparency log entries via HTTPS\`" .-> Rekor
  Skillsign.Cli -. "\`Fetches TUF root metadata via HTTPS\`" .-> Tuf
  classDef slate fill:#64748b,stroke:#475569,color:#f8fafc
  class ClaudeCode,Github,SigstoreDex,Fulcio,Rekor,Tuf slate
  classDef blue fill:#3b82f6,stroke:#2563eb,color:#eff6ff
  class Skillsign.Cli,Skillsign.SkillFiles,Skillsign.TufCache blue
  linkStyle 0,1,2,3,4,5,6,7,8,9 stroke:#8D8D8D,stroke-dasharray:8 4
`;case`index`:return`---
title: "System Context"
---
graph TB
  SkillAuthor@{ icon: "fa:user", shape: rounded, label: "Skill Author" }
  SkillConsumer@{ icon: "fa:user", shape: rounded, label: "Skill Consumer" }
  ClaudeCode@{ shape: rectangle, label: "Claude Code" }
  Skillsign@{ shape: rectangle, label: "SkillSign" }
  Github@{ shape: rectangle, label: "GitHub Actions OIDC" }
  SigstoreDex@{ shape: rectangle, label: "Sigstore Dex (OAuth)" }
  Fulcio@{ shape: rectangle, label: "Fulcio CA" }
  Rekor@{ shape: rectangle, label: "Rekor Transparency Log" }
  Tuf@{ shape: rectangle, label: "TUF Root" }
  SkillAuthor -. "\`Signs skill files for distribution\`" .-> Skillsign
  SkillConsumer -. "\`Verifies skill file authenticity\`" .-> Skillsign
  ClaudeCode -. "\`Asks whether a skill may load, when the hook is configured\`" .-> Skillsign
  Skillsign -. "\`Authenticates CI workflows via OIDC tokens\`" .-> Github
  Skillsign -. "\`Authenticates developers via browser-based OAuth\`" .-> SigstoreDex
  Skillsign -. "\`Obtains signing certificates\`" .-> Fulcio
  Skillsign -. "\`Records and queries signed artifacts\`" .-> Rekor
  Skillsign -. "\`Retrieves trusted signing keys\`" .-> Tuf
  classDef slate fill:#64748b,stroke:#475569,color:#f8fafc
  class ClaudeCode,Github,SigstoreDex,Fulcio,Rekor,Tuf slate
  classDef sky fill:#0284c7,stroke:#0369a1,color:#f0f9ff
  class Skillsign sky
  linkStyle 0,1,2,3,4,5,6,7 stroke:#8D8D8D,stroke-dasharray:8 4
`;case`errorInvalidManifest`:return`---
title: "Invalid Manifest"
---
graph LR
  SkillAuthor@{ icon: "fa:user", shape: rounded, label: "Skill Author" }
  SkillsignCliSigningEngine@{ shape: rectangle, label: "Signing Engine" }
  SkillsignCliSkillTree@{ shape: rectangle, label: "Skill Tree and Digest" }
  SkillsignCliManifestReader@{ shape: rectangle, label: "Manifest Reader" }
  SkillsignSkillFiles@{ shape: disk, label: "Skill File Store" }
  SkillAuthor -. "\`Runs: skillsign sign ./SKILL.md\`" .-> SkillsignCliSigningEngine
  SkillsignCliSigningEngine -. "\`Reads and hashes the files\`" .-> SkillsignCliSkillTree
  SkillsignCliSigningEngine -. "\`Reads and validates the manifest\`" .-> SkillsignCliManifestReader
  SkillsignCliManifestReader -. "\`Reads skillsign.yaml, which fails\`" .-> SkillsignSkillFiles
  SkillsignCliSigningEngine -. "\`CLI error, exit code 10\`" .-> SkillAuthor
  classDef indigo fill:#6366f1,stroke:#4f46e5,color:#eef2ff
  class SkillsignCliSigningEngine,SkillsignCliSkillTree,SkillsignCliManifestReader indigo
  classDef blue fill:#3b82f6,stroke:#2563eb,color:#eff6ff
  class SkillsignSkillFiles blue
  linkStyle 0,1,2,3,4 stroke:#8D8D8D,stroke-dasharray:8 4
`;case`errorInvalidSkillFile`:return`---
title: "Refused Skill"
---
graph LR
  SkillAuthor@{ icon: "fa:user", shape: rounded, label: "Skill Author" }
  SkillsignCliSigningEngine@{ shape: rectangle, label: "Signing Engine" }
  SkillsignCliSkillTree@{ shape: rectangle, label: "Skill Tree and Digest" }
  SkillsignSkillFiles@{ shape: disk, label: "Skill File Store" }
  SkillAuthor -. "\`Runs: skillsign sign ./SKILL.md\`" .-> SkillsignCliSigningEngine
  SkillsignCliSigningEngine -. "\`Reads and hashes the files\`" .-> SkillsignCliSkillTree
  SkillsignCliSkillTree -. "\`Walks the skill directory\`" .-> SkillsignSkillFiles
  SkillsignCliSigningEngine -. "\`CLI error, exit code 10\`" .-> SkillAuthor
  classDef indigo fill:#6366f1,stroke:#4f46e5,color:#eef2ff
  class SkillsignCliSigningEngine,SkillsignCliSkillTree indigo
  classDef blue fill:#3b82f6,stroke:#2563eb,color:#eff6ff
  class SkillsignSkillFiles blue
  linkStyle 0,1,2,3 stroke:#8D8D8D,stroke-dasharray:8 4
`;case`errorSidecarExists`:return`---
title: "Sidecar Already Exists"
---
graph LR
  SkillAuthor@{ icon: "fa:user", shape: rounded, label: "Skill Author" }
  SkillsignCliSigningEngine@{ shape: rectangle, label: "Signing Engine" }
  SkillsignCliSkillTree@{ shape: rectangle, label: "Skill Tree and Digest" }
  SkillsignCliManifestReader@{ shape: rectangle, label: "Manifest Reader" }
  SkillsignCliSidecarManager@{ shape: rectangle, label: "Sidecar Manager" }
  SkillAuthor -. "\`Runs: skillsign sign ./SKILL.md\`" .-> SkillsignCliSigningEngine
  SkillsignCliSigningEngine -. "\`Reads and hashes the files\`" .-> SkillsignCliSkillTree
  SkillsignCliSigningEngine -. "\`Reads and validates the manifest\`" .-> SkillsignCliManifestReader
  SkillsignCliSigningEngine -. "\`Looks for a sidecar\`" .-> SkillsignCliSidecarManager
  SkillsignCliSigningEngine -. "\`CLI error, exit code 10\`" .-> SkillAuthor
  classDef indigo fill:#6366f1,stroke:#4f46e5,color:#eef2ff
  class SkillsignCliSigningEngine,SkillsignCliSkillTree,SkillsignCliManifestReader,SkillsignCliSidecarManager indigo
  linkStyle 0,1,2,3,4 stroke:#8D8D8D,stroke-dasharray:8 4
`;case`errorSigningInfra`:return`---
title: "Signing Infrastructure Failure"
---
graph LR
  SkillAuthor@{ icon: "fa:user", shape: rounded, label: "Skill Author" }
  SkillsignCliSigningEngine@{ shape: rectangle, label: "Signing Engine" }
  SkillsignCliAuthHandler@{ shape: rectangle, label: "Auth Handler" }
  SigstoreDex@{ shape: rectangle, label: "Sigstore Dex (OAuth)" }
  SkillsignCliSigstoreSigner@{ shape: rectangle, label: "Sigstore Signer" }
  Fulcio@{ shape: rectangle, label: "Fulcio CA" }
  Rekor@{ shape: rectangle, label: "Rekor Transparency Log" }
  SkillAuthor -. "\`Runs: skillsign sign ./SKILL.md\`" .-> SkillsignCliSigningEngine
  SkillsignCliSigningEngine -. "\`Requests an identity token\`" .-> SkillsignCliAuthHandler
  SkillsignCliAuthHandler -. "\`Sign-in may fail\`" .-> SigstoreDex
  SkillsignCliSigningEngine -. "\`Has the digest signed and logged\`" .-> SkillsignCliSigstoreSigner
  SkillsignCliSigstoreSigner -. "\`Certificate issuance may fail\`" .-> Fulcio
  SkillsignCliSigstoreSigner -. "\`The log entry may fail\`" .-> Rekor
  SkillsignCliSigningEngine -. "\`CLI error, exit code 10\`" .-> SkillAuthor
  classDef indigo fill:#6366f1,stroke:#4f46e5,color:#eef2ff
  class SkillsignCliSigningEngine,SkillsignCliAuthHandler,SkillsignCliSigstoreSigner indigo
  classDef slate fill:#64748b,stroke:#475569,color:#f8fafc
  class SigstoreDex,Fulcio,Rekor slate
  linkStyle 0,1,2,3,4,5,6 stroke:#8D8D8D,stroke-dasharray:8 4
`;case`signingFlow`:return`---
title: "Signing"
---
graph LR
  SkillAuthor@{ icon: "fa:user", shape: rounded, label: "Skill Author" }
  SkillsignCliSigningEngine@{ shape: rectangle, label: "Signing Engine" }
  SkillsignCliSkillTree@{ shape: rectangle, label: "Skill Tree and Digest" }
  SkillsignSkillFiles@{ shape: disk, label: "Skill File Store" }
  SkillsignCliManifestReader@{ shape: rectangle, label: "Manifest Reader" }
  SkillsignCliSidecarManager@{ shape: rectangle, label: "Sidecar Manager" }
  SkillsignCliAuthHandler@{ shape: rectangle, label: "Auth Handler" }
  Github@{ shape: rectangle, label: "GitHub Actions OIDC" }
  SigstoreDex@{ shape: rectangle, label: "Sigstore Dex (OAuth)" }
  SkillsignCliSigstoreSigner@{ shape: rectangle, label: "Sigstore Signer" }
  Fulcio@{ shape: rectangle, label: "Fulcio CA" }
  Rekor@{ shape: rectangle, label: "Rekor Transparency Log" }
  SkillAuthor -. "\`Runs: skillsign sign ./SKILL.md\`" .-> SkillsignCliSigningEngine
  SkillsignCliSigningEngine -. "\`Reads and hashes every file of the skill (steps 1-2)\`" .-> SkillsignCliSkillTree
  SkillsignCliSkillTree -. "\`Reads the skill directory\`" .-> SkillsignSkillFiles
  SkillsignCliSigningEngine -. "\`Reads skill_id and skill_version (step 3)\`" .-> SkillsignCliManifestReader
  SkillsignCliManifestReader -. "\`Reads skillsign.yaml\`" .-> SkillsignSkillFiles
  SkillsignCliSigningEngine -. "\`Refuses to replace a sidecar without --force (step 4)\`" .-> SkillsignCliSidecarManager
  SkillsignCliSigningEngine -. "\`Computes the digest (step 5)\`" .-> SkillsignCliSkillTree
  SkillsignCliSigningEngine -. "\`Requests an identity token (step 6)\`" .-> SkillsignCliAuthHandler
  SkillsignCliAuthHandler -. "\`CI: ambient OIDC token from GitHub Actions\`" .-> Github
  SkillsignCliAuthHandler -. "\`Otherwise: browser sign-in through Sigstore Dex\`" .-> SigstoreDex
  SkillsignCliSigningEngine -. "\`Has the digest signed and logged (steps 7-9)\`" .-> SkillsignCliSigstoreSigner
  SkillsignCliSigstoreSigner -. "\`Gets a short-lived certificate for an ephemeral key\`" .-> Fulcio
  SkillsignCliSigstoreSigner -. "\`Logs the signature in Rekor version 1\`" .-> Rekor
  SkillsignCliSigningEngine -. "\`Assembles the sidecar fields (step 10)\`" .-> SkillsignCliSidecarManager
  SkillsignCliSidecarManager -. "\`Writes SKILL.md.skillsign atomically (step 11)\`" .-> SkillsignSkillFiles
  SkillsignCliSigningEngine -. "\`Signed, exit code 0\`" .-> SkillAuthor
  classDef indigo fill:#6366f1,stroke:#4f46e5,color:#eef2ff
  class SkillsignCliSigningEngine,SkillsignCliSkillTree,SkillsignCliManifestReader,SkillsignCliSidecarManager,SkillsignCliAuthHandler,SkillsignCliSigstoreSigner indigo
  classDef blue fill:#3b82f6,stroke:#2563eb,color:#eff6ff
  class SkillsignSkillFiles blue
  classDef slate fill:#64748b,stroke:#475569,color:#f8fafc
  class Github,SigstoreDex,Fulcio,Rekor slate
  linkStyle 0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15 stroke:#8D8D8D,stroke-dasharray:8 4
`;case`errorIdentityMismatch`:return`---
title: "IDENTITY_MISMATCH"
---
graph LR
  SkillConsumer@{ icon: "fa:user", shape: rounded, label: "Skill Consumer" }
  SkillsignCliVerificationEngine@{ shape: rectangle, label: "Verification Engine" }
  SkillsignCliSidecarManager@{ shape: rectangle, label: "Sidecar Manager" }
  SkillsignSkillFiles@{ shape: disk, label: "Skill File Store" }
  SkillsignCliSkillTree@{ shape: rectangle, label: "Skill Tree and Digest" }
  SkillConsumer -. "\`Runs: skillsign verify --signer you@example.com --signer-issuer https://github.com/login/oauth ./SKILL.md\`" .-> SkillsignCliVerificationEngine
  SkillsignCliVerificationEngine -. "\`Reads and parses the sidecar\`" .-> SkillsignCliSidecarManager
  SkillsignCliSidecarManager -. "\`Reads SKILL.md.skillsign\`" .-> SkillsignSkillFiles
  SkillsignCliVerificationEngine -. "\`Reads and hashes the files\`" .-> SkillsignCliSkillTree
  SkillsignCliSkillTree -. "\`Reads the skill directory\`" .-> SkillsignSkillFiles
  SkillsignCliVerificationEngine -. "\`Compares the certificate with the signer (step 9)\`" .-> SkillsignCliVerificationEngine
  SkillsignCliVerificationEngine -. "\`IDENTITY_MISMATCH, exit code 1\`" .-> SkillConsumer
  classDef indigo fill:#6366f1,stroke:#4f46e5,color:#eef2ff
  class SkillsignCliVerificationEngine,SkillsignCliSidecarManager,SkillsignCliSkillTree indigo
  classDef blue fill:#3b82f6,stroke:#2563eb,color:#eff6ff
  class SkillsignSkillFiles blue
  linkStyle 0,1,2,3,4,5,6 stroke:#8D8D8D,stroke-dasharray:8 4
`;case`errorInvalidCert`:return`---
title: "INVALID_CERT"
---
graph LR
  SkillConsumer@{ icon: "fa:user", shape: rounded, label: "Skill Consumer" }
  SkillsignCliVerificationEngine@{ shape: rectangle, label: "Verification Engine" }
  SkillsignCliSidecarManager@{ shape: rectangle, label: "Sidecar Manager" }
  SkillsignSkillFiles@{ shape: disk, label: "Skill File Store" }
  SkillsignCliSkillTree@{ shape: rectangle, label: "Skill Tree and Digest" }
  SkillsignCliTufClient@{ shape: rectangle, label: "TUF Client" }
  SkillsignCliRekorClient@{ shape: rectangle, label: "Rekor Client" }
  SkillConsumer -. "\`Runs: skillsign verify --signer you@example.com --signer-issuer https://github.com/login/oauth ./SKILL.md\`" .-> SkillsignCliVerificationEngine
  SkillsignCliVerificationEngine -. "\`Reads and parses the sidecar\`" .-> SkillsignCliSidecarManager
  SkillsignCliSidecarManager -. "\`Reads SKILL.md.skillsign\`" .-> SkillsignSkillFiles
  SkillsignCliVerificationEngine -. "\`Reads and hashes the files\`" .-> SkillsignCliSkillTree
  SkillsignCliSkillTree -. "\`Reads the skill directory\`" .-> SkillsignSkillFiles
  SkillsignCliVerificationEngine -. "\`Gets the Sigstore trust root\`" .-> SkillsignCliTufClient
  SkillsignCliVerificationEngine -. "\`Checks the signed entry timestamp\`" .-> SkillsignCliRekorClient
  SkillsignCliVerificationEngine -. "\`INVALID_CERT, exit code 1\`" .-> SkillConsumer
  classDef indigo fill:#6366f1,stroke:#4f46e5,color:#eef2ff
  class SkillsignCliVerificationEngine,SkillsignCliSidecarManager,SkillsignCliSkillTree,SkillsignCliTufClient,SkillsignCliRekorClient indigo
  classDef blue fill:#3b82f6,stroke:#2563eb,color:#eff6ff
  class SkillsignSkillFiles blue
  linkStyle 0,1,2,3,4,5,6,7 stroke:#8D8D8D,stroke-dasharray:8 4
`;case`errorMalformedSidecar`:return`---
title: "MALFORMED_SIDECAR"
---
graph LR
  SkillConsumer@{ icon: "fa:user", shape: rounded, label: "Skill Consumer" }
  SkillsignCliVerificationEngine@{ shape: rectangle, label: "Verification Engine" }
  SkillsignCliSidecarManager@{ shape: rectangle, label: "Sidecar Manager" }
  SkillsignSkillFiles@{ shape: disk, label: "Skill File Store" }
  SkillConsumer -. "\`Runs: skillsign verify --signer you@example.com --signer-issuer https://github.com/login/oauth ./SKILL.md\`" .-> SkillsignCliVerificationEngine
  SkillsignCliVerificationEngine -. "\`Reads and parses the sidecar\`" .-> SkillsignCliSidecarManager
  SkillsignCliSidecarManager -. "\`Reads SKILL.md.skillsign\`" .-> SkillsignSkillFiles
  SkillsignCliVerificationEngine -. "\`MALFORMED_SIDECAR, exit code 1\`" .-> SkillConsumer
  classDef indigo fill:#6366f1,stroke:#4f46e5,color:#eef2ff
  class SkillsignCliVerificationEngine,SkillsignCliSidecarManager indigo
  classDef blue fill:#3b82f6,stroke:#2563eb,color:#eff6ff
  class SkillsignSkillFiles blue
  linkStyle 0,1,2,3 stroke:#8D8D8D,stroke-dasharray:8 4
`;case`errorPolicyFail`:return`---
title: "POLICY_FAIL"
---
graph LR
  SkillConsumer@{ icon: "fa:user", shape: rounded, label: "Skill Consumer" }
  SkillsignCliVerificationEngine@{ shape: rectangle, label: "Verification Engine" }
  SkillsignCliPolicyEngine@{ shape: rectangle, label: "Policy Engine" }
  SkillConsumer -. "\`Runs: skillsign verify --policy .skillsign-policy.yaml ./SKILL.md\`" .-> SkillsignCliVerificationEngine
  SkillsignCliVerificationEngine -. "\`Applies the rules (step 12)\`" .-> SkillsignCliPolicyEngine
  SkillsignCliPolicyEngine -. "\`Returns a deny\`" .-> SkillsignCliVerificationEngine
  SkillsignCliVerificationEngine -. "\`POLICY_FAIL, exit code 3\`" .-> SkillConsumer
  classDef indigo fill:#6366f1,stroke:#4f46e5,color:#eef2ff
  class SkillsignCliVerificationEngine,SkillsignCliPolicyEngine indigo
  linkStyle 0,1,2,3 stroke:#8D8D8D,stroke-dasharray:8 4
`;case`errorSkillIdMismatch`:return`---
title: "SKILL_ID_MISMATCH"
---
graph LR
  SkillConsumer@{ icon: "fa:user", shape: rounded, label: "Skill Consumer" }
  SkillsignCliVerificationEngine@{ shape: rectangle, label: "Verification Engine" }
  SkillsignCliSidecarManager@{ shape: rectangle, label: "Sidecar Manager" }
  SkillsignSkillFiles@{ shape: disk, label: "Skill File Store" }
  SkillsignCliSkillTree@{ shape: rectangle, label: "Skill Tree and Digest" }
  SkillConsumer -. "\`Runs: skillsign verify --signer https://github.com/acme/tools/.github/workflows/sign.yml@refs/heads/main --signer-issuer https://token.actions.githubusercontent.com ./SKILL.md\`" .-> SkillsignCliVerificationEngine
  SkillsignCliVerificationEngine -. "\`Reads and parses the sidecar\`" .-> SkillsignCliSidecarManager
  SkillsignCliSidecarManager -. "\`Reads SKILL.md.skillsign\`" .-> SkillsignSkillFiles
  SkillsignCliVerificationEngine -. "\`Reads and hashes the files\`" .-> SkillsignCliSkillTree
  SkillsignCliSkillTree -. "\`Reads the skill directory\`" .-> SkillsignSkillFiles
  SkillsignCliVerificationEngine -. "\`Compares the owners\`" .-> SkillsignCliVerificationEngine
  SkillsignCliVerificationEngine -. "\`SKILL_ID_MISMATCH, exit code 1\`" .-> SkillConsumer
  classDef indigo fill:#6366f1,stroke:#4f46e5,color:#eef2ff
  class SkillsignCliVerificationEngine,SkillsignCliSidecarManager,SkillsignCliSkillTree indigo
  classDef blue fill:#3b82f6,stroke:#2563eb,color:#eff6ff
  class SkillsignSkillFiles blue
  linkStyle 0,1,2,3,4,5,6 stroke:#8D8D8D,stroke-dasharray:8 4
`;case`errorTampered`:return`---
title: "TAMPERED"
---
graph LR
  SkillConsumer@{ icon: "fa:user", shape: rounded, label: "Skill Consumer" }
  SkillsignCliVerificationEngine@{ shape: rectangle, label: "Verification Engine" }
  SkillsignCliSidecarManager@{ shape: rectangle, label: "Sidecar Manager" }
  SkillsignSkillFiles@{ shape: disk, label: "Skill File Store" }
  SkillsignCliSkillTree@{ shape: rectangle, label: "Skill Tree and Digest" }
  SkillConsumer -. "\`Runs: skillsign verify --signer you@example.com --signer-issuer https://github.com/login/oauth ./SKILL.md\`" .-> SkillsignCliVerificationEngine
  SkillsignCliVerificationEngine -. "\`Reads and parses the sidecar\`" .-> SkillsignCliSidecarManager
  SkillsignCliSidecarManager -. "\`Reads SKILL.md.skillsign\`" .-> SkillsignSkillFiles
  SkillsignCliVerificationEngine -. "\`Reads and hashes the files\`" .-> SkillsignCliSkillTree
  SkillsignCliSkillTree -. "\`Reads the skill directory\`" .-> SkillsignSkillFiles
  SkillsignCliVerificationEngine -. "\`TAMPERED, exit code 1\`" .-> SkillConsumer
  classDef indigo fill:#6366f1,stroke:#4f46e5,color:#eef2ff
  class SkillsignCliVerificationEngine,SkillsignCliSidecarManager,SkillsignCliSkillTree indigo
  classDef blue fill:#3b82f6,stroke:#2563eb,color:#eff6ff
  class SkillsignSkillFiles blue
  linkStyle 0,1,2,3,4,5 stroke:#8D8D8D,stroke-dasharray:8 4
`;case`errorUnsigned`:return`---
title: "UNSIGNED"
---
graph LR
  SkillConsumer@{ icon: "fa:user", shape: rounded, label: "Skill Consumer" }
  SkillsignCliVerificationEngine@{ shape: rectangle, label: "Verification Engine" }
  SkillsignCliSidecarManager@{ shape: rectangle, label: "Sidecar Manager" }
  SkillsignSkillFiles@{ shape: disk, label: "Skill File Store" }
  SkillConsumer -. "\`Runs: skillsign verify --signer you@example.com --signer-issuer https://github.com/login/oauth ./SKILL.md\`" .-> SkillsignCliVerificationEngine
  SkillsignCliVerificationEngine -. "\`Looks for the sidecar\`" .-> SkillsignCliSidecarManager
  SkillsignCliSidecarManager -. "\`Finds no SKILL.md.skillsign\`" .-> SkillsignSkillFiles
  SkillsignCliVerificationEngine -. "\`UNSIGNED, exit code 2\`" .-> SkillConsumer
  classDef indigo fill:#6366f1,stroke:#4f46e5,color:#eef2ff
  class SkillsignCliVerificationEngine,SkillsignCliSidecarManager indigo
  classDef blue fill:#3b82f6,stroke:#2563eb,color:#eff6ff
  class SkillsignSkillFiles blue
  linkStyle 0,1,2,3 stroke:#8D8D8D,stroke-dasharray:8 4
`;case`policyVerificationFlow`:return`---
title: "Policy Verification"
---
graph LR
  SkillConsumer@{ icon: "fa:user", shape: rounded, label: "Skill Consumer" }
  SkillsignCliVerificationEngine@{ shape: rectangle, label: "Verification Engine" }
  SkillsignCliPolicyEngine@{ shape: rectangle, label: "Policy Engine" }
  SkillsignSkillFiles@{ shape: disk, label: "Skill File Store" }
  SkillsignCliRekorClient@{ shape: rectangle, label: "Rekor Client" }
  Rekor@{ shape: rectangle, label: "Rekor Transparency Log" }
  SkillConsumer -. "\`Runs: skillsign verify --policy .skillsign-policy.yaml --strict ./SKILL.md\`" .-> SkillsignCliVerificationEngine
  SkillsignCliVerificationEngine -. "\`Reads the policy before any skill file\`" .-> SkillsignCliPolicyEngine
  SkillsignCliPolicyEngine -. "\`Reads the file that --policy names\`" .-> SkillsignSkillFiles
  SkillsignCliVerificationEngine -. "\`Runs the checks of the base flow\`" .-> SkillsignCliVerificationEngine
  SkillsignCliVerificationEngine -. "\`Fetches the log entry (step 10)\`" .-> SkillsignCliRekorClient
  SkillsignCliRekorClient -. "\`Gets the entry at the log index\`" .-> Rekor
  SkillsignCliVerificationEngine -. "\`Applies the rules (step 12)\`" .-> SkillsignCliPolicyEngine
  SkillsignCliVerificationEngine -. "\`VERIFIED (0), POLICY_FAIL (3) or a verification failure (1)\`" .-> SkillConsumer
  classDef indigo fill:#6366f1,stroke:#4f46e5,color:#eef2ff
  class SkillsignCliVerificationEngine,SkillsignCliPolicyEngine,SkillsignCliRekorClient indigo
  classDef blue fill:#3b82f6,stroke:#2563eb,color:#eff6ff
  class SkillsignSkillFiles blue
  classDef slate fill:#64748b,stroke:#475569,color:#f8fafc
  class Rekor slate
  linkStyle 0,1,2,3,4,5,6,7 stroke:#8D8D8D,stroke-dasharray:8 4
`;case`verificationFlow`:return`---
title: "Verification"
---
graph LR
  SkillConsumer@{ icon: "fa:user", shape: rounded, label: "Skill Consumer" }
  SkillsignCliVerificationEngine@{ shape: rectangle, label: "Verification Engine" }
  SkillsignCliSidecarManager@{ shape: rectangle, label: "Sidecar Manager" }
  SkillsignSkillFiles@{ shape: disk, label: "Skill File Store" }
  SkillsignCliSkillTree@{ shape: rectangle, label: "Skill Tree and Digest" }
  SkillsignCliTufClient@{ shape: rectangle, label: "TUF Client" }
  Tuf@{ shape: rectangle, label: "TUF Root" }
  SkillsignTufCache@{ shape: disk, label: "TUF Root Cache" }
  SkillsignCliRekorClient@{ shape: rectangle, label: "Rekor Client" }
  SkillConsumer -. "\`Runs: skillsign verify --signer you@example.com --signer-issuer https://github.com/login/oauth ./SKILL.md\`" .-> SkillsignCliVerificationEngine
  SkillsignCliVerificationEngine -. "\`Finds and parses the sidecar (steps 1-2)\`" .-> SkillsignCliSidecarManager
  SkillsignCliSidecarManager -. "\`Reads SKILL.md.skillsign\`" .-> SkillsignSkillFiles
  SkillsignCliVerificationEngine -. "\`Reads and hashes every file of the skill (step 3)\`" .-> SkillsignCliSkillTree
  SkillsignCliSkillTree -. "\`Reads the skill directory\`" .-> SkillsignSkillFiles
  SkillsignCliVerificationEngine -. "\`Gets the Sigstore trust root\`" .-> SkillsignCliTufClient
  SkillsignCliTufClient -. "\`Refreshes TUF metadata\`" .-> Tuf
  SkillsignCliTufClient -. "\`Keeps the trust data\`" .-> SkillsignTufCache
  SkillsignCliVerificationEngine -. "\`Digest and signature (steps 4-6)\`" .-> SkillsignCliVerificationEngine
  SkillsignCliVerificationEngine -. "\`Checks the signed entry timestamp (step 7)\`" .-> SkillsignCliRekorClient
  SkillsignCliVerificationEngine -. "\`Certificate and signer (steps 8-9)\`" .-> SkillsignCliVerificationEngine
  SkillsignCliVerificationEngine -. "\`skill_id owner (step 11)\`" .-> SkillsignCliVerificationEngine
  SkillsignCliVerificationEngine -. "\`VERIFIED (exit 0) or a failure with its exit code\`" .-> SkillConsumer
  classDef indigo fill:#6366f1,stroke:#4f46e5,color:#eef2ff
  class SkillsignCliVerificationEngine,SkillsignCliSidecarManager,SkillsignCliSkillTree,SkillsignCliTufClient,SkillsignCliRekorClient indigo
  classDef blue fill:#3b82f6,stroke:#2563eb,color:#eff6ff
  class SkillsignSkillFiles,SkillsignTufCache blue
  classDef slate fill:#64748b,stroke:#475569,color:#f8fafc
  class Tuf slate
  linkStyle 0,1,2,3,4,5,6,7,8,9,10,11,12 stroke:#8D8D8D,stroke-dasharray:8 4
`;default:throw Error(`Unknown viewId: `+e)}};export{e as mmdSource};