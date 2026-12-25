var e=e=>{switch(e){case`cliComponents`:return`@startuml
title "CLI Internals"
top to bottom direction

hide stereotype
skinparam ranksep 60
skinparam nodesep 30
skinparam {
  arrowFontSize 10
  defaultTextAlignment center
  wrapWidth 200
  maxMessageSize 100
  shadowing false
}

skinparam person<<SkillAuthor>>{
  BackgroundColor #A35829
  FontColor #FFE0C2
  BorderColor #7E451D
}
skinparam person<<SkillConsumer>>{
  BackgroundColor #A35829
  FontColor #FFE0C2
  BorderColor #7E451D
}
skinparam rectangle<<ClaudeCode>>{
  BackgroundColor #64748b
  FontColor #f8fafc
  BorderColor #475569
}
skinparam rectangle<<SkillsignCliSigningEngine>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
skinparam rectangle<<SkillsignCliHook>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
skinparam rectangle<<SkillsignCliAuthHandler>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
skinparam rectangle<<SkillsignCliSigstoreSigner>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
skinparam rectangle<<SkillsignCliManifestReader>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
skinparam rectangle<<SkillsignCliVerificationEngine>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
skinparam rectangle<<Github>>{
  BackgroundColor #64748b
  FontColor #f8fafc
  BorderColor #475569
}
skinparam rectangle<<SigstoreDex>>{
  BackgroundColor #64748b
  FontColor #f8fafc
  BorderColor #475569
}
skinparam rectangle<<Fulcio>>{
  BackgroundColor #64748b
  FontColor #f8fafc
  BorderColor #475569
}
skinparam rectangle<<SkillsignCliSkillTree>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
skinparam rectangle<<SkillsignCliPolicyEngine>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
skinparam rectangle<<SkillsignCliSidecarManager>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
skinparam rectangle<<SkillsignCliTufClient>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
skinparam rectangle<<SkillsignCliRekorClient>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
skinparam database<<SkillsignSkillFiles>>{
  BackgroundColor #3b82f6
  FontColor #eff6ff
  BorderColor #2563eb
}
skinparam rectangle<<Tuf>>{
  BackgroundColor #64748b
  FontColor #f8fafc
  BorderColor #475569
}
skinparam database<<SkillsignTufCache>>{
  BackgroundColor #3b82f6
  FontColor #eff6ff
  BorderColor #2563eb
}
skinparam rectangle<<Rekor>>{
  BackgroundColor #64748b
  FontColor #f8fafc
  BorderColor #475569
}
person "==Skill Author\\n\\nA developer or CI workflow that signs skills for distribution" <<SkillAuthor>> as SkillAuthor
person "==Skill Consumer\\n\\nA developer who installs and uses signed skills in Claude Code" <<SkillConsumer>> as SkillConsumer
rectangle "==Claude Code\\n\\nAnthropic CLI that loads and executes SKILL.md files as instructions. It asks SkillSign first only where the hook is configured" <<ClaudeCode>> as ClaudeCode
rectangle "SkillSign CLI" <<SkillsignCli>> as SkillsignCli {
  skinparam RectangleBorderColor<<SkillsignCli>> #3b82f6
  skinparam RectangleFontColor<<SkillsignCli>> #3b82f6
  skinparam RectangleBorderStyle<<SkillsignCli>> dashed

  rectangle "==Signing Engine\\n<size:10>[Python]</size>\\n\\npresentation/sign.py and domain/signing.py. The order of calls that signs a skill (Section 7.2.1) and the sidecar fields made from the answer." <<SkillsignCliSigningEngine>> as SkillsignCliSigningEngine
  rectangle "==Claude Code Hook\\n<size:10>[Python]</size>\\n\\npresentation/hook.py, domain/claude_code.py and infra/claude_code.py. Finds the skills that a hook event could mean, verifies each and blocks unless all pass (Section 9.4)." <<SkillsignCliHook>> as SkillsignCliHook
  rectangle "==Auth Handler\\n<size:10>[OIDC]</size>\\n\\ninfra/auth.py. Takes the ambient credential of a CI job if there is one, and otherwise opens a browser to sign in through Sigstore. No session is kept." <<SkillsignCliAuthHandler>> as SkillsignCliAuthHandler
  rectangle "==Sigstore Signer\\n<size:10>[sigstore SDK, ECDSA P-256]</size>\\n\\ninfra/signer.py. Has Fulcio certify an ephemeral key, signs the digest with it and logs it in Rekor version 1." <<SkillsignCliSigstoreSigner>> as SkillsignCliSigstoreSigner
  rectangle "==Manifest Reader\\n<size:10>[YAML 1.2]</size>\\n\\ndomain/manifest.py and infra/manifest.py. Reads skill_id and skill_version from skillsign.yaml at signing time (Section 7.3)." <<SkillsignCliManifestReader>> as SkillsignCliManifestReader
  rectangle "==Verification Engine\\n<size:10>[ECDSA P-256, X.509]</size>\\n\\npresentation/verify.py and domain/verify.py. Checks the files, signature, signed entry timestamp (SET), certificate chain, signer and issuer, skill_id owner and policy (Section 8.2). Verification needs a stated signer and issuer, or a policy." <<SkillsignCliVerificationEngine>> as SkillsignCliVerificationEngine
  rectangle "==Skill Tree and Digest\\n<size:10>[SHA-256, RFC 8785]</size>\\n\\ndomain/skill_tree.py, domain/digest.py and infra/skill_tree.py. Walks a skill directory without following links, hashes every file but the sidecar, and computes SHA-256 over "skillsign:v2", the canonical JSON of the file list, skill_id and skill_version. Validates skill_id and skill_version." <<SkillsignCliSkillTree>> as SkillsignCliSkillTree
  rectangle "==Policy Engine\\n<size:10>[YAML 1.2]</size>\\n\\ndomain/policy.py and infra/policy.py. Rules are read in order and the first match decides; the default is deny. A rule names signer with issuer, signer_org or, to deny, skill_id, and may narrow by signer_repo, signer_ref and max_age_days." <<SkillsignCliPolicyEngine>> as SkillsignCliPolicyEngine
  rectangle "==Sidecar Manager\\n<size:10>[YAML 1.2]</size>\\n\\ndomain/sidecar.py and infra/sidecar.py. Version 2 sidecars of at most 512 KiB, accepted only as sign writes them, and written atomically." <<SkillsignCliSidecarManager>> as SkillsignCliSidecarManager
  rectangle "==TUF Client\\n<size:10>[TUF, HTTPS]</size>\\n\\ninfra/tuf.py. Gets the Sigstore trust root, with the Fulcio certificates and Rekor keys. If it cannot be refreshed, verification fails. Cached data is used only with --offline." <<SkillsignCliTufClient>> as SkillsignCliTufClient
  rectangle "==Rekor Client\\n<size:10>[HTTPS, JSON]</size>\\n\\ninfra/rekor.py. Checks the signed entry timestamp against the Rekor keys, and in strict mode fetches the log entry by its index." <<SkillsignCliRekorClient>> as SkillsignCliRekorClient
}
rectangle "==GitHub Actions OIDC\\n\\nCI identity provider: GitHub Actions runtime issues OIDC tokens encoding the exact repo, workflow, and branch. Fulcio verifies these tokens and issues certificates with URI SANs (e.g., https://github.com/{org}/{repo}/.github/workflows/...). The signer cannot forge the token — only code running in the actual workflow receives it." <<Github>> as Github
rectangle "==Sigstore Dex (OAuth)\\n\\nInteractive identity provider: Sigstore-hosted Dex instance (oauth2.sigstore.dev/auth) that federates to other OAuth providers, GitHub among them. Fulcio issues certificates with email SANs (e.g., user@gmail.com) from its tokens. The email proves account ownership but says nothing about which repository or organisation the signer belongs to." <<SigstoreDex>> as SigstoreDex
rectangle "==Fulcio CA\\n\\nSigstore certificate authority that issues short-lived certificates binding a verified OIDC identity to an ephemeral public key" <<Fulcio>> as Fulcio
database "==Skill File Store\\n<size:10>[Local File System]</size>\\n\\nSkill directories with their skillsign.yaml manifests and .skillsign sidecars, and trust policy files" <<SkillsignSkillFiles>> as SkillsignSkillFiles
rectangle "==TUF Root\\n\\nThe Update Framework root of trust distributing Sigstore public keys" <<Tuf>> as Tuf
database "==TUF Root Cache\\n<size:10>[Local File System]</size>\\n\\nSigstore trust data that the sigstore library fetches and keeps. With --offline it is used unchecked" <<SkillsignTufCache>> as SkillsignTufCache
rectangle "==Rekor Transparency Log\\n\\nAppend-only, publicly auditable log recording signatures, certificates, and digests" <<Rekor>> as Rekor

SkillAuthor .[#8D8D8D,thickness=2].> SkillsignCliSigningEngine : <color:#8D8D8D>Signs skills via the CLI
SkillConsumer .[#8D8D8D,thickness=2].> SkillsignCliVerificationEngine : <color:#8D8D8D>Verifies skills via the CLI
ClaudeCode .[#8D8D8D,thickness=2].> SkillsignCliHook : <color:#8D8D8D>Sends a hook event before loading a skill
SkillsignCliSigningEngine .[#8D8D8D,thickness=2].> SkillsignCliAuthHandler : <color:#8D8D8D>Gets an OIDC identity token from
SkillsignCliSigningEngine .[#8D8D8D,thickness=2].> SkillsignCliSkillTree : <color:#8D8D8D>Gets the file list and digest from
SkillsignCliVerificationEngine .[#8D8D8D,thickness=2].> SkillsignCliSkillTree : <color:#8D8D8D>Reads the files and recomputes the digest with
SkillsignCliSigningEngine .[#8D8D8D,thickness=2].> SkillsignCliSigstoreSigner : <color:#8D8D8D>Has the digest signed and logged by
SkillsignCliSigningEngine .[#8D8D8D,thickness=2].> SkillsignCliManifestReader : <color:#8D8D8D>Gets skill_id and skill_version from
SkillsignCliVerificationEngine .[#8D8D8D,thickness=2].> SkillsignCliPolicyEngine : <color:#8D8D8D>Applies the policy with
SkillsignCliVerificationEngine .[#8D8D8D,thickness=2].> SkillsignCliSidecarManager : <color:#8D8D8D>Reads sidecar fields with
SkillsignCliVerificationEngine .[#8D8D8D,thickness=2].> SkillsignCliTufClient : <color:#8D8D8D>Gets the trust root from
SkillsignCliVerificationEngine .[#8D8D8D,thickness=2].> SkillsignCliRekorClient : <color:#8D8D8D>Checks the SET with, and queries in strict mode
SkillsignCliHook .[#8D8D8D,thickness=2].> SkillsignCliVerificationEngine : <color:#8D8D8D>Verifies each matching skill with
SkillsignCliAuthHandler .[#8D8D8D,thickness=2].> Github : <color:#8D8D8D>Gets the ambient OIDC token of a GitHub Actions job
SkillsignCliAuthHandler .[#8D8D8D,thickness=2].> SigstoreDex : <color:#8D8D8D>Opens a browser for OAuth sign-in via Dex
SkillsignCliSkillTree .[#8D8D8D,thickness=2].> SkillsignSkillFiles : <color:#8D8D8D>Reads skill directories
SkillsignCliSigstoreSigner .[#8D8D8D,thickness=2].> Fulcio : <color:#8D8D8D>Gets a short-lived X.509 certificate
SkillsignCliSigstoreSigner .[#8D8D8D,thickness=2].> Rekor : <color:#8D8D8D>Submits a hashedrekord/v0.0.1 entry
SkillsignCliPolicyEngine .[#8D8D8D,thickness=2].> SkillsignSkillFiles : <color:#8D8D8D>Reads the policy file that --policy names
SkillsignCliSidecarManager .[#8D8D8D,thickness=2].> SkillsignSkillFiles : <color:#8D8D8D>Reads and writes .skillsign sidecars
SkillsignCliManifestReader .[#8D8D8D,thickness=2].> SkillsignSkillFiles : <color:#8D8D8D>Reads skillsign.yaml
SkillsignCliTufClient .[#8D8D8D,thickness=2].> Tuf : <color:#8D8D8D>Refreshes TUF metadata
SkillsignCliTufClient .[#8D8D8D,thickness=2].> SkillsignTufCache : <color:#8D8D8D>Uses cached trust data through the sigstore library
SkillsignCliRekorClient .[#8D8D8D,thickness=2].> Rekor : <color:#8D8D8D>Fetches a log entry in strict mode
SkillsignCliHook .[#8D8D8D,thickness=2].> SkillsignSkillFiles : <color:#8D8D8D>Searches skill, command and workflow directories
@enduml
`;case`skillsignContainers`:return`@startuml
title "SkillSign Containers"
top to bottom direction

hide stereotype
skinparam ranksep 60
skinparam nodesep 30
skinparam {
  arrowFontSize 10
  defaultTextAlignment center
  wrapWidth 200
  maxMessageSize 100
  shadowing false
}

skinparam person<<SkillAuthor>>{
  BackgroundColor #A35829
  FontColor #FFE0C2
  BorderColor #7E451D
}
skinparam person<<SkillConsumer>>{
  BackgroundColor #A35829
  FontColor #FFE0C2
  BorderColor #7E451D
}
skinparam rectangle<<ClaudeCode>>{
  BackgroundColor #64748b
  FontColor #f8fafc
  BorderColor #475569
}
skinparam rectangle<<SkillsignCli>>{
  BackgroundColor #3b82f6
  FontColor #eff6ff
  BorderColor #2563eb
}
skinparam database<<SkillsignSkillFiles>>{
  BackgroundColor #3b82f6
  FontColor #eff6ff
  BorderColor #2563eb
}
skinparam database<<SkillsignTufCache>>{
  BackgroundColor #3b82f6
  FontColor #eff6ff
  BorderColor #2563eb
}
skinparam rectangle<<Github>>{
  BackgroundColor #64748b
  FontColor #f8fafc
  BorderColor #475569
}
skinparam rectangle<<SigstoreDex>>{
  BackgroundColor #64748b
  FontColor #f8fafc
  BorderColor #475569
}
skinparam rectangle<<Fulcio>>{
  BackgroundColor #64748b
  FontColor #f8fafc
  BorderColor #475569
}
skinparam rectangle<<Rekor>>{
  BackgroundColor #64748b
  FontColor #f8fafc
  BorderColor #475569
}
skinparam rectangle<<Tuf>>{
  BackgroundColor #64748b
  FontColor #f8fafc
  BorderColor #475569
}
person "==Skill Author\\n\\nA developer or CI workflow that signs skills for distribution" <<SkillAuthor>> as SkillAuthor
person "==Skill Consumer\\n\\nA developer who installs and uses signed skills in Claude Code" <<SkillConsumer>> as SkillConsumer
rectangle "==Claude Code\\n\\nAnthropic CLI that loads and executes SKILL.md files as instructions. It asks SkillSign first only where the hook is configured" <<ClaudeCode>> as ClaudeCode
rectangle "SkillSign" <<Skillsign>> as Skillsign {
  skinparam RectangleBorderColor<<Skillsign>> #0284c7
  skinparam RectangleFontColor<<Skillsign>> #0284c7
  skinparam RectangleBorderStyle<<Skillsign>> dashed

  rectangle "==SkillSign CLI\\n<size:10>[Python, Click]</size>\\n\\nCommand-line tool with sign, verify, inspect, unsign, auth login, auth status and hook claude-code commands (Section 9.1)" <<SkillsignCli>> as SkillsignCli
  database "==Skill File Store\\n<size:10>[Local File System]</size>\\n\\nSkill directories with their skillsign.yaml manifests and .skillsign sidecars, and trust policy files" <<SkillsignSkillFiles>> as SkillsignSkillFiles
  database "==TUF Root Cache\\n<size:10>[Local File System]</size>\\n\\nSigstore trust data that the sigstore library fetches and keeps. With --offline it is used unchecked" <<SkillsignTufCache>> as SkillsignTufCache
}
rectangle "==GitHub Actions OIDC\\n\\nCI identity provider: GitHub Actions runtime issues OIDC tokens encoding the exact repo, workflow, and branch. Fulcio verifies these tokens and issues certificates with URI SANs (e.g., https://github.com/{org}/{repo}/.github/workflows/...). The signer cannot forge the token — only code running in the actual workflow receives it." <<Github>> as Github
rectangle "==Sigstore Dex (OAuth)\\n\\nInteractive identity provider: Sigstore-hosted Dex instance (oauth2.sigstore.dev/auth) that federates to other OAuth providers, GitHub among them. Fulcio issues certificates with email SANs (e.g., user@gmail.com) from its tokens. The email proves account ownership but says nothing about which repository or organisation the signer belongs to." <<SigstoreDex>> as SigstoreDex
rectangle "==Fulcio CA\\n\\nSigstore certificate authority that issues short-lived certificates binding a verified OIDC identity to an ephemeral public key" <<Fulcio>> as Fulcio
rectangle "==Rekor Transparency Log\\n\\nAppend-only, publicly auditable log recording signatures, certificates, and digests" <<Rekor>> as Rekor
rectangle "==TUF Root\\n\\nThe Update Framework root of trust distributing Sigstore public keys" <<Tuf>> as Tuf

SkillsignCli .[#8D8D8D,thickness=2].> SkillsignSkillFiles : <color:#8D8D8D>Reads skills, manifests and policies, and writes sidecars
SkillsignCli .[#8D8D8D,thickness=2].> SkillsignTufCache : <color:#8D8D8D>Reads and writes cached TUF metadata
SkillAuthor .[#8D8D8D,thickness=2].> SkillsignCli : <color:#8D8D8D>Signs SKILL.md files via CLI
SkillConsumer .[#8D8D8D,thickness=2].> SkillsignCli : <color:#8D8D8D>Verifies skill signatures via CLI
ClaudeCode .[#8D8D8D,thickness=2].> SkillsignCli : <color:#8D8D8D>Runs the hook before loading a skill, when configured
SkillsignCli .[#8D8D8D,thickness=2].> Github : <color:#8D8D8D>Authenticates CI workflows via OIDC/HTTPS
SkillsignCli .[#8D8D8D,thickness=2].> SigstoreDex : <color:#8D8D8D>Authenticates developers via browser-based OAuth/HTTPS
SkillsignCli .[#8D8D8D,thickness=2].> Fulcio : <color:#8D8D8D>Obtains short-lived signing certificates via HTTPS
SkillsignCli .[#8D8D8D,thickness=2].> Rekor : <color:#8D8D8D>Submits and queries transparency log entries via HTTPS
SkillsignCli .[#8D8D8D,thickness=2].> Tuf : <color:#8D8D8D>Fetches TUF root metadata via HTTPS
@enduml
`;case`index`:return`@startuml
title "System Context"
top to bottom direction

hide stereotype
skinparam ranksep 60
skinparam nodesep 30
skinparam {
  arrowFontSize 10
  defaultTextAlignment center
  wrapWidth 200
  maxMessageSize 100
  shadowing false
}

skinparam person<<SkillAuthor>>{
  BackgroundColor #A35829
  FontColor #FFE0C2
  BorderColor #7E451D
}
skinparam person<<SkillConsumer>>{
  BackgroundColor #A35829
  FontColor #FFE0C2
  BorderColor #7E451D
}
skinparam rectangle<<ClaudeCode>>{
  BackgroundColor #64748b
  FontColor #f8fafc
  BorderColor #475569
}
skinparam rectangle<<Skillsign>>{
  BackgroundColor #0284c7
  FontColor #f0f9ff
  BorderColor #0369a1
}
skinparam rectangle<<Github>>{
  BackgroundColor #64748b
  FontColor #f8fafc
  BorderColor #475569
}
skinparam rectangle<<SigstoreDex>>{
  BackgroundColor #64748b
  FontColor #f8fafc
  BorderColor #475569
}
skinparam rectangle<<Fulcio>>{
  BackgroundColor #64748b
  FontColor #f8fafc
  BorderColor #475569
}
skinparam rectangle<<Rekor>>{
  BackgroundColor #64748b
  FontColor #f8fafc
  BorderColor #475569
}
skinparam rectangle<<Tuf>>{
  BackgroundColor #64748b
  FontColor #f8fafc
  BorderColor #475569
}
person "==Skill Author\\n\\nA developer or CI workflow that signs skills for distribution" <<SkillAuthor>> as SkillAuthor
person "==Skill Consumer\\n\\nA developer who installs and uses signed skills in Claude Code" <<SkillConsumer>> as SkillConsumer
rectangle "==Claude Code\\n\\nAnthropic CLI that loads and executes SKILL.md files as instructions. It asks SkillSign first only where the hook is configured" <<ClaudeCode>> as ClaudeCode
rectangle "==SkillSign\\n\\nCryptographic signing and verification system for Claude Code SKILL.md files using Sigstore keyless signing" <<Skillsign>> as Skillsign
rectangle "==GitHub Actions OIDC\\n\\nCI identity provider: GitHub Actions runtime issues OIDC tokens encoding the exact repo, workflow, and branch. Fulcio verifies these tokens and issues certificates with URI SANs (e.g., https://github.com/{org}/{repo}/.github/workflows/...). The signer cannot forge the token — only code running in the actual workflow receives it." <<Github>> as Github
rectangle "==Sigstore Dex (OAuth)\\n\\nInteractive identity provider: Sigstore-hosted Dex instance (oauth2.sigstore.dev/auth) that federates to other OAuth providers, GitHub among them. Fulcio issues certificates with email SANs (e.g., user@gmail.com) from its tokens. The email proves account ownership but says nothing about which repository or organisation the signer belongs to." <<SigstoreDex>> as SigstoreDex
rectangle "==Fulcio CA\\n\\nSigstore certificate authority that issues short-lived certificates binding a verified OIDC identity to an ephemeral public key" <<Fulcio>> as Fulcio
rectangle "==Rekor Transparency Log\\n\\nAppend-only, publicly auditable log recording signatures, certificates, and digests" <<Rekor>> as Rekor
rectangle "==TUF Root\\n\\nThe Update Framework root of trust distributing Sigstore public keys" <<Tuf>> as Tuf

SkillAuthor .[#8D8D8D,thickness=2].> Skillsign : <color:#8D8D8D>Signs skill files for distribution
SkillConsumer .[#8D8D8D,thickness=2].> Skillsign : <color:#8D8D8D>Verifies skill file authenticity
ClaudeCode .[#8D8D8D,thickness=2].> Skillsign : <color:#8D8D8D>Asks whether a skill may load, when the hook is configured
Skillsign .[#8D8D8D,thickness=2].> Github : <color:#8D8D8D>Authenticates CI workflows via OIDC tokens
Skillsign .[#8D8D8D,thickness=2].> SigstoreDex : <color:#8D8D8D>Authenticates developers via browser-based OAuth
Skillsign .[#8D8D8D,thickness=2].> Fulcio : <color:#8D8D8D>Obtains signing certificates
Skillsign .[#8D8D8D,thickness=2].> Rekor : <color:#8D8D8D>Records and queries signed artifacts
Skillsign .[#8D8D8D,thickness=2].> Tuf : <color:#8D8D8D>Retrieves trusted signing keys
@enduml
`;case`errorInvalidManifest`:return`@startuml
title "Invalid Manifest"
left to right direction

hide stereotype
skinparam ranksep 60
skinparam nodesep 30
skinparam {
  arrowFontSize 10
  defaultTextAlignment center
  wrapWidth 200
  maxMessageSize 100
  shadowing false
}

skinparam person<<SkillAuthor>>{
  BackgroundColor #A35829
  FontColor #FFE0C2
  BorderColor #7E451D
}
skinparam rectangle<<SkillsignCliSigningEngine>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
skinparam rectangle<<SkillsignCliSkillTree>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
skinparam rectangle<<SkillsignCliManifestReader>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
skinparam database<<SkillsignSkillFiles>>{
  BackgroundColor #3b82f6
  FontColor #eff6ff
  BorderColor #2563eb
}
person "==Skill Author\\n\\nA developer or CI workflow that signs skills for distribution" <<SkillAuthor>> as SkillAuthor
rectangle "==Signing Engine\\n<size:10>[Python]</size>\\n\\npresentation/sign.py and domain/signing.py. The order of calls that signs a skill (Section 7.2.1) and the sidecar fields made from the answer." <<SkillsignCliSigningEngine>> as SkillsignCliSigningEngine
rectangle "==Skill Tree and Digest\\n<size:10>[SHA-256, RFC 8785]</size>\\n\\ndomain/skill_tree.py, domain/digest.py and infra/skill_tree.py. Walks a skill directory without following links, hashes every file but the sidecar, and computes SHA-256 over "skillsign:v2", the canonical JSON of the file list, skill_id and skill_version. Validates skill_id and skill_version." <<SkillsignCliSkillTree>> as SkillsignCliSkillTree
rectangle "==Manifest Reader\\n<size:10>[YAML 1.2]</size>\\n\\ndomain/manifest.py and infra/manifest.py. Reads skill_id and skill_version from skillsign.yaml at signing time (Section 7.3)." <<SkillsignCliManifestReader>> as SkillsignCliManifestReader
database "==Skill File Store\\n<size:10>[Local File System]</size>\\n\\nSkill directories with their skillsign.yaml manifests and .skillsign sidecars, and trust policy files" <<SkillsignSkillFiles>> as SkillsignSkillFiles

SkillAuthor .[#8D8D8D,thickness=2].> SkillsignCliSigningEngine : <color:#8D8D8D>Runs: skillsign sign ./SKILL.md
SkillsignCliSigningEngine .[#8D8D8D,thickness=2].> SkillsignCliSkillTree : <color:#8D8D8D>Reads and hashes the files
SkillsignCliSigningEngine .[#8D8D8D,thickness=2].> SkillsignCliManifestReader : <color:#8D8D8D>Reads and validates the manifest
SkillsignCliManifestReader .[#8D8D8D,thickness=2].> SkillsignSkillFiles : <color:#8D8D8D>Reads skillsign.yaml, which fails
SkillsignCliSigningEngine .[#8D8D8D,thickness=2].> SkillAuthor : <color:#8D8D8D>CLI error, exit code 10
@enduml
`;case`errorInvalidSkillFile`:return`@startuml
title "Refused Skill"
left to right direction

hide stereotype
skinparam ranksep 60
skinparam nodesep 30
skinparam {
  arrowFontSize 10
  defaultTextAlignment center
  wrapWidth 200
  maxMessageSize 100
  shadowing false
}

skinparam person<<SkillAuthor>>{
  BackgroundColor #A35829
  FontColor #FFE0C2
  BorderColor #7E451D
}
skinparam rectangle<<SkillsignCliSigningEngine>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
skinparam rectangle<<SkillsignCliSkillTree>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
skinparam database<<SkillsignSkillFiles>>{
  BackgroundColor #3b82f6
  FontColor #eff6ff
  BorderColor #2563eb
}
person "==Skill Author\\n\\nA developer or CI workflow that signs skills for distribution" <<SkillAuthor>> as SkillAuthor
rectangle "==Signing Engine\\n<size:10>[Python]</size>\\n\\npresentation/sign.py and domain/signing.py. The order of calls that signs a skill (Section 7.2.1) and the sidecar fields made from the answer." <<SkillsignCliSigningEngine>> as SkillsignCliSigningEngine
rectangle "==Skill Tree and Digest\\n<size:10>[SHA-256, RFC 8785]</size>\\n\\ndomain/skill_tree.py, domain/digest.py and infra/skill_tree.py. Walks a skill directory without following links, hashes every file but the sidecar, and computes SHA-256 over "skillsign:v2", the canonical JSON of the file list, skill_id and skill_version. Validates skill_id and skill_version." <<SkillsignCliSkillTree>> as SkillsignCliSkillTree
database "==Skill File Store\\n<size:10>[Local File System]</size>\\n\\nSkill directories with their skillsign.yaml manifests and .skillsign sidecars, and trust policy files" <<SkillsignSkillFiles>> as SkillsignSkillFiles

SkillAuthor .[#8D8D8D,thickness=2].> SkillsignCliSigningEngine : <color:#8D8D8D>Runs: skillsign sign ./SKILL.md
SkillsignCliSigningEngine .[#8D8D8D,thickness=2].> SkillsignCliSkillTree : <color:#8D8D8D>Reads and hashes the files
SkillsignCliSkillTree .[#8D8D8D,thickness=2].> SkillsignSkillFiles : <color:#8D8D8D>Walks the skill directory
SkillsignCliSigningEngine .[#8D8D8D,thickness=2].> SkillAuthor : <color:#8D8D8D>CLI error, exit code 10
@enduml
`;case`errorSidecarExists`:return`@startuml
title "Sidecar Already Exists"
left to right direction

hide stereotype
skinparam ranksep 60
skinparam nodesep 30
skinparam {
  arrowFontSize 10
  defaultTextAlignment center
  wrapWidth 200
  maxMessageSize 100
  shadowing false
}

skinparam person<<SkillAuthor>>{
  BackgroundColor #A35829
  FontColor #FFE0C2
  BorderColor #7E451D
}
skinparam rectangle<<SkillsignCliSigningEngine>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
skinparam rectangle<<SkillsignCliSkillTree>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
skinparam rectangle<<SkillsignCliManifestReader>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
skinparam rectangle<<SkillsignCliSidecarManager>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
person "==Skill Author\\n\\nA developer or CI workflow that signs skills for distribution" <<SkillAuthor>> as SkillAuthor
rectangle "==Signing Engine\\n<size:10>[Python]</size>\\n\\npresentation/sign.py and domain/signing.py. The order of calls that signs a skill (Section 7.2.1) and the sidecar fields made from the answer." <<SkillsignCliSigningEngine>> as SkillsignCliSigningEngine
rectangle "==Skill Tree and Digest\\n<size:10>[SHA-256, RFC 8785]</size>\\n\\ndomain/skill_tree.py, domain/digest.py and infra/skill_tree.py. Walks a skill directory without following links, hashes every file but the sidecar, and computes SHA-256 over "skillsign:v2", the canonical JSON of the file list, skill_id and skill_version. Validates skill_id and skill_version." <<SkillsignCliSkillTree>> as SkillsignCliSkillTree
rectangle "==Manifest Reader\\n<size:10>[YAML 1.2]</size>\\n\\ndomain/manifest.py and infra/manifest.py. Reads skill_id and skill_version from skillsign.yaml at signing time (Section 7.3)." <<SkillsignCliManifestReader>> as SkillsignCliManifestReader
rectangle "==Sidecar Manager\\n<size:10>[YAML 1.2]</size>\\n\\ndomain/sidecar.py and infra/sidecar.py. Version 2 sidecars of at most 512 KiB, accepted only as sign writes them, and written atomically." <<SkillsignCliSidecarManager>> as SkillsignCliSidecarManager

SkillAuthor .[#8D8D8D,thickness=2].> SkillsignCliSigningEngine : <color:#8D8D8D>Runs: skillsign sign ./SKILL.md
SkillsignCliSigningEngine .[#8D8D8D,thickness=2].> SkillsignCliSkillTree : <color:#8D8D8D>Reads and hashes the files
SkillsignCliSigningEngine .[#8D8D8D,thickness=2].> SkillsignCliManifestReader : <color:#8D8D8D>Reads and validates the manifest
SkillsignCliSigningEngine .[#8D8D8D,thickness=2].> SkillsignCliSidecarManager : <color:#8D8D8D>Looks for a sidecar
SkillsignCliSigningEngine .[#8D8D8D,thickness=2].> SkillAuthor : <color:#8D8D8D>CLI error, exit code 10
@enduml
`;case`errorSigningInfra`:return`@startuml
title "Signing Infrastructure Failure"
left to right direction

hide stereotype
skinparam ranksep 60
skinparam nodesep 30
skinparam {
  arrowFontSize 10
  defaultTextAlignment center
  wrapWidth 200
  maxMessageSize 100
  shadowing false
}

skinparam person<<SkillAuthor>>{
  BackgroundColor #A35829
  FontColor #FFE0C2
  BorderColor #7E451D
}
skinparam rectangle<<SkillsignCliSigningEngine>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
skinparam rectangle<<SkillsignCliAuthHandler>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
skinparam rectangle<<SigstoreDex>>{
  BackgroundColor #64748b
  FontColor #f8fafc
  BorderColor #475569
}
skinparam rectangle<<SkillsignCliSigstoreSigner>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
skinparam rectangle<<Fulcio>>{
  BackgroundColor #64748b
  FontColor #f8fafc
  BorderColor #475569
}
skinparam rectangle<<Rekor>>{
  BackgroundColor #64748b
  FontColor #f8fafc
  BorderColor #475569
}
person "==Skill Author\\n\\nA developer or CI workflow that signs skills for distribution" <<SkillAuthor>> as SkillAuthor
rectangle "==Signing Engine\\n<size:10>[Python]</size>\\n\\npresentation/sign.py and domain/signing.py. The order of calls that signs a skill (Section 7.2.1) and the sidecar fields made from the answer." <<SkillsignCliSigningEngine>> as SkillsignCliSigningEngine
rectangle "==Auth Handler\\n<size:10>[OIDC]</size>\\n\\ninfra/auth.py. Takes the ambient credential of a CI job if there is one, and otherwise opens a browser to sign in through Sigstore. No session is kept." <<SkillsignCliAuthHandler>> as SkillsignCliAuthHandler
rectangle "==Sigstore Dex (OAuth)\\n\\nInteractive identity provider: Sigstore-hosted Dex instance (oauth2.sigstore.dev/auth) that federates to other OAuth providers, GitHub among them. Fulcio issues certificates with email SANs (e.g., user@gmail.com) from its tokens. The email proves account ownership but says nothing about which repository or organisation the signer belongs to." <<SigstoreDex>> as SigstoreDex
rectangle "==Sigstore Signer\\n<size:10>[sigstore SDK, ECDSA P-256]</size>\\n\\ninfra/signer.py. Has Fulcio certify an ephemeral key, signs the digest with it and logs it in Rekor version 1." <<SkillsignCliSigstoreSigner>> as SkillsignCliSigstoreSigner
rectangle "==Fulcio CA\\n\\nSigstore certificate authority that issues short-lived certificates binding a verified OIDC identity to an ephemeral public key" <<Fulcio>> as Fulcio
rectangle "==Rekor Transparency Log\\n\\nAppend-only, publicly auditable log recording signatures, certificates, and digests" <<Rekor>> as Rekor

SkillAuthor .[#8D8D8D,thickness=2].> SkillsignCliSigningEngine : <color:#8D8D8D>Runs: skillsign sign ./SKILL.md
SkillsignCliSigningEngine .[#8D8D8D,thickness=2].> SkillsignCliAuthHandler : <color:#8D8D8D>Requests an identity token
SkillsignCliAuthHandler .[#8D8D8D,thickness=2].> SigstoreDex : <color:#8D8D8D>Sign-in may fail
SkillsignCliSigningEngine .[#8D8D8D,thickness=2].> SkillsignCliSigstoreSigner : <color:#8D8D8D>Has the digest signed and logged
SkillsignCliSigstoreSigner .[#8D8D8D,thickness=2].> Fulcio : <color:#8D8D8D>Certificate issuance may fail
SkillsignCliSigstoreSigner .[#8D8D8D,thickness=2].> Rekor : <color:#8D8D8D>The log entry may fail
SkillsignCliSigningEngine .[#8D8D8D,thickness=2].> SkillAuthor : <color:#8D8D8D>CLI error, exit code 10
@enduml
`;case`signingFlow`:return`@startuml
title "Signing"
left to right direction

hide stereotype
skinparam ranksep 60
skinparam nodesep 30
skinparam {
  arrowFontSize 10
  defaultTextAlignment center
  wrapWidth 200
  maxMessageSize 100
  shadowing false
}

skinparam person<<SkillAuthor>>{
  BackgroundColor #A35829
  FontColor #FFE0C2
  BorderColor #7E451D
}
skinparam rectangle<<SkillsignCliSigningEngine>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
skinparam rectangle<<SkillsignCliSkillTree>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
skinparam database<<SkillsignSkillFiles>>{
  BackgroundColor #3b82f6
  FontColor #eff6ff
  BorderColor #2563eb
}
skinparam rectangle<<SkillsignCliManifestReader>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
skinparam rectangle<<SkillsignCliSidecarManager>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
skinparam rectangle<<SkillsignCliAuthHandler>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
skinparam rectangle<<Github>>{
  BackgroundColor #64748b
  FontColor #f8fafc
  BorderColor #475569
}
skinparam rectangle<<SigstoreDex>>{
  BackgroundColor #64748b
  FontColor #f8fafc
  BorderColor #475569
}
skinparam rectangle<<SkillsignCliSigstoreSigner>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
skinparam rectangle<<Fulcio>>{
  BackgroundColor #64748b
  FontColor #f8fafc
  BorderColor #475569
}
skinparam rectangle<<Rekor>>{
  BackgroundColor #64748b
  FontColor #f8fafc
  BorderColor #475569
}
person "==Skill Author\\n\\nA developer or CI workflow that signs skills for distribution" <<SkillAuthor>> as SkillAuthor
rectangle "==Signing Engine\\n<size:10>[Python]</size>\\n\\npresentation/sign.py and domain/signing.py. The order of calls that signs a skill (Section 7.2.1) and the sidecar fields made from the answer." <<SkillsignCliSigningEngine>> as SkillsignCliSigningEngine
rectangle "==Skill Tree and Digest\\n<size:10>[SHA-256, RFC 8785]</size>\\n\\ndomain/skill_tree.py, domain/digest.py and infra/skill_tree.py. Walks a skill directory without following links, hashes every file but the sidecar, and computes SHA-256 over "skillsign:v2", the canonical JSON of the file list, skill_id and skill_version. Validates skill_id and skill_version." <<SkillsignCliSkillTree>> as SkillsignCliSkillTree
database "==Skill File Store\\n<size:10>[Local File System]</size>\\n\\nSkill directories with their skillsign.yaml manifests and .skillsign sidecars, and trust policy files" <<SkillsignSkillFiles>> as SkillsignSkillFiles
rectangle "==Manifest Reader\\n<size:10>[YAML 1.2]</size>\\n\\ndomain/manifest.py and infra/manifest.py. Reads skill_id and skill_version from skillsign.yaml at signing time (Section 7.3)." <<SkillsignCliManifestReader>> as SkillsignCliManifestReader
rectangle "==Sidecar Manager\\n<size:10>[YAML 1.2]</size>\\n\\ndomain/sidecar.py and infra/sidecar.py. Version 2 sidecars of at most 512 KiB, accepted only as sign writes them, and written atomically." <<SkillsignCliSidecarManager>> as SkillsignCliSidecarManager
rectangle "==Auth Handler\\n<size:10>[OIDC]</size>\\n\\ninfra/auth.py. Takes the ambient credential of a CI job if there is one, and otherwise opens a browser to sign in through Sigstore. No session is kept." <<SkillsignCliAuthHandler>> as SkillsignCliAuthHandler
rectangle "==GitHub Actions OIDC\\n\\nCI identity provider: GitHub Actions runtime issues OIDC tokens encoding the exact repo, workflow, and branch. Fulcio verifies these tokens and issues certificates with URI SANs (e.g., https://github.com/{org}/{repo}/.github/workflows/...). The signer cannot forge the token — only code running in the actual workflow receives it." <<Github>> as Github
rectangle "==Sigstore Dex (OAuth)\\n\\nInteractive identity provider: Sigstore-hosted Dex instance (oauth2.sigstore.dev/auth) that federates to other OAuth providers, GitHub among them. Fulcio issues certificates with email SANs (e.g., user@gmail.com) from its tokens. The email proves account ownership but says nothing about which repository or organisation the signer belongs to." <<SigstoreDex>> as SigstoreDex
rectangle "==Sigstore Signer\\n<size:10>[sigstore SDK, ECDSA P-256]</size>\\n\\ninfra/signer.py. Has Fulcio certify an ephemeral key, signs the digest with it and logs it in Rekor version 1." <<SkillsignCliSigstoreSigner>> as SkillsignCliSigstoreSigner
rectangle "==Fulcio CA\\n\\nSigstore certificate authority that issues short-lived certificates binding a verified OIDC identity to an ephemeral public key" <<Fulcio>> as Fulcio
rectangle "==Rekor Transparency Log\\n\\nAppend-only, publicly auditable log recording signatures, certificates, and digests" <<Rekor>> as Rekor

SkillAuthor .[#8D8D8D,thickness=2].> SkillsignCliSigningEngine : <color:#8D8D8D>Runs: skillsign sign ./SKILL.md
SkillsignCliSigningEngine .[#8D8D8D,thickness=2].> SkillsignCliSkillTree : <color:#8D8D8D>Reads and hashes every file of the skill (steps 1-2)
SkillsignCliSkillTree .[#8D8D8D,thickness=2].> SkillsignSkillFiles : <color:#8D8D8D>Reads the skill directory
SkillsignCliSigningEngine .[#8D8D8D,thickness=2].> SkillsignCliManifestReader : <color:#8D8D8D>Reads skill_id and skill_version (step 3)
SkillsignCliManifestReader .[#8D8D8D,thickness=2].> SkillsignSkillFiles : <color:#8D8D8D>Reads skillsign.yaml
SkillsignCliSigningEngine .[#8D8D8D,thickness=2].> SkillsignCliSidecarManager : <color:#8D8D8D>Refuses to replace a sidecar without --force (step 4)
SkillsignCliSigningEngine .[#8D8D8D,thickness=2].> SkillsignCliSkillTree : <color:#8D8D8D>Computes the digest (step 5)
SkillsignCliSigningEngine .[#8D8D8D,thickness=2].> SkillsignCliAuthHandler : <color:#8D8D8D>Requests an identity token (step 6)
SkillsignCliAuthHandler .[#8D8D8D,thickness=2].> Github : <color:#8D8D8D>CI: ambient OIDC token from GitHub Actions
SkillsignCliAuthHandler .[#8D8D8D,thickness=2].> SigstoreDex : <color:#8D8D8D>Otherwise: browser sign-in through Sigstore Dex
SkillsignCliSigningEngine .[#8D8D8D,thickness=2].> SkillsignCliSigstoreSigner : <color:#8D8D8D>Has the digest signed and logged (steps 7-9)
SkillsignCliSigstoreSigner .[#8D8D8D,thickness=2].> Fulcio : <color:#8D8D8D>Gets a short-lived certificate for an ephemeral key
SkillsignCliSigstoreSigner .[#8D8D8D,thickness=2].> Rekor : <color:#8D8D8D>Logs the signature in Rekor version 1
SkillsignCliSigningEngine .[#8D8D8D,thickness=2].> SkillsignCliSidecarManager : <color:#8D8D8D>Assembles the sidecar fields (step 10)
SkillsignCliSidecarManager .[#8D8D8D,thickness=2].> SkillsignSkillFiles : <color:#8D8D8D>Writes SKILL.md.skillsign atomically (step 11)
SkillsignCliSigningEngine .[#8D8D8D,thickness=2].> SkillAuthor : <color:#8D8D8D>Signed, exit code 0
@enduml
`;case`errorIdentityMismatch`:return`@startuml
title "IDENTITY_MISMATCH"
left to right direction

hide stereotype
skinparam ranksep 60
skinparam nodesep 30
skinparam {
  arrowFontSize 10
  defaultTextAlignment center
  wrapWidth 200
  maxMessageSize 100
  shadowing false
}

skinparam person<<SkillConsumer>>{
  BackgroundColor #A35829
  FontColor #FFE0C2
  BorderColor #7E451D
}
skinparam rectangle<<SkillsignCliVerificationEngine>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
skinparam rectangle<<SkillsignCliSidecarManager>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
skinparam database<<SkillsignSkillFiles>>{
  BackgroundColor #3b82f6
  FontColor #eff6ff
  BorderColor #2563eb
}
skinparam rectangle<<SkillsignCliSkillTree>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
person "==Skill Consumer\\n\\nA developer who installs and uses signed skills in Claude Code" <<SkillConsumer>> as SkillConsumer
rectangle "==Verification Engine\\n<size:10>[ECDSA P-256, X.509]</size>\\n\\npresentation/verify.py and domain/verify.py. Checks the files, signature, signed entry timestamp (SET), certificate chain, signer and issuer, skill_id owner and policy (Section 8.2). Verification needs a stated signer and issuer, or a policy." <<SkillsignCliVerificationEngine>> as SkillsignCliVerificationEngine
rectangle "==Sidecar Manager\\n<size:10>[YAML 1.2]</size>\\n\\ndomain/sidecar.py and infra/sidecar.py. Version 2 sidecars of at most 512 KiB, accepted only as sign writes them, and written atomically." <<SkillsignCliSidecarManager>> as SkillsignCliSidecarManager
database "==Skill File Store\\n<size:10>[Local File System]</size>\\n\\nSkill directories with their skillsign.yaml manifests and .skillsign sidecars, and trust policy files" <<SkillsignSkillFiles>> as SkillsignSkillFiles
rectangle "==Skill Tree and Digest\\n<size:10>[SHA-256, RFC 8785]</size>\\n\\ndomain/skill_tree.py, domain/digest.py and infra/skill_tree.py. Walks a skill directory without following links, hashes every file but the sidecar, and computes SHA-256 over "skillsign:v2", the canonical JSON of the file list, skill_id and skill_version. Validates skill_id and skill_version." <<SkillsignCliSkillTree>> as SkillsignCliSkillTree

SkillConsumer .[#8D8D8D,thickness=2].> SkillsignCliVerificationEngine : <color:#8D8D8D>Runs: skillsign verify --signer you@example.com --signer-issuer https://github.com/login/oauth ./SKILL.md
SkillsignCliVerificationEngine .[#8D8D8D,thickness=2].> SkillsignCliSidecarManager : <color:#8D8D8D>Reads and parses the sidecar
SkillsignCliSidecarManager .[#8D8D8D,thickness=2].> SkillsignSkillFiles : <color:#8D8D8D>Reads SKILL.md.skillsign
SkillsignCliVerificationEngine .[#8D8D8D,thickness=2].> SkillsignCliSkillTree : <color:#8D8D8D>Reads and hashes the files
SkillsignCliSkillTree .[#8D8D8D,thickness=2].> SkillsignSkillFiles : <color:#8D8D8D>Reads the skill directory
SkillsignCliVerificationEngine .[#8D8D8D,thickness=2].> SkillsignCliVerificationEngine : <color:#8D8D8D>Compares the certificate with the signer (step 9)
SkillsignCliVerificationEngine .[#8D8D8D,thickness=2].> SkillConsumer : <color:#8D8D8D>IDENTITY_MISMATCH, exit code 1
@enduml
`;case`errorInvalidCert`:return`@startuml
title "INVALID_CERT"
left to right direction

hide stereotype
skinparam ranksep 60
skinparam nodesep 30
skinparam {
  arrowFontSize 10
  defaultTextAlignment center
  wrapWidth 200
  maxMessageSize 100
  shadowing false
}

skinparam person<<SkillConsumer>>{
  BackgroundColor #A35829
  FontColor #FFE0C2
  BorderColor #7E451D
}
skinparam rectangle<<SkillsignCliVerificationEngine>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
skinparam rectangle<<SkillsignCliSidecarManager>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
skinparam database<<SkillsignSkillFiles>>{
  BackgroundColor #3b82f6
  FontColor #eff6ff
  BorderColor #2563eb
}
skinparam rectangle<<SkillsignCliSkillTree>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
skinparam rectangle<<SkillsignCliTufClient>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
skinparam rectangle<<SkillsignCliRekorClient>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
person "==Skill Consumer\\n\\nA developer who installs and uses signed skills in Claude Code" <<SkillConsumer>> as SkillConsumer
rectangle "==Verification Engine\\n<size:10>[ECDSA P-256, X.509]</size>\\n\\npresentation/verify.py and domain/verify.py. Checks the files, signature, signed entry timestamp (SET), certificate chain, signer and issuer, skill_id owner and policy (Section 8.2). Verification needs a stated signer and issuer, or a policy." <<SkillsignCliVerificationEngine>> as SkillsignCliVerificationEngine
rectangle "==Sidecar Manager\\n<size:10>[YAML 1.2]</size>\\n\\ndomain/sidecar.py and infra/sidecar.py. Version 2 sidecars of at most 512 KiB, accepted only as sign writes them, and written atomically." <<SkillsignCliSidecarManager>> as SkillsignCliSidecarManager
database "==Skill File Store\\n<size:10>[Local File System]</size>\\n\\nSkill directories with their skillsign.yaml manifests and .skillsign sidecars, and trust policy files" <<SkillsignSkillFiles>> as SkillsignSkillFiles
rectangle "==Skill Tree and Digest\\n<size:10>[SHA-256, RFC 8785]</size>\\n\\ndomain/skill_tree.py, domain/digest.py and infra/skill_tree.py. Walks a skill directory without following links, hashes every file but the sidecar, and computes SHA-256 over "skillsign:v2", the canonical JSON of the file list, skill_id and skill_version. Validates skill_id and skill_version." <<SkillsignCliSkillTree>> as SkillsignCliSkillTree
rectangle "==TUF Client\\n<size:10>[TUF, HTTPS]</size>\\n\\ninfra/tuf.py. Gets the Sigstore trust root, with the Fulcio certificates and Rekor keys. If it cannot be refreshed, verification fails. Cached data is used only with --offline." <<SkillsignCliTufClient>> as SkillsignCliTufClient
rectangle "==Rekor Client\\n<size:10>[HTTPS, JSON]</size>\\n\\ninfra/rekor.py. Checks the signed entry timestamp against the Rekor keys, and in strict mode fetches the log entry by its index." <<SkillsignCliRekorClient>> as SkillsignCliRekorClient

SkillConsumer .[#8D8D8D,thickness=2].> SkillsignCliVerificationEngine : <color:#8D8D8D>Runs: skillsign verify --signer you@example.com --signer-issuer https://github.com/login/oauth ./SKILL.md
SkillsignCliVerificationEngine .[#8D8D8D,thickness=2].> SkillsignCliSidecarManager : <color:#8D8D8D>Reads and parses the sidecar
SkillsignCliSidecarManager .[#8D8D8D,thickness=2].> SkillsignSkillFiles : <color:#8D8D8D>Reads SKILL.md.skillsign
SkillsignCliVerificationEngine .[#8D8D8D,thickness=2].> SkillsignCliSkillTree : <color:#8D8D8D>Reads and hashes the files
SkillsignCliSkillTree .[#8D8D8D,thickness=2].> SkillsignSkillFiles : <color:#8D8D8D>Reads the skill directory
SkillsignCliVerificationEngine .[#8D8D8D,thickness=2].> SkillsignCliTufClient : <color:#8D8D8D>Gets the Sigstore trust root
SkillsignCliVerificationEngine .[#8D8D8D,thickness=2].> SkillsignCliRekorClient : <color:#8D8D8D>Checks the signed entry timestamp
SkillsignCliVerificationEngine .[#8D8D8D,thickness=2].> SkillConsumer : <color:#8D8D8D>INVALID_CERT, exit code 1
@enduml
`;case`errorMalformedSidecar`:return`@startuml
title "MALFORMED_SIDECAR"
left to right direction

hide stereotype
skinparam ranksep 60
skinparam nodesep 30
skinparam {
  arrowFontSize 10
  defaultTextAlignment center
  wrapWidth 200
  maxMessageSize 100
  shadowing false
}

skinparam person<<SkillConsumer>>{
  BackgroundColor #A35829
  FontColor #FFE0C2
  BorderColor #7E451D
}
skinparam rectangle<<SkillsignCliVerificationEngine>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
skinparam rectangle<<SkillsignCliSidecarManager>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
skinparam database<<SkillsignSkillFiles>>{
  BackgroundColor #3b82f6
  FontColor #eff6ff
  BorderColor #2563eb
}
person "==Skill Consumer\\n\\nA developer who installs and uses signed skills in Claude Code" <<SkillConsumer>> as SkillConsumer
rectangle "==Verification Engine\\n<size:10>[ECDSA P-256, X.509]</size>\\n\\npresentation/verify.py and domain/verify.py. Checks the files, signature, signed entry timestamp (SET), certificate chain, signer and issuer, skill_id owner and policy (Section 8.2). Verification needs a stated signer and issuer, or a policy." <<SkillsignCliVerificationEngine>> as SkillsignCliVerificationEngine
rectangle "==Sidecar Manager\\n<size:10>[YAML 1.2]</size>\\n\\ndomain/sidecar.py and infra/sidecar.py. Version 2 sidecars of at most 512 KiB, accepted only as sign writes them, and written atomically." <<SkillsignCliSidecarManager>> as SkillsignCliSidecarManager
database "==Skill File Store\\n<size:10>[Local File System]</size>\\n\\nSkill directories with their skillsign.yaml manifests and .skillsign sidecars, and trust policy files" <<SkillsignSkillFiles>> as SkillsignSkillFiles

SkillConsumer .[#8D8D8D,thickness=2].> SkillsignCliVerificationEngine : <color:#8D8D8D>Runs: skillsign verify --signer you@example.com --signer-issuer https://github.com/login/oauth ./SKILL.md
SkillsignCliVerificationEngine .[#8D8D8D,thickness=2].> SkillsignCliSidecarManager : <color:#8D8D8D>Reads and parses the sidecar
SkillsignCliSidecarManager .[#8D8D8D,thickness=2].> SkillsignSkillFiles : <color:#8D8D8D>Reads SKILL.md.skillsign
SkillsignCliVerificationEngine .[#8D8D8D,thickness=2].> SkillConsumer : <color:#8D8D8D>MALFORMED_SIDECAR, exit code 1
@enduml
`;case`errorPolicyFail`:return`@startuml
title "POLICY_FAIL"
left to right direction

hide stereotype
skinparam ranksep 60
skinparam nodesep 30
skinparam {
  arrowFontSize 10
  defaultTextAlignment center
  wrapWidth 200
  maxMessageSize 100
  shadowing false
}

skinparam person<<SkillConsumer>>{
  BackgroundColor #A35829
  FontColor #FFE0C2
  BorderColor #7E451D
}
skinparam rectangle<<SkillsignCliVerificationEngine>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
skinparam rectangle<<SkillsignCliPolicyEngine>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
person "==Skill Consumer\\n\\nA developer who installs and uses signed skills in Claude Code" <<SkillConsumer>> as SkillConsumer
rectangle "==Verification Engine\\n<size:10>[ECDSA P-256, X.509]</size>\\n\\npresentation/verify.py and domain/verify.py. Checks the files, signature, signed entry timestamp (SET), certificate chain, signer and issuer, skill_id owner and policy (Section 8.2). Verification needs a stated signer and issuer, or a policy." <<SkillsignCliVerificationEngine>> as SkillsignCliVerificationEngine
rectangle "==Policy Engine\\n<size:10>[YAML 1.2]</size>\\n\\ndomain/policy.py and infra/policy.py. Rules are read in order and the first match decides; the default is deny. A rule names signer with issuer, signer_org or, to deny, skill_id, and may narrow by signer_repo, signer_ref and max_age_days." <<SkillsignCliPolicyEngine>> as SkillsignCliPolicyEngine

SkillConsumer .[#8D8D8D,thickness=2].> SkillsignCliVerificationEngine : <color:#8D8D8D>Runs: skillsign verify --policy .skillsign-policy.yaml ./SKILL.md
SkillsignCliVerificationEngine .[#8D8D8D,thickness=2].> SkillsignCliPolicyEngine : <color:#8D8D8D>Applies the rules (step 12)
SkillsignCliPolicyEngine .[#8D8D8D,thickness=2].> SkillsignCliVerificationEngine : <color:#8D8D8D>Returns a deny
SkillsignCliVerificationEngine .[#8D8D8D,thickness=2].> SkillConsumer : <color:#8D8D8D>POLICY_FAIL, exit code 3
@enduml
`;case`errorSkillIdMismatch`:return`@startuml
title "SKILL_ID_MISMATCH"
left to right direction

hide stereotype
skinparam ranksep 60
skinparam nodesep 30
skinparam {
  arrowFontSize 10
  defaultTextAlignment center
  wrapWidth 200
  maxMessageSize 100
  shadowing false
}

skinparam person<<SkillConsumer>>{
  BackgroundColor #A35829
  FontColor #FFE0C2
  BorderColor #7E451D
}
skinparam rectangle<<SkillsignCliVerificationEngine>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
skinparam rectangle<<SkillsignCliSidecarManager>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
skinparam database<<SkillsignSkillFiles>>{
  BackgroundColor #3b82f6
  FontColor #eff6ff
  BorderColor #2563eb
}
skinparam rectangle<<SkillsignCliSkillTree>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
person "==Skill Consumer\\n\\nA developer who installs and uses signed skills in Claude Code" <<SkillConsumer>> as SkillConsumer
rectangle "==Verification Engine\\n<size:10>[ECDSA P-256, X.509]</size>\\n\\npresentation/verify.py and domain/verify.py. Checks the files, signature, signed entry timestamp (SET), certificate chain, signer and issuer, skill_id owner and policy (Section 8.2). Verification needs a stated signer and issuer, or a policy." <<SkillsignCliVerificationEngine>> as SkillsignCliVerificationEngine
rectangle "==Sidecar Manager\\n<size:10>[YAML 1.2]</size>\\n\\ndomain/sidecar.py and infra/sidecar.py. Version 2 sidecars of at most 512 KiB, accepted only as sign writes them, and written atomically." <<SkillsignCliSidecarManager>> as SkillsignCliSidecarManager
database "==Skill File Store\\n<size:10>[Local File System]</size>\\n\\nSkill directories with their skillsign.yaml manifests and .skillsign sidecars, and trust policy files" <<SkillsignSkillFiles>> as SkillsignSkillFiles
rectangle "==Skill Tree and Digest\\n<size:10>[SHA-256, RFC 8785]</size>\\n\\ndomain/skill_tree.py, domain/digest.py and infra/skill_tree.py. Walks a skill directory without following links, hashes every file but the sidecar, and computes SHA-256 over "skillsign:v2", the canonical JSON of the file list, skill_id and skill_version. Validates skill_id and skill_version." <<SkillsignCliSkillTree>> as SkillsignCliSkillTree

SkillConsumer .[#8D8D8D,thickness=2].> SkillsignCliVerificationEngine : <color:#8D8D8D>Runs: skillsign verify --signer https://github.com/acme/tools/.github/workflows/sign.yml@refs/heads/main --signer-issuer https://token.actions.githubusercontent.com ./SKILL.md
SkillsignCliVerificationEngine .[#8D8D8D,thickness=2].> SkillsignCliSidecarManager : <color:#8D8D8D>Reads and parses the sidecar
SkillsignCliSidecarManager .[#8D8D8D,thickness=2].> SkillsignSkillFiles : <color:#8D8D8D>Reads SKILL.md.skillsign
SkillsignCliVerificationEngine .[#8D8D8D,thickness=2].> SkillsignCliSkillTree : <color:#8D8D8D>Reads and hashes the files
SkillsignCliSkillTree .[#8D8D8D,thickness=2].> SkillsignSkillFiles : <color:#8D8D8D>Reads the skill directory
SkillsignCliVerificationEngine .[#8D8D8D,thickness=2].> SkillsignCliVerificationEngine : <color:#8D8D8D>Compares the owners
SkillsignCliVerificationEngine .[#8D8D8D,thickness=2].> SkillConsumer : <color:#8D8D8D>SKILL_ID_MISMATCH, exit code 1
@enduml
`;case`errorTampered`:return`@startuml
title "TAMPERED"
left to right direction

hide stereotype
skinparam ranksep 60
skinparam nodesep 30
skinparam {
  arrowFontSize 10
  defaultTextAlignment center
  wrapWidth 200
  maxMessageSize 100
  shadowing false
}

skinparam person<<SkillConsumer>>{
  BackgroundColor #A35829
  FontColor #FFE0C2
  BorderColor #7E451D
}
skinparam rectangle<<SkillsignCliVerificationEngine>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
skinparam rectangle<<SkillsignCliSidecarManager>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
skinparam database<<SkillsignSkillFiles>>{
  BackgroundColor #3b82f6
  FontColor #eff6ff
  BorderColor #2563eb
}
skinparam rectangle<<SkillsignCliSkillTree>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
person "==Skill Consumer\\n\\nA developer who installs and uses signed skills in Claude Code" <<SkillConsumer>> as SkillConsumer
rectangle "==Verification Engine\\n<size:10>[ECDSA P-256, X.509]</size>\\n\\npresentation/verify.py and domain/verify.py. Checks the files, signature, signed entry timestamp (SET), certificate chain, signer and issuer, skill_id owner and policy (Section 8.2). Verification needs a stated signer and issuer, or a policy." <<SkillsignCliVerificationEngine>> as SkillsignCliVerificationEngine
rectangle "==Sidecar Manager\\n<size:10>[YAML 1.2]</size>\\n\\ndomain/sidecar.py and infra/sidecar.py. Version 2 sidecars of at most 512 KiB, accepted only as sign writes them, and written atomically." <<SkillsignCliSidecarManager>> as SkillsignCliSidecarManager
database "==Skill File Store\\n<size:10>[Local File System]</size>\\n\\nSkill directories with their skillsign.yaml manifests and .skillsign sidecars, and trust policy files" <<SkillsignSkillFiles>> as SkillsignSkillFiles
rectangle "==Skill Tree and Digest\\n<size:10>[SHA-256, RFC 8785]</size>\\n\\ndomain/skill_tree.py, domain/digest.py and infra/skill_tree.py. Walks a skill directory without following links, hashes every file but the sidecar, and computes SHA-256 over "skillsign:v2", the canonical JSON of the file list, skill_id and skill_version. Validates skill_id and skill_version." <<SkillsignCliSkillTree>> as SkillsignCliSkillTree

SkillConsumer .[#8D8D8D,thickness=2].> SkillsignCliVerificationEngine : <color:#8D8D8D>Runs: skillsign verify --signer you@example.com --signer-issuer https://github.com/login/oauth ./SKILL.md
SkillsignCliVerificationEngine .[#8D8D8D,thickness=2].> SkillsignCliSidecarManager : <color:#8D8D8D>Reads and parses the sidecar
SkillsignCliSidecarManager .[#8D8D8D,thickness=2].> SkillsignSkillFiles : <color:#8D8D8D>Reads SKILL.md.skillsign
SkillsignCliVerificationEngine .[#8D8D8D,thickness=2].> SkillsignCliSkillTree : <color:#8D8D8D>Reads and hashes the files
SkillsignCliSkillTree .[#8D8D8D,thickness=2].> SkillsignSkillFiles : <color:#8D8D8D>Reads the skill directory
SkillsignCliVerificationEngine .[#8D8D8D,thickness=2].> SkillConsumer : <color:#8D8D8D>TAMPERED, exit code 1
@enduml
`;case`errorUnsigned`:return`@startuml
title "UNSIGNED"
left to right direction

hide stereotype
skinparam ranksep 60
skinparam nodesep 30
skinparam {
  arrowFontSize 10
  defaultTextAlignment center
  wrapWidth 200
  maxMessageSize 100
  shadowing false
}

skinparam person<<SkillConsumer>>{
  BackgroundColor #A35829
  FontColor #FFE0C2
  BorderColor #7E451D
}
skinparam rectangle<<SkillsignCliVerificationEngine>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
skinparam rectangle<<SkillsignCliSidecarManager>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
skinparam database<<SkillsignSkillFiles>>{
  BackgroundColor #3b82f6
  FontColor #eff6ff
  BorderColor #2563eb
}
person "==Skill Consumer\\n\\nA developer who installs and uses signed skills in Claude Code" <<SkillConsumer>> as SkillConsumer
rectangle "==Verification Engine\\n<size:10>[ECDSA P-256, X.509]</size>\\n\\npresentation/verify.py and domain/verify.py. Checks the files, signature, signed entry timestamp (SET), certificate chain, signer and issuer, skill_id owner and policy (Section 8.2). Verification needs a stated signer and issuer, or a policy." <<SkillsignCliVerificationEngine>> as SkillsignCliVerificationEngine
rectangle "==Sidecar Manager\\n<size:10>[YAML 1.2]</size>\\n\\ndomain/sidecar.py and infra/sidecar.py. Version 2 sidecars of at most 512 KiB, accepted only as sign writes them, and written atomically." <<SkillsignCliSidecarManager>> as SkillsignCliSidecarManager
database "==Skill File Store\\n<size:10>[Local File System]</size>\\n\\nSkill directories with their skillsign.yaml manifests and .skillsign sidecars, and trust policy files" <<SkillsignSkillFiles>> as SkillsignSkillFiles

SkillConsumer .[#8D8D8D,thickness=2].> SkillsignCliVerificationEngine : <color:#8D8D8D>Runs: skillsign verify --signer you@example.com --signer-issuer https://github.com/login/oauth ./SKILL.md
SkillsignCliVerificationEngine .[#8D8D8D,thickness=2].> SkillsignCliSidecarManager : <color:#8D8D8D>Looks for the sidecar
SkillsignCliSidecarManager .[#8D8D8D,thickness=2].> SkillsignSkillFiles : <color:#8D8D8D>Finds no SKILL.md.skillsign
SkillsignCliVerificationEngine .[#8D8D8D,thickness=2].> SkillConsumer : <color:#8D8D8D>UNSIGNED, exit code 2
@enduml
`;case`policyVerificationFlow`:return`@startuml
title "Policy Verification"
left to right direction

hide stereotype
skinparam ranksep 60
skinparam nodesep 30
skinparam {
  arrowFontSize 10
  defaultTextAlignment center
  wrapWidth 200
  maxMessageSize 100
  shadowing false
}

skinparam person<<SkillConsumer>>{
  BackgroundColor #A35829
  FontColor #FFE0C2
  BorderColor #7E451D
}
skinparam rectangle<<SkillsignCliVerificationEngine>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
skinparam rectangle<<SkillsignCliPolicyEngine>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
skinparam database<<SkillsignSkillFiles>>{
  BackgroundColor #3b82f6
  FontColor #eff6ff
  BorderColor #2563eb
}
skinparam rectangle<<SkillsignCliRekorClient>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
skinparam rectangle<<Rekor>>{
  BackgroundColor #64748b
  FontColor #f8fafc
  BorderColor #475569
}
person "==Skill Consumer\\n\\nA developer who installs and uses signed skills in Claude Code" <<SkillConsumer>> as SkillConsumer
rectangle "==Verification Engine\\n<size:10>[ECDSA P-256, X.509]</size>\\n\\npresentation/verify.py and domain/verify.py. Checks the files, signature, signed entry timestamp (SET), certificate chain, signer and issuer, skill_id owner and policy (Section 8.2). Verification needs a stated signer and issuer, or a policy." <<SkillsignCliVerificationEngine>> as SkillsignCliVerificationEngine
rectangle "==Policy Engine\\n<size:10>[YAML 1.2]</size>\\n\\ndomain/policy.py and infra/policy.py. Rules are read in order and the first match decides; the default is deny. A rule names signer with issuer, signer_org or, to deny, skill_id, and may narrow by signer_repo, signer_ref and max_age_days." <<SkillsignCliPolicyEngine>> as SkillsignCliPolicyEngine
database "==Skill File Store\\n<size:10>[Local File System]</size>\\n\\nSkill directories with their skillsign.yaml manifests and .skillsign sidecars, and trust policy files" <<SkillsignSkillFiles>> as SkillsignSkillFiles
rectangle "==Rekor Client\\n<size:10>[HTTPS, JSON]</size>\\n\\ninfra/rekor.py. Checks the signed entry timestamp against the Rekor keys, and in strict mode fetches the log entry by its index." <<SkillsignCliRekorClient>> as SkillsignCliRekorClient
rectangle "==Rekor Transparency Log\\n\\nAppend-only, publicly auditable log recording signatures, certificates, and digests" <<Rekor>> as Rekor

SkillConsumer .[#8D8D8D,thickness=2].> SkillsignCliVerificationEngine : <color:#8D8D8D>Runs: skillsign verify --policy .skillsign-policy.yaml --strict ./SKILL.md
SkillsignCliVerificationEngine .[#8D8D8D,thickness=2].> SkillsignCliPolicyEngine : <color:#8D8D8D>Reads the policy before any skill file
SkillsignCliPolicyEngine .[#8D8D8D,thickness=2].> SkillsignSkillFiles : <color:#8D8D8D>Reads the file that --policy names
SkillsignCliVerificationEngine .[#8D8D8D,thickness=2].> SkillsignCliVerificationEngine : <color:#8D8D8D>Runs the checks of the base flow
SkillsignCliVerificationEngine .[#8D8D8D,thickness=2].> SkillsignCliRekorClient : <color:#8D8D8D>Fetches the log entry (step 10)
SkillsignCliRekorClient .[#8D8D8D,thickness=2].> Rekor : <color:#8D8D8D>Gets the entry at the log index
SkillsignCliVerificationEngine .[#8D8D8D,thickness=2].> SkillsignCliPolicyEngine : <color:#8D8D8D>Applies the rules (step 12)
SkillsignCliVerificationEngine .[#8D8D8D,thickness=2].> SkillConsumer : <color:#8D8D8D>VERIFIED (0), POLICY_FAIL (3) or a verification failure (1)
@enduml
`;case`verificationFlow`:return`@startuml
title "Verification"
left to right direction

hide stereotype
skinparam ranksep 60
skinparam nodesep 30
skinparam {
  arrowFontSize 10
  defaultTextAlignment center
  wrapWidth 200
  maxMessageSize 100
  shadowing false
}

skinparam person<<SkillConsumer>>{
  BackgroundColor #A35829
  FontColor #FFE0C2
  BorderColor #7E451D
}
skinparam rectangle<<SkillsignCliVerificationEngine>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
skinparam rectangle<<SkillsignCliSidecarManager>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
skinparam database<<SkillsignSkillFiles>>{
  BackgroundColor #3b82f6
  FontColor #eff6ff
  BorderColor #2563eb
}
skinparam rectangle<<SkillsignCliSkillTree>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
skinparam rectangle<<SkillsignCliTufClient>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
skinparam rectangle<<Tuf>>{
  BackgroundColor #64748b
  FontColor #f8fafc
  BorderColor #475569
}
skinparam database<<SkillsignTufCache>>{
  BackgroundColor #3b82f6
  FontColor #eff6ff
  BorderColor #2563eb
}
skinparam rectangle<<SkillsignCliRekorClient>>{
  BackgroundColor #6366f1
  FontColor #eef2ff
  BorderColor #4f46e5
}
person "==Skill Consumer\\n\\nA developer who installs and uses signed skills in Claude Code" <<SkillConsumer>> as SkillConsumer
rectangle "==Verification Engine\\n<size:10>[ECDSA P-256, X.509]</size>\\n\\npresentation/verify.py and domain/verify.py. Checks the files, signature, signed entry timestamp (SET), certificate chain, signer and issuer, skill_id owner and policy (Section 8.2). Verification needs a stated signer and issuer, or a policy." <<SkillsignCliVerificationEngine>> as SkillsignCliVerificationEngine
rectangle "==Sidecar Manager\\n<size:10>[YAML 1.2]</size>\\n\\ndomain/sidecar.py and infra/sidecar.py. Version 2 sidecars of at most 512 KiB, accepted only as sign writes them, and written atomically." <<SkillsignCliSidecarManager>> as SkillsignCliSidecarManager
database "==Skill File Store\\n<size:10>[Local File System]</size>\\n\\nSkill directories with their skillsign.yaml manifests and .skillsign sidecars, and trust policy files" <<SkillsignSkillFiles>> as SkillsignSkillFiles
rectangle "==Skill Tree and Digest\\n<size:10>[SHA-256, RFC 8785]</size>\\n\\ndomain/skill_tree.py, domain/digest.py and infra/skill_tree.py. Walks a skill directory without following links, hashes every file but the sidecar, and computes SHA-256 over "skillsign:v2", the canonical JSON of the file list, skill_id and skill_version. Validates skill_id and skill_version." <<SkillsignCliSkillTree>> as SkillsignCliSkillTree
rectangle "==TUF Client\\n<size:10>[TUF, HTTPS]</size>\\n\\ninfra/tuf.py. Gets the Sigstore trust root, with the Fulcio certificates and Rekor keys. If it cannot be refreshed, verification fails. Cached data is used only with --offline." <<SkillsignCliTufClient>> as SkillsignCliTufClient
rectangle "==TUF Root\\n\\nThe Update Framework root of trust distributing Sigstore public keys" <<Tuf>> as Tuf
database "==TUF Root Cache\\n<size:10>[Local File System]</size>\\n\\nSigstore trust data that the sigstore library fetches and keeps. With --offline it is used unchecked" <<SkillsignTufCache>> as SkillsignTufCache
rectangle "==Rekor Client\\n<size:10>[HTTPS, JSON]</size>\\n\\ninfra/rekor.py. Checks the signed entry timestamp against the Rekor keys, and in strict mode fetches the log entry by its index." <<SkillsignCliRekorClient>> as SkillsignCliRekorClient

SkillConsumer .[#8D8D8D,thickness=2].> SkillsignCliVerificationEngine : <color:#8D8D8D>Runs: skillsign verify --signer you@example.com --signer-issuer https://github.com/login/oauth ./SKILL.md
SkillsignCliVerificationEngine .[#8D8D8D,thickness=2].> SkillsignCliSidecarManager : <color:#8D8D8D>Finds and parses the sidecar (steps 1-2)
SkillsignCliSidecarManager .[#8D8D8D,thickness=2].> SkillsignSkillFiles : <color:#8D8D8D>Reads SKILL.md.skillsign
SkillsignCliVerificationEngine .[#8D8D8D,thickness=2].> SkillsignCliSkillTree : <color:#8D8D8D>Reads and hashes every file of the skill (step 3)
SkillsignCliSkillTree .[#8D8D8D,thickness=2].> SkillsignSkillFiles : <color:#8D8D8D>Reads the skill directory
SkillsignCliVerificationEngine .[#8D8D8D,thickness=2].> SkillsignCliTufClient : <color:#8D8D8D>Gets the Sigstore trust root
SkillsignCliTufClient .[#8D8D8D,thickness=2].> Tuf : <color:#8D8D8D>Refreshes TUF metadata
SkillsignCliTufClient .[#8D8D8D,thickness=2].> SkillsignTufCache : <color:#8D8D8D>Keeps the trust data
SkillsignCliVerificationEngine .[#8D8D8D,thickness=2].> SkillsignCliVerificationEngine : <color:#8D8D8D>Digest and signature (steps 4-6)
SkillsignCliVerificationEngine .[#8D8D8D,thickness=2].> SkillsignCliRekorClient : <color:#8D8D8D>Checks the signed entry timestamp (step 7)
SkillsignCliVerificationEngine .[#8D8D8D,thickness=2].> SkillsignCliVerificationEngine : <color:#8D8D8D>Certificate and signer (steps 8-9)
SkillsignCliVerificationEngine .[#8D8D8D,thickness=2].> SkillsignCliVerificationEngine : <color:#8D8D8D>skill_id owner (step 11)
SkillsignCliVerificationEngine .[#8D8D8D,thickness=2].> SkillConsumer : <color:#8D8D8D>VERIFIED (exit 0) or a failure with its exit code
@enduml
`;default:throw Error(`Unknown viewId: `+e)}};export{e as pumlSource};