var e=e=>{switch(e){case`cliComponents`:return`digraph {
    graph [TBbalance=min,
        bgcolor=transparent,
        compound=true,
        fontname=Arial,
        fontsize=20,
        labeljust=l,
        labelloc=t,
        layout=dot,
        likec4_viewId=cliComponents,
        nodesep=1.528,
        outputorder=nodesfirst,
        pad=0.209,
        rankdir=TB,
        ranksep=1.667,
        splines=spline
    ];
    node [color="#2563eb",
        fillcolor="#3b82f6",
        fontcolor="#eff6ff",
        fontname=Arial,
        penwidth=0,
        shape=rect,
        style=filled
    ];
    edge [arrowsize=0.75,
        color="#8D8D8D",
        fontcolor="#C9C9C9",
        fontname=Arial,
        fontsize=14,
        penwidth=2,
        style=""
    ];
    subgraph cluster_cli {
        graph [color="#1b3d88",
            fillcolor="#194b9e",
            label=<<FONT POINT-SIZE="11" COLOR="#bfdbfeb3"><B>SKILLSIGN CLI</B></FONT>>,
            likec4_depth=1,
            likec4_id="skillsign.cli",
            likec4_level=0,
            margin=40,
            style=filled
        ];
        signingengine [color="#4f46e5",
            fillcolor="#6366f1",
            fixedsize=true,
            fontcolor="#eef2ff",
            height=2.5,
            label=<<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Signing Engine</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">Python</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">presentation/sign.py and<BR/>domain/signing.py. The order of calls that<BR/>signs a skill (Section 7.2.1) and the sidecar<BR/>fields made from the answer.</FONT></TD></TR></TABLE>>,
            likec4_id="skillsign.cli.signingEngine",
            likec4_level=1,
            margin="0.223,0.223",
            width=4.445];
        hook [color="#4f46e5",
            fillcolor="#6366f1",
            fixedsize=true,
            fontcolor="#eef2ff",
            height=2.5,
            label=<<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Claude Code Hook</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">Python</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">presentation/hook.py,<BR/>domain/claude_code.py and<BR/>infra/claude_code.py. Finds the skills that<BR/>a hook event could mean, verifies each<BR/>and blocks unless all pass (Section 9.4).</FONT></TD></TR></TABLE>>,
            likec4_id="skillsign.cli.hook",
            likec4_level=1,
            margin="0.223,0.223",
            width=4.445];
        authhandler [color="#4f46e5",
            fillcolor="#6366f1",
            fixedsize=true,
            fontcolor="#eef2ff",
            height=2.5,
            label=<<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Auth Handler</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">OIDC</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">infra/auth.py. Takes the ambient<BR/>credential of a CI job if there is one, and<BR/>otherwise opens a browser to sign in<BR/>through Sigstore. No session is kept.</FONT></TD></TR></TABLE>>,
            likec4_id="skillsign.cli.authHandler",
            likec4_level=1,
            margin="0.223,0.223",
            width=4.445];
        sigstoresigner [color="#4f46e5",
            fillcolor="#6366f1",
            fixedsize=true,
            fontcolor="#eef2ff",
            height=2.5,
            label=<<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Sigstore Signer</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">sigstore SDK, ECDSA P-256</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">infra/signer.py. Has Fulcio certify an<BR/>ephemeral key, signs the digest with it and<BR/>logs it in Rekor version 1.</FONT></TD></TR></TABLE>>,
            likec4_id="skillsign.cli.sigstoreSigner",
            likec4_level=1,
            margin="0.223,0.223",
            width=4.445];
        manifestreader [color="#4f46e5",
            fillcolor="#6366f1",
            fixedsize=true,
            fontcolor="#eef2ff",
            height=2.5,
            label=<<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Manifest Reader</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">YAML 1.2</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">domain/manifest.py and infra/manifest.py.<BR/>Reads skill_id and skill_version from<BR/>skillsign.yaml at signing time (Section 7.3).</FONT></TD></TR></TABLE>>,
            likec4_id="skillsign.cli.manifestReader",
            likec4_level=1,
            margin="0.223,0.223",
            width=4.445];
        verificationengine [color="#4f46e5",
            fillcolor="#6366f1",
            fixedsize=true,
            fontcolor="#eef2ff",
            height=2.5,
            label=<<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Verification Engine</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">ECDSA P-256, X.509</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">presentation/verify.py and<BR/>domain/verify.py. Checks the files,<BR/>signature, signed entry timestamp (SET),<BR/>certificate chain, signer and issuer, skill_id<BR/>owner and policy (Section 8.2).</FONT></TD></TR></TABLE>>,
            likec4_id="skillsign.cli.verificationEngine",
            likec4_level=1,
            margin="0.223,0.223",
            width=4.445];
        skilltree [color="#4f46e5",
            fillcolor="#6366f1",
            fixedsize=true,
            fontcolor="#eef2ff",
            height=2.5,
            label=<<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Skill Tree and Digest</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">SHA-256, RFC 8785</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">domain/skill_tree.py, domain/digest.py<BR/>and infra/skill_tree.py. Walks a skill<BR/>directory without following links, hashes<BR/>every file but the sidecar, and computes<BR/>SHA-256 over "skillsign:v2", the canonical</FONT></TD></TR></TABLE>>,
            likec4_id="skillsign.cli.skillTree",
            likec4_level=1,
            margin="0.223,0.223",
            width=4.445];
        policyengine [color="#4f46e5",
            fillcolor="#6366f1",
            fixedsize=true,
            fontcolor="#eef2ff",
            height=2.5,
            label=<<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Policy Engine</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">YAML 1.2</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">domain/policy.py and infra/policy.py.<BR/>Rules are read in order and the first match<BR/>decides; the default is deny. A rule names<BR/>signer with issuer, signer_org or, to deny,<BR/>skill_id, and may narrow by signer_repo,</FONT></TD></TR></TABLE>>,
            likec4_id="skillsign.cli.policyEngine",
            likec4_level=1,
            margin="0.223,0.223",
            width=4.445];
        sidecarmanager [color="#4f46e5",
            fillcolor="#6366f1",
            fixedsize=true,
            fontcolor="#eef2ff",
            height=2.5,
            label=<<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Sidecar Manager</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">YAML 1.2</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">domain/sidecar.py and infra/sidecar.py.<BR/>Version 2 sidecars of at most 512 KiB,<BR/>accepted only as sign writes them, and<BR/>written atomically.</FONT></TD></TR></TABLE>>,
            likec4_id="skillsign.cli.sidecarManager",
            likec4_level=1,
            margin="0.223,0.223",
            width=4.445];
        tufclient [color="#4f46e5",
            fillcolor="#6366f1",
            fixedsize=true,
            fontcolor="#eef2ff",
            height=2.5,
            label=<<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">TUF Client</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">TUF, HTTPS</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">infra/tuf.py. Gets the Sigstore trust root,<BR/>with the Fulcio certificates and Rekor keys.<BR/>If it cannot be refreshed, verification fails.<BR/>Cached data is used only with --offline.</FONT></TD></TR></TABLE>>,
            likec4_id="skillsign.cli.tufClient",
            likec4_level=1,
            margin="0.223,0.223",
            width=4.445];
        rekorclient [color="#4f46e5",
            fillcolor="#6366f1",
            fixedsize=true,
            fontcolor="#eef2ff",
            height=2.5,
            label=<<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Rekor Client</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">HTTPS, JSON</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">infra/rekor.py. Checks the signed entry<BR/>timestamp against the Rekor keys, and in<BR/>strict mode fetches the log entry by its<BR/>index.</FONT></TD></TR></TABLE>>,
            likec4_id="skillsign.cli.rekorClient",
            likec4_level=1,
            margin="0.223,0.223",
            width=4.445];
    }
    skillauthor [color="#7E451D",
        fillcolor="#A35829",
        fixedsize=true,
        fontcolor="#FFE0C2",
        height=2.5,
        label=<<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Skill Author</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#f9b27c">A developer or CI workflow that signs<BR/>skills for distribution</FONT></TD></TR></TABLE>>,
        likec4_id=skillAuthor,
        likec4_level=0,
        margin="0.223,0.223",
        width=4.445];
    skillauthor -> signingengine [arrowhead=normal,
        label=<<TABLE FIXEDSIZE="TRUE" WIDTH="151" HEIGHT="25" BORDER="0" CELLPADDING="0" CELLSPACING="0" BGCOLOR="#18191BA0"><TR><TD ALIGN="TEXT" BALIGN="LEFT"><FONT POINT-SIZE="14">Signs skills via the CLI</FONT></TD></TR></TABLE>>,
        likec4_id=yeyp4n,
        minlen=1,
        style=dashed];
    skillconsumer [color="#7E451D",
        fillcolor="#A35829",
        fixedsize=true,
        fontcolor="#FFE0C2",
        height=2.5,
        label=<<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Skill Consumer</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#f9b27c">A developer who installs and uses signed<BR/>skills in Claude Code</FONT></TD></TR></TABLE>>,
        likec4_id=skillConsumer,
        likec4_level=0,
        margin="0.223,0.223",
        width=4.445];
    skillconsumer -> verificationengine [arrowhead=normal,
        label=<<TABLE FIXEDSIZE="TRUE" WIDTH="164" HEIGHT="25" BORDER="0" CELLPADDING="0" CELLSPACING="0" BGCOLOR="#18191BA0"><TR><TD ALIGN="TEXT" BALIGN="LEFT"><FONT POINT-SIZE="14">Verifies skills via the CLI</FONT></TD></TR></TABLE>>,
        likec4_id=w5mnsm,
        minlen=1,
        style=dashed];
    claudecode [color="#475569",
        fillcolor="#64748b",
        fixedsize=true,
        fontcolor="#f8fafc",
        height=2.5,
        label=<<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Claude Code</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#cbd5e1">Anthropic CLI that loads and executes<BR/>SKILL.md files as instructions. It asks<BR/>SkillSign first only where the hook is<BR/>configured</FONT></TD></TR></TABLE>>,
        likec4_id=claudeCode,
        likec4_level=0,
        margin="0.223,0.223",
        width=4.445];
    claudecode -> hook [arrowhead=normal,
        label=<<TABLE FIXEDSIZE="TRUE" WIDTH="142" HEIGHT="42" BORDER="0" CELLPADDING="0" CELLSPACING="0" BGCOLOR="#18191BA0"><TR><TD ALIGN="TEXT" BALIGN="LEFT"><FONT POINT-SIZE="14">Sends a hook event<BR/>before loading a skill</FONT></TD></TR></TABLE>>,
        likec4_id=p5l94q,
        minlen=1,
        style=dashed];
    signingengine -> authhandler [arrowhead=normal,
        label=<<TABLE FIXEDSIZE="TRUE" WIDTH="220" HEIGHT="25" BORDER="0" CELLPADDING="0" CELLSPACING="0" BGCOLOR="#18191BA0"><TR><TD ALIGN="TEXT" BALIGN="LEFT"><FONT POINT-SIZE="14">Gets an OIDC identity token from</FONT></TD></TR></TABLE>>,
        likec4_id="3k55mv",
        style=dashed,
        weight=3];
    signingengine -> sigstoresigner [arrowhead=normal,
        label=<<TABLE FIXEDSIZE="TRUE" WIDTH="145" HEIGHT="42" BORDER="0" CELLPADDING="0" CELLSPACING="0" BGCOLOR="#18191BA0"><TR><TD ALIGN="TEXT" BALIGN="LEFT"><FONT POINT-SIZE="14">Has the digest<BR/>signed and logged by</FONT></TD></TR></TABLE>>,
        likec4_id="195a3rl",
        style=dashed,
        weight=3];
    signingengine -> manifestreader [arrowhead=normal,
        label=<<TABLE FIXEDSIZE="TRUE" WIDTH="231" HEIGHT="25" BORDER="0" CELLPADDING="0" CELLSPACING="0" BGCOLOR="#18191BA0"><TR><TD ALIGN="TEXT" BALIGN="LEFT"><FONT POINT-SIZE="14">Gets skill_id and skill_version from</FONT></TD></TR></TABLE>>,
        likec4_id=au2xrx,
        style=dashed,
        weight=3];
    signingengine -> skilltree [arrowhead=normal,
        label=<<TABLE FIXEDSIZE="TRUE" WIDTH="212" HEIGHT="25" BORDER="0" CELLPADDING="0" CELLSPACING="0" BGCOLOR="#18191BA0"><TR><TD ALIGN="TEXT" BALIGN="LEFT"><FONT POINT-SIZE="14">Gets the file list and digest from</FONT></TD></TR></TABLE>>,
        likec4_id=ebek4g,
        style=dashed,
        weight=3];
    hook -> verificationengine [arrowhead=normal,
        label=<<TABLE FIXEDSIZE="TRUE" WIDTH="213" HEIGHT="25" BORDER="0" CELLPADDING="0" CELLSPACING="0" BGCOLOR="#18191BA0"><TR><TD ALIGN="TEXT" BALIGN="LEFT"><FONT POINT-SIZE="14">Verifies each matching skill with</FONT></TD></TR></TABLE>>,
        likec4_id=nxcczi,
        style=dashed,
        weight=3];
    skillfiles [fixedsize=true,
        height=2.5,
        label=<<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Skill File Store</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#bfdbfe">Local File System</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#bfdbfe">Skill directories with their skillsign.yaml<BR/>manifests and .skillsign sidecars, and trust<BR/>policy files</FONT></TD></TR></TABLE>>,
        likec4_id="skillsign.skillFiles",
        likec4_level=0,
        margin="0.223,0",
        penwidth=2,
        shape=cylinder,
        width=4.445];
    hook -> skillfiles [arrowhead=normal,
        label=<<TABLE FIXEDSIZE="TRUE" WIDTH="169" HEIGHT="42" BORDER="0" CELLPADDING="0" CELLSPACING="0" BGCOLOR="#18191BA0"><TR><TD ALIGN="TEXT" BALIGN="LEFT"><FONT POINT-SIZE="14">Searches skill, command<BR/>and workflow directories</FONT></TD></TR></TABLE>>,
        likec4_id=o5sv39,
        style=dashed,
        weight=2];
    github [color="#475569",
        fillcolor="#64748b",
        fixedsize=true,
        fontcolor="#f8fafc",
        height=2.5,
        label=<<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">GitHub Actions OIDC</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#cbd5e1">CI identity provider: GitHub Actions<BR/>runtime issues OIDC tokens encoding the<BR/>exact repo, workflow, and branch. Fulcio<BR/>verifies these tokens and issues<BR/>certificates with URI SANs (e.g.,</FONT></TD></TR></TABLE>>,
        likec4_id=github,
        likec4_level=0,
        margin="0.223,0.223",
        width=4.445];
    authhandler -> github [arrowhead=normal,
        label=<<TABLE FIXEDSIZE="TRUE" WIDTH="195" HEIGHT="42" BORDER="0" CELLPADDING="0" CELLSPACING="0" BGCOLOR="#18191BA0"><TR><TD ALIGN="TEXT" BALIGN="LEFT"><FONT POINT-SIZE="14">Gets the ambient OIDC<BR/>token of a GitHub Actions job</FONT></TD></TR></TABLE>>,
        likec4_id=wzrfx7,
        minlen=1,
        style=dashed];
    sigstoredex [color="#475569",
        fillcolor="#64748b",
        fixedsize=true,
        fontcolor="#f8fafc",
        height=2.5,
        label=<<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Sigstore Dex (OAuth)</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#cbd5e1">Interactive identity provider: Sigstore-<BR/>hosted Dex instance<BR/>(oauth2.sigstore.dev/auth) that federates<BR/>to other OAuth providers, GitHub among<BR/>them. Fulcio issues certificates with email</FONT></TD></TR></TABLE>>,
        likec4_id=sigstoreDex,
        likec4_level=0,
        margin="0.223,0.223",
        width=4.445];
    authhandler -> sigstoredex [arrowhead=normal,
        label=<<TABLE FIXEDSIZE="TRUE" WIDTH="146" HEIGHT="42" BORDER="0" CELLPADDING="0" CELLSPACING="0" BGCOLOR="#18191BA0"><TR><TD ALIGN="TEXT" BALIGN="LEFT"><FONT POINT-SIZE="14">Opens a browser for<BR/>OAuth sign-in via Dex</FONT></TD></TR></TABLE>>,
        likec4_id=idhkyt,
        minlen=1,
        style=dashed];
    fulcio [color="#475569",
        fillcolor="#64748b",
        fixedsize=true,
        fontcolor="#f8fafc",
        height=2.5,
        label=<<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Fulcio CA</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#cbd5e1">Sigstore certificate authority that issues<BR/>short-lived certificates binding a verified<BR/>OIDC identity to an ephemeral public key</FONT></TD></TR></TABLE>>,
        likec4_id=fulcio,
        likec4_level=0,
        margin="0.223,0.223",
        width=4.445];
    sigstoresigner -> fulcio [arrowhead=normal,
        label=<<TABLE FIXEDSIZE="TRUE" WIDTH="231" HEIGHT="25" BORDER="0" CELLPADDING="0" CELLSPACING="0" BGCOLOR="#18191BA0"><TR><TD ALIGN="TEXT" BALIGN="LEFT"><FONT POINT-SIZE="14">Gets a short-lived X.509 certificate</FONT></TD></TR></TABLE>>,
        likec4_id="17adm1e",
        minlen=1,
        style=dashed];
    rekor [color="#475569",
        fillcolor="#64748b",
        fixedsize=true,
        fontcolor="#f8fafc",
        height=2.5,
        label=<<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Rekor Transparency Log</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#cbd5e1">Append-only, publicly auditable log<BR/>recording signatures, certificates, and<BR/>digests</FONT></TD></TR></TABLE>>,
        likec4_id=rekor,
        likec4_level=0,
        margin="0.223,0.223",
        width=4.445];
    sigstoresigner -> rekor [arrowhead=normal,
        label=<<TABLE FIXEDSIZE="TRUE" WIDTH="181" HEIGHT="42" BORDER="0" CELLPADDING="0" CELLSPACING="0" BGCOLOR="#18191BA0"><TR><TD ALIGN="TEXT" BALIGN="LEFT"><FONT POINT-SIZE="14">Submits a<BR/>hashedrekord/v0.0.1 entry</FONT></TD></TR></TABLE>>,
        likec4_id="16fsog9",
        style=dashed];
    manifestreader -> skillfiles [arrowhead=normal,
        label=<<TABLE FIXEDSIZE="TRUE" WIDTH="139" HEIGHT="25" BORDER="0" CELLPADDING="0" CELLSPACING="0" BGCOLOR="#18191BA0"><TR><TD ALIGN="TEXT" BALIGN="LEFT"><FONT POINT-SIZE="14">Reads skillsign.yaml</FONT></TD></TR></TABLE>>,
        likec4_id=bt4g98,
        style=dashed];
    verificationengine -> skilltree [arrowhead=normal,
        label=<<TABLE FIXEDSIZE="TRUE" WIDTH="184" HEIGHT="42" BORDER="0" CELLPADDING="0" CELLSPACING="0" BGCOLOR="#18191BA0"><TR><TD ALIGN="TEXT" BALIGN="LEFT"><FONT POINT-SIZE="14">Reads the files and<BR/>recomputes the digest with</FONT></TD></TR></TABLE>>,
        likec4_id=itu9m2,
        style=dashed,
        weight=3];
    verificationengine -> policyengine [arrowhead=normal,
        label=<<TABLE FIXEDSIZE="TRUE" WIDTH="154" HEIGHT="25" BORDER="0" CELLPADDING="0" CELLSPACING="0" BGCOLOR="#18191BA0"><TR><TD ALIGN="TEXT" BALIGN="LEFT"><FONT POINT-SIZE="14">Applies the policy with</FONT></TD></TR></TABLE>>,
        likec4_id="16ertsj",
        style=dashed,
        weight=3];
    verificationengine -> sidecarmanager [arrowhead=normal,
        label=<<TABLE FIXEDSIZE="TRUE" WIDTH="169" HEIGHT="25" BORDER="0" CELLPADDING="0" CELLSPACING="0" BGCOLOR="#18191BA0"><TR><TD ALIGN="TEXT" BALIGN="LEFT"><FONT POINT-SIZE="14">Reads sidecar fields with</FONT></TD></TR></TABLE>>,
        likec4_id="12ytpz9",
        style=dashed,
        weight=3];
    verificationengine -> tufclient [arrowhead=normal,
        label=<<TABLE FIXEDSIZE="TRUE" WIDTH="160" HEIGHT="25" BORDER="0" CELLPADDING="0" CELLSPACING="0" BGCOLOR="#18191BA0"><TR><TD ALIGN="TEXT" BALIGN="LEFT"><FONT POINT-SIZE="14">Gets the trust root from</FONT></TD></TR></TABLE>>,
        likec4_id=yjyegz,
        style=dashed,
        weight=3];
    verificationengine -> rekorclient [arrowhead=normal,
        label=<<TABLE FIXEDSIZE="TRUE" WIDTH="170" HEIGHT="42" BORDER="0" CELLPADDING="0" CELLSPACING="0" BGCOLOR="#18191BA0"><TR><TD ALIGN="TEXT" BALIGN="LEFT"><FONT POINT-SIZE="14">Checks the SET with, and<BR/>queries in strict mode</FONT></TD></TR></TABLE>>,
        likec4_id=xcpy79,
        style=dashed,
        weight=3];
    skilltree -> skillfiles [arrowhead=normal,
        label=<<TABLE FIXEDSIZE="TRUE" WIDTH="150" HEIGHT="25" BORDER="0" CELLPADDING="0" CELLSPACING="0" BGCOLOR="#18191BA0"><TR><TD ALIGN="TEXT" BALIGN="LEFT"><FONT POINT-SIZE="14">Reads skill directories</FONT></TD></TR></TABLE>>,
        likec4_id=yjnikx,
        style=dashed];
    policyengine -> skillfiles [arrowhead=normal,
        label=<<TABLE FIXEDSIZE="TRUE" WIDTH="139" HEIGHT="42" BORDER="0" CELLPADDING="0" CELLSPACING="0" BGCOLOR="#18191BA0"><TR><TD ALIGN="TEXT" BALIGN="LEFT"><FONT POINT-SIZE="14">Reads the policy file<BR/>that --policy names</FONT></TD></TR></TABLE>>,
        likec4_id="16xnu3s",
        style=dashed];
    sidecarmanager -> skillfiles [arrowhead=normal,
        label=<<TABLE FIXEDSIZE="TRUE" WIDTH="123" HEIGHT="42" BORDER="0" CELLPADDING="0" CELLSPACING="0" BGCOLOR="#18191BA0"><TR><TD ALIGN="TEXT" BALIGN="LEFT"><FONT POINT-SIZE="14">Reads and writes<BR/>.skillsign sidecars</FONT></TD></TR></TABLE>>,
        likec4_id=xqq2m,
        style=dashed];
    tuf [color="#475569",
        fillcolor="#64748b",
        fixedsize=true,
        fontcolor="#f8fafc",
        height=2.5,
        label=<<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">TUF Root</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#cbd5e1">The Update Framework root of trust<BR/>distributing Sigstore public keys</FONT></TD></TR></TABLE>>,
        likec4_id=tuf,
        likec4_level=0,
        margin="0.223,0.223",
        width=4.445];
    tufclient -> tuf [arrowhead=normal,
        label=<<TABLE FIXEDSIZE="TRUE" WIDTH="168" HEIGHT="25" BORDER="0" CELLPADDING="0" CELLSPACING="0" BGCOLOR="#18191BA0"><TR><TD ALIGN="TEXT" BALIGN="LEFT"><FONT POINT-SIZE="14">Refreshes TUF metadata</FONT></TD></TR></TABLE>>,
        likec4_id="3zuxcn",
        minlen=1,
        style=dashed];
    tufcache [fixedsize=true,
        height=2.5,
        label=<<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">TUF Root Cache</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#bfdbfe">Local File System</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#bfdbfe">Sigstore trust data that the sigstore library<BR/>fetches and keeps. With --offline it is used<BR/>unchecked</FONT></TD></TR></TABLE>>,
        likec4_id="skillsign.tufCache",
        likec4_level=0,
        margin="0.223,0",
        penwidth=2,
        shape=cylinder,
        width=4.445];
    tufclient -> tufcache [arrowhead=normal,
        label=<<TABLE FIXEDSIZE="TRUE" WIDTH="182" HEIGHT="42" BORDER="0" CELLPADDING="0" CELLSPACING="0" BGCOLOR="#18191BA0"><TR><TD ALIGN="TEXT" BALIGN="LEFT"><FONT POINT-SIZE="14">Uses cached trust data<BR/>through the sigstore library</FONT></TD></TR></TABLE>>,
        likec4_id="1b9w9yv",
        minlen=1,
        style=dashed,
        weight=2];
    rekorclient -> rekor [arrowhead=normal,
        label=<<TABLE FIXEDSIZE="TRUE" WIDTH="221" HEIGHT="25" BORDER="0" CELLPADDING="0" CELLSPACING="0" BGCOLOR="#18191BA0"><TR><TD ALIGN="TEXT" BALIGN="LEFT"><FONT POINT-SIZE="14">Fetches a log entry in strict mode</FONT></TD></TR></TABLE>>,
        likec4_id="1yk4lsn",
        style=dashed];
}
`;case`skillsignContainers`:return`digraph {
    graph [TBbalance=min,
        bgcolor=transparent,
        compound=true,
        fontname=Arial,
        fontsize=20,
        labeljust=l,
        labelloc=t,
        layout=dot,
        likec4_viewId=skillsignContainers,
        nodesep=1.528,
        outputorder=nodesfirst,
        pad=0.209,
        rankdir=TB,
        ranksep=1.667,
        splines=spline
    ];
    node [color="#2563eb",
        fillcolor="#3b82f6",
        fontcolor="#eff6ff",
        fontname=Arial,
        penwidth=0,
        shape=rect,
        style=filled
    ];
    edge [arrowsize=0.75,
        color="#8D8D8D",
        fontcolor="#C9C9C9",
        fontname=Arial,
        fontsize=14,
        penwidth=2,
        style=""
    ];
    subgraph cluster_skillsign {
        graph [color="#0b3c57",
            fillcolor="#0d4b6c",
            label=<<FONT POINT-SIZE="11" COLOR="#b6ecf7b3"><B>SKILLSIGN</B></FONT>>,
            likec4_depth=1,
            likec4_id=skillsign,
            likec4_level=0,
            margin=40,
            style=filled
        ];
        cli [fixedsize=true,
            group=skillsign,
            height=2.5,
            label=<<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">SkillSign CLI</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#bfdbfe">Python, Click</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#bfdbfe">Command-line tool with sign, verify,<BR/>inspect, unsign, auth login, auth status<BR/>and hook claude-code commands (Section<BR/>9.1)</FONT></TD></TR></TABLE>>,
            likec4_id="skillsign.cli",
            likec4_level=1,
            margin="0.223,0.223",
            width=4.445];
        skillfiles [fixedsize=true,
            group=skillsign,
            height=2.5,
            label=<<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Skill File Store</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#bfdbfe">Local File System</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#bfdbfe">Skill directories with their skillsign.yaml<BR/>manifests and .skillsign sidecars, and trust<BR/>policy files</FONT></TD></TR></TABLE>>,
            likec4_id="skillsign.skillFiles",
            likec4_level=1,
            margin="0.223,0",
            penwidth=2,
            shape=cylinder,
            width=4.445];
        tufcache [fixedsize=true,
            group=skillsign,
            height=2.5,
            label=<<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">TUF Root Cache</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#bfdbfe">Local File System</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#bfdbfe">Sigstore trust data that the sigstore library<BR/>fetches and keeps. With --offline it is used<BR/>unchecked</FONT></TD></TR></TABLE>>,
            likec4_id="skillsign.tufCache",
            likec4_level=1,
            margin="0.223,0",
            penwidth=2,
            shape=cylinder,
            width=4.445];
    }
    skillauthor [color="#7E451D",
        fillcolor="#A35829",
        fixedsize=true,
        fontcolor="#FFE0C2",
        height=2.5,
        label=<<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Skill Author</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#f9b27c">A developer or CI workflow that signs<BR/>skills for distribution</FONT></TD></TR></TABLE>>,
        likec4_id=skillAuthor,
        likec4_level=0,
        margin="0.223,0.223",
        width=4.445];
    skillauthor -> cli [arrowhead=normal,
        label=<<TABLE FIXEDSIZE="TRUE" WIDTH="186" HEIGHT="25" BORDER="0" CELLPADDING="0" CELLSPACING="0" BGCOLOR="#18191BA0"><TR><TD ALIGN="TEXT" BALIGN="LEFT"><FONT POINT-SIZE="14">Signs SKILL.md files via CLI</FONT></TD></TR></TABLE>>,
        likec4_id="1iil0v8",
        minlen=1,
        style=dashed];
    skillconsumer [color="#7E451D",
        fillcolor="#A35829",
        fixedsize=true,
        fontcolor="#FFE0C2",
        height=2.5,
        label=<<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Skill Consumer</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#f9b27c">A developer who installs and uses signed<BR/>skills in Claude Code</FONT></TD></TR></TABLE>>,
        likec4_id=skillConsumer,
        likec4_level=0,
        margin="0.223,0.223",
        width=4.445];
    skillconsumer -> cli [arrowhead=normal,
        label=<<TABLE FIXEDSIZE="TRUE" WIDTH="203" HEIGHT="25" BORDER="0" CELLPADDING="0" CELLSPACING="0" BGCOLOR="#18191BA0"><TR><TD ALIGN="TEXT" BALIGN="LEFT"><FONT POINT-SIZE="14">Verifies skill signatures via CLI</FONT></TD></TR></TABLE>>,
        likec4_id=nb9f4f,
        minlen=1,
        style=dashed];
    claudecode [color="#475569",
        fillcolor="#64748b",
        fixedsize=true,
        fontcolor="#f8fafc",
        height=2.5,
        label=<<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Claude Code</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#cbd5e1">Anthropic CLI that loads and executes<BR/>SKILL.md files as instructions. It asks<BR/>SkillSign first only where the hook is<BR/>configured</FONT></TD></TR></TABLE>>,
        likec4_id=claudeCode,
        likec4_level=0,
        margin="0.223,0.223",
        width=4.445];
    claudecode -> cli [arrowhead=normal,
        label=<<TABLE FIXEDSIZE="TRUE" WIDTH="196" HEIGHT="42" BORDER="0" CELLPADDING="0" CELLSPACING="0" BGCOLOR="#18191BA0"><TR><TD ALIGN="TEXT" BALIGN="LEFT"><FONT POINT-SIZE="14">Runs the hook before loading<BR/>a skill, when configured</FONT></TD></TR></TABLE>>,
        likec4_id="1wvrnrr",
        minlen=1,
        style=dashed];
    cli -> skillfiles [arrowhead=normal,
        label=<<TABLE FIXEDSIZE="TRUE" WIDTH="189" HEIGHT="42" BORDER="0" CELLPADDING="0" CELLSPACING="0" BGCOLOR="#18191BA0"><TR><TD ALIGN="TEXT" BALIGN="LEFT"><FONT POINT-SIZE="14">Reads skills, manifests and<BR/>policies, and writes sidecars</FONT></TD></TR></TABLE>>,
        likec4_id=ysfp8o,
        minlen=1,
        style=dashed,
        weight=2];
    cli -> tufcache [arrowhead=normal,
        label=<<TABLE FIXEDSIZE="TRUE" WIDTH="150" HEIGHT="42" BORDER="0" CELLPADDING="0" CELLSPACING="0" BGCOLOR="#18191BA0"><TR><TD ALIGN="TEXT" BALIGN="LEFT"><FONT POINT-SIZE="14">Reads and writes<BR/>cached TUF metadata</FONT></TD></TR></TABLE>>,
        likec4_id="1vjp0vb",
        minlen=1,
        style=dashed,
        weight=2];
    github [color="#475569",
        fillcolor="#64748b",
        fixedsize=true,
        fontcolor="#f8fafc",
        height=2.5,
        label=<<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">GitHub Actions OIDC</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#cbd5e1">CI identity provider: GitHub Actions<BR/>runtime issues OIDC tokens encoding the<BR/>exact repo, workflow, and branch. Fulcio<BR/>verifies these tokens and issues<BR/>certificates with URI SANs (e.g.,</FONT></TD></TR></TABLE>>,
        likec4_id=github,
        likec4_level=0,
        margin="0.223,0.223",
        width=4.445];
    cli -> github [arrowhead=normal,
        label=<<TABLE FIXEDSIZE="TRUE" WIDTH="183" HEIGHT="42" BORDER="0" CELLPADDING="0" CELLSPACING="0" BGCOLOR="#18191BA0"><TR><TD ALIGN="TEXT" BALIGN="LEFT"><FONT POINT-SIZE="14">Authenticates CI<BR/>workflows via OIDC/HTTPS</FONT></TD></TR></TABLE>>,
        likec4_id=q4ylol,
        minlen=1,
        style=dashed];
    sigstoredex [color="#475569",
        fillcolor="#64748b",
        fixedsize=true,
        fontcolor="#f8fafc",
        height=2.5,
        label=<<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Sigstore Dex (OAuth)</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#cbd5e1">Interactive identity provider: Sigstore-<BR/>hosted Dex instance<BR/>(oauth2.sigstore.dev/auth) that federates<BR/>to other OAuth providers, GitHub among<BR/>them. Fulcio issues certificates with email</FONT></TD></TR></TABLE>>,
        likec4_id=sigstoreDex,
        likec4_level=0,
        margin="0.223,0.223",
        width=4.445];
    cli -> sigstoredex [arrowhead=normal,
        label=<<TABLE FIXEDSIZE="TRUE" WIDTH="198" HEIGHT="42" BORDER="0" CELLPADDING="0" CELLSPACING="0" BGCOLOR="#18191BA0"><TR><TD ALIGN="TEXT" BALIGN="LEFT"><FONT POINT-SIZE="14">Authenticates developers via<BR/>browser-based OAuth/HTTPS</FONT></TD></TR></TABLE>>,
        likec4_id=p0ypx7,
        minlen=1,
        style=dashed];
    fulcio [color="#475569",
        fillcolor="#64748b",
        fixedsize=true,
        fontcolor="#f8fafc",
        height=2.5,
        label=<<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Fulcio CA</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#cbd5e1">Sigstore certificate authority that issues<BR/>short-lived certificates binding a verified<BR/>OIDC identity to an ephemeral public key</FONT></TD></TR></TABLE>>,
        likec4_id=fulcio,
        likec4_level=0,
        margin="0.223,0.223",
        width=4.445];
    cli -> fulcio [arrowhead=normal,
        label=<<TABLE FIXEDSIZE="TRUE" WIDTH="180" HEIGHT="42" BORDER="0" CELLPADDING="0" CELLSPACING="0" BGCOLOR="#18191BA0"><TR><TD ALIGN="TEXT" BALIGN="LEFT"><FONT POINT-SIZE="14">Obtains short-lived signing<BR/>certificates via HTTPS</FONT></TD></TR></TABLE>>,
        likec4_id=lrh2be,
        minlen=1,
        style=dashed];
    rekor [color="#475569",
        fillcolor="#64748b",
        fixedsize=true,
        fontcolor="#f8fafc",
        height=2.5,
        label=<<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Rekor Transparency Log</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#cbd5e1">Append-only, publicly auditable log<BR/>recording signatures, certificates, and<BR/>digests</FONT></TD></TR></TABLE>>,
        likec4_id=rekor,
        likec4_level=0,
        margin="0.223,0.223",
        width=4.445];
    cli -> rekor [arrowhead=normal,
        label=<<TABLE FIXEDSIZE="TRUE" WIDTH="227" HEIGHT="42" BORDER="0" CELLPADDING="0" CELLSPACING="0" BGCOLOR="#18191BA0"><TR><TD ALIGN="TEXT" BALIGN="LEFT"><FONT POINT-SIZE="14">Submits and queries transparency<BR/>log entries via HTTPS</FONT></TD></TR></TABLE>>,
        likec4_id="1n0842p",
        minlen=1,
        style=dashed];
    tuf [color="#475569",
        fillcolor="#64748b",
        fixedsize=true,
        fontcolor="#f8fafc",
        height=2.5,
        label=<<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">TUF Root</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#cbd5e1">The Update Framework root of trust<BR/>distributing Sigstore public keys</FONT></TD></TR></TABLE>>,
        likec4_id=tuf,
        likec4_level=0,
        margin="0.223,0.223",
        width=4.445];
    cli -> tuf [arrowhead=normal,
        label=<<TABLE FIXEDSIZE="TRUE" WIDTH="140" HEIGHT="42" BORDER="0" CELLPADDING="0" CELLSPACING="0" BGCOLOR="#18191BA0"><TR><TD ALIGN="TEXT" BALIGN="LEFT"><FONT POINT-SIZE="14">Fetches TUF root<BR/>metadata via HTTPS</FONT></TD></TR></TABLE>>,
        likec4_id="17vwa6f",
        minlen=1,
        style=dashed];
}
`;case`index`:return`digraph {
    graph [TBbalance=min,
        bgcolor=transparent,
        compound=true,
        fontname=Arial,
        fontsize=20,
        labeljust=l,
        labelloc=t,
        layout=dot,
        likec4_viewId=index,
        nodesep=1.528,
        outputorder=nodesfirst,
        pad=0.209,
        rankdir=TB,
        ranksep=1.667,
        splines=spline
    ];
    node [color="#2563eb",
        fillcolor="#3b82f6",
        fontcolor="#eff6ff",
        fontname=Arial,
        penwidth=0,
        shape=rect,
        style=filled
    ];
    edge [arrowsize=0.75,
        color="#8D8D8D",
        fontcolor="#C9C9C9",
        fontname=Arial,
        fontsize=14,
        penwidth=2,
        style=""
    ];
    skillauthor [color="#7E451D",
        fillcolor="#A35829",
        fixedsize=true,
        fontcolor="#FFE0C2",
        height=2.5,
        label=<<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Skill Author</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#f9b27c">A developer or CI workflow that signs<BR/>skills for distribution</FONT></TD></TR></TABLE>>,
        likec4_id=skillAuthor,
        likec4_level=0,
        margin="0.223,0.223",
        width=4.445];
    skillsign [color="#0369a1",
        fillcolor="#0284c7",
        fixedsize=true,
        fontcolor="#f0f9ff",
        height=2.5,
        label=<<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">SkillSign</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#B6ECF7">Cryptographic signing and verification<BR/>system for Claude Code SKILL.md files<BR/>using Sigstore keyless signing</FONT></TD></TR></TABLE>>,
        likec4_id=skillsign,
        likec4_level=0,
        margin="0.223,0.223",
        width=4.445];
    skillauthor -> skillsign [arrowhead=normal,
        label=<<TABLE FIXEDSIZE="TRUE" WIDTH="201" HEIGHT="25" BORDER="0" CELLPADDING="0" CELLSPACING="0" BGCOLOR="#18191BA0"><TR><TD ALIGN="TEXT" BALIGN="LEFT"><FONT POINT-SIZE="14">Signs skill files for distribution</FONT></TD></TR></TABLE>>,
        likec4_id=qk5ay4,
        minlen=1,
        style=dashed];
    skillconsumer [color="#7E451D",
        fillcolor="#A35829",
        fixedsize=true,
        fontcolor="#FFE0C2",
        height=2.5,
        label=<<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Skill Consumer</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#f9b27c">A developer who installs and uses signed<BR/>skills in Claude Code</FONT></TD></TR></TABLE>>,
        likec4_id=skillConsumer,
        likec4_level=0,
        margin="0.223,0.223",
        width=4.445];
    skillconsumer -> skillsign [arrowhead=normal,
        label=<<TABLE FIXEDSIZE="TRUE" WIDTH="189" HEIGHT="25" BORDER="0" CELLPADDING="0" CELLSPACING="0" BGCOLOR="#18191BA0"><TR><TD ALIGN="TEXT" BALIGN="LEFT"><FONT POINT-SIZE="14">Verifies skill file authenticity</FONT></TD></TR></TABLE>>,
        likec4_id=fz387b,
        minlen=1,
        style=dashed];
    claudecode [color="#475569",
        fillcolor="#64748b",
        fixedsize=true,
        fontcolor="#f8fafc",
        height=2.5,
        label=<<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Claude Code</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#cbd5e1">Anthropic CLI that loads and executes<BR/>SKILL.md files as instructions. It asks<BR/>SkillSign first only where the hook is<BR/>configured</FONT></TD></TR></TABLE>>,
        likec4_id=claudeCode,
        likec4_level=0,
        margin="0.223,0.223",
        width=4.445];
    claudecode -> skillsign [arrowhead=normal,
        label=<<TABLE FIXEDSIZE="TRUE" WIDTH="201" HEIGHT="42" BORDER="0" CELLPADDING="0" CELLSPACING="0" BGCOLOR="#18191BA0"><TR><TD ALIGN="TEXT" BALIGN="LEFT"><FONT POINT-SIZE="14">Asks whether a skill may load,<BR/>when the hook is configured</FONT></TD></TR></TABLE>>,
        likec4_id=sdmgbj,
        minlen=1,
        style=dashed];
    github [color="#475569",
        fillcolor="#64748b",
        fixedsize=true,
        fontcolor="#f8fafc",
        height=2.5,
        label=<<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">GitHub Actions OIDC</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#cbd5e1">CI identity provider: GitHub Actions<BR/>runtime issues OIDC tokens encoding the<BR/>exact repo, workflow, and branch. Fulcio<BR/>verifies these tokens and issues<BR/>certificates with URI SANs (e.g.,</FONT></TD></TR></TABLE>>,
        likec4_id=github,
        likec4_level=0,
        margin="0.223,0.223",
        width=4.445];
    skillsign -> github [arrowhead=normal,
        label=<<TABLE FIXEDSIZE="TRUE" WIDTH="181" HEIGHT="42" BORDER="0" CELLPADDING="0" CELLSPACING="0" BGCOLOR="#18191BA0"><TR><TD ALIGN="TEXT" BALIGN="LEFT"><FONT POINT-SIZE="14">Authenticates CI<BR/>workflows via OIDC tokens</FONT></TD></TR></TABLE>>,
        likec4_id="1vlysst",
        minlen=1,
        style=dashed];
    sigstoredex [color="#475569",
        fillcolor="#64748b",
        fixedsize=true,
        fontcolor="#f8fafc",
        height=2.5,
        label=<<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Sigstore Dex (OAuth)</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#cbd5e1">Interactive identity provider: Sigstore-<BR/>hosted Dex instance<BR/>(oauth2.sigstore.dev/auth) that federates<BR/>to other OAuth providers, GitHub among<BR/>them. Fulcio issues certificates with email</FONT></TD></TR></TABLE>>,
        likec4_id=sigstoreDex,
        likec4_level=0,
        margin="0.223,0.223",
        width=4.445];
    skillsign -> sigstoredex [arrowhead=normal,
        label=<<TABLE FIXEDSIZE="TRUE" WIDTH="173" HEIGHT="42" BORDER="0" CELLPADDING="0" CELLSPACING="0" BGCOLOR="#18191BA0"><TR><TD ALIGN="TEXT" BALIGN="LEFT"><FONT POINT-SIZE="14">Authenticates developers<BR/>via browser-based OAuth</FONT></TD></TR></TABLE>>,
        likec4_id="1q0ilkj",
        minlen=1,
        style=dashed];
    fulcio [color="#475569",
        fillcolor="#64748b",
        fixedsize=true,
        fontcolor="#f8fafc",
        height=2.5,
        label=<<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Fulcio CA</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#cbd5e1">Sigstore certificate authority that issues<BR/>short-lived certificates binding a verified<BR/>OIDC identity to an ephemeral public key</FONT></TD></TR></TABLE>>,
        likec4_id=fulcio,
        likec4_level=0,
        margin="0.223,0.223",
        width=4.445];
    skillsign -> fulcio [arrowhead=normal,
        label=<<TABLE FIXEDSIZE="TRUE" WIDTH="182" HEIGHT="25" BORDER="0" CELLPADDING="0" CELLSPACING="0" BGCOLOR="#18191BA0"><TR><TD ALIGN="TEXT" BALIGN="LEFT"><FONT POINT-SIZE="14">Obtains signing certificates</FONT></TD></TR></TABLE>>,
        likec4_id="1rjf9pu",
        minlen=1,
        style=dashed];
    rekor [color="#475569",
        fillcolor="#64748b",
        fixedsize=true,
        fontcolor="#f8fafc",
        height=2.5,
        label=<<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Rekor Transparency Log</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#cbd5e1">Append-only, publicly auditable log<BR/>recording signatures, certificates, and<BR/>digests</FONT></TD></TR></TABLE>>,
        likec4_id=rekor,
        likec4_level=0,
        margin="0.223,0.223",
        width=4.445];
    skillsign -> rekor [arrowhead=normal,
        label=<<TABLE FIXEDSIZE="TRUE" WIDTH="141" HEIGHT="42" BORDER="0" CELLPADDING="0" CELLSPACING="0" BGCOLOR="#18191BA0"><TR><TD ALIGN="TEXT" BALIGN="LEFT"><FONT POINT-SIZE="14">Records and queries<BR/>signed artifacts</FONT></TD></TR></TABLE>>,
        likec4_id="4b3s89",
        minlen=1,
        style=dashed];
    tuf [color="#475569",
        fillcolor="#64748b",
        fixedsize=true,
        fontcolor="#f8fafc",
        height=2.5,
        label=<<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">TUF Root</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#cbd5e1">The Update Framework root of trust<BR/>distributing Sigstore public keys</FONT></TD></TR></TABLE>>,
        likec4_id=tuf,
        likec4_level=0,
        margin="0.223,0.223",
        width=4.445];
    skillsign -> tuf [arrowhead=normal,
        label=<<TABLE FIXEDSIZE="TRUE" WIDTH="200" HEIGHT="25" BORDER="0" CELLPADDING="0" CELLSPACING="0" BGCOLOR="#18191BA0"><TR><TD ALIGN="TEXT" BALIGN="LEFT"><FONT POINT-SIZE="14">Retrieves trusted signing keys</FONT></TD></TR></TABLE>>,
        likec4_id=dyn8gf,
        minlen=1,
        style=dashed];
}
`;case`errorIdentityMismatch`:return`digraph {
  likec4_viewId = "errorIdentityMismatch";
  bgcolor = "transparent";
  layout = "dot";
  compound = true;
  rankdir = "LR";
  splines = "spline";
  outputorder = "nodesfirst";
  nodesep = 1.528;
  ranksep = 1.667;
  pad = 0.209;
  fontname = "Arial";
  ordering = "in";
  graph [
    fontsize = 20;
    labeljust = "l";
    labelloc = "t";
  ];
  edge [
    arrowsize = 0.75;
    fontname = "Arial";
    fontsize = 14;
    penwidth = 2;
    color = "#8D8D8D";
    fontcolor = "#C9C9C9";
    style = "dashed";
  ];
  node [
    fontname = "Arial";
    shape = "rect";
    fillcolor = "#3b82f6";
    fontcolor = "#eff6ff";
    color = "#2563eb";
    style = "filled";
    penwidth = 0;
  ];
  "skillconsumer" [
    likec4_id = "skillConsumer";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Skill Consumer</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#f9b27c">A developer who installs and uses signed<BR/>skills in Claude Code</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#A35829";
    fontcolor = "#FFE0C2";
    color = "#7E451D";
  ];
  "verificationengine" [
    likec4_id = "skillsign.cli.verificationEngine";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Verification Engine</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">ECDSA P-256, X.509</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">presentation/verify.py and<BR/>domain/verify.py. Checks the files,<BR/>signature, signed entry timestamp (SET),<BR/>certificate chain, signer and issuer, skill_id<BR/>owner and policy (Section 8.2).</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#6366f1";
    fontcolor = "#eef2ff";
    color = "#4f46e5";
  ];
  "sidecarmanager" [
    likec4_id = "skillsign.cli.sidecarManager";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Sidecar Manager</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">YAML 1.2</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">domain/sidecar.py and infra/sidecar.py.<BR/>Version 2 sidecars of at most 512 KiB,<BR/>accepted only as sign writes them, and<BR/>written atomically.</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#6366f1";
    fontcolor = "#eef2ff";
    color = "#4f46e5";
  ];
  "skillfiles" [
    likec4_id = "skillsign.skillFiles";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Skill File Store</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#bfdbfe">Local File System</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#bfdbfe">Skill directories with their skillsign.yaml<BR/>manifests and .skillsign sidecars, and trust<BR/>policy files</FONT></TD></TR></TABLE>>;
    margin = "0.223,0";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#3b82f6";
    fontcolor = "#eff6ff";
    color = "#2563eb";
    penwidth = 2;
    shape = "cylinder";
  ];
  "skilltree" [
    likec4_id = "skillsign.cli.skillTree";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Skill Tree and Digest</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">SHA-256, RFC 8785</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">domain/skill_tree.py, domain/digest.py<BR/>and infra/skill_tree.py. Walks a skill<BR/>directory without following links, hashes<BR/>every file but the sidecar, and computes<BR/>SHA-256 over "skillsign:v2", the canonical</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#6366f1";
    fontcolor = "#eef2ff";
    color = "#4f46e5";
  ];
  "skillconsumer" -> "verificationengine" [
    likec4_id = "step-01";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>0</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Runs: skillsign verify --signer<BR/>you@example.com --signer-issuer<BR/>https://github.com/login/oauth<BR/>./SKILL.md</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "verificationengine" -> "sidecarmanager" [
    likec4_id = "step-02";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>1</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Reads and parses the sidecar</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "sidecarmanager" -> "skillfiles" [
    likec4_id = "step-03";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>2</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Reads SKILL.md.skillsign</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "verificationengine" -> "skilltree" [
    likec4_id = "step-04";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>3</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Reads and hashes the files</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "skillfiles" -> "skilltree" [
    likec4_id = "step-05";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>4</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Reads the skill directory</FONT></TD></TR></TABLE>>;
    arrowtail = "normal";
    dir = "back";
  ];
  "verificationengine" -> "verificationengine" [
    likec4_id = "step-06";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>5</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Compares the certificate with the signer<BR/>(step 9)</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "skillconsumer" -> "verificationengine" [
    likec4_id = "step-07";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>6</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">IDENTITY_MISMATCH, exit code 1</FONT></TD></TR></TABLE>>;
    arrowtail = "normal";
    dir = "back";
  ];
}`;case`errorInvalidCert`:return`digraph {
  likec4_viewId = "errorInvalidCert";
  bgcolor = "transparent";
  layout = "dot";
  compound = true;
  rankdir = "LR";
  splines = "spline";
  outputorder = "nodesfirst";
  nodesep = 1.528;
  ranksep = 1.667;
  pad = 0.209;
  fontname = "Arial";
  ordering = "in";
  graph [
    fontsize = 20;
    labeljust = "l";
    labelloc = "t";
  ];
  edge [
    arrowsize = 0.75;
    fontname = "Arial";
    fontsize = 14;
    penwidth = 2;
    color = "#8D8D8D";
    fontcolor = "#C9C9C9";
    style = "dashed";
  ];
  node [
    fontname = "Arial";
    shape = "rect";
    fillcolor = "#3b82f6";
    fontcolor = "#eff6ff";
    color = "#2563eb";
    style = "filled";
    penwidth = 0;
  ];
  "skillconsumer" [
    likec4_id = "skillConsumer";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Skill Consumer</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#f9b27c">A developer who installs and uses signed<BR/>skills in Claude Code</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#A35829";
    fontcolor = "#FFE0C2";
    color = "#7E451D";
  ];
  "verificationengine" [
    likec4_id = "skillsign.cli.verificationEngine";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Verification Engine</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">ECDSA P-256, X.509</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">presentation/verify.py and<BR/>domain/verify.py. Checks the files,<BR/>signature, signed entry timestamp (SET),<BR/>certificate chain, signer and issuer, skill_id<BR/>owner and policy (Section 8.2).</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#6366f1";
    fontcolor = "#eef2ff";
    color = "#4f46e5";
  ];
  "sidecarmanager" [
    likec4_id = "skillsign.cli.sidecarManager";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Sidecar Manager</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">YAML 1.2</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">domain/sidecar.py and infra/sidecar.py.<BR/>Version 2 sidecars of at most 512 KiB,<BR/>accepted only as sign writes them, and<BR/>written atomically.</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#6366f1";
    fontcolor = "#eef2ff";
    color = "#4f46e5";
  ];
  "skillfiles" [
    likec4_id = "skillsign.skillFiles";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Skill File Store</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#bfdbfe">Local File System</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#bfdbfe">Skill directories with their skillsign.yaml<BR/>manifests and .skillsign sidecars, and trust<BR/>policy files</FONT></TD></TR></TABLE>>;
    margin = "0.223,0";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#3b82f6";
    fontcolor = "#eff6ff";
    color = "#2563eb";
    penwidth = 2;
    shape = "cylinder";
  ];
  "skilltree" [
    likec4_id = "skillsign.cli.skillTree";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Skill Tree and Digest</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">SHA-256, RFC 8785</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">domain/skill_tree.py, domain/digest.py<BR/>and infra/skill_tree.py. Walks a skill<BR/>directory without following links, hashes<BR/>every file but the sidecar, and computes<BR/>SHA-256 over "skillsign:v2", the canonical</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#6366f1";
    fontcolor = "#eef2ff";
    color = "#4f46e5";
  ];
  "tufclient" [
    likec4_id = "skillsign.cli.tufClient";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">TUF Client</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">TUF, HTTPS</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">infra/tuf.py. Gets the Sigstore trust root,<BR/>with the Fulcio certificates and Rekor keys.<BR/>If it cannot be refreshed, verification fails.<BR/>Cached data is used only with --offline.</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#6366f1";
    fontcolor = "#eef2ff";
    color = "#4f46e5";
  ];
  "rekorclient" [
    likec4_id = "skillsign.cli.rekorClient";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Rekor Client</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">HTTPS, JSON</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">infra/rekor.py. Checks the signed entry<BR/>timestamp against the Rekor keys, and in<BR/>strict mode fetches the log entry by its<BR/>index.</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#6366f1";
    fontcolor = "#eef2ff";
    color = "#4f46e5";
  ];
  "skillconsumer" -> "verificationengine" [
    likec4_id = "step-01";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>0</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Runs: skillsign verify --signer<BR/>you@example.com --signer-issuer<BR/>https://github.com/login/oauth<BR/>./SKILL.md</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "verificationengine" -> "sidecarmanager" [
    likec4_id = "step-02";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>1</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Reads and parses the sidecar</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "sidecarmanager" -> "skillfiles" [
    likec4_id = "step-03";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>2</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Reads SKILL.md.skillsign</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "verificationengine" -> "skilltree" [
    likec4_id = "step-04";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>3</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Reads and hashes the files</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "skillfiles" -> "skilltree" [
    likec4_id = "step-05";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>4</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Reads the skill directory</FONT></TD></TR></TABLE>>;
    arrowtail = "normal";
    dir = "back";
  ];
  "verificationengine" -> "tufclient" [
    likec4_id = "step-06";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>5</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Gets the Sigstore trust root</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "verificationengine" -> "rekorclient" [
    likec4_id = "step-07";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>6</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Checks the signed entry timestamp</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "skillconsumer" -> "verificationengine" [
    likec4_id = "step-08";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>7</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">INVALID_CERT, exit code 1</FONT></TD></TR></TABLE>>;
    arrowtail = "normal";
    dir = "back";
  ];
}`;case`errorInvalidManifest`:return`digraph {
  likec4_viewId = "errorInvalidManifest";
  bgcolor = "transparent";
  layout = "dot";
  compound = true;
  rankdir = "LR";
  splines = "spline";
  outputorder = "nodesfirst";
  nodesep = 1.528;
  ranksep = 1.667;
  pad = 0.209;
  fontname = "Arial";
  ordering = "in";
  graph [
    fontsize = 20;
    labeljust = "l";
    labelloc = "t";
  ];
  edge [
    arrowsize = 0.75;
    fontname = "Arial";
    fontsize = 14;
    penwidth = 2;
    color = "#8D8D8D";
    fontcolor = "#C9C9C9";
    style = "dashed";
  ];
  node [
    fontname = "Arial";
    shape = "rect";
    fillcolor = "#3b82f6";
    fontcolor = "#eff6ff";
    color = "#2563eb";
    style = "filled";
    penwidth = 0;
  ];
  "skillauthor" [
    likec4_id = "skillAuthor";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Skill Author</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#f9b27c">A developer or CI workflow that signs<BR/>skills for distribution</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#A35829";
    fontcolor = "#FFE0C2";
    color = "#7E451D";
  ];
  "signingengine" [
    likec4_id = "skillsign.cli.signingEngine";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Signing Engine</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">Python</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">presentation/sign.py and<BR/>domain/signing.py. The order of calls that<BR/>signs a skill (Section 7.2.1) and the sidecar<BR/>fields made from the answer.</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#6366f1";
    fontcolor = "#eef2ff";
    color = "#4f46e5";
  ];
  "skilltree" [
    likec4_id = "skillsign.cli.skillTree";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Skill Tree and Digest</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">SHA-256, RFC 8785</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">domain/skill_tree.py, domain/digest.py<BR/>and infra/skill_tree.py. Walks a skill<BR/>directory without following links, hashes<BR/>every file but the sidecar, and computes<BR/>SHA-256 over "skillsign:v2", the canonical</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#6366f1";
    fontcolor = "#eef2ff";
    color = "#4f46e5";
  ];
  "manifestreader" [
    likec4_id = "skillsign.cli.manifestReader";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Manifest Reader</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">YAML 1.2</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">domain/manifest.py and infra/manifest.py.<BR/>Reads skill_id and skill_version from<BR/>skillsign.yaml at signing time (Section 7.3).</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#6366f1";
    fontcolor = "#eef2ff";
    color = "#4f46e5";
  ];
  "skillfiles" [
    likec4_id = "skillsign.skillFiles";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Skill File Store</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#bfdbfe">Local File System</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#bfdbfe">Skill directories with their skillsign.yaml<BR/>manifests and .skillsign sidecars, and trust<BR/>policy files</FONT></TD></TR></TABLE>>;
    margin = "0.223,0";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#3b82f6";
    fontcolor = "#eff6ff";
    color = "#2563eb";
    penwidth = 2;
    shape = "cylinder";
  ];
  "skillauthor" -> "signingengine" [
    likec4_id = "step-01";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>0</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Runs: skillsign sign ./SKILL.md</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "signingengine" -> "skilltree" [
    likec4_id = "step-02";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>1</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Reads and hashes the files</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "signingengine" -> "manifestreader" [
    likec4_id = "step-03";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>2</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Reads and validates the manifest</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "manifestreader" -> "skillfiles" [
    likec4_id = "step-04";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>3</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Reads skillsign.yaml, which fails</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "skillauthor" -> "signingengine" [
    likec4_id = "step-05";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>4</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">CLI error, exit code 10</FONT></TD></TR></TABLE>>;
    arrowtail = "normal";
    dir = "back";
  ];
}`;case`errorInvalidSkillFile`:return`digraph {
  likec4_viewId = "errorInvalidSkillFile";
  bgcolor = "transparent";
  layout = "dot";
  compound = true;
  rankdir = "LR";
  splines = "spline";
  outputorder = "nodesfirst";
  nodesep = 1.528;
  ranksep = 1.667;
  pad = 0.209;
  fontname = "Arial";
  ordering = "in";
  graph [
    fontsize = 20;
    labeljust = "l";
    labelloc = "t";
  ];
  edge [
    arrowsize = 0.75;
    fontname = "Arial";
    fontsize = 14;
    penwidth = 2;
    color = "#8D8D8D";
    fontcolor = "#C9C9C9";
    style = "dashed";
  ];
  node [
    fontname = "Arial";
    shape = "rect";
    fillcolor = "#3b82f6";
    fontcolor = "#eff6ff";
    color = "#2563eb";
    style = "filled";
    penwidth = 0;
  ];
  "skillauthor" [
    likec4_id = "skillAuthor";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Skill Author</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#f9b27c">A developer or CI workflow that signs<BR/>skills for distribution</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#A35829";
    fontcolor = "#FFE0C2";
    color = "#7E451D";
  ];
  "signingengine" [
    likec4_id = "skillsign.cli.signingEngine";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Signing Engine</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">Python</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">presentation/sign.py and<BR/>domain/signing.py. The order of calls that<BR/>signs a skill (Section 7.2.1) and the sidecar<BR/>fields made from the answer.</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#6366f1";
    fontcolor = "#eef2ff";
    color = "#4f46e5";
  ];
  "skilltree" [
    likec4_id = "skillsign.cli.skillTree";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Skill Tree and Digest</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">SHA-256, RFC 8785</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">domain/skill_tree.py, domain/digest.py<BR/>and infra/skill_tree.py. Walks a skill<BR/>directory without following links, hashes<BR/>every file but the sidecar, and computes<BR/>SHA-256 over "skillsign:v2", the canonical</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#6366f1";
    fontcolor = "#eef2ff";
    color = "#4f46e5";
  ];
  "skillfiles" [
    likec4_id = "skillsign.skillFiles";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Skill File Store</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#bfdbfe">Local File System</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#bfdbfe">Skill directories with their skillsign.yaml<BR/>manifests and .skillsign sidecars, and trust<BR/>policy files</FONT></TD></TR></TABLE>>;
    margin = "0.223,0";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#3b82f6";
    fontcolor = "#eff6ff";
    color = "#2563eb";
    penwidth = 2;
    shape = "cylinder";
  ];
  "skillauthor" -> "signingengine" [
    likec4_id = "step-01";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>0</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Runs: skillsign sign ./SKILL.md</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "signingengine" -> "skilltree" [
    likec4_id = "step-02";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>1</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Reads and hashes the files</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "skilltree" -> "skillfiles" [
    likec4_id = "step-03";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>2</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Walks the skill directory</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "skillauthor" -> "signingengine" [
    likec4_id = "step-04";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>3</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">CLI error, exit code 10</FONT></TD></TR></TABLE>>;
    arrowtail = "normal";
    dir = "back";
  ];
}`;case`errorMalformedSidecar`:return`digraph {
  likec4_viewId = "errorMalformedSidecar";
  bgcolor = "transparent";
  layout = "dot";
  compound = true;
  rankdir = "LR";
  splines = "spline";
  outputorder = "nodesfirst";
  nodesep = 1.528;
  ranksep = 1.667;
  pad = 0.209;
  fontname = "Arial";
  ordering = "in";
  graph [
    fontsize = 20;
    labeljust = "l";
    labelloc = "t";
  ];
  edge [
    arrowsize = 0.75;
    fontname = "Arial";
    fontsize = 14;
    penwidth = 2;
    color = "#8D8D8D";
    fontcolor = "#C9C9C9";
    style = "dashed";
  ];
  node [
    fontname = "Arial";
    shape = "rect";
    fillcolor = "#3b82f6";
    fontcolor = "#eff6ff";
    color = "#2563eb";
    style = "filled";
    penwidth = 0;
  ];
  "skillconsumer" [
    likec4_id = "skillConsumer";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Skill Consumer</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#f9b27c">A developer who installs and uses signed<BR/>skills in Claude Code</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#A35829";
    fontcolor = "#FFE0C2";
    color = "#7E451D";
  ];
  "verificationengine" [
    likec4_id = "skillsign.cli.verificationEngine";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Verification Engine</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">ECDSA P-256, X.509</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">presentation/verify.py and<BR/>domain/verify.py. Checks the files,<BR/>signature, signed entry timestamp (SET),<BR/>certificate chain, signer and issuer, skill_id<BR/>owner and policy (Section 8.2).</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#6366f1";
    fontcolor = "#eef2ff";
    color = "#4f46e5";
  ];
  "sidecarmanager" [
    likec4_id = "skillsign.cli.sidecarManager";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Sidecar Manager</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">YAML 1.2</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">domain/sidecar.py and infra/sidecar.py.<BR/>Version 2 sidecars of at most 512 KiB,<BR/>accepted only as sign writes them, and<BR/>written atomically.</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#6366f1";
    fontcolor = "#eef2ff";
    color = "#4f46e5";
  ];
  "skillfiles" [
    likec4_id = "skillsign.skillFiles";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Skill File Store</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#bfdbfe">Local File System</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#bfdbfe">Skill directories with their skillsign.yaml<BR/>manifests and .skillsign sidecars, and trust<BR/>policy files</FONT></TD></TR></TABLE>>;
    margin = "0.223,0";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#3b82f6";
    fontcolor = "#eff6ff";
    color = "#2563eb";
    penwidth = 2;
    shape = "cylinder";
  ];
  "skillconsumer" -> "verificationengine" [
    likec4_id = "step-01";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>0</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Runs: skillsign verify --signer<BR/>you@example.com --signer-issuer<BR/>https://github.com/login/oauth<BR/>./SKILL.md</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "verificationengine" -> "sidecarmanager" [
    likec4_id = "step-02";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>1</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Reads and parses the sidecar</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "sidecarmanager" -> "skillfiles" [
    likec4_id = "step-03";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>2</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Reads SKILL.md.skillsign</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "skillconsumer" -> "verificationengine" [
    likec4_id = "step-04";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>3</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">MALFORMED_SIDECAR, exit code 1</FONT></TD></TR></TABLE>>;
    arrowtail = "normal";
    dir = "back";
  ];
}`;case`errorPolicyFail`:return`digraph {
  likec4_viewId = "errorPolicyFail";
  bgcolor = "transparent";
  layout = "dot";
  compound = true;
  rankdir = "LR";
  splines = "spline";
  outputorder = "nodesfirst";
  nodesep = 1.528;
  ranksep = 1.667;
  pad = 0.209;
  fontname = "Arial";
  ordering = "in";
  graph [
    fontsize = 20;
    labeljust = "l";
    labelloc = "t";
  ];
  edge [
    arrowsize = 0.75;
    fontname = "Arial";
    fontsize = 14;
    penwidth = 2;
    color = "#8D8D8D";
    fontcolor = "#C9C9C9";
    style = "dashed";
  ];
  node [
    fontname = "Arial";
    shape = "rect";
    fillcolor = "#3b82f6";
    fontcolor = "#eff6ff";
    color = "#2563eb";
    style = "filled";
    penwidth = 0;
  ];
  "skillconsumer" [
    likec4_id = "skillConsumer";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Skill Consumer</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#f9b27c">A developer who installs and uses signed<BR/>skills in Claude Code</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#A35829";
    fontcolor = "#FFE0C2";
    color = "#7E451D";
  ];
  "verificationengine" [
    likec4_id = "skillsign.cli.verificationEngine";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Verification Engine</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">ECDSA P-256, X.509</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">presentation/verify.py and<BR/>domain/verify.py. Checks the files,<BR/>signature, signed entry timestamp (SET),<BR/>certificate chain, signer and issuer, skill_id<BR/>owner and policy (Section 8.2).</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#6366f1";
    fontcolor = "#eef2ff";
    color = "#4f46e5";
  ];
  "policyengine" [
    likec4_id = "skillsign.cli.policyEngine";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Policy Engine</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">YAML 1.2</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">domain/policy.py and infra/policy.py.<BR/>Rules are read in order and the first match<BR/>decides; the default is deny. A rule names<BR/>signer with issuer, signer_org or, to deny,<BR/>skill_id, and may narrow by signer_repo,</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#6366f1";
    fontcolor = "#eef2ff";
    color = "#4f46e5";
  ];
  "skillconsumer" -> "verificationengine" [
    likec4_id = "step-01";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>0</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Runs: skillsign verify --policy<BR/>.skillsign-policy.yaml ./SKILL.md</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "verificationengine" -> "policyengine" [
    likec4_id = "step-02";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>1</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Applies the rules (step 12)</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "verificationengine" -> "policyengine" [
    likec4_id = "step-03";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>2</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Returns a deny</FONT></TD></TR></TABLE>>;
    arrowtail = "normal";
    dir = "back";
  ];
  "skillconsumer" -> "verificationengine" [
    likec4_id = "step-04";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>3</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">POLICY_FAIL, exit code 3</FONT></TD></TR></TABLE>>;
    arrowtail = "normal";
    dir = "back";
  ];
}`;case`errorSidecarExists`:return`digraph {
  likec4_viewId = "errorSidecarExists";
  bgcolor = "transparent";
  layout = "dot";
  compound = true;
  rankdir = "LR";
  splines = "spline";
  outputorder = "nodesfirst";
  nodesep = 1.528;
  ranksep = 1.667;
  pad = 0.209;
  fontname = "Arial";
  ordering = "in";
  graph [
    fontsize = 20;
    labeljust = "l";
    labelloc = "t";
  ];
  edge [
    arrowsize = 0.75;
    fontname = "Arial";
    fontsize = 14;
    penwidth = 2;
    color = "#8D8D8D";
    fontcolor = "#C9C9C9";
    style = "dashed";
  ];
  node [
    fontname = "Arial";
    shape = "rect";
    fillcolor = "#3b82f6";
    fontcolor = "#eff6ff";
    color = "#2563eb";
    style = "filled";
    penwidth = 0;
  ];
  "skillauthor" [
    likec4_id = "skillAuthor";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Skill Author</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#f9b27c">A developer or CI workflow that signs<BR/>skills for distribution</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#A35829";
    fontcolor = "#FFE0C2";
    color = "#7E451D";
  ];
  "signingengine" [
    likec4_id = "skillsign.cli.signingEngine";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Signing Engine</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">Python</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">presentation/sign.py and<BR/>domain/signing.py. The order of calls that<BR/>signs a skill (Section 7.2.1) and the sidecar<BR/>fields made from the answer.</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#6366f1";
    fontcolor = "#eef2ff";
    color = "#4f46e5";
  ];
  "skilltree" [
    likec4_id = "skillsign.cli.skillTree";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Skill Tree and Digest</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">SHA-256, RFC 8785</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">domain/skill_tree.py, domain/digest.py<BR/>and infra/skill_tree.py. Walks a skill<BR/>directory without following links, hashes<BR/>every file but the sidecar, and computes<BR/>SHA-256 over "skillsign:v2", the canonical</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#6366f1";
    fontcolor = "#eef2ff";
    color = "#4f46e5";
  ];
  "manifestreader" [
    likec4_id = "skillsign.cli.manifestReader";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Manifest Reader</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">YAML 1.2</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">domain/manifest.py and infra/manifest.py.<BR/>Reads skill_id and skill_version from<BR/>skillsign.yaml at signing time (Section 7.3).</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#6366f1";
    fontcolor = "#eef2ff";
    color = "#4f46e5";
  ];
  "sidecarmanager" [
    likec4_id = "skillsign.cli.sidecarManager";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Sidecar Manager</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">YAML 1.2</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">domain/sidecar.py and infra/sidecar.py.<BR/>Version 2 sidecars of at most 512 KiB,<BR/>accepted only as sign writes them, and<BR/>written atomically.</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#6366f1";
    fontcolor = "#eef2ff";
    color = "#4f46e5";
  ];
  "skillauthor" -> "signingengine" [
    likec4_id = "step-01";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>0</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Runs: skillsign sign ./SKILL.md</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "signingengine" -> "skilltree" [
    likec4_id = "step-02";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>1</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Reads and hashes the files</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "signingengine" -> "manifestreader" [
    likec4_id = "step-03";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>2</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Reads and validates the manifest</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "signingengine" -> "sidecarmanager" [
    likec4_id = "step-04";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>3</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Looks for a sidecar</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "skillauthor" -> "signingengine" [
    likec4_id = "step-05";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>4</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">CLI error, exit code 10</FONT></TD></TR></TABLE>>;
    arrowtail = "normal";
    dir = "back";
  ];
}`;case`errorSigningInfra`:return`digraph {
  likec4_viewId = "errorSigningInfra";
  bgcolor = "transparent";
  layout = "dot";
  compound = true;
  rankdir = "LR";
  splines = "spline";
  outputorder = "nodesfirst";
  nodesep = 1.528;
  ranksep = 1.667;
  pad = 0.209;
  fontname = "Arial";
  ordering = "in";
  graph [
    fontsize = 20;
    labeljust = "l";
    labelloc = "t";
  ];
  edge [
    arrowsize = 0.75;
    fontname = "Arial";
    fontsize = 14;
    penwidth = 2;
    color = "#8D8D8D";
    fontcolor = "#C9C9C9";
    style = "dashed";
  ];
  node [
    fontname = "Arial";
    shape = "rect";
    fillcolor = "#3b82f6";
    fontcolor = "#eff6ff";
    color = "#2563eb";
    style = "filled";
    penwidth = 0;
  ];
  "skillauthor" [
    likec4_id = "skillAuthor";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Skill Author</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#f9b27c">A developer or CI workflow that signs<BR/>skills for distribution</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#A35829";
    fontcolor = "#FFE0C2";
    color = "#7E451D";
  ];
  "signingengine" [
    likec4_id = "skillsign.cli.signingEngine";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Signing Engine</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">Python</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">presentation/sign.py and<BR/>domain/signing.py. The order of calls that<BR/>signs a skill (Section 7.2.1) and the sidecar<BR/>fields made from the answer.</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#6366f1";
    fontcolor = "#eef2ff";
    color = "#4f46e5";
  ];
  "authhandler" [
    likec4_id = "skillsign.cli.authHandler";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Auth Handler</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">OIDC</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">infra/auth.py. Takes the ambient<BR/>credential of a CI job if there is one, and<BR/>otherwise opens a browser to sign in<BR/>through Sigstore. No session is kept.</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#6366f1";
    fontcolor = "#eef2ff";
    color = "#4f46e5";
  ];
  "sigstoredex" [
    likec4_id = "sigstoreDex";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Sigstore Dex (OAuth)</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#cbd5e1">Interactive identity provider: Sigstore-<BR/>hosted Dex instance<BR/>(oauth2.sigstore.dev/auth) that federates<BR/>to other OAuth providers, GitHub among<BR/>them. Fulcio issues certificates with email</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#64748b";
    fontcolor = "#f8fafc";
    color = "#475569";
  ];
  "sigstoresigner" [
    likec4_id = "skillsign.cli.sigstoreSigner";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Sigstore Signer</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">sigstore SDK, ECDSA P-256</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">infra/signer.py. Has Fulcio certify an<BR/>ephemeral key, signs the digest with it and<BR/>logs it in Rekor version 1.</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#6366f1";
    fontcolor = "#eef2ff";
    color = "#4f46e5";
  ];
  "fulcio" [
    likec4_id = "fulcio";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Fulcio CA</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#cbd5e1">Sigstore certificate authority that issues<BR/>short-lived certificates binding a verified<BR/>OIDC identity to an ephemeral public key</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#64748b";
    fontcolor = "#f8fafc";
    color = "#475569";
  ];
  "rekor" [
    likec4_id = "rekor";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Rekor Transparency Log</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#cbd5e1">Append-only, publicly auditable log<BR/>recording signatures, certificates, and<BR/>digests</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#64748b";
    fontcolor = "#f8fafc";
    color = "#475569";
  ];
  "skillauthor" -> "signingengine" [
    likec4_id = "step-01";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>0</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Runs: skillsign sign ./SKILL.md</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "signingengine" -> "authhandler" [
    likec4_id = "step-02";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>1</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Requests an identity token</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "authhandler" -> "sigstoredex" [
    likec4_id = "step-03";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>2</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Sign-in may fail</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "signingengine" -> "sigstoresigner" [
    likec4_id = "step-04";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>3</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Has the digest signed and logged</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "sigstoresigner" -> "fulcio" [
    likec4_id = "step-05";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>4</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Certificate issuance may fail</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "sigstoresigner" -> "rekor" [
    likec4_id = "step-06";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>5</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">The log entry may fail</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "skillauthor" -> "signingengine" [
    likec4_id = "step-07";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>6</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">CLI error, exit code 10</FONT></TD></TR></TABLE>>;
    arrowtail = "normal";
    dir = "back";
  ];
}`;case`errorSkillIdMismatch`:return`digraph {
  likec4_viewId = "errorSkillIdMismatch";
  bgcolor = "transparent";
  layout = "dot";
  compound = true;
  rankdir = "LR";
  splines = "spline";
  outputorder = "nodesfirst";
  nodesep = 1.528;
  ranksep = 1.667;
  pad = 0.209;
  fontname = "Arial";
  ordering = "in";
  graph [
    fontsize = 20;
    labeljust = "l";
    labelloc = "t";
  ];
  edge [
    arrowsize = 0.75;
    fontname = "Arial";
    fontsize = 14;
    penwidth = 2;
    color = "#8D8D8D";
    fontcolor = "#C9C9C9";
    style = "dashed";
  ];
  node [
    fontname = "Arial";
    shape = "rect";
    fillcolor = "#3b82f6";
    fontcolor = "#eff6ff";
    color = "#2563eb";
    style = "filled";
    penwidth = 0;
  ];
  "skillconsumer" [
    likec4_id = "skillConsumer";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Skill Consumer</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#f9b27c">A developer who installs and uses signed<BR/>skills in Claude Code</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#A35829";
    fontcolor = "#FFE0C2";
    color = "#7E451D";
  ];
  "verificationengine" [
    likec4_id = "skillsign.cli.verificationEngine";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Verification Engine</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">ECDSA P-256, X.509</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">presentation/verify.py and<BR/>domain/verify.py. Checks the files,<BR/>signature, signed entry timestamp (SET),<BR/>certificate chain, signer and issuer, skill_id<BR/>owner and policy (Section 8.2).</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#6366f1";
    fontcolor = "#eef2ff";
    color = "#4f46e5";
  ];
  "sidecarmanager" [
    likec4_id = "skillsign.cli.sidecarManager";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Sidecar Manager</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">YAML 1.2</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">domain/sidecar.py and infra/sidecar.py.<BR/>Version 2 sidecars of at most 512 KiB,<BR/>accepted only as sign writes them, and<BR/>written atomically.</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#6366f1";
    fontcolor = "#eef2ff";
    color = "#4f46e5";
  ];
  "skillfiles" [
    likec4_id = "skillsign.skillFiles";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Skill File Store</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#bfdbfe">Local File System</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#bfdbfe">Skill directories with their skillsign.yaml<BR/>manifests and .skillsign sidecars, and trust<BR/>policy files</FONT></TD></TR></TABLE>>;
    margin = "0.223,0";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#3b82f6";
    fontcolor = "#eff6ff";
    color = "#2563eb";
    penwidth = 2;
    shape = "cylinder";
  ];
  "skilltree" [
    likec4_id = "skillsign.cli.skillTree";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Skill Tree and Digest</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">SHA-256, RFC 8785</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">domain/skill_tree.py, domain/digest.py<BR/>and infra/skill_tree.py. Walks a skill<BR/>directory without following links, hashes<BR/>every file but the sidecar, and computes<BR/>SHA-256 over "skillsign:v2", the canonical</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#6366f1";
    fontcolor = "#eef2ff";
    color = "#4f46e5";
  ];
  "skillconsumer" -> "verificationengine" [
    likec4_id = "step-01";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>0</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Runs: skillsign verify --signer<BR/>https://github.com/acme/tools/.github/workflows/sign.yml@refs/heads/main<BR/>--signer-issuer<BR/>https://token.actions.githubusercontent.com<BR/>./SKILL.md</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "verificationengine" -> "sidecarmanager" [
    likec4_id = "step-02";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>1</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Reads and parses the sidecar</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "sidecarmanager" -> "skillfiles" [
    likec4_id = "step-03";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>2</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Reads SKILL.md.skillsign</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "verificationengine" -> "skilltree" [
    likec4_id = "step-04";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>3</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Reads and hashes the files</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "skillfiles" -> "skilltree" [
    likec4_id = "step-05";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>4</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Reads the skill directory</FONT></TD></TR></TABLE>>;
    arrowtail = "normal";
    dir = "back";
  ];
  "verificationengine" -> "verificationengine" [
    likec4_id = "step-06";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>5</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Compares the owners</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "skillconsumer" -> "verificationengine" [
    likec4_id = "step-07";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>6</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">SKILL_ID_MISMATCH, exit code 1</FONT></TD></TR></TABLE>>;
    arrowtail = "normal";
    dir = "back";
  ];
}`;case`errorTampered`:return`digraph {
  likec4_viewId = "errorTampered";
  bgcolor = "transparent";
  layout = "dot";
  compound = true;
  rankdir = "LR";
  splines = "spline";
  outputorder = "nodesfirst";
  nodesep = 1.528;
  ranksep = 1.667;
  pad = 0.209;
  fontname = "Arial";
  ordering = "in";
  graph [
    fontsize = 20;
    labeljust = "l";
    labelloc = "t";
  ];
  edge [
    arrowsize = 0.75;
    fontname = "Arial";
    fontsize = 14;
    penwidth = 2;
    color = "#8D8D8D";
    fontcolor = "#C9C9C9";
    style = "dashed";
  ];
  node [
    fontname = "Arial";
    shape = "rect";
    fillcolor = "#3b82f6";
    fontcolor = "#eff6ff";
    color = "#2563eb";
    style = "filled";
    penwidth = 0;
  ];
  "skillconsumer" [
    likec4_id = "skillConsumer";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Skill Consumer</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#f9b27c">A developer who installs and uses signed<BR/>skills in Claude Code</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#A35829";
    fontcolor = "#FFE0C2";
    color = "#7E451D";
  ];
  "verificationengine" [
    likec4_id = "skillsign.cli.verificationEngine";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Verification Engine</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">ECDSA P-256, X.509</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">presentation/verify.py and<BR/>domain/verify.py. Checks the files,<BR/>signature, signed entry timestamp (SET),<BR/>certificate chain, signer and issuer, skill_id<BR/>owner and policy (Section 8.2).</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#6366f1";
    fontcolor = "#eef2ff";
    color = "#4f46e5";
  ];
  "sidecarmanager" [
    likec4_id = "skillsign.cli.sidecarManager";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Sidecar Manager</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">YAML 1.2</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">domain/sidecar.py and infra/sidecar.py.<BR/>Version 2 sidecars of at most 512 KiB,<BR/>accepted only as sign writes them, and<BR/>written atomically.</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#6366f1";
    fontcolor = "#eef2ff";
    color = "#4f46e5";
  ];
  "skillfiles" [
    likec4_id = "skillsign.skillFiles";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Skill File Store</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#bfdbfe">Local File System</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#bfdbfe">Skill directories with their skillsign.yaml<BR/>manifests and .skillsign sidecars, and trust<BR/>policy files</FONT></TD></TR></TABLE>>;
    margin = "0.223,0";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#3b82f6";
    fontcolor = "#eff6ff";
    color = "#2563eb";
    penwidth = 2;
    shape = "cylinder";
  ];
  "skilltree" [
    likec4_id = "skillsign.cli.skillTree";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Skill Tree and Digest</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">SHA-256, RFC 8785</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">domain/skill_tree.py, domain/digest.py<BR/>and infra/skill_tree.py. Walks a skill<BR/>directory without following links, hashes<BR/>every file but the sidecar, and computes<BR/>SHA-256 over "skillsign:v2", the canonical</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#6366f1";
    fontcolor = "#eef2ff";
    color = "#4f46e5";
  ];
  "skillconsumer" -> "verificationengine" [
    likec4_id = "step-01";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>0</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Runs: skillsign verify --signer<BR/>you@example.com --signer-issuer<BR/>https://github.com/login/oauth<BR/>./SKILL.md</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "verificationengine" -> "sidecarmanager" [
    likec4_id = "step-02";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>1</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Reads and parses the sidecar</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "sidecarmanager" -> "skillfiles" [
    likec4_id = "step-03";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>2</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Reads SKILL.md.skillsign</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "verificationengine" -> "skilltree" [
    likec4_id = "step-04";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>3</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Reads and hashes the files</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "skillfiles" -> "skilltree" [
    likec4_id = "step-05";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>4</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Reads the skill directory</FONT></TD></TR></TABLE>>;
    arrowtail = "normal";
    dir = "back";
  ];
  "skillconsumer" -> "verificationengine" [
    likec4_id = "step-06";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>5</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">TAMPERED, exit code 1</FONT></TD></TR></TABLE>>;
    arrowtail = "normal";
    dir = "back";
  ];
}`;case`errorUnsigned`:return`digraph {
  likec4_viewId = "errorUnsigned";
  bgcolor = "transparent";
  layout = "dot";
  compound = true;
  rankdir = "LR";
  splines = "spline";
  outputorder = "nodesfirst";
  nodesep = 1.528;
  ranksep = 1.667;
  pad = 0.209;
  fontname = "Arial";
  ordering = "in";
  graph [
    fontsize = 20;
    labeljust = "l";
    labelloc = "t";
  ];
  edge [
    arrowsize = 0.75;
    fontname = "Arial";
    fontsize = 14;
    penwidth = 2;
    color = "#8D8D8D";
    fontcolor = "#C9C9C9";
    style = "dashed";
  ];
  node [
    fontname = "Arial";
    shape = "rect";
    fillcolor = "#3b82f6";
    fontcolor = "#eff6ff";
    color = "#2563eb";
    style = "filled";
    penwidth = 0;
  ];
  "skillconsumer" [
    likec4_id = "skillConsumer";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Skill Consumer</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#f9b27c">A developer who installs and uses signed<BR/>skills in Claude Code</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#A35829";
    fontcolor = "#FFE0C2";
    color = "#7E451D";
  ];
  "verificationengine" [
    likec4_id = "skillsign.cli.verificationEngine";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Verification Engine</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">ECDSA P-256, X.509</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">presentation/verify.py and<BR/>domain/verify.py. Checks the files,<BR/>signature, signed entry timestamp (SET),<BR/>certificate chain, signer and issuer, skill_id<BR/>owner and policy (Section 8.2).</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#6366f1";
    fontcolor = "#eef2ff";
    color = "#4f46e5";
  ];
  "sidecarmanager" [
    likec4_id = "skillsign.cli.sidecarManager";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Sidecar Manager</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">YAML 1.2</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">domain/sidecar.py and infra/sidecar.py.<BR/>Version 2 sidecars of at most 512 KiB,<BR/>accepted only as sign writes them, and<BR/>written atomically.</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#6366f1";
    fontcolor = "#eef2ff";
    color = "#4f46e5";
  ];
  "skillfiles" [
    likec4_id = "skillsign.skillFiles";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Skill File Store</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#bfdbfe">Local File System</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#bfdbfe">Skill directories with their skillsign.yaml<BR/>manifests and .skillsign sidecars, and trust<BR/>policy files</FONT></TD></TR></TABLE>>;
    margin = "0.223,0";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#3b82f6";
    fontcolor = "#eff6ff";
    color = "#2563eb";
    penwidth = 2;
    shape = "cylinder";
  ];
  "skillconsumer" -> "verificationengine" [
    likec4_id = "step-01";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>0</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Runs: skillsign verify --signer<BR/>you@example.com --signer-issuer<BR/>https://github.com/login/oauth<BR/>./SKILL.md</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "verificationengine" -> "sidecarmanager" [
    likec4_id = "step-02";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>1</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Looks for the sidecar</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "sidecarmanager" -> "skillfiles" [
    likec4_id = "step-03";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>2</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Finds no SKILL.md.skillsign</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "skillconsumer" -> "verificationengine" [
    likec4_id = "step-04";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>3</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">UNSIGNED, exit code 2</FONT></TD></TR></TABLE>>;
    arrowtail = "normal";
    dir = "back";
  ];
}`;case`policyVerificationFlow`:return`digraph {
  likec4_viewId = "policyVerificationFlow";
  bgcolor = "transparent";
  layout = "dot";
  compound = true;
  rankdir = "LR";
  splines = "spline";
  outputorder = "nodesfirst";
  nodesep = 1.528;
  ranksep = 1.667;
  pad = 0.209;
  fontname = "Arial";
  ordering = "in";
  graph [
    fontsize = 20;
    labeljust = "l";
    labelloc = "t";
  ];
  edge [
    arrowsize = 0.75;
    fontname = "Arial";
    fontsize = 14;
    penwidth = 2;
    color = "#8D8D8D";
    fontcolor = "#C9C9C9";
    style = "dashed";
  ];
  node [
    fontname = "Arial";
    shape = "rect";
    fillcolor = "#3b82f6";
    fontcolor = "#eff6ff";
    color = "#2563eb";
    style = "filled";
    penwidth = 0;
  ];
  "skillconsumer" [
    likec4_id = "skillConsumer";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Skill Consumer</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#f9b27c">A developer who installs and uses signed<BR/>skills in Claude Code</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#A35829";
    fontcolor = "#FFE0C2";
    color = "#7E451D";
  ];
  "verificationengine" [
    likec4_id = "skillsign.cli.verificationEngine";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Verification Engine</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">ECDSA P-256, X.509</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">presentation/verify.py and<BR/>domain/verify.py. Checks the files,<BR/>signature, signed entry timestamp (SET),<BR/>certificate chain, signer and issuer, skill_id<BR/>owner and policy (Section 8.2).</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#6366f1";
    fontcolor = "#eef2ff";
    color = "#4f46e5";
  ];
  "policyengine" [
    likec4_id = "skillsign.cli.policyEngine";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Policy Engine</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">YAML 1.2</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">domain/policy.py and infra/policy.py.<BR/>Rules are read in order and the first match<BR/>decides; the default is deny. A rule names<BR/>signer with issuer, signer_org or, to deny,<BR/>skill_id, and may narrow by signer_repo,</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#6366f1";
    fontcolor = "#eef2ff";
    color = "#4f46e5";
  ];
  "skillfiles" [
    likec4_id = "skillsign.skillFiles";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Skill File Store</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#bfdbfe">Local File System</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#bfdbfe">Skill directories with their skillsign.yaml<BR/>manifests and .skillsign sidecars, and trust<BR/>policy files</FONT></TD></TR></TABLE>>;
    margin = "0.223,0";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#3b82f6";
    fontcolor = "#eff6ff";
    color = "#2563eb";
    penwidth = 2;
    shape = "cylinder";
  ];
  "rekorclient" [
    likec4_id = "skillsign.cli.rekorClient";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Rekor Client</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">HTTPS, JSON</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">infra/rekor.py. Checks the signed entry<BR/>timestamp against the Rekor keys, and in<BR/>strict mode fetches the log entry by its<BR/>index.</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#6366f1";
    fontcolor = "#eef2ff";
    color = "#4f46e5";
  ];
  "rekor" [
    likec4_id = "rekor";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Rekor Transparency Log</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#cbd5e1">Append-only, publicly auditable log<BR/>recording signatures, certificates, and<BR/>digests</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#64748b";
    fontcolor = "#f8fafc";
    color = "#475569";
  ];
  "skillconsumer" -> "verificationengine" [
    likec4_id = "step-01";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>0</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Runs: skillsign verify --policy<BR/>.skillsign-policy.yaml --strict<BR/>./SKILL.md</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "verificationengine" -> "policyengine" [
    likec4_id = "step-02";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>1</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Reads the policy before any skill file</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "policyengine" -> "skillfiles" [
    likec4_id = "step-03";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>2</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Reads the file that --policy names</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "verificationengine" -> "verificationengine" [
    likec4_id = "step-04";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>3</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Runs the checks of the base flow</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "verificationengine" -> "rekorclient" [
    likec4_id = "step-05";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>4</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Fetches the log entry (step 10)</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "rekorclient" -> "rekor" [
    likec4_id = "step-06";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>5</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Gets the entry at the log index</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "verificationengine" -> "policyengine" [
    likec4_id = "step-07";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>6</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Applies the rules (step 12)</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "skillconsumer" -> "verificationengine" [
    likec4_id = "step-08";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>7</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">VERIFIED (0), POLICY_FAIL (3) or a<BR/>verification failure (1)</FONT></TD></TR></TABLE>>;
    arrowtail = "normal";
    dir = "back";
  ];
}`;case`signingFlow`:return`digraph {
  likec4_viewId = "signingFlow";
  bgcolor = "transparent";
  layout = "dot";
  compound = true;
  rankdir = "LR";
  splines = "spline";
  outputorder = "nodesfirst";
  nodesep = 1.528;
  ranksep = 1.667;
  pad = 0.209;
  fontname = "Arial";
  ordering = "in";
  graph [
    fontsize = 20;
    labeljust = "l";
    labelloc = "t";
  ];
  edge [
    arrowsize = 0.75;
    fontname = "Arial";
    fontsize = 14;
    penwidth = 2;
    color = "#8D8D8D";
    fontcolor = "#C9C9C9";
    style = "dashed";
  ];
  node [
    fontname = "Arial";
    shape = "rect";
    fillcolor = "#3b82f6";
    fontcolor = "#eff6ff";
    color = "#2563eb";
    style = "filled";
    penwidth = 0;
  ];
  "skillauthor" [
    likec4_id = "skillAuthor";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Skill Author</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#f9b27c">A developer or CI workflow that signs<BR/>skills for distribution</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#A35829";
    fontcolor = "#FFE0C2";
    color = "#7E451D";
  ];
  "signingengine" [
    likec4_id = "skillsign.cli.signingEngine";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Signing Engine</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">Python</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">presentation/sign.py and<BR/>domain/signing.py. The order of calls that<BR/>signs a skill (Section 7.2.1) and the sidecar<BR/>fields made from the answer.</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#6366f1";
    fontcolor = "#eef2ff";
    color = "#4f46e5";
  ];
  "skilltree" [
    likec4_id = "skillsign.cli.skillTree";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Skill Tree and Digest</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">SHA-256, RFC 8785</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">domain/skill_tree.py, domain/digest.py<BR/>and infra/skill_tree.py. Walks a skill<BR/>directory without following links, hashes<BR/>every file but the sidecar, and computes<BR/>SHA-256 over "skillsign:v2", the canonical</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#6366f1";
    fontcolor = "#eef2ff";
    color = "#4f46e5";
  ];
  "skillfiles" [
    likec4_id = "skillsign.skillFiles";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Skill File Store</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#bfdbfe">Local File System</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#bfdbfe">Skill directories with their skillsign.yaml<BR/>manifests and .skillsign sidecars, and trust<BR/>policy files</FONT></TD></TR></TABLE>>;
    margin = "0.223,0";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#3b82f6";
    fontcolor = "#eff6ff";
    color = "#2563eb";
    penwidth = 2;
    shape = "cylinder";
  ];
  "manifestreader" [
    likec4_id = "skillsign.cli.manifestReader";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Manifest Reader</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">YAML 1.2</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">domain/manifest.py and infra/manifest.py.<BR/>Reads skill_id and skill_version from<BR/>skillsign.yaml at signing time (Section 7.3).</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#6366f1";
    fontcolor = "#eef2ff";
    color = "#4f46e5";
  ];
  "sidecarmanager" [
    likec4_id = "skillsign.cli.sidecarManager";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Sidecar Manager</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">YAML 1.2</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">domain/sidecar.py and infra/sidecar.py.<BR/>Version 2 sidecars of at most 512 KiB,<BR/>accepted only as sign writes them, and<BR/>written atomically.</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#6366f1";
    fontcolor = "#eef2ff";
    color = "#4f46e5";
  ];
  "authhandler" [
    likec4_id = "skillsign.cli.authHandler";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Auth Handler</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">OIDC</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">infra/auth.py. Takes the ambient<BR/>credential of a CI job if there is one, and<BR/>otherwise opens a browser to sign in<BR/>through Sigstore. No session is kept.</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#6366f1";
    fontcolor = "#eef2ff";
    color = "#4f46e5";
  ];
  "github" [
    likec4_id = "github";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">GitHub Actions OIDC</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#cbd5e1">CI identity provider: GitHub Actions<BR/>runtime issues OIDC tokens encoding the<BR/>exact repo, workflow, and branch. Fulcio<BR/>verifies these tokens and issues<BR/>certificates with URI SANs (e.g.,</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#64748b";
    fontcolor = "#f8fafc";
    color = "#475569";
  ];
  "sigstoredex" [
    likec4_id = "sigstoreDex";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Sigstore Dex (OAuth)</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#cbd5e1">Interactive identity provider: Sigstore-<BR/>hosted Dex instance<BR/>(oauth2.sigstore.dev/auth) that federates<BR/>to other OAuth providers, GitHub among<BR/>them. Fulcio issues certificates with email</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#64748b";
    fontcolor = "#f8fafc";
    color = "#475569";
  ];
  "sigstoresigner" [
    likec4_id = "skillsign.cli.sigstoreSigner";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Sigstore Signer</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">sigstore SDK, ECDSA P-256</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">infra/signer.py. Has Fulcio certify an<BR/>ephemeral key, signs the digest with it and<BR/>logs it in Rekor version 1.</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#6366f1";
    fontcolor = "#eef2ff";
    color = "#4f46e5";
  ];
  "fulcio" [
    likec4_id = "fulcio";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Fulcio CA</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#cbd5e1">Sigstore certificate authority that issues<BR/>short-lived certificates binding a verified<BR/>OIDC identity to an ephemeral public key</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#64748b";
    fontcolor = "#f8fafc";
    color = "#475569";
  ];
  "rekor" [
    likec4_id = "rekor";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Rekor Transparency Log</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#cbd5e1">Append-only, publicly auditable log<BR/>recording signatures, certificates, and<BR/>digests</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#64748b";
    fontcolor = "#f8fafc";
    color = "#475569";
  ];
  "skillauthor" -> "signingengine" [
    likec4_id = "step-01";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>0</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Runs: skillsign sign ./SKILL.md</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "signingengine" -> "skilltree" [
    likec4_id = "step-02";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>1</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Reads and hashes every file of the skill<BR/>(steps 1-2)</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "skilltree" -> "skillfiles" [
    likec4_id = "step-03";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>2</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Reads the skill directory</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "signingengine" -> "manifestreader" [
    likec4_id = "step-04";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>3</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Reads skill_id and skill_version (step<BR/>3)</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "skillfiles" -> "manifestreader" [
    likec4_id = "step-05";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>4</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Reads skillsign.yaml</FONT></TD></TR></TABLE>>;
    arrowtail = "normal";
    dir = "back";
  ];
  "signingengine" -> "sidecarmanager" [
    likec4_id = "step-06";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>5</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Refuses to replace a sidecar without<BR/>--force (step 4)</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "signingengine" -> "skilltree" [
    likec4_id = "step-07";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>6</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Computes the digest (step 5)</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "signingengine" -> "authhandler" [
    likec4_id = "step-08";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>7</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Requests an identity token (step 6)</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "authhandler" -> "github" [
    likec4_id = "step-09";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>8</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">CI: ambient OIDC token from GitHub<BR/>Actions</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "authhandler" -> "sigstoredex" [
    likec4_id = "step-10";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>9</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Otherwise: browser sign-in through<BR/>Sigstore Dex</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "signingengine" -> "sigstoresigner" [
    likec4_id = "step-11";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>10</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Has the digest signed and logged (steps<BR/>7-9)</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "sigstoresigner" -> "fulcio" [
    likec4_id = "step-12";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>11</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Gets a short-lived certificate for an<BR/>ephemeral key</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "sigstoresigner" -> "rekor" [
    likec4_id = "step-13";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>12</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Logs the signature in Rekor version 1</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "signingengine" -> "sidecarmanager" [
    likec4_id = "step-14";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>13</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Assembles the sidecar fields (step 10)</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "skillfiles" -> "sidecarmanager" [
    likec4_id = "step-15";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>14</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Writes SKILL.md.skillsign atomically<BR/>(step 11)</FONT></TD></TR></TABLE>>;
    arrowtail = "normal";
    dir = "back";
  ];
  "skillauthor" -> "signingengine" [
    likec4_id = "step-16";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>15</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Signed, exit code 0</FONT></TD></TR></TABLE>>;
    arrowtail = "normal";
    dir = "back";
  ];
}`;case`verificationFlow`:return`digraph {
  likec4_viewId = "verificationFlow";
  bgcolor = "transparent";
  layout = "dot";
  compound = true;
  rankdir = "LR";
  splines = "spline";
  outputorder = "nodesfirst";
  nodesep = 1.528;
  ranksep = 1.667;
  pad = 0.209;
  fontname = "Arial";
  ordering = "in";
  graph [
    fontsize = 20;
    labeljust = "l";
    labelloc = "t";
  ];
  edge [
    arrowsize = 0.75;
    fontname = "Arial";
    fontsize = 14;
    penwidth = 2;
    color = "#8D8D8D";
    fontcolor = "#C9C9C9";
    style = "dashed";
  ];
  node [
    fontname = "Arial";
    shape = "rect";
    fillcolor = "#3b82f6";
    fontcolor = "#eff6ff";
    color = "#2563eb";
    style = "filled";
    penwidth = 0;
  ];
  "skillconsumer" [
    likec4_id = "skillConsumer";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Skill Consumer</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#f9b27c">A developer who installs and uses signed<BR/>skills in Claude Code</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#A35829";
    fontcolor = "#FFE0C2";
    color = "#7E451D";
  ];
  "verificationengine" [
    likec4_id = "skillsign.cli.verificationEngine";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Verification Engine</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">ECDSA P-256, X.509</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">presentation/verify.py and<BR/>domain/verify.py. Checks the files,<BR/>signature, signed entry timestamp (SET),<BR/>certificate chain, signer and issuer, skill_id<BR/>owner and policy (Section 8.2).</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#6366f1";
    fontcolor = "#eef2ff";
    color = "#4f46e5";
  ];
  "sidecarmanager" [
    likec4_id = "skillsign.cli.sidecarManager";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Sidecar Manager</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">YAML 1.2</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">domain/sidecar.py and infra/sidecar.py.<BR/>Version 2 sidecars of at most 512 KiB,<BR/>accepted only as sign writes them, and<BR/>written atomically.</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#6366f1";
    fontcolor = "#eef2ff";
    color = "#4f46e5";
  ];
  "skillfiles" [
    likec4_id = "skillsign.skillFiles";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Skill File Store</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#bfdbfe">Local File System</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#bfdbfe">Skill directories with their skillsign.yaml<BR/>manifests and .skillsign sidecars, and trust<BR/>policy files</FONT></TD></TR></TABLE>>;
    margin = "0.223,0";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#3b82f6";
    fontcolor = "#eff6ff";
    color = "#2563eb";
    penwidth = 2;
    shape = "cylinder";
  ];
  "skilltree" [
    likec4_id = "skillsign.cli.skillTree";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Skill Tree and Digest</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">SHA-256, RFC 8785</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">domain/skill_tree.py, domain/digest.py<BR/>and infra/skill_tree.py. Walks a skill<BR/>directory without following links, hashes<BR/>every file but the sidecar, and computes<BR/>SHA-256 over "skillsign:v2", the canonical</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#6366f1";
    fontcolor = "#eef2ff";
    color = "#4f46e5";
  ];
  "tufclient" [
    likec4_id = "skillsign.cli.tufClient";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">TUF Client</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">TUF, HTTPS</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">infra/tuf.py. Gets the Sigstore trust root,<BR/>with the Fulcio certificates and Rekor keys.<BR/>If it cannot be refreshed, verification fails.<BR/>Cached data is used only with --offline.</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#6366f1";
    fontcolor = "#eef2ff";
    color = "#4f46e5";
  ];
  "tuf" [
    likec4_id = "tuf";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">TUF Root</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#cbd5e1">The Update Framework root of trust<BR/>distributing Sigstore public keys</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#64748b";
    fontcolor = "#f8fafc";
    color = "#475569";
  ];
  "tufcache" [
    likec4_id = "skillsign.tufCache";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">TUF Root Cache</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#bfdbfe">Local File System</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#bfdbfe">Sigstore trust data that the sigstore library<BR/>fetches and keeps. With --offline it is used<BR/>unchecked</FONT></TD></TR></TABLE>>;
    margin = "0.223,0";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#3b82f6";
    fontcolor = "#eff6ff";
    color = "#2563eb";
    penwidth = 2;
    shape = "cylinder";
  ];
  "rekorclient" [
    likec4_id = "skillsign.cli.rekorClient";
    likec4_level = 0;
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="4"><TR><TD><FONT POINT-SIZE="20">Rekor Client</FONT></TD></TR><TR><TD><FONT POINT-SIZE="13" COLOR="#c7d2fe">HTTPS, JSON</FONT></TD></TR><TR><TD><FONT POINT-SIZE="15" COLOR="#c7d2fe">infra/rekor.py. Checks the signed entry<BR/>timestamp against the Rekor keys, and in<BR/>strict mode fetches the log entry by its<BR/>index.</FONT></TD></TR></TABLE>>;
    margin = "0.223,0.223";
    width = 4.445;
    height = 2.5;
    fixedsize = true;
    fillcolor = "#6366f1";
    fontcolor = "#eef2ff";
    color = "#4f46e5";
  ];
  "skillconsumer" -> "verificationengine" [
    likec4_id = "step-01";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>0</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Runs: skillsign verify --signer<BR/>you@example.com --signer-issuer<BR/>https://github.com/login/oauth<BR/>./SKILL.md</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "verificationengine" -> "sidecarmanager" [
    likec4_id = "step-02";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>1</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Finds and parses the sidecar (steps 1-2)</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "sidecarmanager" -> "skillfiles" [
    likec4_id = "step-03";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>2</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Reads SKILL.md.skillsign</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "verificationengine" -> "skilltree" [
    likec4_id = "step-04";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>3</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Reads and hashes every file of the skill<BR/>(step 3)</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "skillfiles" -> "skilltree" [
    likec4_id = "step-05";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>4</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Reads the skill directory</FONT></TD></TR></TABLE>>;
    arrowtail = "normal";
    dir = "back";
  ];
  "verificationengine" -> "tufclient" [
    likec4_id = "step-06";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>5</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Gets the Sigstore trust root</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "tufclient" -> "tuf" [
    likec4_id = "step-07:par.01";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>6</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Refreshes TUF metadata</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "tufclient" -> "tufcache" [
    likec4_id = "step-07:par.02";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>7</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Keeps the trust data</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "verificationengine" -> "verificationengine" [
    likec4_id = "step-08";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>8</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Digest and signature (steps 4-6)</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "verificationengine" -> "rekorclient" [
    likec4_id = "step-09";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>9</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Checks the signed entry timestamp (step<BR/>7)</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "verificationengine" -> "verificationengine" [
    likec4_id = "step-10";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>10</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">Certificate and signer (steps 8-9)</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "verificationengine" -> "verificationengine" [
    likec4_id = "step-11";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>11</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">skill_id owner (step 11)</FONT></TD></TR></TABLE>>;
    arrowhead = "normal";
  ];
  "skillconsumer" -> "verificationengine" [
    likec4_id = "step-12";
    label = <<TABLE BORDER="0" CELLPADDING="0" CELLSPACING="3"><TR><TD><TABLE BORDER="0" CELLPADDING="6" BGCOLOR="#18191BA0"><TR><TD WIDTH="20" HEIGHT="20"><FONT POINT-SIZE="14"><B>12</B></FONT></TD></TR></TABLE></TD><TD BGCOLOR="#18191BA0" CELLPADDING="3"><FONT POINT-SIZE="14">VERIFIED (exit 0) or a failure with its<BR/>exit code</FONT></TD></TR></TABLE>>;
    arrowtail = "normal";
    dir = "back";
  ];
}`;default:throw Error(`Unknown viewId: `+e)}},t=e=>{switch(e){case`cliComponents`:return`<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<!DOCTYPE svg PUBLIC "-//W3C//DTD SVG 1.1//EN"
 "http://www.w3.org/Graphics/SVG/1.1/DTD/svg11.dtd">
<!-- Generated by graphviz version 16.1.0 (0)
 -->
<!-- Pages: 1 -->
<svg width="4046pt" height="1570pt"
 viewBox="0.00 0.00 4046.00 1570.00" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">
<g id="graph0" class="graph" transform="scale(1 1) rotate(0) translate(15.05 1555.25)">
<g id="clust1" class="cluster">
<title>cluster_cli</title>
<polygon fill="#194b9e" stroke="#1b3d88" points="390.02,-302 390.02,-1250.2 3800,-1250.2 3800,-302 390.02,-302"/>
<text xml:space="preserve" text-anchor="start" x="398.02" y="-1237.3" font-family="Arial" font-weight="bold" font-size="11.00" fill="#bfdbfe" fill-opacity="0.701961">SKILLSIGN CLI</text>
</g>
<!-- signingengine -->
<g id="node1" class="node">
<title>signingengine</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="2327.02,-1189 2006.98,-1189 2006.98,-1009 2327.02,-1009 2327.02,-1189"/>
<text xml:space="preserve" text-anchor="start" x="2099.72" y="-1138.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Signing Engine</text>
<text xml:space="preserve" text-anchor="start" x="2146.76" y="-1117.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">Python</text>
<text xml:space="preserve" text-anchor="start" x="2085.28" y="-1096.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">presentation/sign.py and</text>
<text xml:space="preserve" text-anchor="start" x="2029.84" y="-1078.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">domain/signing.py. The order of calls that</text>
<text xml:space="preserve" text-anchor="start" x="2024.43" y="-1060.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">signs a skill (Section 7.2.1) and the sidecar</text>
<text xml:space="preserve" text-anchor="start" x="2070.71" y="-1042.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">fields made from the answer.</text>
</g>
<!-- authhandler -->
<g id="node2" class="node">
<title>authhandler</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="750.04,-522 430,-522 430,-342 750.04,-342 750.04,-522"/>
<text xml:space="preserve" text-anchor="start" x="531.65" y="-471.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Auth Handler</text>
<text xml:space="preserve" text-anchor="start" x="573.77" y="-450.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">OIDC</text>
<text xml:space="preserve" text-anchor="start" x="482.88" y="-429.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">infra/auth.py. Takes the ambient</text>
<text xml:space="preserve" text-anchor="start" x="457.44" y="-411.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">credential of a CI job if there is one, and</text>
<text xml:space="preserve" text-anchor="start" x="468.29" y="-393.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">otherwise opens a browser to sign in</text>
<text xml:space="preserve" text-anchor="start" x="467.87" y="-375.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">through Sigstore. No session is kept.</text>
</g>
<!-- sigstoresigner -->
<g id="node3" class="node">
<title>sigstoresigner</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="1180.02,-522 859.98,-522 859.98,-342 1180.02,-342 1180.02,-522"/>
<text xml:space="preserve" text-anchor="start" x="951.63" y="-462.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Sigstore Signer</text>
<text xml:space="preserve" text-anchor="start" x="936.91" y="-441.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">sigstore SDK, ECDSA P&#45;256</text>
<text xml:space="preserve" text-anchor="start" x="900.79" y="-420.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">infra/signer.py. Has Fulcio certify an</text>
<text xml:space="preserve" text-anchor="start" x="878.67" y="-402.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">ephemeral key, signs the digest with it and</text>
<text xml:space="preserve" text-anchor="start" x="935.8" y="-384.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">logs it in Rekor version 1.</text>
</g>
<!-- manifestreader -->
<g id="node4" class="node">
<title>manifestreader</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="3760.02,-522 3439.98,-522 3439.98,-342 3760.02,-342 3760.02,-522"/>
<text xml:space="preserve" text-anchor="start" x="3526.63" y="-462.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Manifest Reader</text>
<text xml:space="preserve" text-anchor="start" x="3571.46" y="-441.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">YAML 1.2</text>
<text xml:space="preserve" text-anchor="start" x="3461.18" y="-420.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">domain/manifest.py and infra/manifest.py.</text>
<text xml:space="preserve" text-anchor="start" x="3479.12" y="-402.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">Reads skill_id and skill_version from</text>
<text xml:space="preserve" text-anchor="start" x="3458.69" y="-384.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">skillsign.yaml at signing time (Section 7.3).</text>
</g>
<!-- skilltree -->
<g id="node5" class="node">
<title>skilltree</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="3330.02,-522 3009.98,-522 3009.98,-342 3330.02,-342 3330.02,-522"/>
<text xml:space="preserve" text-anchor="start" x="3077.74" y="-480.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Skill Tree and Digest</text>
<text xml:space="preserve" text-anchor="start" x="3110.39" y="-459.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">SHA&#45;256, RFC 8785</text>
<text xml:space="preserve" text-anchor="start" x="3042.85" y="-438.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">domain/skill_tree.py, domain/digest.py</text>
<text xml:space="preserve" text-anchor="start" x="3053.71" y="-420.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">and infra/skill_tree.py. Walks a skill</text>
<text xml:space="preserve" text-anchor="start" x="3038.69" y="-402.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">directory without following links, hashes</text>
<text xml:space="preserve" text-anchor="start" x="3037.43" y="-384.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">every file but the sidecar, and computes</text>
<text xml:space="preserve" text-anchor="start" x="3030.86" y="-366.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">SHA&#45;256 over &quot;skillsign:v2&quot;, the canonical</text>
</g>
<!-- hook -->
<g id="node6" class="node">
<title>hook</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="3707.02,-1189 3386.98,-1189 3386.98,-1009 3707.02,-1009 3707.02,-1189"/>
<text xml:space="preserve" text-anchor="start" x="3462.5" y="-1147.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Claude Code Hook</text>
<text xml:space="preserve" text-anchor="start" x="3526.76" y="-1126.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">Python</text>
<text xml:space="preserve" text-anchor="start" x="3475.28" y="-1105.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">presentation/hook.py,</text>
<text xml:space="preserve" text-anchor="start" x="3453.18" y="-1087.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">domain/claude_code.py and</text>
<text xml:space="preserve" text-anchor="start" x="3409.84" y="-1069.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">infra/claude_code.py. Finds the skills that</text>
<text xml:space="preserve" text-anchor="start" x="3416.92" y="-1051.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">a hook event could mean, verifies each</text>
<text xml:space="preserve" text-anchor="start" x="3413.18" y="-1033.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">and blocks unless all pass (Section 9.4).</text>
</g>
<!-- verificationengine -->
<g id="node7" class="node">
<title>verificationengine</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="2425.02,-864 2104.98,-864 2104.98,-684 2425.02,-684 2425.02,-864"/>
<text xml:space="preserve" text-anchor="start" x="2181.62" y="-822.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Verification Engine</text>
<text xml:space="preserve" text-anchor="start" x="2202.86" y="-801.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">ECDSA P&#45;256, X.509</text>
<text xml:space="preserve" text-anchor="start" x="2179.12" y="-780.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">presentation/verify.py and</text>
<text xml:space="preserve" text-anchor="start" x="2151.2" y="-762.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">domain/verify.py. Checks the files,</text>
<text xml:space="preserve" text-anchor="start" x="2128.7" y="-744.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">signature, signed entry timestamp (SET),</text>
<text xml:space="preserve" text-anchor="start" x="2124.94" y="-726.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">certificate chain, signer and issuer, skill_id</text>
<text xml:space="preserve" text-anchor="start" x="2162.03" y="-708.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">owner and policy (Section 8.2).</text>
</g>
<!-- policyengine -->
<g id="node8" class="node">
<title>policyengine</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="2900.02,-522 2579.98,-522 2579.98,-342 2900.02,-342 2900.02,-522"/>
<text xml:space="preserve" text-anchor="start" x="2679.41" y="-480.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Policy Engine</text>
<text xml:space="preserve" text-anchor="start" x="2711.46" y="-459.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">YAML 1.2</text>
<text xml:space="preserve" text-anchor="start" x="2619.52" y="-438.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">domain/policy.py and infra/policy.py.</text>
<text xml:space="preserve" text-anchor="start" x="2599.51" y="-420.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">Rules are read in order and the first match</text>
<text xml:space="preserve" text-anchor="start" x="2600.75" y="-402.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">decides; the default is deny. A rule names</text>
<text xml:space="preserve" text-anchor="start" x="2602.85" y="-384.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">signer with issuer, signer_org or, to deny,</text>
<text xml:space="preserve" text-anchor="start" x="2605.77" y="-366.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">skill_id, and may narrow by signer_repo,</text>
</g>
<!-- sidecarmanager -->
<g id="node9" class="node">
<title>sidecarmanager</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="1610.02,-522 1289.98,-522 1289.98,-342 1610.02,-342 1610.02,-522"/>
<text xml:space="preserve" text-anchor="start" x="1373.85" y="-471.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Sidecar Manager</text>
<text xml:space="preserve" text-anchor="start" x="1421.46" y="-450.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">YAML 1.2</text>
<text xml:space="preserve" text-anchor="start" x="1319.52" y="-429.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">domain/sidecar.py and infra/sidecar.py.</text>
<text xml:space="preserve" text-anchor="start" x="1322.86" y="-411.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">Version 2 sidecars of at most 512 KiB,</text>
<text xml:space="preserve" text-anchor="start" x="1320.76" y="-393.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">accepted only as sign writes them, and</text>
<text xml:space="preserve" text-anchor="start" x="1390.4" y="-375.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">written atomically.</text>
</g>
<!-- tufclient -->
<g id="node10" class="node">
<title>tufclient</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="2470.02,-522 2149.98,-522 2149.98,-342 2470.02,-342 2470.02,-522"/>
<text xml:space="preserve" text-anchor="start" x="2262.22" y="-471.8" font-family="Arial" font-size="20.00" fill="#eef2ff">TUF Client</text>
<text xml:space="preserve" text-anchor="start" x="2272.45" y="-450.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">TUF, HTTPS</text>
<text xml:space="preserve" text-anchor="start" x="2179.11" y="-429.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">infra/tuf.py. Gets the Sigstore trust root,</text>
<text xml:space="preserve" text-anchor="start" x="2167.86" y="-411.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">with the Fulcio certificates and Rekor keys.</text>
<text xml:space="preserve" text-anchor="start" x="2173.68" y="-393.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">If it cannot be refreshed, verification fails.</text>
<text xml:space="preserve" text-anchor="start" x="2181.18" y="-375.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">Cached data is used only with &#45;&#45;offline.</text>
</g>
<!-- rekorclient -->
<g id="node11" class="node">
<title>rekorclient</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="2040.02,-522 1719.98,-522 1719.98,-342 2040.02,-342 2040.02,-522"/>
<text xml:space="preserve" text-anchor="start" x="1824.98" y="-471.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Rekor Client</text>
<text xml:space="preserve" text-anchor="start" x="1837.75" y="-450.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">HTTPS, JSON</text>
<text xml:space="preserve" text-anchor="start" x="1751.61" y="-429.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">infra/rekor.py. Checks the signed entry</text>
<text xml:space="preserve" text-anchor="start" x="1742.43" y="-411.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">timestamp against the Rekor keys, and in</text>
<text xml:space="preserve" text-anchor="start" x="1754.11" y="-393.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">strict mode fetches the log entry by its</text>
<text xml:space="preserve" text-anchor="start" x="1859.99" y="-375.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">index.</text>
</g>
<!-- skillfiles -->
<g id="node12" class="node">
<title>skillfiles</title>
<path fill="#3b82f6" stroke="#2563eb" stroke-width="2" d="M3616.02,-163.64C3616.02,-172.67 3544.3,-180 3456,-180 3367.7,-180 3295.98,-172.67 3295.98,-163.64 3295.98,-163.64 3295.98,-16.36 3295.98,-16.36 3295.98,-7.33 3367.7,0 3456,0 3544.3,0 3616.02,-7.33 3616.02,-16.36 3616.02,-16.36 3616.02,-163.64 3616.02,-163.64"/>
<path fill="none" stroke="#2563eb" stroke-width="2" d="M3616.02,-163.64C3616.02,-154.61 3544.3,-147.27 3456,-147.27 3367.7,-147.27 3295.98,-154.61 3295.98,-163.64"/>
<text xml:space="preserve" text-anchor="start" x="3392.09" y="-120.8" font-family="Arial" font-size="20.00" fill="#eff6ff">Skill File Store</text>
<text xml:space="preserve" text-anchor="start" x="3404.7" y="-99.8" font-family="Arial" font-size="13.00" fill="#bfdbfe">Local File System</text>
<text xml:space="preserve" text-anchor="start" x="3327.21" y="-78.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">Skill directories with their skillsign.yaml</text>
<text xml:space="preserve" text-anchor="start" x="3315.52" y="-60.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">manifests and .skillsign sidecars, and trust</text>
<text xml:space="preserve" text-anchor="start" x="3421.4" y="-42.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">policy files</text>
</g>
<!-- github -->
<g id="node13" class="node">
<title>github</title>
<polygon fill="#64748b" stroke="#475569" stroke-width="0" points="750.04,-180 430,-180 430,0 750.04,0 750.04,-180"/>
<text xml:space="preserve" text-anchor="start" x="495.55" y="-129" font-family="Arial" font-size="20.00" fill="#f8fafc">GitHub Actions OIDC</text>
<text xml:space="preserve" text-anchor="start" x="473.3" y="-106" font-family="Arial" font-size="15.00" fill="#cbd5e1">CI identity provider: GitHub Actions</text>
<text xml:space="preserve" text-anchor="start" x="451.62" y="-88" font-family="Arial" font-size="15.00" fill="#cbd5e1">runtime issues OIDC tokens encoding the</text>
<text xml:space="preserve" text-anchor="start" x="455.79" y="-70" font-family="Arial" font-size="15.00" fill="#cbd5e1">exact repo, workflow, and branch. Fulcio</text>
<text xml:space="preserve" text-anchor="start" x="483.71" y="-52" font-family="Arial" font-size="15.00" fill="#cbd5e1">verifies these tokens and issues</text>
<text xml:space="preserve" text-anchor="start" x="483.32" y="-34" font-family="Arial" font-size="15.00" fill="#cbd5e1">certificates with URI SANs (e.g.,</text>
</g>
<!-- sigstoredex -->
<g id="node14" class="node">
<title>sigstoredex</title>
<polygon fill="#64748b" stroke="#475569" stroke-width="0" points="320.04,-180 0,-180 0,0 320.04,0 320.04,-180"/>
<text xml:space="preserve" text-anchor="start" x="64.99" y="-129" font-family="Arial" font-size="20.00" fill="#f8fafc">Sigstore Dex (OAuth)</text>
<text xml:space="preserve" text-anchor="start" x="36.22" y="-106" font-family="Arial" font-size="15.00" fill="#cbd5e1">Interactive identity provider: Sigstore&#45;</text>
<text xml:space="preserve" text-anchor="start" x="92.06" y="-88" font-family="Arial" font-size="15.00" fill="#cbd5e1">hosted Dex instance</text>
<text xml:space="preserve" text-anchor="start" x="24.94" y="-70" font-family="Arial" font-size="15.00" fill="#cbd5e1">(oauth2.sigstore.dev/auth) that federates</text>
<text xml:space="preserve" text-anchor="start" x="25.79" y="-52" font-family="Arial" font-size="15.00" fill="#cbd5e1">to other OAuth providers, GitHub among</text>
<text xml:space="preserve" text-anchor="start" x="22.47" y="-34" font-family="Arial" font-size="15.00" fill="#cbd5e1">them. Fulcio issues certificates with email</text>
</g>
<!-- fulcio -->
<g id="node15" class="node">
<title>fulcio</title>
<polygon fill="#64748b" stroke="#475569" stroke-width="0" points="1180.02,-180 859.98,-180 859.98,0 1180.02,0 1180.02,-180"/>
<text xml:space="preserve" text-anchor="start" x="976.66" y="-111" font-family="Arial" font-size="20.00" fill="#f8fafc">Fulcio CA</text>
<text xml:space="preserve" text-anchor="start" x="889.52" y="-88" font-family="Arial" font-size="15.00" fill="#cbd5e1">Sigstore certificate authority that issues</text>
<text xml:space="preserve" text-anchor="start" x="888.69" y="-70" font-family="Arial" font-size="15.00" fill="#cbd5e1">short&#45;lived certificates binding a verified</text>
<text xml:space="preserve" text-anchor="start" x="883.68" y="-52" font-family="Arial" font-size="15.00" fill="#cbd5e1">OIDC identity to an ephemeral public key</text>
</g>
<!-- rekor -->
<g id="node16" class="node">
<title>rekor</title>
<polygon fill="#64748b" stroke="#475569" stroke-width="0" points="1825.02,-180 1504.98,-180 1504.98,0 1825.02,0 1825.02,-180"/>
<text xml:space="preserve" text-anchor="start" x="1554.95" y="-111" font-family="Arial" font-size="20.00" fill="#f8fafc">Rekor Transparency Log</text>
<text xml:space="preserve" text-anchor="start" x="1549.09" y="-88" font-family="Arial" font-size="15.00" fill="#cbd5e1">Append&#45;only, publicly auditable log</text>
<text xml:space="preserve" text-anchor="start" x="1540.35" y="-70" font-family="Arial" font-size="15.00" fill="#cbd5e1">recording signatures, certificates, and</text>
<text xml:space="preserve" text-anchor="start" x="1641.24" y="-52" font-family="Arial" font-size="15.00" fill="#cbd5e1">digests</text>
</g>
<!-- tuf -->
<g id="node17" class="node">
<title>tuf</title>
<polygon fill="#64748b" stroke="#475569" stroke-width="0" points="2900.02,-180 2579.98,-180 2579.98,0 2900.02,0 2900.02,-180"/>
<text xml:space="preserve" text-anchor="start" x="2696.66" y="-102" font-family="Arial" font-size="20.00" fill="#f8fafc">TUF Root</text>
<text xml:space="preserve" text-anchor="start" x="2621.2" y="-79" font-family="Arial" font-size="15.00" fill="#cbd5e1">The Update Framework root of trust</text>
<text xml:space="preserve" text-anchor="start" x="2634.95" y="-61" font-family="Arial" font-size="15.00" fill="#cbd5e1">distributing Sigstore public keys</text>
</g>
<!-- tufcache -->
<g id="node18" class="node">
<title>tufcache</title>
<path fill="#3b82f6" stroke="#2563eb" stroke-width="2" d="M2470.02,-163.64C2470.02,-172.67 2398.3,-180 2310,-180 2221.7,-180 2149.98,-172.67 2149.98,-163.64 2149.98,-163.64 2149.98,-16.36 2149.98,-16.36 2149.98,-7.33 2221.7,0 2310,0 2398.3,0 2470.02,-7.33 2470.02,-16.36 2470.02,-16.36 2470.02,-163.64 2470.02,-163.64"/>
<path fill="none" stroke="#2563eb" stroke-width="2" d="M2470.02,-163.64C2470.02,-154.61 2398.3,-147.27 2310,-147.27 2221.7,-147.27 2149.98,-154.61 2149.98,-163.64"/>
<text xml:space="preserve" text-anchor="start" x="2234.98" y="-120.8" font-family="Arial" font-size="20.00" fill="#eff6ff">TUF Root Cache</text>
<text xml:space="preserve" text-anchor="start" x="2258.7" y="-99.8" font-family="Arial" font-size="13.00" fill="#bfdbfe">Local File System</text>
<text xml:space="preserve" text-anchor="start" x="2171.18" y="-78.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">Sigstore trust data that the sigstore library</text>
<text xml:space="preserve" text-anchor="start" x="2171.18" y="-60.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">fetches and keeps. With &#45;&#45;offline it is used</text>
<text xml:space="preserve" text-anchor="start" x="2273.72" y="-42.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">unchecked</text>
</g>
<!-- skillauthor -->
<g id="node19" class="node">
<title>skillauthor</title>
<polygon fill="#a35829" stroke="#7e451d" stroke-width="0" points="2327.02,-1540.2 2006.98,-1540.2 2006.98,-1360.2 2327.02,-1360.2 2327.02,-1540.2"/>
<text xml:space="preserve" text-anchor="start" x="2116.42" y="-1462.2" font-family="Arial" font-size="20.00" fill="#ffe0c2">Skill Author</text>
<text xml:space="preserve" text-anchor="start" x="2043.2" y="-1439.2" font-family="Arial" font-size="15.00" fill="#f9b27c">A developer or CI workflow that signs</text>
<text xml:space="preserve" text-anchor="start" x="2101.56" y="-1421.2" font-family="Arial" font-size="15.00" fill="#f9b27c">skills for distribution</text>
</g>
<!-- skillconsumer -->
<g id="node20" class="node">
<title>skillconsumer</title>
<polygon fill="#a35829" stroke="#7e451d" stroke-width="0" points="350.04,-1189 30,-1189 30,-1009 350.04,-1009 350.04,-1189"/>
<text xml:space="preserve" text-anchor="start" x="122.78" y="-1111" font-family="Arial" font-size="20.00" fill="#ffe0c2">Skill Consumer</text>
<text xml:space="preserve" text-anchor="start" x="52.43" y="-1088" font-family="Arial" font-size="15.00" fill="#f9b27c">A developer who installs and uses signed</text>
<text xml:space="preserve" text-anchor="start" x="119.99" y="-1070" font-family="Arial" font-size="15.00" fill="#f9b27c">skills in Claude Code</text>
</g>
<!-- claudecode -->
<g id="node21" class="node">
<title>claudecode</title>
<polygon fill="#64748b" stroke="#475569" stroke-width="0" points="3707.02,-1540.2 3386.98,-1540.2 3386.98,-1360.2 3707.02,-1360.2 3707.02,-1540.2"/>
<text xml:space="preserve" text-anchor="start" x="3488.63" y="-1480.2" font-family="Arial" font-size="20.00" fill="#f8fafc">Claude Code</text>
<text xml:space="preserve" text-anchor="start" x="3420.25" y="-1457.2" font-family="Arial" font-size="15.00" fill="#cbd5e1">Anthropic CLI that loads and executes</text>
<text xml:space="preserve" text-anchor="start" x="3422.78" y="-1439.2" font-family="Arial" font-size="15.00" fill="#cbd5e1">SKILL.md files as instructions. It asks</text>
<text xml:space="preserve" text-anchor="start" x="3427.36" y="-1421.2" font-family="Arial" font-size="15.00" fill="#cbd5e1">SkillSign first only where the hook is</text>
<text xml:space="preserve" text-anchor="start" x="3511.98" y="-1403.2" font-family="Arial" font-size="15.00" fill="#cbd5e1">configured</text>
</g>
<!-- signingengine&#45;&gt;authhandler -->
<g id="edge1" class="edge">
<title>signingengine&#45;&gt;authhandler</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M2007.3,-1076.9C1813.2,-1047.3 1478.7,-983.05 1214,-864 1019,-776.3 820.32,-626.43 701.08,-528.56"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="702.79,-526.56 695.33,-523.82 699.45,-530.62 702.79,-526.56"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1214,-761.5 1214,-786.5 1434,-786.5 1434,-761.5 1214,-761.5"/>
<text xml:space="preserve" text-anchor="start" x="1214" y="-772.5" font-family="Arial" font-size="14.00" fill="#c9c9c9">Gets an OIDC identity token from</text>
</g>
<!-- signingengine&#45;&gt;sigstoresigner -->
<g id="edge2" class="edge">
<title>signingengine&#45;&gt;sigstoresigner</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M2013.5,-1009C1797.1,-883.51 1403.9,-655.57 1182.6,-527.28"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="1183.92,-525.01 1176.12,-523.52 1181.29,-529.55 1183.92,-525.01"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1763.3,-753 1763.3,-795 1908.3,-795 1908.3,-753 1763.3,-753"/>
<text xml:space="preserve" text-anchor="start" x="1763.3" y="-781" font-family="Arial" font-size="14.00" fill="#c9c9c9">Has the digest</text>
<text xml:space="preserve" text-anchor="start" x="1763.3" y="-764.2" font-family="Arial" font-size="14.00" fill="#c9c9c9">signed and logged by</text>
</g>
<!-- signingengine&#45;&gt;manifestreader -->
<g id="edge3" class="edge">
<title>signingengine&#45;&gt;manifestreader</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M2327,-1086.1C2530.1,-1065.4 2886.1,-1009.8 3153,-864 3306.8,-779.95 3445.6,-628.8 3526.4,-529.69"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="3528.23,-531.6 3530.9,-524.12 3524.15,-528.3 3528.23,-531.6"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="3383.1,-761.5 3383.1,-786.5 3614.1,-786.5 3614.1,-761.5 3383.1,-761.5"/>
<text xml:space="preserve" text-anchor="start" x="3383.1" y="-772.5" font-family="Arial" font-size="14.00" fill="#c9c9c9">Gets skill_id and skill_version from</text>
</g>
<!-- signingengine&#45;&gt;skilltree -->
<g id="edge4" class="edge">
<title>signingengine&#45;&gt;skilltree</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M2326.9,-1024.7C2500.4,-941.07 2781.2,-793.76 2994,-624 3028.8,-596.28 3062.9,-561.58 3091.6,-529.38"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="3093.42,-531.29 3096.48,-523.95 3089.51,-527.78 3093.42,-531.29"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="2914.1,-761.5 2914.1,-786.5 3126.1,-786.5 3126.1,-761.5 2914.1,-761.5"/>
<text xml:space="preserve" text-anchor="start" x="2914.1" y="-772.5" font-family="Arial" font-size="14.00" fill="#c9c9c9">Gets the file list and digest from</text>
</g>
<!-- authhandler&#45;&gt;github -->
<g id="edge12" class="edge">
<title>authhandler&#45;&gt;github</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M590.02,-342.11C590.02,-295.55 590.02,-238.39 590.02,-190.37"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="592.65,-190.49 590.02,-182.99 587.4,-190.49 592.65,-190.49"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="590.02,-240 590.02,-282 785.02,-282 785.02,-240 590.02,-240"/>
<text xml:space="preserve" text-anchor="start" x="590.02" y="-268" font-family="Arial" font-size="14.00" fill="#c9c9c9">Gets the ambient OIDC</text>
<text xml:space="preserve" text-anchor="start" x="590.02" y="-251.2" font-family="Arial" font-size="14.00" fill="#c9c9c9">token of a GitHub Actions job</text>
</g>
<!-- authhandler&#45;&gt;sigstoredex -->
<g id="edge13" class="edge">
<title>authhandler&#45;&gt;sigstoredex</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M477.6,-342.11C417.12,-294.28 342.48,-235.27 280.76,-186.47"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="282.41,-184.43 274.9,-181.84 279.16,-188.55 282.41,-184.43"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="400.76,-240 400.76,-282 546.76,-282 546.76,-240 400.76,-240"/>
<text xml:space="preserve" text-anchor="start" x="400.76" y="-268" font-family="Arial" font-size="14.00" fill="#c9c9c9">Opens a browser for</text>
<text xml:space="preserve" text-anchor="start" x="400.76" y="-251.2" font-family="Arial" font-size="14.00" fill="#c9c9c9">OAuth sign&#45;in via Dex</text>
</g>
<!-- sigstoresigner&#45;&gt;fulcio -->
<g id="edge14" class="edge">
<title>sigstoresigner&#45;&gt;fulcio</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M1004.7,-342.2C1001.9,-322.45 999.46,-301.56 998.02,-282 995.82,-252.07 997.88,-219.61 1001.5,-190.08"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="1004.09,-190.54 1002.42,-182.77 998.88,-189.89 1004.09,-190.54"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="998,-248.5 998,-273.5 1229,-273.5 1229,-248.5 998,-248.5"/>
<text xml:space="preserve" text-anchor="start" x="998" y="-259.5" font-family="Arial" font-size="14.00" fill="#c9c9c9">Gets a short&#45;lived X.509 certificate</text>
</g>
<!-- sigstoresigner&#45;&gt;rekor -->
<g id="edge15" class="edge">
<title>sigstoresigner&#45;&gt;rekor</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M1167.2,-342.07C1189.9,-328.56 1213,-314.85 1235,-302 1283.1,-273.88 1294.5,-265.53 1344,-240 1392.8,-214.88 1446.5,-189.17 1495.9,-166.32"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="1496.94,-168.73 1502.65,-163.21 1494.74,-163.96 1496.94,-168.73"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1344,-240 1344,-282 1525,-282 1525,-240 1344,-240"/>
<text xml:space="preserve" text-anchor="start" x="1344" y="-268" font-family="Arial" font-size="14.00" fill="#c9c9c9">Submits a</text>
<text xml:space="preserve" text-anchor="start" x="1344" y="-251.2" font-family="Arial" font-size="14.00" fill="#c9c9c9">hashedrekord/v0.0.1 entry</text>
</g>
<!-- manifestreader&#45;&gt;skillfiles -->
<g id="edge16" class="edge">
<title>manifestreader&#45;&gt;skillfiles</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M3562.4,-342.11C3542.6,-295.54 3518.4,-238.35 3498.1,-190.32"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="3500.61,-189.52 3495.28,-183.63 3495.77,-191.56 3500.61,-189.52"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="3536.6,-248.5 3536.6,-273.5 3675.6,-273.5 3675.6,-248.5 3536.6,-248.5"/>
<text xml:space="preserve" text-anchor="start" x="3536.6" y="-259.5" font-family="Arial" font-size="14.00" fill="#c9c9c9">Reads skillsign.yaml</text>
</g>
<!-- skilltree&#45;&gt;skillfiles -->
<g id="edge17" class="edge">
<title>skilltree&#45;&gt;skillfiles</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M3244.8,-342.11C3284.4,-295.05 3333.1,-237.16 3373.7,-188.82"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="3375.64,-190.59 3378.45,-183.16 3371.62,-187.21 3375.64,-190.59"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="3330.1,-248.5 3330.1,-273.5 3480.1,-273.5 3480.1,-248.5 3330.1,-248.5"/>
<text xml:space="preserve" text-anchor="start" x="3330.1" y="-259.5" font-family="Arial" font-size="14.00" fill="#c9c9c9">Reads skill directories</text>
</g>
<!-- hook&#45;&gt;verificationengine -->
<g id="edge5" class="edge">
<title>hook&#45;&gt;verificationengine</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M3387.2,-1057.7C3144.2,-996.5 2683.5,-880.43 2434.6,-817.74"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="2435.65,-815.3 2427.73,-816 2434.36,-820.39 2435.65,-815.3"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="2944.5,-924 2944.5,-949 3157.5,-949 3157.5,-924 2944.5,-924"/>
<text xml:space="preserve" text-anchor="start" x="2944.5" y="-935" font-family="Arial" font-size="14.00" fill="#c9c9c9">Verifies each matching skill with</text>
</g>
<!-- hook&#45;&gt;skillfiles -->
<g id="edge11" class="edge">
<title>hook&#45;&gt;skillfiles</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M3623,-1009.1C3743.4,-856.85 3951,-539.62 3815,-302 3773.9,-230.09 3697.6,-180.28 3625.9,-147.19"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="3627.47,-145.02 3619.55,-144.3 3625.29,-149.8 3627.47,-145.02"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="3847.2,-582 3847.2,-624 4016.2,-624 4016.2,-582 3847.2,-582"/>
<text xml:space="preserve" text-anchor="start" x="3847.2" y="-610" font-family="Arial" font-size="14.00" fill="#c9c9c9">Searches skill, command</text>
<text xml:space="preserve" text-anchor="start" x="3847.2" y="-593.2" font-family="Arial" font-size="14.00" fill="#c9c9c9">and workflow directories</text>
</g>
<!-- verificationengine&#45;&gt;skilltree -->
<g id="edge6" class="edge">
<title>verificationengine&#45;&gt;skilltree</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M2424.9,-721.62C2506.4,-694.41 2606.7,-659.36 2695,-624 2736.7,-607.29 2745.4,-598.91 2787,-582 2860.5,-552.18 2881,-550.5 2955,-522 2969.8,-516.29 2985.2,-510.23 3000.6,-504.07"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="3001.33,-506.61 3007.29,-501.36 2999.36,-501.74 3001.33,-506.61"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="2787,-582 2787,-624 2971,-624 2971,-582 2787,-582"/>
<text xml:space="preserve" text-anchor="start" x="2787" y="-610" font-family="Arial" font-size="14.00" fill="#c9c9c9">Reads the files and</text>
<text xml:space="preserve" text-anchor="start" x="2787" y="-593.2" font-family="Arial" font-size="14.00" fill="#c9c9c9">recomputes the digest with</text>
</g>
<!-- verificationengine&#45;&gt;policyengine -->
<g id="edge7" class="edge">
<title>verificationengine&#45;&gt;policyengine</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M2379.9,-684.16C2422.8,-651.5 2472.3,-614.57 2518,-582 2543.2,-564.08 2570.3,-545.41 2596.6,-527.59"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="2597.86,-529.91 2602.59,-523.53 2594.91,-525.56 2597.86,-529.91"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="2518,-590.5 2518,-615.5 2672,-615.5 2672,-590.5 2518,-590.5"/>
<text xml:space="preserve" text-anchor="start" x="2518" y="-601.5" font-family="Arial" font-size="14.00" fill="#c9c9c9">Applies the policy with</text>
</g>
<!-- verificationengine&#45;&gt;sidecarmanager -->
<g id="edge8" class="edge">
<title>verificationengine&#45;&gt;sidecarmanager</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M2105.3,-728.79C2015.8,-702.16 1903.1,-665.42 1806,-624 1740.4,-595.99 1670.6,-560.07 1610.5,-526.95"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="1611.78,-524.66 1603.95,-523.33 1609.25,-529.26 1611.78,-524.66"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1806,-590.5 1806,-615.5 1975,-615.5 1975,-590.5 1806,-590.5"/>
<text xml:space="preserve" text-anchor="start" x="1806" y="-601.5" font-family="Arial" font-size="14.00" fill="#c9c9c9">Reads sidecar fields with</text>
</g>
<!-- verificationengine&#45;&gt;tufclient -->
<g id="edge9" class="edge">
<title>verificationengine&#45;&gt;tufclient</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M2242.9,-684.46C2237.9,-652.01 2235.9,-615.13 2243,-582 2246.6,-565.19 2252.3,-547.99 2258.8,-531.53"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="2261.17,-532.67 2261.56,-524.73 2256.31,-530.69 2261.17,-532.67"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="2243,-590.5 2243,-615.5 2403,-615.5 2403,-590.5 2243,-590.5"/>
<text xml:space="preserve" text-anchor="start" x="2243" y="-601.5" font-family="Arial" font-size="14.00" fill="#c9c9c9">Gets the trust root from</text>
</g>
<!-- verificationengine&#45;&gt;rekorclient -->
<g id="edge10" class="edge">
<title>verificationengine&#45;&gt;rekorclient</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M2118.4,-684.17C2091.6,-665.58 2064.7,-645.15 2041,-624 2009.6,-595.91 1978.8,-561.6 1952.7,-529.84"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="1954.82,-528.29 1948.02,-524.17 1950.77,-531.62 1954.82,-528.29"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="2041,-582 2041,-624 2211,-624 2211,-582 2041,-582"/>
<text xml:space="preserve" text-anchor="start" x="2041" y="-610" font-family="Arial" font-size="14.00" fill="#c9c9c9">Checks the SET with, and</text>
<text xml:space="preserve" text-anchor="start" x="2041" y="-593.2" font-family="Arial" font-size="14.00" fill="#c9c9c9">queries in strict mode</text>
</g>
<!-- policyengine&#45;&gt;skillfiles -->
<g id="edge18" class="edge">
<title>policyengine&#45;&gt;skillfiles</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M2881.8,-342.07C2905.9,-328.07 2931,-314.21 2955,-302 3062.4,-247.5 3187.3,-194.9 3285.5,-155.85"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="3286.39,-158.32 3292.39,-153.11 3284.45,-153.44 3286.39,-158.32"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="3076.1,-240 3076.1,-282 3215.1,-282 3215.1,-240 3076.1,-240"/>
<text xml:space="preserve" text-anchor="start" x="3076.1" y="-268" font-family="Arial" font-size="14.00" fill="#c9c9c9">Reads the policy file</text>
<text xml:space="preserve" text-anchor="start" x="3076.1" y="-251.2" font-family="Arial" font-size="14.00" fill="#c9c9c9">that &#45;&#45;policy names</text>
</g>
<!-- sidecarmanager&#45;&gt;skillfiles -->
<g id="edge19" class="edge">
<title>sidecarmanager&#45;&gt;skillfiles</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M1511.7,-342.34C1543.9,-303.63 1586.8,-262.09 1636,-240 1769.9,-179.9 2809.2,-196.2 2955,-180 3065.6,-167.72 3188.6,-145.99 3285,-127.07"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="3285.37,-129.67 3292.23,-125.66 3284.37,-124.52 3285.37,-129.67"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1636,-240 1636,-282 1759,-282 1759,-240 1636,-240"/>
<text xml:space="preserve" text-anchor="start" x="1636" y="-268" font-family="Arial" font-size="14.00" fill="#c9c9c9">Reads and writes</text>
<text xml:space="preserve" text-anchor="start" x="1636" y="-251.2" font-family="Arial" font-size="14.00" fill="#c9c9c9">.skillsign sidecars</text>
</g>
<!-- tufclient&#45;&gt;tuf -->
<g id="edge20" class="edge">
<title>tufclient&#45;&gt;tuf</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M2438.8,-342.05C2465.6,-322.71 2493.5,-302.03 2519,-282 2557.3,-251.94 2597.9,-217.59 2633.7,-186.39"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="2635.08,-188.67 2639.02,-181.77 2631.63,-184.71 2635.08,-188.67"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="2568.8,-248.5 2568.8,-273.5 2736.8,-273.5 2736.8,-248.5 2568.8,-248.5"/>
<text xml:space="preserve" text-anchor="start" x="2568.8" y="-259.5" font-family="Arial" font-size="14.00" fill="#c9c9c9">Refreshes TUF metadata</text>
</g>
<!-- tufclient&#45;&gt;tufcache -->
<g id="edge21" class="edge">
<title>tufclient&#45;&gt;tufcache</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M2310,-342.11C2310,-295.83 2310,-239.07 2310,-191.22"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="2312.63,-191.37 2310,-183.87 2307.38,-191.37 2312.63,-191.37"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="2310,-240 2310,-282 2492,-282 2492,-240 2310,-240"/>
<text xml:space="preserve" text-anchor="start" x="2310" y="-268" font-family="Arial" font-size="14.00" fill="#c9c9c9">Uses cached trust data</text>
<text xml:space="preserve" text-anchor="start" x="2310" y="-251.2" font-family="Arial" font-size="14.00" fill="#c9c9c9">through the sigstore library</text>
</g>
<!-- rekorclient&#45;&gt;rekor -->
<g id="edge22" class="edge">
<title>rekorclient&#45;&gt;rekor</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M1841.4,-342.23C1825.8,-309.23 1806.6,-272.05 1786,-240 1774.9,-222.64 1762.1,-204.96 1749,-188.14"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="1751.15,-186.63 1744.47,-182.34 1747.02,-189.87 1751.15,-186.63"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1809.8,-248.5 1809.8,-273.5 2030.8,-273.5 2030.8,-248.5 1809.8,-248.5"/>
<text xml:space="preserve" text-anchor="start" x="1809.8" y="-259.5" font-family="Arial" font-size="14.00" fill="#c9c9c9">Fetches a log entry in strict mode</text>
</g>
<!-- skillauthor&#45;&gt;signingengine -->
<g id="edge23" class="edge">
<title>skillauthor&#45;&gt;signingengine</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M2167,-1360.6C2167,-1311.4 2167,-1250 2167,-1199.1"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="2169.63,-1199.33 2167,-1191.83 2164.38,-1199.33 2169.63,-1199.33"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="2167,-1266.7 2167,-1291.7 2318,-1291.7 2318,-1266.7 2167,-1266.7"/>
<text xml:space="preserve" text-anchor="start" x="2167" y="-1277.7" font-family="Arial" font-size="14.00" fill="#c9c9c9">Signs skills via the CLI</text>
</g>
<!-- skillconsumer&#45;&gt;verificationengine -->
<g id="edge24" class="edge">
<title>skillconsumer&#45;&gt;verificationengine</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M349.9,-1013.3C354.28,-1011.8 358.66,-1010.3 363.02,-1009 445.48,-983.6 1643.6,-845.67 2094.8,-794.29"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="2094.84,-796.93 2101.99,-793.47 2094.24,-791.71 2094.84,-796.93"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="970,-924 970,-949 1134,-949 1134,-924 970,-924"/>
<text xml:space="preserve" text-anchor="start" x="970" y="-935" font-family="Arial" font-size="14.00" fill="#c9c9c9">Verifies skills via the CLI</text>
</g>
<!-- claudecode&#45;&gt;hook -->
<g id="edge25" class="edge">
<title>claudecode&#45;&gt;hook</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M3547,-1360.6C3547,-1311.4 3547,-1250 3547,-1199.1"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="3549.63,-1199.33 3547,-1191.83 3544.38,-1199.33 3549.63,-1199.33"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="3547,-1258.2 3547,-1300.2 3689,-1300.2 3689,-1258.2 3547,-1258.2"/>
<text xml:space="preserve" text-anchor="start" x="3547" y="-1286.2" font-family="Arial" font-size="14.00" fill="#c9c9c9">Sends a hook event</text>
<text xml:space="preserve" text-anchor="start" x="3547" y="-1269.4" font-family="Arial" font-size="14.00" fill="#c9c9c9">before loading a skill</text>
</g>
</g>
</svg>
`;case`skillsignContainers`:return`<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<!DOCTYPE svg PUBLIC "-//W3C//DTD SVG 1.1//EN"
 "http://www.w3.org/Graphics/SVG/1.1/DTD/svg11.dtd">
<!-- Generated by graphviz version 16.1.0 (0)
 -->
<!-- Pages: 1 -->
<svg width="2970pt" height="943pt"
 viewBox="0.00 0.00 2970.00 943.00" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">
<g id="graph0" class="graph" transform="scale(1 1) rotate(0) translate(15.05 928.25)">
<g id="clust1" class="cluster">
<title>cluster_skillsign</title>
<polygon fill="#0d4b6c" stroke="#0b3c57" points="0,0 0,-623.2 830,-623.2 830,0 0,0"/>
<text xml:space="preserve" text-anchor="start" x="8" y="-610.3" font-family="Arial" font-weight="bold" font-size="11.00" fill="#b6ecf7" fill-opacity="0.701961">SKILLSIGN</text>
</g>
<!-- cli -->
<g id="node1" class="node">
<title>cli</title>
<polygon fill="#3b82f6" stroke="#2563eb" stroke-width="0" points="790.02,-562 469.98,-562 469.98,-382 790.02,-382 790.02,-562"/>
<text xml:space="preserve" text-anchor="start" x="573.31" y="-511.8" font-family="Arial" font-size="20.00" fill="#eff6ff">SkillSign CLI</text>
<text xml:space="preserve" text-anchor="start" x="592.07" y="-490.8" font-family="Arial" font-size="13.00" fill="#bfdbfe">Python, Click</text>
<text xml:space="preserve" text-anchor="start" x="511.62" y="-469.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">Command&#45;line tool with sign, verify,</text>
<text xml:space="preserve" text-anchor="start" x="502.42" y="-451.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">inspect, unsign, auth login, auth status</text>
<text xml:space="preserve" text-anchor="start" x="487.83" y="-433.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">and hook claude&#45;code commands (Section</text>
<text xml:space="preserve" text-anchor="start" x="617.08" y="-415.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">9.1)</text>
</g>
<!-- skillfiles -->
<g id="node2" class="node">
<title>skillfiles</title>
<path fill="#3b82f6" stroke="#2563eb" stroke-width="2" d="M360.02,-203.64C360.02,-212.67 288.3,-220 200,-220 111.7,-220 39.98,-212.67 39.98,-203.64 39.98,-203.64 39.98,-56.36 39.98,-56.36 39.98,-47.33 111.7,-40 200,-40 288.3,-40 360.02,-47.33 360.02,-56.36 360.02,-56.36 360.02,-203.64 360.02,-203.64"/>
<path fill="none" stroke="#2563eb" stroke-width="2" d="M360.02,-203.64C360.02,-194.61 288.3,-187.27 200,-187.27 111.7,-187.27 39.98,-194.61 39.98,-203.64"/>
<text xml:space="preserve" text-anchor="start" x="136.09" y="-160.8" font-family="Arial" font-size="20.00" fill="#eff6ff">Skill File Store</text>
<text xml:space="preserve" text-anchor="start" x="148.7" y="-139.8" font-family="Arial" font-size="13.00" fill="#bfdbfe">Local File System</text>
<text xml:space="preserve" text-anchor="start" x="71.21" y="-118.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">Skill directories with their skillsign.yaml</text>
<text xml:space="preserve" text-anchor="start" x="59.52" y="-100.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">manifests and .skillsign sidecars, and trust</text>
<text xml:space="preserve" text-anchor="start" x="165.4" y="-82.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">policy files</text>
</g>
<!-- tufcache -->
<g id="node3" class="node">
<title>tufcache</title>
<path fill="#3b82f6" stroke="#2563eb" stroke-width="2" d="M790.02,-203.64C790.02,-212.67 718.3,-220 630,-220 541.7,-220 469.98,-212.67 469.98,-203.64 469.98,-203.64 469.98,-56.36 469.98,-56.36 469.98,-47.33 541.7,-40 630,-40 718.3,-40 790.02,-47.33 790.02,-56.36 790.02,-56.36 790.02,-203.64 790.02,-203.64"/>
<path fill="none" stroke="#2563eb" stroke-width="2" d="M790.02,-203.64C790.02,-194.61 718.3,-187.27 630,-187.27 541.7,-187.27 469.98,-194.61 469.98,-203.64"/>
<text xml:space="preserve" text-anchor="start" x="554.98" y="-160.8" font-family="Arial" font-size="20.00" fill="#eff6ff">TUF Root Cache</text>
<text xml:space="preserve" text-anchor="start" x="578.7" y="-139.8" font-family="Arial" font-size="13.00" fill="#bfdbfe">Local File System</text>
<text xml:space="preserve" text-anchor="start" x="491.18" y="-118.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">Sigstore trust data that the sigstore library</text>
<text xml:space="preserve" text-anchor="start" x="491.18" y="-100.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">fetches and keeps. With &#45;&#45;offline it is used</text>
<text xml:space="preserve" text-anchor="start" x="593.72" y="-82.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">unchecked</text>
</g>
<!-- github -->
<g id="node4" class="node">
<title>github</title>
<polygon fill="#64748b" stroke="#475569" stroke-width="0" points="1220.02,-220 899.98,-220 899.98,-40 1220.02,-40 1220.02,-220"/>
<text xml:space="preserve" text-anchor="start" x="965.53" y="-169" font-family="Arial" font-size="20.00" fill="#f8fafc">GitHub Actions OIDC</text>
<text xml:space="preserve" text-anchor="start" x="943.28" y="-146" font-family="Arial" font-size="15.00" fill="#cbd5e1">CI identity provider: GitHub Actions</text>
<text xml:space="preserve" text-anchor="start" x="921.6" y="-128" font-family="Arial" font-size="15.00" fill="#cbd5e1">runtime issues OIDC tokens encoding the</text>
<text xml:space="preserve" text-anchor="start" x="925.77" y="-110" font-family="Arial" font-size="15.00" fill="#cbd5e1">exact repo, workflow, and branch. Fulcio</text>
<text xml:space="preserve" text-anchor="start" x="953.69" y="-92" font-family="Arial" font-size="15.00" fill="#cbd5e1">verifies these tokens and issues</text>
<text xml:space="preserve" text-anchor="start" x="953.3" y="-74" font-family="Arial" font-size="15.00" fill="#cbd5e1">certificates with URI SANs (e.g.,</text>
</g>
<!-- sigstoredex -->
<g id="node5" class="node">
<title>sigstoredex</title>
<polygon fill="#64748b" stroke="#475569" stroke-width="0" points="1650.02,-220 1329.98,-220 1329.98,-40 1650.02,-40 1650.02,-220"/>
<text xml:space="preserve" text-anchor="start" x="1394.97" y="-169" font-family="Arial" font-size="20.00" fill="#f8fafc">Sigstore Dex (OAuth)</text>
<text xml:space="preserve" text-anchor="start" x="1366.2" y="-146" font-family="Arial" font-size="15.00" fill="#cbd5e1">Interactive identity provider: Sigstore&#45;</text>
<text xml:space="preserve" text-anchor="start" x="1422.04" y="-128" font-family="Arial" font-size="15.00" fill="#cbd5e1">hosted Dex instance</text>
<text xml:space="preserve" text-anchor="start" x="1354.92" y="-110" font-family="Arial" font-size="15.00" fill="#cbd5e1">(oauth2.sigstore.dev/auth) that federates</text>
<text xml:space="preserve" text-anchor="start" x="1355.77" y="-92" font-family="Arial" font-size="15.00" fill="#cbd5e1">to other OAuth providers, GitHub among</text>
<text xml:space="preserve" text-anchor="start" x="1352.45" y="-74" font-family="Arial" font-size="15.00" fill="#cbd5e1">them. Fulcio issues certificates with email</text>
</g>
<!-- fulcio -->
<g id="node6" class="node">
<title>fulcio</title>
<polygon fill="#64748b" stroke="#475569" stroke-width="0" points="2080.02,-220 1759.98,-220 1759.98,-40 2080.02,-40 2080.02,-220"/>
<text xml:space="preserve" text-anchor="start" x="1876.66" y="-151" font-family="Arial" font-size="20.00" fill="#f8fafc">Fulcio CA</text>
<text xml:space="preserve" text-anchor="start" x="1789.52" y="-128" font-family="Arial" font-size="15.00" fill="#cbd5e1">Sigstore certificate authority that issues</text>
<text xml:space="preserve" text-anchor="start" x="1788.69" y="-110" font-family="Arial" font-size="15.00" fill="#cbd5e1">short&#45;lived certificates binding a verified</text>
<text xml:space="preserve" text-anchor="start" x="1783.68" y="-92" font-family="Arial" font-size="15.00" fill="#cbd5e1">OIDC identity to an ephemeral public key</text>
</g>
<!-- rekor -->
<g id="node7" class="node">
<title>rekor</title>
<polygon fill="#64748b" stroke="#475569" stroke-width="0" points="2510.02,-220 2189.98,-220 2189.98,-40 2510.02,-40 2510.02,-220"/>
<text xml:space="preserve" text-anchor="start" x="2239.95" y="-151" font-family="Arial" font-size="20.00" fill="#f8fafc">Rekor Transparency Log</text>
<text xml:space="preserve" text-anchor="start" x="2234.09" y="-128" font-family="Arial" font-size="15.00" fill="#cbd5e1">Append&#45;only, publicly auditable log</text>
<text xml:space="preserve" text-anchor="start" x="2225.35" y="-110" font-family="Arial" font-size="15.00" fill="#cbd5e1">recording signatures, certificates, and</text>
<text xml:space="preserve" text-anchor="start" x="2326.24" y="-92" font-family="Arial" font-size="15.00" fill="#cbd5e1">digests</text>
</g>
<!-- tuf -->
<g id="node8" class="node">
<title>tuf</title>
<polygon fill="#64748b" stroke="#475569" stroke-width="0" points="2940.02,-220 2619.98,-220 2619.98,-40 2940.02,-40 2940.02,-220"/>
<text xml:space="preserve" text-anchor="start" x="2736.66" y="-142" font-family="Arial" font-size="20.00" fill="#f8fafc">TUF Root</text>
<text xml:space="preserve" text-anchor="start" x="2661.2" y="-119" font-family="Arial" font-size="15.00" fill="#cbd5e1">The Update Framework root of trust</text>
<text xml:space="preserve" text-anchor="start" x="2674.95" y="-101" font-family="Arial" font-size="15.00" fill="#cbd5e1">distributing Sigstore public keys</text>
</g>
<!-- skillauthor -->
<g id="node9" class="node">
<title>skillauthor</title>
<polygon fill="#a35829" stroke="#7e451d" stroke-width="0" points="360.02,-913.2 39.98,-913.2 39.98,-733.2 360.02,-733.2 360.02,-913.2"/>
<text xml:space="preserve" text-anchor="start" x="149.42" y="-835.2" font-family="Arial" font-size="20.00" fill="#ffe0c2">Skill Author</text>
<text xml:space="preserve" text-anchor="start" x="76.2" y="-812.2" font-family="Arial" font-size="15.00" fill="#f9b27c">A developer or CI workflow that signs</text>
<text xml:space="preserve" text-anchor="start" x="134.56" y="-794.2" font-family="Arial" font-size="15.00" fill="#f9b27c">skills for distribution</text>
</g>
<!-- skillconsumer -->
<g id="node10" class="node">
<title>skillconsumer</title>
<polygon fill="#a35829" stroke="#7e451d" stroke-width="0" points="790.02,-913.2 469.98,-913.2 469.98,-733.2 790.02,-733.2 790.02,-913.2"/>
<text xml:space="preserve" text-anchor="start" x="562.76" y="-835.2" font-family="Arial" font-size="20.00" fill="#ffe0c2">Skill Consumer</text>
<text xml:space="preserve" text-anchor="start" x="492.41" y="-812.2" font-family="Arial" font-size="15.00" fill="#f9b27c">A developer who installs and uses signed</text>
<text xml:space="preserve" text-anchor="start" x="559.97" y="-794.2" font-family="Arial" font-size="15.00" fill="#f9b27c">skills in Claude Code</text>
</g>
<!-- claudecode -->
<g id="node11" class="node">
<title>claudecode</title>
<polygon fill="#64748b" stroke="#475569" stroke-width="0" points="1220.02,-913.2 899.98,-913.2 899.98,-733.2 1220.02,-733.2 1220.02,-913.2"/>
<text xml:space="preserve" text-anchor="start" x="1001.63" y="-853.2" font-family="Arial" font-size="20.00" fill="#f8fafc">Claude Code</text>
<text xml:space="preserve" text-anchor="start" x="933.25" y="-830.2" font-family="Arial" font-size="15.00" fill="#cbd5e1">Anthropic CLI that loads and executes</text>
<text xml:space="preserve" text-anchor="start" x="935.78" y="-812.2" font-family="Arial" font-size="15.00" fill="#cbd5e1">SKILL.md files as instructions. It asks</text>
<text xml:space="preserve" text-anchor="start" x="940.36" y="-794.2" font-family="Arial" font-size="15.00" fill="#cbd5e1">SkillSign first only where the hook is</text>
<text xml:space="preserve" text-anchor="start" x="1024.98" y="-776.2" font-family="Arial" font-size="15.00" fill="#cbd5e1">configured</text>
</g>
<!-- cli&#45;&gt;skillfiles -->
<g id="edge1" class="edge">
<title>cli&#45;&gt;skillfiles</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M495.61,-382.15C468.15,-362.93 439.79,-342.27 414,-322 376.51,-292.53 337.13,-258.38 302.51,-227.18"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="304.31,-225.27 296.98,-222.18 300.79,-229.16 304.31,-225.27"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="414,-280 414,-322 603,-322 603,-280 414,-280"/>
<text xml:space="preserve" text-anchor="start" x="414" y="-308" font-family="Arial" font-size="14.00" fill="#c9c9c9">Reads skills, manifests and</text>
<text xml:space="preserve" text-anchor="start" x="414" y="-291.2" font-family="Arial" font-size="14.00" fill="#c9c9c9">policies, and writes sidecars</text>
</g>
<!-- cli&#45;&gt;tufcache -->
<g id="edge2" class="edge">
<title>cli&#45;&gt;tufcache</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M630,-382.11C630,-335.83 630,-279.07 630,-231.22"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="632.63,-231.37 630,-223.87 627.38,-231.37 632.63,-231.37"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="630,-280 630,-322 780,-322 780,-280 630,-280"/>
<text xml:space="preserve" text-anchor="start" x="630" y="-308" font-family="Arial" font-size="14.00" fill="#c9c9c9">Reads and writes</text>
<text xml:space="preserve" text-anchor="start" x="630" y="-291.2" font-family="Arial" font-size="14.00" fill="#c9c9c9">cached TUF metadata</text>
</g>
<!-- cli&#45;&gt;github -->
<g id="edge3" class="edge">
<title>cli&#45;&gt;github</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M742.42,-382.11C802.9,-334.28 877.54,-275.27 939.26,-226.47"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="940.86,-228.55 945.12,-221.84 937.61,-224.43 940.86,-228.55"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="870.74,-280 870.74,-322 1053.74,-322 1053.74,-280 870.74,-280"/>
<text xml:space="preserve" text-anchor="start" x="870.74" y="-308" font-family="Arial" font-size="14.00" fill="#c9c9c9">Authenticates CI</text>
<text xml:space="preserve" text-anchor="start" x="870.74" y="-291.2" font-family="Arial" font-size="14.00" fill="#c9c9c9">workflows via OIDC/HTTPS</text>
</g>
<!-- cli&#45;&gt;sigstoredex -->
<g id="edge4" class="edge">
<title>cli&#45;&gt;sigstoredex</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M790,-423.19C876.96,-395.95 985.87,-359.77 1081,-322 1161.2,-290.17 1248,-250.42 1320.9,-215.43"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="1321.85,-217.89 1327.47,-212.27 1319.57,-213.15 1321.85,-217.89"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1172.2,-280 1172.2,-322 1370.2,-322 1370.2,-280 1172.2,-280"/>
<text xml:space="preserve" text-anchor="start" x="1172.2" y="-308" font-family="Arial" font-size="14.00" fill="#c9c9c9">Authenticates developers via</text>
<text xml:space="preserve" text-anchor="start" x="1172.2" y="-291.2" font-family="Arial" font-size="14.00" fill="#c9c9c9">browser&#45;based OAuth/HTTPS</text>
</g>
<!-- cli&#45;&gt;fulcio -->
<g id="edge5" class="edge">
<title>cli&#45;&gt;fulcio</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M789.99,-446.06C946.08,-420.28 1189.7,-376.24 1397,-322 1536.5,-285.51 1569.8,-270.28 1705,-220 1719.9,-214.46 1735.3,-208.52 1750.7,-202.44"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="1751.41,-204.98 1757.39,-199.76 1749.45,-200.11 1751.41,-204.98"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1537.2,-280 1537.2,-322 1717.2,-322 1717.2,-280 1537.2,-280"/>
<text xml:space="preserve" text-anchor="start" x="1537.2" y="-308" font-family="Arial" font-size="14.00" fill="#c9c9c9">Obtains short&#45;lived signing</text>
<text xml:space="preserve" text-anchor="start" x="1537.2" y="-291.2" font-family="Arial" font-size="14.00" fill="#c9c9c9">certificates via HTTPS</text>
</g>
<!-- cli&#45;&gt;rekor -->
<g id="edge6" class="edge">
<title>cli&#45;&gt;rekor</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M789.99,-460.99C1069.4,-439.87 1661.6,-378.88 2135,-220 2149.9,-215 2165.3,-209.46 2180.6,-203.66"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="2181.21,-206.24 2187.27,-201.1 2179.33,-201.34 2181.21,-206.24"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1896,-280 1896,-322 2123,-322 2123,-280 1896,-280"/>
<text xml:space="preserve" text-anchor="start" x="1896" y="-308" font-family="Arial" font-size="14.00" fill="#c9c9c9">Submits and queries transparency</text>
<text xml:space="preserve" text-anchor="start" x="1896" y="-291.2" font-family="Arial" font-size="14.00" fill="#c9c9c9">log entries via HTTPS</text>
</g>
<!-- cli&#45;&gt;tuf -->
<g id="edge7" class="edge">
<title>cli&#45;&gt;tuf</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M789.93,-462.88C1068,-447.07 1658.2,-406.1 2150,-322 2337.2,-289.99 2384.5,-279.16 2565,-220 2579.9,-215.1 2595.3,-209.64 2610.6,-203.89"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="2611.27,-206.44 2617.37,-201.35 2609.42,-201.53 2611.27,-206.44"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="2360,-280 2360,-322 2500,-322 2500,-280 2360,-280"/>
<text xml:space="preserve" text-anchor="start" x="2360" y="-308" font-family="Arial" font-size="14.00" fill="#c9c9c9">Fetches TUF root</text>
<text xml:space="preserve" text-anchor="start" x="2360" y="-291.2" font-family="Arial" font-size="14.00" fill="#c9c9c9">metadata via HTTPS</text>
</g>
<!-- skillauthor&#45;&gt;cli -->
<g id="edge8" class="edge">
<title>skillauthor&#45;&gt;cli</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M297.63,-733.2C334.46,-700.44 377.11,-663.48 417,-631.2 442.88,-610.26 471.12,-588.53 498.34,-568.13"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="499.88,-570.26 504.32,-563.66 496.74,-566.05 499.88,-570.26"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="417,-639.7 417,-664.7 603,-664.7 603,-639.7 417,-639.7"/>
<text xml:space="preserve" text-anchor="start" x="417" y="-650.7" font-family="Arial" font-size="14.00" fill="#c9c9c9">Signs SKILL.md files via CLI</text>
</g>
<!-- skillconsumer&#45;&gt;cli -->
<g id="edge9" class="edge">
<title>skillconsumer&#45;&gt;cli</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M630,-733.63C630,-684.39 630,-622.97 630,-572.13"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="632.63,-572.31 630,-564.81 627.38,-572.31 632.63,-572.31"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="630,-639.7 630,-664.7 833,-664.7 833,-639.7 630,-639.7"/>
<text xml:space="preserve" text-anchor="start" x="630" y="-650.7" font-family="Arial" font-size="14.00" fill="#c9c9c9">Verifies skill signatures via CLI</text>
</g>
<!-- claudecode&#45;&gt;cli -->
<g id="edge10" class="edge">
<title>claudecode&#45;&gt;cli</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M973.19,-733.46C939.02,-700.12 898.75,-662.69 860,-631.2 833.47,-609.64 804.1,-587.95 775.47,-567.84"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="777.14,-565.81 769.49,-563.66 774.14,-570.11 777.14,-565.81"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="906,-631.2 906,-673.2 1102,-673.2 1102,-631.2 906,-631.2"/>
<text xml:space="preserve" text-anchor="start" x="906" y="-659.2" font-family="Arial" font-size="14.00" fill="#c9c9c9">Runs the hook before loading</text>
<text xml:space="preserve" text-anchor="start" x="906" y="-642.4" font-family="Arial" font-size="14.00" fill="#c9c9c9">a skill, when configured</text>
</g>
</g>
</svg>
`;case`index`:return`<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<!DOCTYPE svg PUBLIC "-//W3C//DTD SVG 1.1//EN"
 "http://www.w3.org/Graphics/SVG/1.1/DTD/svg11.dtd">
<!-- Generated by graphviz version 16.1.0 (0)
 -->
<!-- Pages: 1 -->
<svg width="2070pt" height="894pt"
 viewBox="0.00 0.00 2070.00 894.00" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">
<g id="graph0" class="graph" transform="scale(1 1) rotate(0) translate(15.05 879.05)">
<!-- skillauthor -->
<g id="node1" class="node">
<title>skillauthor</title>
<polygon fill="#a35829" stroke="#7e451d" stroke-width="0" points="750.04,-864 430,-864 430,-684 750.04,-684 750.04,-864"/>
<text xml:space="preserve" text-anchor="start" x="539.44" y="-786" font-family="Arial" font-size="20.00" fill="#ffe0c2">Skill Author</text>
<text xml:space="preserve" text-anchor="start" x="466.22" y="-763" font-family="Arial" font-size="15.00" fill="#f9b27c">A developer or CI workflow that signs</text>
<text xml:space="preserve" text-anchor="start" x="524.58" y="-745" font-family="Arial" font-size="15.00" fill="#f9b27c">skills for distribution</text>
</g>
<!-- skillsign -->
<g id="node2" class="node">
<title>skillsign</title>
<polygon fill="#0284c7" stroke="#0369a1" stroke-width="0" points="1180.02,-522 859.98,-522 859.98,-342 1180.02,-342 1180.02,-522"/>
<text xml:space="preserve" text-anchor="start" x="981.65" y="-453" font-family="Arial" font-size="20.00" fill="#f0f9ff">SkillSign</text>
<text xml:space="preserve" text-anchor="start" x="894.93" y="-430" font-family="Arial" font-size="15.00" fill="#b6ecf7">Cryptographic signing and verification</text>
<text xml:space="preserve" text-anchor="start" x="889.11" y="-412" font-family="Arial" font-size="15.00" fill="#b6ecf7">system for Claude Code SKILL.md files</text>
<text xml:space="preserve" text-anchor="start" x="919.53" y="-394" font-family="Arial" font-size="15.00" fill="#b6ecf7">using Sigstore keyless signing</text>
</g>
<!-- github -->
<g id="node3" class="node">
<title>github</title>
<polygon fill="#64748b" stroke="#475569" stroke-width="0" points="320.04,-180 0,-180 0,0 320.04,0 320.04,-180"/>
<text xml:space="preserve" text-anchor="start" x="65.55" y="-129" font-family="Arial" font-size="20.00" fill="#f8fafc">GitHub Actions OIDC</text>
<text xml:space="preserve" text-anchor="start" x="43.3" y="-106" font-family="Arial" font-size="15.00" fill="#cbd5e1">CI identity provider: GitHub Actions</text>
<text xml:space="preserve" text-anchor="start" x="21.62" y="-88" font-family="Arial" font-size="15.00" fill="#cbd5e1">runtime issues OIDC tokens encoding the</text>
<text xml:space="preserve" text-anchor="start" x="25.79" y="-70" font-family="Arial" font-size="15.00" fill="#cbd5e1">exact repo, workflow, and branch. Fulcio</text>
<text xml:space="preserve" text-anchor="start" x="53.71" y="-52" font-family="Arial" font-size="15.00" fill="#cbd5e1">verifies these tokens and issues</text>
<text xml:space="preserve" text-anchor="start" x="53.32" y="-34" font-family="Arial" font-size="15.00" fill="#cbd5e1">certificates with URI SANs (e.g.,</text>
</g>
<!-- sigstoredex -->
<g id="node4" class="node">
<title>sigstoredex</title>
<polygon fill="#64748b" stroke="#475569" stroke-width="0" points="750.04,-180 430,-180 430,0 750.04,0 750.04,-180"/>
<text xml:space="preserve" text-anchor="start" x="494.99" y="-129" font-family="Arial" font-size="20.00" fill="#f8fafc">Sigstore Dex (OAuth)</text>
<text xml:space="preserve" text-anchor="start" x="466.22" y="-106" font-family="Arial" font-size="15.00" fill="#cbd5e1">Interactive identity provider: Sigstore&#45;</text>
<text xml:space="preserve" text-anchor="start" x="522.06" y="-88" font-family="Arial" font-size="15.00" fill="#cbd5e1">hosted Dex instance</text>
<text xml:space="preserve" text-anchor="start" x="454.94" y="-70" font-family="Arial" font-size="15.00" fill="#cbd5e1">(oauth2.sigstore.dev/auth) that federates</text>
<text xml:space="preserve" text-anchor="start" x="455.79" y="-52" font-family="Arial" font-size="15.00" fill="#cbd5e1">to other OAuth providers, GitHub among</text>
<text xml:space="preserve" text-anchor="start" x="452.47" y="-34" font-family="Arial" font-size="15.00" fill="#cbd5e1">them. Fulcio issues certificates with email</text>
</g>
<!-- fulcio -->
<g id="node5" class="node">
<title>fulcio</title>
<polygon fill="#64748b" stroke="#475569" stroke-width="0" points="1180.02,-180 859.98,-180 859.98,0 1180.02,0 1180.02,-180"/>
<text xml:space="preserve" text-anchor="start" x="976.66" y="-111" font-family="Arial" font-size="20.00" fill="#f8fafc">Fulcio CA</text>
<text xml:space="preserve" text-anchor="start" x="889.52" y="-88" font-family="Arial" font-size="15.00" fill="#cbd5e1">Sigstore certificate authority that issues</text>
<text xml:space="preserve" text-anchor="start" x="888.69" y="-70" font-family="Arial" font-size="15.00" fill="#cbd5e1">short&#45;lived certificates binding a verified</text>
<text xml:space="preserve" text-anchor="start" x="883.68" y="-52" font-family="Arial" font-size="15.00" fill="#cbd5e1">OIDC identity to an ephemeral public key</text>
</g>
<!-- rekor -->
<g id="node6" class="node">
<title>rekor</title>
<polygon fill="#64748b" stroke="#475569" stroke-width="0" points="1610.02,-180 1289.98,-180 1289.98,0 1610.02,0 1610.02,-180"/>
<text xml:space="preserve" text-anchor="start" x="1339.95" y="-111" font-family="Arial" font-size="20.00" fill="#f8fafc">Rekor Transparency Log</text>
<text xml:space="preserve" text-anchor="start" x="1334.09" y="-88" font-family="Arial" font-size="15.00" fill="#cbd5e1">Append&#45;only, publicly auditable log</text>
<text xml:space="preserve" text-anchor="start" x="1325.35" y="-70" font-family="Arial" font-size="15.00" fill="#cbd5e1">recording signatures, certificates, and</text>
<text xml:space="preserve" text-anchor="start" x="1426.24" y="-52" font-family="Arial" font-size="15.00" fill="#cbd5e1">digests</text>
</g>
<!-- tuf -->
<g id="node7" class="node">
<title>tuf</title>
<polygon fill="#64748b" stroke="#475569" stroke-width="0" points="2040.02,-180 1719.98,-180 1719.98,0 2040.02,0 2040.02,-180"/>
<text xml:space="preserve" text-anchor="start" x="1836.66" y="-102" font-family="Arial" font-size="20.00" fill="#f8fafc">TUF Root</text>
<text xml:space="preserve" text-anchor="start" x="1761.2" y="-79" font-family="Arial" font-size="15.00" fill="#cbd5e1">The Update Framework root of trust</text>
<text xml:space="preserve" text-anchor="start" x="1774.95" y="-61" font-family="Arial" font-size="15.00" fill="#cbd5e1">distributing Sigstore public keys</text>
</g>
<!-- skillconsumer -->
<g id="node8" class="node">
<title>skillconsumer</title>
<polygon fill="#a35829" stroke="#7e451d" stroke-width="0" points="1180.02,-864 859.98,-864 859.98,-684 1180.02,-684 1180.02,-864"/>
<text xml:space="preserve" text-anchor="start" x="952.76" y="-786" font-family="Arial" font-size="20.00" fill="#ffe0c2">Skill Consumer</text>
<text xml:space="preserve" text-anchor="start" x="882.41" y="-763" font-family="Arial" font-size="15.00" fill="#f9b27c">A developer who installs and uses signed</text>
<text xml:space="preserve" text-anchor="start" x="949.97" y="-745" font-family="Arial" font-size="15.00" fill="#f9b27c">skills in Claude Code</text>
</g>
<!-- claudecode -->
<g id="node9" class="node">
<title>claudecode</title>
<polygon fill="#64748b" stroke="#475569" stroke-width="0" points="1610.02,-864 1289.98,-864 1289.98,-684 1610.02,-684 1610.02,-864"/>
<text xml:space="preserve" text-anchor="start" x="1391.63" y="-804" font-family="Arial" font-size="20.00" fill="#f8fafc">Claude Code</text>
<text xml:space="preserve" text-anchor="start" x="1323.25" y="-781" font-family="Arial" font-size="15.00" fill="#cbd5e1">Anthropic CLI that loads and executes</text>
<text xml:space="preserve" text-anchor="start" x="1325.78" y="-763" font-family="Arial" font-size="15.00" fill="#cbd5e1">SKILL.md files as instructions. It asks</text>
<text xml:space="preserve" text-anchor="start" x="1330.36" y="-745" font-family="Arial" font-size="15.00" fill="#cbd5e1">SkillSign first only where the hook is</text>
<text xml:space="preserve" text-anchor="start" x="1414.98" y="-727" font-family="Arial" font-size="15.00" fill="#cbd5e1">configured</text>
</g>
<!-- skillauthor&#45;&gt;skillsign -->
<g id="edge1" class="edge">
<title>skillauthor&#45;&gt;skillsign</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M676.92,-684.32C711.5,-650.81 752.43,-613.25 792.02,-582 815.45,-563.51 841.18,-545.08 866.66,-527.81"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="868.03,-530.05 872.78,-523.68 865.09,-525.7 868.03,-530.05"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="792.02,-590.5 792.02,-615.5 993.02,-615.5 993.02,-590.5 792.02,-590.5"/>
<text xml:space="preserve" text-anchor="start" x="792.02" y="-601.5" font-family="Arial" font-size="14.00" fill="#c9c9c9">Signs skill files for distribution</text>
</g>
<!-- skillsign&#45;&gt;github -->
<g id="edge2" class="edge">
<title>skillsign&#45;&gt;github</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M860.21,-384.74C771.14,-357.56 658.79,-320.96 561.02,-282 483.55,-251.13 399.97,-212.26 329.27,-177.65"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="330.44,-175.3 322.55,-174.35 328.13,-180.01 330.44,-175.3"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="561.02,-240 561.02,-282 742.02,-282 742.02,-240 561.02,-240"/>
<text xml:space="preserve" text-anchor="start" x="561.02" y="-268" font-family="Arial" font-size="14.00" fill="#c9c9c9">Authenticates CI</text>
<text xml:space="preserve" text-anchor="start" x="561.02" y="-251.2" font-family="Arial" font-size="14.00" fill="#c9c9c9">workflows via OIDC tokens</text>
</g>
<!-- skillsign&#45;&gt;sigstoredex -->
<g id="edge3" class="edge">
<title>skillsign&#45;&gt;sigstoredex</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M898.67,-342.19C872.54,-322.62 845.2,-301.81 820.02,-282 781.27,-251.51 739.61,-217.35 702.53,-186.44"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="704.46,-184.63 697.01,-181.84 701.09,-188.66 704.46,-184.63"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="820.02,-240 820.02,-282 993.02,-282 993.02,-240 820.02,-240"/>
<text xml:space="preserve" text-anchor="start" x="820.02" y="-268" font-family="Arial" font-size="14.00" fill="#c9c9c9">Authenticates developers</text>
<text xml:space="preserve" text-anchor="start" x="820.02" y="-251.2" font-family="Arial" font-size="14.00" fill="#c9c9c9">via browser&#45;based OAuth</text>
</g>
<!-- skillsign&#45;&gt;fulcio -->
<g id="edge4" class="edge">
<title>skillsign&#45;&gt;fulcio</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M1020,-342.11C1020,-295.55 1020,-238.39 1020,-190.37"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="1022.63,-190.49 1020,-182.99 1017.38,-190.49 1022.63,-190.49"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1020,-248.5 1020,-273.5 1202,-273.5 1202,-248.5 1020,-248.5"/>
<text xml:space="preserve" text-anchor="start" x="1020" y="-259.5" font-family="Arial" font-size="14.00" fill="#c9c9c9">Obtains signing certificates</text>
</g>
<!-- skillsign&#45;&gt;rekor -->
<g id="edge5" class="edge">
<title>skillsign&#45;&gt;rekor</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M1148.8,-342.05C1175.6,-322.71 1203.5,-302.03 1229,-282 1267.3,-251.94 1307.9,-217.59 1343.7,-186.39"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="1345.08,-188.67 1349.02,-181.77 1341.63,-184.71 1345.08,-188.67"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1278.8,-240 1278.8,-282 1419.8,-282 1419.8,-240 1278.8,-240"/>
<text xml:space="preserve" text-anchor="start" x="1278.8" y="-268" font-family="Arial" font-size="14.00" fill="#c9c9c9">Records and queries</text>
<text xml:space="preserve" text-anchor="start" x="1278.8" y="-251.2" font-family="Arial" font-size="14.00" fill="#c9c9c9">signed artifacts</text>
</g>
<!-- skillsign&#45;&gt;tuf -->
<g id="edge6" class="edge">
<title>skillsign&#45;&gt;tuf</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M1179.8,-378.62C1260.5,-351.31 1359.6,-316.49 1447,-282 1535.1,-247.28 1631.5,-205.14 1711,-169.28"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="1711.59,-171.9 1717.34,-166.42 1709.43,-167.11 1711.59,-171.9"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1543,-248.5 1543,-273.5 1743,-273.5 1743,-248.5 1543,-248.5"/>
<text xml:space="preserve" text-anchor="start" x="1543" y="-259.5" font-family="Arial" font-size="14.00" fill="#c9c9c9">Retrieves trusted signing keys</text>
</g>
<!-- skillconsumer&#45;&gt;skillsign -->
<g id="edge7" class="edge">
<title>skillconsumer&#45;&gt;skillsign</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M1020,-684.11C1020,-637.55 1020,-580.39 1020,-532.37"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="1022.63,-532.49 1020,-524.99 1017.38,-532.49 1022.63,-532.49"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1020,-590.5 1020,-615.5 1209,-615.5 1209,-590.5 1020,-590.5"/>
<text xml:space="preserve" text-anchor="start" x="1020" y="-601.5" font-family="Arial" font-size="14.00" fill="#c9c9c9">Verifies skill file authenticity</text>
</g>
<!-- claudecode&#45;&gt;skillsign -->
<g id="edge8" class="edge">
<title>claudecode&#45;&gt;skillsign</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M1355.5,-684.09C1319.1,-650.99 1276.4,-613.78 1236,-582 1212.9,-563.79 1187.6,-545.26 1162.8,-527.75"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="1164.52,-525.75 1156.88,-523.59 1161.51,-530.05 1164.52,-525.75"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1284.6,-582 1284.6,-624 1485.6,-624 1485.6,-582 1284.6,-582"/>
<text xml:space="preserve" text-anchor="start" x="1284.6" y="-610" font-family="Arial" font-size="14.00" fill="#c9c9c9">Asks whether a skill may load,</text>
<text xml:space="preserve" text-anchor="start" x="1284.6" y="-593.2" font-family="Arial" font-size="14.00" fill="#c9c9c9">when the hook is configured</text>
</g>
</g>
</svg>
`;case`errorIdentityMismatch`:return`<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<!DOCTYPE svg PUBLIC "-//W3C//DTD SVG 1.1//EN"
 "http://www.w3.org/Graphics/SVG/1.1/DTD/svg11.dtd">
<!-- Generated by graphviz version 16.1.0 (0)
 -->
<!-- Pages: 1 -->
<svg width="2992pt" height="494pt"
 viewBox="0.00 0.00 2992.00 494.00" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">
<g id="graph0" class="graph" transform="scale(1 1) rotate(0) translate(15.05 478.65)">
<!-- skillconsumer -->
<g id="node1" class="node">
<title>skillconsumer</title>
<polygon fill="#a35829" stroke="#7e451d" stroke-width="0" points="320.04,-308 0,-308 0,-128 320.04,-128 320.04,-308"/>
<text xml:space="preserve" text-anchor="start" x="92.78" y="-230" font-family="Arial" font-size="20.00" fill="#ffe0c2">Skill Consumer</text>
<text xml:space="preserve" text-anchor="start" x="22.43" y="-207" font-family="Arial" font-size="15.00" fill="#f9b27c">A developer who installs and uses signed</text>
<text xml:space="preserve" text-anchor="start" x="89.99" y="-189" font-family="Arial" font-size="15.00" fill="#f9b27c">skills in Claude Code</text>
</g>
<!-- verificationengine -->
<g id="node2" class="node">
<title>verificationengine</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="1020.8,-308 700.76,-308 700.76,-128 1020.8,-128 1020.8,-308"/>
<text xml:space="preserve" text-anchor="start" x="777.4" y="-266.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Verification Engine</text>
<text xml:space="preserve" text-anchor="start" x="798.64" y="-245.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">ECDSA P&#45;256, X.509</text>
<text xml:space="preserve" text-anchor="start" x="774.9" y="-224.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">presentation/verify.py and</text>
<text xml:space="preserve" text-anchor="start" x="746.98" y="-206.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">domain/verify.py. Checks the files,</text>
<text xml:space="preserve" text-anchor="start" x="724.48" y="-188.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">signature, signed entry timestamp (SET),</text>
<text xml:space="preserve" text-anchor="start" x="720.72" y="-170.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">certificate chain, signer and issuer, skill_id</text>
<text xml:space="preserve" text-anchor="start" x="757.81" y="-152.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">owner and policy (Section 8.2).</text>
</g>
<!-- sidecarmanager -->
<g id="node3" class="node">
<title>sidecarmanager</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="1685.82,-180 1365.78,-180 1365.78,0 1685.82,0 1685.82,-180"/>
<text xml:space="preserve" text-anchor="start" x="1449.65" y="-129.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Sidecar Manager</text>
<text xml:space="preserve" text-anchor="start" x="1497.26" y="-108.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">YAML 1.2</text>
<text xml:space="preserve" text-anchor="start" x="1395.32" y="-87.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">domain/sidecar.py and infra/sidecar.py.</text>
<text xml:space="preserve" text-anchor="start" x="1398.66" y="-69.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">Version 2 sidecars of at most 512 KiB,</text>
<text xml:space="preserve" text-anchor="start" x="1396.56" y="-51.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">accepted only as sign writes them, and</text>
<text xml:space="preserve" text-anchor="start" x="1466.2" y="-33.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">written atomically.</text>
</g>
<!-- skilltree -->
<g id="node4" class="node">
<title>skilltree</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="2961.42,-308 2641.38,-308 2641.38,-128 2961.42,-128 2961.42,-308"/>
<text xml:space="preserve" text-anchor="start" x="2709.14" y="-266.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Skill Tree and Digest</text>
<text xml:space="preserve" text-anchor="start" x="2741.79" y="-245.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">SHA&#45;256, RFC 8785</text>
<text xml:space="preserve" text-anchor="start" x="2674.25" y="-224.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">domain/skill_tree.py, domain/digest.py</text>
<text xml:space="preserve" text-anchor="start" x="2685.11" y="-206.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">and infra/skill_tree.py. Walks a skill</text>
<text xml:space="preserve" text-anchor="start" x="2670.09" y="-188.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">directory without following links, hashes</text>
<text xml:space="preserve" text-anchor="start" x="2668.83" y="-170.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">every file but the sidecar, and computes</text>
<text xml:space="preserve" text-anchor="start" x="2662.26" y="-152.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">SHA&#45;256 over &quot;skillsign:v2&quot;, the canonical</text>
</g>
<!-- skillfiles -->
<g id="node5" class="node">
<title>skillfiles</title>
<path fill="#3b82f6" stroke="#2563eb" stroke-width="2" d="M2333.72,-163.64C2333.72,-172.67 2262,-180 2173.7,-180 2085.4,-180 2013.68,-172.67 2013.68,-163.64 2013.68,-163.64 2013.68,-16.36 2013.68,-16.36 2013.68,-7.33 2085.4,0 2173.7,0 2262,0 2333.72,-7.33 2333.72,-16.36 2333.72,-16.36 2333.72,-163.64 2333.72,-163.64"/>
<path fill="none" stroke="#2563eb" stroke-width="2" d="M2333.72,-163.64C2333.72,-154.61 2262,-147.27 2173.7,-147.27 2085.4,-147.27 2013.68,-154.61 2013.68,-163.64"/>
<text xml:space="preserve" text-anchor="start" x="2109.79" y="-120.8" font-family="Arial" font-size="20.00" fill="#eff6ff">Skill File Store</text>
<text xml:space="preserve" text-anchor="start" x="2122.4" y="-99.8" font-family="Arial" font-size="13.00" fill="#bfdbfe">Local File System</text>
<text xml:space="preserve" text-anchor="start" x="2044.91" y="-78.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">Skill directories with their skillsign.yaml</text>
<text xml:space="preserve" text-anchor="start" x="2033.22" y="-60.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">manifests and .skillsign sidecars, and trust</text>
<text xml:space="preserve" text-anchor="start" x="2139.1" y="-42.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">policy files</text>
</g>
<!-- skillconsumer&#45;&gt;verificationengine -->
<g id="edge1" class="edge">
<title>skillconsumer&#45;&gt;verificationengine</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M320.02,-218C430.54,-218 577.65,-218 690.38,-218"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="690.3,-220.63 697.8,-218 690.3,-215.38 690.3,-220.63"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="387.2,-221 387.2,-294.2 411.2,-294.2 411.2,-221 387.2,-221"/>
<text xml:space="preserve" text-anchor="start" x="395.31" y="-254.4" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">0</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="414.2,-221 414.2,-294.2 633.6,-294.2 633.6,-221 414.2,-221"/>
<text xml:space="preserve" text-anchor="start" x="434.82" y="-277.2" font-family="Arial" font-size="14.00" fill="#c9c9c9">Runs: skillsign verify &#45;&#45;signer</text>
<text xml:space="preserve" text-anchor="start" x="417.2" y="-260.4" font-family="Arial" font-size="14.00" fill="#c9c9c9">you@example.com &#45;&#45;signer&#45;issuer</text>
<text xml:space="preserve" text-anchor="start" x="432.45" y="-243.6" font-family="Arial" font-size="14.00" fill="#c9c9c9">https://github.com/login/oauth</text>
<text xml:space="preserve" text-anchor="start" x="489.27" y="-226.8" font-family="Arial" font-size="14.00" fill="#c9c9c9">./SKILL.md</text>
</g>
<!-- skillconsumer&#45;&gt;verificationengine -->
<g id="edge2" class="edge">
<title>skillconsumer&#45;&gt;verificationengine</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M329.7,-162.02C346.56,-158.03 363.54,-154.63 380.04,-152.2 494.68,-135.35 526.11,-135.35 640.76,-152.2 660.5,-155.1 680.92,-159.4 701.01,-164.43"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="329.4,-159.39 322.73,-163.71 330.64,-164.49 329.4,-159.39"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="383.04,-155.2 383.04,-188 407.04,-188 407.04,-155.2 383.04,-155.2"/>
<text xml:space="preserve" text-anchor="start" x="391.15" y="-168.4" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">6</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="410.04,-155.2 410.04,-188 637.76,-188 637.76,-155.2 410.04,-155.2"/>
<text xml:space="preserve" text-anchor="start" x="413.04" y="-166" font-family="Arial" font-size="14.00" fill="#c9c9c9">IDENTITY_MISMATCH, exit code 1</text>
</g>
<!-- verificationengine&#45;&gt;verificationengine -->
<g id="edge3" class="edge">
<title>verificationengine&#45;&gt;verificationengine</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M802.96,-307.98C788.74,-364.28 808.01,-418 860.78,-418 910.35,-418 930.36,-370.58 920.81,-318.17"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="923.4,-317.71 919.23,-310.94 918.27,-318.82 923.4,-317.71"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="721.34,-421 721.34,-460.6 745.34,-460.6 745.34,-421 721.34,-421"/>
<text xml:space="preserve" text-anchor="start" x="729.44" y="-437.6" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">5</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="748.34,-421 748.34,-460.6 1000.22,-460.6 1000.22,-421 748.34,-421"/>
<text xml:space="preserve" text-anchor="start" x="751.34" y="-443.6" font-family="Arial" font-size="14.00" fill="#c9c9c9">Compares the certificate with the signer</text>
<text xml:space="preserve" text-anchor="start" x="850.55" y="-426.8" font-family="Arial" font-size="14.00" fill="#c9c9c9">(step 9)</text>
</g>
<!-- verificationengine&#45;&gt;sidecarmanager -->
<g id="edge4" class="edge">
<title>verificationengine&#45;&gt;sidecarmanager</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M1020.6,-187.34C1121.7,-167.82 1252.6,-142.55 1355.7,-122.66"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="1356.06,-125.26 1362.93,-121.26 1355.07,-120.11 1356.06,-125.26"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1083.8,-175.94 1083.8,-208.74 1107.8,-208.74 1107.8,-175.94 1083.8,-175.94"/>
<text xml:space="preserve" text-anchor="start" x="1091.91" y="-189.14" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">1</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1110.8,-175.94 1110.8,-208.74 1302.8,-208.74 1302.8,-175.94 1110.8,-175.94"/>
<text xml:space="preserve" text-anchor="start" x="1113.8" y="-186.74" font-family="Arial" font-size="14.00" fill="#c9c9c9">Reads and parses the sidecar</text>
</g>
<!-- verificationengine&#45;&gt;skilltree -->
<g id="edge5" class="edge">
<title>verificationengine&#45;&gt;skilltree</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M1020.7,-235.04C1040.9,-236.68 1061.3,-238.07 1080.8,-239 1747,-270.86 1915.2,-270.86 2581.4,-239 2597.5,-238.23 2614.3,-237.14 2631,-235.86"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="2631.11,-238.48 2638.38,-235.28 2630.7,-233.25 2631.11,-238.48"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1748.86,-265.9 1748.86,-298.7 1772.86,-298.7 1772.86,-265.9 1748.86,-265.9"/>
<text xml:space="preserve" text-anchor="start" x="1756.96" y="-279.1" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">3</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1775.86,-265.9 1775.86,-298.7 1950.74,-298.7 1950.74,-265.9 1775.86,-265.9"/>
<text xml:space="preserve" text-anchor="start" x="1778.86" y="-276.7" font-family="Arial" font-size="14.00" fill="#c9c9c9">Reads and hashes the files</text>
</g>
<!-- sidecarmanager&#45;&gt;skillfiles -->
<g id="edge6" class="edge">
<title>sidecarmanager&#45;&gt;skillfiles</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M1685.7,-90C1781.8,-90 1904.4,-90 2002.5,-90"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="2002.27,-92.63 2009.77,-90 2002.27,-87.38 2002.27,-92.63"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1753.93,-93 1753.93,-125.8 1777.93,-125.8 1777.93,-93 1753.93,-93"/>
<text xml:space="preserve" text-anchor="start" x="1762.04" y="-106.2" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">2</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1780.93,-93 1780.93,-125.8 1945.67,-125.8 1945.67,-93 1780.93,-93"/>
<text xml:space="preserve" text-anchor="start" x="1783.93" y="-103.8" font-family="Arial" font-size="14.00" fill="#c9c9c9">Reads SKILL.md.skillsign</text>
</g>
<!-- skillfiles&#45;&gt;skilltree -->
<g id="edge7" class="edge">
<title>skillfiles&#45;&gt;skilltree</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M2344.9,-124.82C2437.3,-143.72 2550.8,-166.94 2641.4,-185.47"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="2345.44,-122.25 2337.57,-123.32 2344.39,-127.39 2345.44,-122.25"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="2396.79,-175.94 2396.79,-208.74 2420.79,-208.74 2420.79,-175.94 2396.79,-175.94"/>
<text xml:space="preserve" text-anchor="start" x="2404.9" y="-189.14" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">4</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="2423.79,-175.94 2423.79,-208.74 2578.41,-208.74 2578.41,-175.94 2423.79,-175.94"/>
<text xml:space="preserve" text-anchor="start" x="2426.79" y="-186.74" font-family="Arial" font-size="14.00" fill="#c9c9c9">Reads the skill directory</text>
</g>
</g>
</svg>
`;case`errorInvalidCert`:return`<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<!DOCTYPE svg PUBLIC "-//W3C//DTD SVG 1.1//EN"
 "http://www.w3.org/Graphics/SVG/1.1/DTD/svg11.dtd">
<!-- Generated by graphviz version 16.1.0 (0)
 -->
<!-- Pages: 1 -->
<svg width="3016pt" height="934pt"
 viewBox="0.00 0.00 3016.00 934.00" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">
<g id="graph0" class="graph" transform="scale(1 1) rotate(0) translate(15.05 918.49)">
<!-- skillconsumer -->
<g id="node1" class="node">
<title>skillconsumer</title>
<polygon fill="#a35829" stroke="#7e451d" stroke-width="0" points="320.04,-615 0,-615 0,-435 320.04,-435 320.04,-615"/>
<text xml:space="preserve" text-anchor="start" x="92.78" y="-537" font-family="Arial" font-size="20.00" fill="#ffe0c2">Skill Consumer</text>
<text xml:space="preserve" text-anchor="start" x="22.43" y="-514" font-family="Arial" font-size="15.00" fill="#f9b27c">A developer who installs and uses signed</text>
<text xml:space="preserve" text-anchor="start" x="89.99" y="-496" font-family="Arial" font-size="15.00" fill="#f9b27c">skills in Claude Code</text>
</g>
<!-- verificationengine -->
<g id="node2" class="node">
<title>verificationengine</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="1012.47,-615 692.43,-615 692.43,-435 1012.47,-435 1012.47,-615"/>
<text xml:space="preserve" text-anchor="start" x="769.07" y="-573.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Verification Engine</text>
<text xml:space="preserve" text-anchor="start" x="790.31" y="-552.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">ECDSA P&#45;256, X.509</text>
<text xml:space="preserve" text-anchor="start" x="766.57" y="-531.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">presentation/verify.py and</text>
<text xml:space="preserve" text-anchor="start" x="738.65" y="-513.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">domain/verify.py. Checks the files,</text>
<text xml:space="preserve" text-anchor="start" x="716.15" y="-495.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">signature, signed entry timestamp (SET),</text>
<text xml:space="preserve" text-anchor="start" x="712.39" y="-477.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">certificate chain, signer and issuer, skill_id</text>
<text xml:space="preserve" text-anchor="start" x="749.48" y="-459.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">owner and policy (Section 8.2).</text>
</g>
<!-- sidecarmanager -->
<g id="node3" class="node">
<title>sidecarmanager</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="1710.12,-760 1390.08,-760 1390.08,-580 1710.12,-580 1710.12,-760"/>
<text xml:space="preserve" text-anchor="start" x="1473.95" y="-709.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Sidecar Manager</text>
<text xml:space="preserve" text-anchor="start" x="1521.56" y="-688.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">YAML 1.2</text>
<text xml:space="preserve" text-anchor="start" x="1419.62" y="-667.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">domain/sidecar.py and infra/sidecar.py.</text>
<text xml:space="preserve" text-anchor="start" x="1422.96" y="-649.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">Version 2 sidecars of at most 512 KiB,</text>
<text xml:space="preserve" text-anchor="start" x="1420.86" y="-631.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">accepted only as sign writes them, and</text>
<text xml:space="preserve" text-anchor="start" x="1490.5" y="-613.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">written atomically.</text>
</g>
<!-- skilltree -->
<g id="node4" class="node">
<title>skilltree</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="2985.72,-888 2665.68,-888 2665.68,-708 2985.72,-708 2985.72,-888"/>
<text xml:space="preserve" text-anchor="start" x="2733.44" y="-846.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Skill Tree and Digest</text>
<text xml:space="preserve" text-anchor="start" x="2766.09" y="-825.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">SHA&#45;256, RFC 8785</text>
<text xml:space="preserve" text-anchor="start" x="2698.55" y="-804.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">domain/skill_tree.py, domain/digest.py</text>
<text xml:space="preserve" text-anchor="start" x="2709.41" y="-786.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">and infra/skill_tree.py. Walks a skill</text>
<text xml:space="preserve" text-anchor="start" x="2694.39" y="-768.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">directory without following links, hashes</text>
<text xml:space="preserve" text-anchor="start" x="2693.13" y="-750.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">every file but the sidecar, and computes</text>
<text xml:space="preserve" text-anchor="start" x="2686.56" y="-732.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">SHA&#45;256 over &quot;skillsign:v2&quot;, the canonical</text>
</g>
<!-- tufclient -->
<g id="node5" class="node">
<title>tufclient</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="1710.12,-470 1390.08,-470 1390.08,-290 1710.12,-290 1710.12,-470"/>
<text xml:space="preserve" text-anchor="start" x="1502.32" y="-419.8" font-family="Arial" font-size="20.00" fill="#eef2ff">TUF Client</text>
<text xml:space="preserve" text-anchor="start" x="1512.55" y="-398.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">TUF, HTTPS</text>
<text xml:space="preserve" text-anchor="start" x="1419.21" y="-377.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">infra/tuf.py. Gets the Sigstore trust root,</text>
<text xml:space="preserve" text-anchor="start" x="1407.96" y="-359.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">with the Fulcio certificates and Rekor keys.</text>
<text xml:space="preserve" text-anchor="start" x="1413.78" y="-341.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">If it cannot be refreshed, verification fails.</text>
<text xml:space="preserve" text-anchor="start" x="1421.28" y="-323.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">Cached data is used only with &#45;&#45;offline.</text>
</g>
<!-- rekorclient -->
<g id="node6" class="node">
<title>rekorclient</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="1710.12,-180 1390.08,-180 1390.08,0 1710.12,0 1710.12,-180"/>
<text xml:space="preserve" text-anchor="start" x="1495.08" y="-129.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Rekor Client</text>
<text xml:space="preserve" text-anchor="start" x="1507.85" y="-108.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">HTTPS, JSON</text>
<text xml:space="preserve" text-anchor="start" x="1421.71" y="-87.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">infra/rekor.py. Checks the signed entry</text>
<text xml:space="preserve" text-anchor="start" x="1412.53" y="-69.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">timestamp against the Rekor keys, and in</text>
<text xml:space="preserve" text-anchor="start" x="1424.21" y="-51.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">strict mode fetches the log entry by its</text>
<text xml:space="preserve" text-anchor="start" x="1530.09" y="-33.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">index.</text>
</g>
<!-- skillfiles -->
<g id="node7" class="node">
<title>skillfiles</title>
<path fill="#3b82f6" stroke="#2563eb" stroke-width="2" d="M2358.12,-743.64C2358.12,-752.67 2286.4,-760 2198.1,-760 2109.8,-760 2038.08,-752.67 2038.08,-743.64 2038.08,-743.64 2038.08,-596.36 2038.08,-596.36 2038.08,-587.33 2109.8,-580 2198.1,-580 2286.4,-580 2358.12,-587.33 2358.12,-596.36 2358.12,-596.36 2358.12,-743.64 2358.12,-743.64"/>
<path fill="none" stroke="#2563eb" stroke-width="2" d="M2358.12,-743.64C2358.12,-734.61 2286.4,-727.27 2198.1,-727.27 2109.8,-727.27 2038.08,-734.61 2038.08,-743.64"/>
<text xml:space="preserve" text-anchor="start" x="2134.19" y="-700.8" font-family="Arial" font-size="20.00" fill="#eff6ff">Skill File Store</text>
<text xml:space="preserve" text-anchor="start" x="2146.8" y="-679.8" font-family="Arial" font-size="13.00" fill="#bfdbfe">Local File System</text>
<text xml:space="preserve" text-anchor="start" x="2069.31" y="-658.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">Skill directories with their skillsign.yaml</text>
<text xml:space="preserve" text-anchor="start" x="2057.62" y="-640.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">manifests and .skillsign sidecars, and trust</text>
<text xml:space="preserve" text-anchor="start" x="2163.5" y="-622.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">policy files</text>
</g>
<!-- skillconsumer&#45;&gt;verificationengine -->
<g id="edge1" class="edge">
<title>skillconsumer&#45;&gt;verificationengine</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M319.85,-525C428.26,-525 571.68,-525 682.24,-525"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="681.96,-527.63 689.46,-525 681.96,-522.38 681.96,-527.63"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="383.04,-528 383.04,-601.2 407.04,-601.2 407.04,-528 383.04,-528"/>
<text xml:space="preserve" text-anchor="start" x="391.15" y="-561.4" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">0</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="410.04,-528 410.04,-601.2 629.44,-601.2 629.44,-528 410.04,-528"/>
<text xml:space="preserve" text-anchor="start" x="430.66" y="-584.2" font-family="Arial" font-size="14.00" fill="#c9c9c9">Runs: skillsign verify &#45;&#45;signer</text>
<text xml:space="preserve" text-anchor="start" x="413.04" y="-567.4" font-family="Arial" font-size="14.00" fill="#c9c9c9">you@example.com &#45;&#45;signer&#45;issuer</text>
<text xml:space="preserve" text-anchor="start" x="428.29" y="-550.6" font-family="Arial" font-size="14.00" fill="#c9c9c9">https://github.com/login/oauth</text>
<text xml:space="preserve" text-anchor="start" x="485.11" y="-533.8" font-family="Arial" font-size="14.00" fill="#c9c9c9">./SKILL.md</text>
</g>
<!-- skillconsumer&#45;&gt;verificationengine -->
<g id="edge2" class="edge">
<title>skillconsumer&#45;&gt;verificationengine</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M329.7,-469.02C346.56,-465.03 363.54,-461.63 380.04,-459.2 491.02,-442.89 521.45,-442.89 632.43,-459.2 652.17,-462.1 672.6,-466.4 692.68,-471.43"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="329.4,-466.39 322.73,-470.71 330.64,-471.49 329.4,-466.39"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="401.82,-462.2 401.82,-495 425.82,-495 425.82,-462.2 401.82,-462.2"/>
<text xml:space="preserve" text-anchor="start" x="409.92" y="-475.4" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">7</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="428.82,-462.2 428.82,-495 610.66,-495 610.66,-462.2 428.82,-462.2"/>
<text xml:space="preserve" text-anchor="start" x="431.82" y="-473" font-family="Arial" font-size="14.00" fill="#c9c9c9">INVALID_CERT, exit code 1</text>
</g>
<!-- verificationengine&#45;&gt;sidecarmanager -->
<g id="edge3" class="edge">
<title>verificationengine&#45;&gt;sidecarmanager</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M1012.2,-558.08C1122.1,-580.98 1268.1,-611.42 1380.1,-634.78"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="1379.36,-637.31 1387.24,-636.26 1380.42,-632.17 1379.36,-637.31"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1091.8,-626.1 1091.8,-658.9 1115.8,-658.9 1115.8,-626.1 1091.8,-626.1"/>
<text xml:space="preserve" text-anchor="start" x="1099.91" y="-639.3" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">1</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1118.8,-626.1 1118.8,-658.9 1310.8,-658.9 1310.8,-626.1 1118.8,-626.1"/>
<text xml:space="preserve" text-anchor="start" x="1121.8" y="-636.9" font-family="Arial" font-size="14.00" fill="#c9c9c9">Reads and parses the sidecar</text>
</g>
<!-- verificationengine&#45;&gt;skilltree -->
<g id="edge4" class="edge">
<title>verificationengine&#45;&gt;skilltree</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M961.55,-614.83C995.74,-640.77 1034.5,-667.77 1072.5,-689 1205,-763.17 1241,-786.2 1390.1,-815 1840.4,-901.96 2385.1,-855.03 2655.5,-821.83"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="2655.68,-824.45 2662.8,-820.92 2655.03,-819.24 2655.68,-824.45"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1773.16,-867.64 1773.16,-900.44 1797.16,-900.44 1797.16,-867.64 1773.16,-867.64"/>
<text xml:space="preserve" text-anchor="start" x="1781.26" y="-880.84" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">3</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1800.16,-867.64 1800.16,-900.44 1975.04,-900.44 1975.04,-867.64 1800.16,-867.64"/>
<text xml:space="preserve" text-anchor="start" x="1803.16" y="-878.44" font-family="Arial" font-size="14.00" fill="#c9c9c9">Reads and hashes the files</text>
</g>
<!-- verificationengine&#45;&gt;tufclient -->
<g id="edge5" class="edge">
<title>verificationengine&#45;&gt;tufclient</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M1012.2,-491.92C1122.1,-469.02 1268.1,-438.58 1380.1,-415.22"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="1380.42,-417.83 1387.24,-413.74 1379.36,-412.69 1380.42,-417.83"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1101.15,-481.1 1101.15,-513.9 1125.15,-513.9 1125.15,-481.1 1101.15,-481.1"/>
<text xml:space="preserve" text-anchor="start" x="1109.26" y="-494.3" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">5</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1128.15,-481.1 1128.15,-513.9 1301.45,-513.9 1301.45,-481.1 1128.15,-481.1"/>
<text xml:space="preserve" text-anchor="start" x="1131.15" y="-491.9" font-family="Arial" font-size="14.00" fill="#c9c9c9">Gets the Sigstore trust root</text>
</g>
<!-- verificationengine&#45;&gt;rekorclient -->
<g id="edge6" class="edge">
<title>verificationengine&#45;&gt;rekorclient</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M968.02,-435.11C1001.1,-410.3 1037.7,-383.96 1072.5,-361.2 1172.2,-295.9 1288.4,-229.6 1381.1,-178.9"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="1382.31,-181.23 1387.64,-175.34 1379.8,-176.62 1382.31,-181.23"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1075.47,-364.2 1075.47,-397 1099.47,-397 1099.47,-364.2 1075.47,-364.2"/>
<text xml:space="preserve" text-anchor="start" x="1083.58" y="-377.4" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">6</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1102.47,-364.2 1102.47,-397 1327.13,-397 1327.13,-364.2 1102.47,-364.2"/>
<text xml:space="preserve" text-anchor="start" x="1105.47" y="-375" font-family="Arial" font-size="14.00" fill="#c9c9c9">Checks the signed entry timestamp</text>
</g>
<!-- sidecarmanager&#45;&gt;skillfiles -->
<g id="edge7" class="edge">
<title>sidecarmanager&#45;&gt;skillfiles</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M1710,-670C1806.1,-670 1928.7,-670 2026.8,-670"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="2026.67,-672.63 2034.17,-670 2026.67,-667.38 2026.67,-672.63"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1778.23,-673 1778.23,-705.8 1802.23,-705.8 1802.23,-673 1778.23,-673"/>
<text xml:space="preserve" text-anchor="start" x="1786.34" y="-686.2" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">2</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1805.23,-673 1805.23,-705.8 1969.97,-705.8 1969.97,-673 1805.23,-673"/>
<text xml:space="preserve" text-anchor="start" x="1808.23" y="-683.8" font-family="Arial" font-size="14.00" fill="#c9c9c9">Reads SKILL.md.skillsign</text>
</g>
<!-- skillfiles&#45;&gt;skilltree -->
<g id="edge8" class="edge">
<title>skillfiles&#45;&gt;skilltree</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M2369.3,-704.82C2461.7,-723.72 2575.1,-746.94 2665.7,-765.47"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="2369.84,-702.25 2361.97,-703.32 2368.79,-707.39 2369.84,-702.25"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="2421.09,-755.94 2421.09,-788.74 2445.09,-788.74 2445.09,-755.94 2421.09,-755.94"/>
<text xml:space="preserve" text-anchor="start" x="2429.2" y="-769.14" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">4</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="2448.09,-755.94 2448.09,-788.74 2602.71,-788.74 2602.71,-755.94 2448.09,-755.94"/>
<text xml:space="preserve" text-anchor="start" x="2451.09" y="-766.74" font-family="Arial" font-size="14.00" fill="#c9c9c9">Reads the skill directory</text>
</g>
</g>
</svg>
`;case`errorInvalidManifest`:return`<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<!DOCTYPE svg PUBLIC "-//W3C//DTD SVG 1.1//EN"
 "http://www.w3.org/Graphics/SVG/1.1/DTD/svg11.dtd">
<!-- Generated by graphviz version 16.1.0 (0)
 -->
<!-- Pages: 1 -->
<svg width="2386pt" height="500pt"
 viewBox="0.00 0.00 2386.00 500.00" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">
<g id="graph0" class="graph" transform="scale(1 1) rotate(0) translate(15.05 485.05)">
<!-- skillauthor -->
<g id="node1" class="node">
<title>skillauthor</title>
<polygon fill="#a35829" stroke="#7e451d" stroke-width="0" points="320.04,-325 0,-325 0,-145 320.04,-145 320.04,-325"/>
<text xml:space="preserve" text-anchor="start" x="109.44" y="-247" font-family="Arial" font-size="20.00" fill="#ffe0c2">Skill Author</text>
<text xml:space="preserve" text-anchor="start" x="36.22" y="-224" font-family="Arial" font-size="15.00" fill="#f9b27c">A developer or CI workflow that signs</text>
<text xml:space="preserve" text-anchor="start" x="94.58" y="-206" font-family="Arial" font-size="15.00" fill="#f9b27c">skills for distribution</text>
</g>
<!-- signingengine -->
<g id="node2" class="node">
<title>signingengine</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="991.27,-325 671.23,-325 671.23,-145 991.27,-145 991.27,-325"/>
<text xml:space="preserve" text-anchor="start" x="763.97" y="-274.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Signing Engine</text>
<text xml:space="preserve" text-anchor="start" x="811.01" y="-253.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">Python</text>
<text xml:space="preserve" text-anchor="start" x="749.53" y="-232.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">presentation/sign.py and</text>
<text xml:space="preserve" text-anchor="start" x="694.09" y="-214.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">domain/signing.py. The order of calls that</text>
<text xml:space="preserve" text-anchor="start" x="688.68" y="-196.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">signs a skill (Section 7.2.1) and the sidecar</text>
<text xml:space="preserve" text-anchor="start" x="734.96" y="-178.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">fields made from the answer.</text>
</g>
<!-- skilltree -->
<g id="node3" class="node">
<title>skilltree</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="1677.32,-470 1357.28,-470 1357.28,-290 1677.32,-290 1677.32,-470"/>
<text xml:space="preserve" text-anchor="start" x="1425.04" y="-428.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Skill Tree and Digest</text>
<text xml:space="preserve" text-anchor="start" x="1457.69" y="-407.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">SHA&#45;256, RFC 8785</text>
<text xml:space="preserve" text-anchor="start" x="1390.15" y="-386.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">domain/skill_tree.py, domain/digest.py</text>
<text xml:space="preserve" text-anchor="start" x="1401.01" y="-368.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">and infra/skill_tree.py. Walks a skill</text>
<text xml:space="preserve" text-anchor="start" x="1385.99" y="-350.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">directory without following links, hashes</text>
<text xml:space="preserve" text-anchor="start" x="1384.73" y="-332.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">every file but the sidecar, and computes</text>
<text xml:space="preserve" text-anchor="start" x="1378.16" y="-314.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">SHA&#45;256 over &quot;skillsign:v2&quot;, the canonical</text>
</g>
<!-- manifestreader -->
<g id="node4" class="node">
<title>manifestreader</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="1677.32,-180 1357.28,-180 1357.28,0 1677.32,0 1677.32,-180"/>
<text xml:space="preserve" text-anchor="start" x="1443.93" y="-120.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Manifest Reader</text>
<text xml:space="preserve" text-anchor="start" x="1488.76" y="-99.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">YAML 1.2</text>
<text xml:space="preserve" text-anchor="start" x="1378.48" y="-78.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">domain/manifest.py and infra/manifest.py.</text>
<text xml:space="preserve" text-anchor="start" x="1396.42" y="-60.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">Reads skill_id and skill_version from</text>
<text xml:space="preserve" text-anchor="start" x="1375.99" y="-42.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">skillsign.yaml at signing time (Section 7.3).</text>
</g>
<!-- skillfiles -->
<g id="node5" class="node">
<title>skillfiles</title>
<path fill="#3b82f6" stroke="#2563eb" stroke-width="2" d="M2355.52,-163.64C2355.52,-172.67 2283.8,-180 2195.5,-180 2107.2,-180 2035.48,-172.67 2035.48,-163.64 2035.48,-163.64 2035.48,-16.36 2035.48,-16.36 2035.48,-7.33 2107.2,0 2195.5,0 2283.8,0 2355.52,-7.33 2355.52,-16.36 2355.52,-16.36 2355.52,-163.64 2355.52,-163.64"/>
<path fill="none" stroke="#2563eb" stroke-width="2" d="M2355.52,-163.64C2355.52,-154.61 2283.8,-147.27 2195.5,-147.27 2107.2,-147.27 2035.48,-154.61 2035.48,-163.64"/>
<text xml:space="preserve" text-anchor="start" x="2131.59" y="-120.8" font-family="Arial" font-size="20.00" fill="#eff6ff">Skill File Store</text>
<text xml:space="preserve" text-anchor="start" x="2144.2" y="-99.8" font-family="Arial" font-size="13.00" fill="#bfdbfe">Local File System</text>
<text xml:space="preserve" text-anchor="start" x="2066.71" y="-78.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">Skill directories with their skillsign.yaml</text>
<text xml:space="preserve" text-anchor="start" x="2055.02" y="-60.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">manifests and .skillsign sidecars, and trust</text>
<text xml:space="preserve" text-anchor="start" x="2160.9" y="-42.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">policy files</text>
</g>
<!-- skillauthor&#45;&gt;signingengine -->
<g id="edge1" class="edge">
<title>skillauthor&#45;&gt;signingengine</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M319.62,-235C422.39,-235 556.14,-235 660.97,-235"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="660.81,-237.63 668.31,-235 660.81,-232.38 660.81,-237.63"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="383.04,-238 383.04,-270.8 407.04,-270.8 407.04,-238 383.04,-238"/>
<text xml:space="preserve" text-anchor="start" x="391.15" y="-251.2" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">0</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="410.04,-238 410.04,-270.8 608.24,-270.8 608.24,-238 410.04,-238"/>
<text xml:space="preserve" text-anchor="start" x="413.04" y="-248.8" font-family="Arial" font-size="14.00" fill="#c9c9c9">Runs: skillsign sign ./SKILL.md</text>
</g>
<!-- skillauthor&#45;&gt;signingengine -->
<g id="edge2" class="edge">
<title>skillauthor&#45;&gt;signingengine</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M329.7,-179.02C346.56,-175.03 363.54,-171.63 380.04,-169.2 481.7,-154.26 509.57,-154.26 611.23,-169.2 630.97,-172.1 651.4,-176.4 671.49,-181.43"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="329.4,-176.39 322.73,-180.71 330.64,-181.49 329.4,-176.39"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="409.89,-172.2 409.89,-205 433.89,-205 433.89,-172.2 409.89,-172.2"/>
<text xml:space="preserve" text-anchor="start" x="417.99" y="-185.4" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">4</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="436.89,-172.2 436.89,-205 581.39,-205 581.39,-172.2 436.89,-172.2"/>
<text xml:space="preserve" text-anchor="start" x="439.89" y="-183" font-family="Arial" font-size="14.00" fill="#c9c9c9">CLI error, exit code 10</text>
</g>
<!-- signingengine&#45;&gt;skilltree -->
<g id="edge3" class="edge">
<title>signingengine&#45;&gt;skilltree</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M990.91,-268.63C1097.7,-291.27 1238.3,-321.08 1347.2,-344.16"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="1346.46,-346.69 1354.34,-345.67 1347.55,-341.55 1346.46,-346.69"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1073.36,-336.1 1073.36,-368.9 1097.36,-368.9 1097.36,-336.1 1073.36,-336.1"/>
<text xml:space="preserve" text-anchor="start" x="1081.46" y="-349.3" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">1</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1100.36,-336.1 1100.36,-368.9 1275.24,-368.9 1275.24,-336.1 1100.36,-336.1"/>
<text xml:space="preserve" text-anchor="start" x="1103.36" y="-346.9" font-family="Arial" font-size="14.00" fill="#c9c9c9">Reads and hashes the files</text>
</g>
<!-- signingengine&#45;&gt;manifestreader -->
<g id="edge4" class="edge">
<title>signingengine&#45;&gt;manifestreader</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M990.91,-201.37C1097.7,-178.73 1238.3,-148.92 1347.2,-125.84"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="1347.55,-128.45 1354.34,-124.33 1346.46,-123.31 1347.55,-128.45"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1054.29,-191.1 1054.29,-223.9 1078.29,-223.9 1078.29,-191.1 1054.29,-191.1"/>
<text xml:space="preserve" text-anchor="start" x="1062.4" y="-204.3" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">2</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1081.29,-191.1 1081.29,-223.9 1294.31,-223.9 1294.31,-191.1 1081.29,-191.1"/>
<text xml:space="preserve" text-anchor="start" x="1084.29" y="-201.9" font-family="Arial" font-size="14.00" fill="#c9c9c9">Reads and validates the manifest</text>
</g>
<!-- manifestreader&#45;&gt;skillfiles -->
<g id="edge5" class="edge">
<title>manifestreader&#45;&gt;skillfiles</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M1677.3,-90C1781.6,-90 1917.8,-90 2024.3,-90"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="2023.97,-92.63 2031.47,-90 2023.97,-87.38 2023.97,-92.63"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1740.31,-93 1740.31,-125.8 1764.31,-125.8 1764.31,-93 1740.31,-93"/>
<text xml:space="preserve" text-anchor="start" x="1748.42" y="-106.2" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">3</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1767.31,-93 1767.31,-125.8 1972.49,-125.8 1972.49,-93 1767.31,-93"/>
<text xml:space="preserve" text-anchor="start" x="1770.31" y="-103.8" font-family="Arial" font-size="14.00" fill="#c9c9c9">Reads skillsign.yaml, which fails</text>
</g>
</g>
</svg>
`;case`errorInvalidSkillFile`:return`<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<!DOCTYPE svg PUBLIC "-//W3C//DTD SVG 1.1//EN"
 "http://www.w3.org/Graphics/SVG/1.1/DTD/svg11.dtd">
<!-- Generated by graphviz version 16.1.0 (0)
 -->
<!-- Pages: 1 -->
<svg width="2295pt" height="210pt"
 viewBox="0.00 0.00 2295.00 210.00" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">
<g id="graph0" class="graph" transform="scale(1 1) rotate(0) translate(15.05 195.05)">
<!-- skillauthor -->
<g id="node1" class="node">
<title>skillauthor</title>
<polygon fill="#a35829" stroke="#7e451d" stroke-width="0" points="320.04,-180 0,-180 0,0 320.04,0 320.04,-180"/>
<text xml:space="preserve" text-anchor="start" x="109.44" y="-102" font-family="Arial" font-size="20.00" fill="#ffe0c2">Skill Author</text>
<text xml:space="preserve" text-anchor="start" x="36.22" y="-79" font-family="Arial" font-size="15.00" fill="#f9b27c">A developer or CI workflow that signs</text>
<text xml:space="preserve" text-anchor="start" x="94.58" y="-61" font-family="Arial" font-size="15.00" fill="#f9b27c">skills for distribution</text>
</g>
<!-- signingengine -->
<g id="node2" class="node">
<title>signingengine</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="991.27,-180 671.23,-180 671.23,0 991.27,0 991.27,-180"/>
<text xml:space="preserve" text-anchor="start" x="763.97" y="-129.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Signing Engine</text>
<text xml:space="preserve" text-anchor="start" x="811.01" y="-108.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">Python</text>
<text xml:space="preserve" text-anchor="start" x="749.53" y="-87.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">presentation/sign.py and</text>
<text xml:space="preserve" text-anchor="start" x="694.09" y="-69.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">domain/signing.py. The order of calls that</text>
<text xml:space="preserve" text-anchor="start" x="688.68" y="-51.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">signs a skill (Section 7.2.1) and the sidecar</text>
<text xml:space="preserve" text-anchor="start" x="734.96" y="-33.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">fields made from the answer.</text>
</g>
<!-- skilltree -->
<g id="node3" class="node">
<title>skilltree</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="1639.22,-180 1319.18,-180 1319.18,0 1639.22,0 1639.22,-180"/>
<text xml:space="preserve" text-anchor="start" x="1386.94" y="-138.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Skill Tree and Digest</text>
<text xml:space="preserve" text-anchor="start" x="1419.59" y="-117.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">SHA&#45;256, RFC 8785</text>
<text xml:space="preserve" text-anchor="start" x="1352.05" y="-96.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">domain/skill_tree.py, domain/digest.py</text>
<text xml:space="preserve" text-anchor="start" x="1362.91" y="-78.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">and infra/skill_tree.py. Walks a skill</text>
<text xml:space="preserve" text-anchor="start" x="1347.89" y="-60.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">directory without following links, hashes</text>
<text xml:space="preserve" text-anchor="start" x="1346.63" y="-42.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">every file but the sidecar, and computes</text>
<text xml:space="preserve" text-anchor="start" x="1340.06" y="-24.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">SHA&#45;256 over &quot;skillsign:v2&quot;, the canonical</text>
</g>
<!-- skillfiles -->
<g id="node4" class="node">
<title>skillfiles</title>
<path fill="#3b82f6" stroke="#2563eb" stroke-width="2" d="M2264.52,-163.64C2264.52,-172.67 2192.8,-180 2104.5,-180 2016.2,-180 1944.48,-172.67 1944.48,-163.64 1944.48,-163.64 1944.48,-16.36 1944.48,-16.36 1944.48,-7.33 2016.2,0 2104.5,0 2192.8,0 2264.52,-7.33 2264.52,-16.36 2264.52,-16.36 2264.52,-163.64 2264.52,-163.64"/>
<path fill="none" stroke="#2563eb" stroke-width="2" d="M2264.52,-163.64C2264.52,-154.61 2192.8,-147.27 2104.5,-147.27 2016.2,-147.27 1944.48,-154.61 1944.48,-163.64"/>
<text xml:space="preserve" text-anchor="start" x="2040.59" y="-120.8" font-family="Arial" font-size="20.00" fill="#eff6ff">Skill File Store</text>
<text xml:space="preserve" text-anchor="start" x="2053.2" y="-99.8" font-family="Arial" font-size="13.00" fill="#bfdbfe">Local File System</text>
<text xml:space="preserve" text-anchor="start" x="1975.71" y="-78.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">Skill directories with their skillsign.yaml</text>
<text xml:space="preserve" text-anchor="start" x="1964.02" y="-60.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">manifests and .skillsign sidecars, and trust</text>
<text xml:space="preserve" text-anchor="start" x="2069.9" y="-42.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">policy files</text>
</g>
<!-- skillauthor&#45;&gt;signingengine -->
<g id="edge1" class="edge">
<title>skillauthor&#45;&gt;signingengine</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M319.62,-90C422.39,-90 556.14,-90 660.97,-90"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="660.81,-92.63 668.31,-90 660.81,-87.38 660.81,-92.63"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="383.04,-93 383.04,-125.8 407.04,-125.8 407.04,-93 383.04,-93"/>
<text xml:space="preserve" text-anchor="start" x="391.15" y="-106.2" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">0</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="410.04,-93 410.04,-125.8 608.24,-125.8 608.24,-93 410.04,-93"/>
<text xml:space="preserve" text-anchor="start" x="413.04" y="-103.8" font-family="Arial" font-size="14.00" fill="#c9c9c9">Runs: skillsign sign ./SKILL.md</text>
</g>
<!-- skillauthor&#45;&gt;signingengine -->
<g id="edge2" class="edge">
<title>skillauthor&#45;&gt;signingengine</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M329.7,-34.02C346.56,-30.03 363.54,-26.62 380.04,-24.2 481.7,-9.26 509.57,-9.26 611.23,-24.2 630.97,-27.1 651.4,-31.4 671.49,-36.43"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="329.4,-31.39 322.73,-35.72 330.64,-36.49 329.4,-31.39"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="409.89,-27.2 409.89,-60 433.89,-60 433.89,-27.2 409.89,-27.2"/>
<text xml:space="preserve" text-anchor="start" x="417.99" y="-40.4" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">3</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="436.89,-27.2 436.89,-60 581.39,-60 581.39,-27.2 436.89,-27.2"/>
<text xml:space="preserve" text-anchor="start" x="439.89" y="-38" font-family="Arial" font-size="14.00" fill="#c9c9c9">CLI error, exit code 10</text>
</g>
<!-- signingengine&#45;&gt;skilltree -->
<g id="edge3" class="edge">
<title>signingengine&#45;&gt;skilltree</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M991.09,-90C1087.6,-90 1210.7,-90 1309.1,-90"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="1308.87,-92.63 1316.37,-90 1308.87,-87.38 1308.87,-92.63"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1054.26,-93 1054.26,-125.8 1078.26,-125.8 1078.26,-93 1054.26,-93"/>
<text xml:space="preserve" text-anchor="start" x="1062.36" y="-106.2" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">1</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1081.26,-93 1081.26,-125.8 1256.14,-125.8 1256.14,-93 1081.26,-93"/>
<text xml:space="preserve" text-anchor="start" x="1084.26" y="-103.8" font-family="Arial" font-size="14.00" fill="#c9c9c9">Reads and hashes the files</text>
</g>
<!-- skilltree&#45;&gt;skillfiles -->
<g id="edge4" class="edge">
<title>skilltree&#45;&gt;skillfiles</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M1639.1,-90C1728.9,-90 1841.3,-90 1933,-90"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="1932.97,-92.63 1940.47,-90 1932.97,-87.38 1932.97,-92.63"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1702.17,-93 1702.17,-125.8 1726.17,-125.8 1726.17,-93 1702.17,-93"/>
<text xml:space="preserve" text-anchor="start" x="1710.28" y="-106.2" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">2</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1729.17,-93 1729.17,-125.8 1881.43,-125.8 1881.43,-93 1729.17,-93"/>
<text xml:space="preserve" text-anchor="start" x="1732.17" y="-103.8" font-family="Arial" font-size="14.00" fill="#c9c9c9">Walks the skill directory</text>
</g>
</g>
</svg>
`;case`errorMalformedSidecar`:return`<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<!DOCTYPE svg PUBLIC "-//W3C//DTD SVG 1.1//EN"
 "http://www.w3.org/Graphics/SVG/1.1/DTD/svg11.dtd">
<!-- Generated by graphviz version 16.1.0 (0)
 -->
<!-- Pages: 1 -->
<svg width="2367pt" height="210pt"
 viewBox="0.00 0.00 2367.00 210.00" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">
<g id="graph0" class="graph" transform="scale(1 1) rotate(0) translate(15.05 195.05)">
<!-- skillconsumer -->
<g id="node1" class="node">
<title>skillconsumer</title>
<polygon fill="#a35829" stroke="#7e451d" stroke-width="0" points="320.04,-180 0,-180 0,0 320.04,0 320.04,-180"/>
<text xml:space="preserve" text-anchor="start" x="92.78" y="-102" font-family="Arial" font-size="20.00" fill="#ffe0c2">Skill Consumer</text>
<text xml:space="preserve" text-anchor="start" x="22.43" y="-79" font-family="Arial" font-size="15.00" fill="#f9b27c">A developer who installs and uses signed</text>
<text xml:space="preserve" text-anchor="start" x="89.99" y="-61" font-family="Arial" font-size="15.00" fill="#f9b27c">skills in Claude Code</text>
</g>
<!-- verificationengine -->
<g id="node2" class="node">
<title>verificationengine</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="1034.04,-180 714,-180 714,0 1034.04,0 1034.04,-180"/>
<text xml:space="preserve" text-anchor="start" x="790.64" y="-138.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Verification Engine</text>
<text xml:space="preserve" text-anchor="start" x="811.88" y="-117.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">ECDSA P&#45;256, X.509</text>
<text xml:space="preserve" text-anchor="start" x="788.14" y="-96.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">presentation/verify.py and</text>
<text xml:space="preserve" text-anchor="start" x="760.22" y="-78.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">domain/verify.py. Checks the files,</text>
<text xml:space="preserve" text-anchor="start" x="737.72" y="-60.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">signature, signed entry timestamp (SET),</text>
<text xml:space="preserve" text-anchor="start" x="733.96" y="-42.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">certificate chain, signer and issuer, skill_id</text>
<text xml:space="preserve" text-anchor="start" x="771.05" y="-24.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">owner and policy (Section 8.2).</text>
</g>
<!-- sidecarmanager -->
<g id="node3" class="node">
<title>sidecarmanager</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="1699.12,-180 1379.08,-180 1379.08,0 1699.12,0 1699.12,-180"/>
<text xml:space="preserve" text-anchor="start" x="1462.95" y="-129.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Sidecar Manager</text>
<text xml:space="preserve" text-anchor="start" x="1510.56" y="-108.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">YAML 1.2</text>
<text xml:space="preserve" text-anchor="start" x="1408.62" y="-87.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">domain/sidecar.py and infra/sidecar.py.</text>
<text xml:space="preserve" text-anchor="start" x="1411.96" y="-69.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">Version 2 sidecars of at most 512 KiB,</text>
<text xml:space="preserve" text-anchor="start" x="1409.86" y="-51.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">accepted only as sign writes them, and</text>
<text xml:space="preserve" text-anchor="start" x="1479.5" y="-33.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">written atomically.</text>
</g>
<!-- skillfiles -->
<g id="node4" class="node">
<title>skillfiles</title>
<path fill="#3b82f6" stroke="#2563eb" stroke-width="2" d="M2336.82,-163.64C2336.82,-172.67 2265.1,-180 2176.8,-180 2088.5,-180 2016.78,-172.67 2016.78,-163.64 2016.78,-163.64 2016.78,-16.36 2016.78,-16.36 2016.78,-7.33 2088.5,0 2176.8,0 2265.1,0 2336.82,-7.33 2336.82,-16.36 2336.82,-16.36 2336.82,-163.64 2336.82,-163.64"/>
<path fill="none" stroke="#2563eb" stroke-width="2" d="M2336.82,-163.64C2336.82,-154.61 2265.1,-147.27 2176.8,-147.27 2088.5,-147.27 2016.78,-154.61 2016.78,-163.64"/>
<text xml:space="preserve" text-anchor="start" x="2112.89" y="-120.8" font-family="Arial" font-size="20.00" fill="#eff6ff">Skill File Store</text>
<text xml:space="preserve" text-anchor="start" x="2125.5" y="-99.8" font-family="Arial" font-size="13.00" fill="#bfdbfe">Local File System</text>
<text xml:space="preserve" text-anchor="start" x="2048.01" y="-78.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">Skill directories with their skillsign.yaml</text>
<text xml:space="preserve" text-anchor="start" x="2036.32" y="-60.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">manifests and .skillsign sidecars, and trust</text>
<text xml:space="preserve" text-anchor="start" x="2142.2" y="-42.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">policy files</text>
</g>
<!-- skillconsumer&#45;&gt;verificationengine -->
<g id="edge1" class="edge">
<title>skillconsumer&#45;&gt;verificationengine</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M319.92,-90C434,-90 587.51,-90 703.87,-90"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="703.77,-92.63 711.27,-90 703.77,-87.38 703.77,-92.63"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="393.82,-93 393.82,-166.2 417.82,-166.2 417.82,-93 393.82,-93"/>
<text xml:space="preserve" text-anchor="start" x="401.93" y="-126.4" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">0</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="420.82,-93 420.82,-166.2 640.22,-166.2 640.22,-93 420.82,-93"/>
<text xml:space="preserve" text-anchor="start" x="441.44" y="-149.2" font-family="Arial" font-size="14.00" fill="#c9c9c9">Runs: skillsign verify &#45;&#45;signer</text>
<text xml:space="preserve" text-anchor="start" x="423.82" y="-132.4" font-family="Arial" font-size="14.00" fill="#c9c9c9">you@example.com &#45;&#45;signer&#45;issuer</text>
<text xml:space="preserve" text-anchor="start" x="439.07" y="-115.6" font-family="Arial" font-size="14.00" fill="#c9c9c9">https://github.com/login/oauth</text>
<text xml:space="preserve" text-anchor="start" x="495.89" y="-98.8" font-family="Arial" font-size="14.00" fill="#c9c9c9">./SKILL.md</text>
</g>
<!-- skillconsumer&#45;&gt;verificationengine -->
<g id="edge2" class="edge">
<title>skillconsumer&#45;&gt;verificationengine</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M329.7,-34.02C346.56,-30.03 363.54,-26.62 380.04,-24.2 500.51,-6.5 533.53,-6.5 654,-24.2 673.74,-27.1 694.17,-31.4 714.25,-36.43"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="329.4,-31.39 322.73,-35.72 330.64,-36.49 329.4,-31.39"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="383.04,-27.2 383.04,-60 407.04,-60 407.04,-27.2 383.04,-27.2"/>
<text xml:space="preserve" text-anchor="start" x="391.15" y="-40.4" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">3</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="410.04,-27.2 410.04,-60 651,-60 651,-27.2 410.04,-27.2"/>
<text xml:space="preserve" text-anchor="start" x="413.04" y="-38" font-family="Arial" font-size="14.00" fill="#c9c9c9">MALFORMED_SIDECAR, exit code 1</text>
</g>
<!-- verificationengine&#45;&gt;sidecarmanager -->
<g id="edge3" class="edge">
<title>verificationengine&#45;&gt;sidecarmanager</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M1033.8,-90C1134.9,-90 1265.6,-90 1368.6,-90"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="1368.57,-92.63 1376.07,-90 1368.57,-87.38 1368.57,-92.63"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1097,-93 1097,-125.8 1121,-125.8 1121,-93 1097,-93"/>
<text xml:space="preserve" text-anchor="start" x="1105.11" y="-106.2" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">1</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1124,-93 1124,-125.8 1316,-125.8 1316,-93 1124,-93"/>
<text xml:space="preserve" text-anchor="start" x="1127" y="-103.8" font-family="Arial" font-size="14.00" fill="#c9c9c9">Reads and parses the sidecar</text>
</g>
<!-- sidecarmanager&#45;&gt;skillfiles -->
<g id="edge4" class="edge">
<title>sidecarmanager&#45;&gt;skillfiles</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M1698.9,-90C1792.3,-90 1910.4,-90 2005.7,-90"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="2005.47,-92.63 2012.97,-90 2005.47,-87.38 2005.47,-92.63"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1762.03,-93 1762.03,-125.8 1786.03,-125.8 1786.03,-93 1762.03,-93"/>
<text xml:space="preserve" text-anchor="start" x="1770.14" y="-106.2" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">2</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1789.03,-93 1789.03,-125.8 1953.77,-125.8 1953.77,-93 1789.03,-93"/>
<text xml:space="preserve" text-anchor="start" x="1792.03" y="-103.8" font-family="Arial" font-size="14.00" fill="#c9c9c9">Reads SKILL.md.skillsign</text>
</g>
</g>
</svg>
`;case`errorPolicyFail`:return`<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<!DOCTYPE svg PUBLIC "-//W3C//DTD SVG 1.1//EN"
 "http://www.w3.org/Graphics/SVG/1.1/DTD/svg11.dtd">
<!-- Generated by graphviz version 16.1.0 (0)
 -->
<!-- Pages: 1 -->
<svg width="1671pt" height="210pt"
 viewBox="0.00 0.00 1671.00 210.00" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">
<g id="graph0" class="graph" transform="scale(1 1) rotate(0) translate(15.05 195.05)">
<!-- skillconsumer -->
<g id="node1" class="node">
<title>skillconsumer</title>
<polygon fill="#a35829" stroke="#7e451d" stroke-width="0" points="320.04,-180 0,-180 0,0 320.04,0 320.04,-180"/>
<text xml:space="preserve" text-anchor="start" x="92.78" y="-102" font-family="Arial" font-size="20.00" fill="#ffe0c2">Skill Consumer</text>
<text xml:space="preserve" text-anchor="start" x="22.43" y="-79" font-family="Arial" font-size="15.00" fill="#f9b27c">A developer who installs and uses signed</text>
<text xml:space="preserve" text-anchor="start" x="89.99" y="-61" font-family="Arial" font-size="15.00" fill="#f9b27c">skills in Claude Code</text>
</g>
<!-- verificationengine -->
<g id="node2" class="node">
<title>verificationengine</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="999.03,-180 678.99,-180 678.99,0 999.03,0 999.03,-180"/>
<text xml:space="preserve" text-anchor="start" x="755.63" y="-138.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Verification Engine</text>
<text xml:space="preserve" text-anchor="start" x="776.87" y="-117.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">ECDSA P&#45;256, X.509</text>
<text xml:space="preserve" text-anchor="start" x="753.13" y="-96.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">presentation/verify.py and</text>
<text xml:space="preserve" text-anchor="start" x="725.21" y="-78.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">domain/verify.py. Checks the files,</text>
<text xml:space="preserve" text-anchor="start" x="702.71" y="-60.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">signature, signed entry timestamp (SET),</text>
<text xml:space="preserve" text-anchor="start" x="698.95" y="-42.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">certificate chain, signer and issuer, skill_id</text>
<text xml:space="preserve" text-anchor="start" x="736.04" y="-24.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">owner and policy (Section 8.2).</text>
</g>
<!-- policyengine -->
<g id="node3" class="node">
<title>policyengine</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="1640.72,-180 1320.68,-180 1320.68,0 1640.72,0 1640.72,-180"/>
<text xml:space="preserve" text-anchor="start" x="1420.11" y="-138.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Policy Engine</text>
<text xml:space="preserve" text-anchor="start" x="1452.16" y="-117.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">YAML 1.2</text>
<text xml:space="preserve" text-anchor="start" x="1360.22" y="-96.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">domain/policy.py and infra/policy.py.</text>
<text xml:space="preserve" text-anchor="start" x="1340.21" y="-78.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">Rules are read in order and the first match</text>
<text xml:space="preserve" text-anchor="start" x="1341.45" y="-60.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">decides; the default is deny. A rule names</text>
<text xml:space="preserve" text-anchor="start" x="1343.55" y="-42.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">signer with issuer, signer_org or, to deny,</text>
<text xml:space="preserve" text-anchor="start" x="1346.47" y="-24.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">skill_id, and may narrow by signer_repo,</text>
</g>
<!-- skillconsumer&#45;&gt;verificationengine -->
<g id="edge1" class="edge">
<title>skillconsumer&#45;&gt;verificationengine</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M319.74,-90C424.62,-90 561.92,-90 668.86,-90"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="668.58,-92.63 676.08,-90 668.58,-87.38 668.58,-92.63"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="383.04,-93 383.04,-132.6 407.04,-132.6 407.04,-93 383.04,-93"/>
<text xml:space="preserve" text-anchor="start" x="391.15" y="-109.6" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">0</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="410.04,-93 410.04,-132.6 616,-132.6 616,-93 410.04,-93"/>
<text xml:space="preserve" text-anchor="start" x="425.11" y="-115.6" font-family="Arial" font-size="14.00" fill="#c9c9c9">Runs: skillsign verify &#45;&#45;policy</text>
<text xml:space="preserve" text-anchor="start" x="413.04" y="-98.8" font-family="Arial" font-size="14.00" fill="#c9c9c9">.skillsign&#45;policy.yaml ./SKILL.md</text>
</g>
<!-- skillconsumer&#45;&gt;verificationengine -->
<g id="edge2" class="edge">
<title>skillconsumer&#45;&gt;verificationengine</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M329.7,-34.02C346.56,-30.03 363.54,-26.62 380.04,-24.2 485.11,-8.76 513.92,-8.76 618.99,-24.2 638.73,-27.1 659.16,-31.4 679.25,-36.43"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="329.4,-31.39 322.73,-35.72 330.64,-36.49 329.4,-31.39"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="400.92,-27.2 400.92,-60 424.92,-60 424.92,-27.2 400.92,-27.2"/>
<text xml:space="preserve" text-anchor="start" x="409.03" y="-40.4" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">3</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="427.92,-27.2 427.92,-60 598.12,-60 598.12,-27.2 427.92,-27.2"/>
<text xml:space="preserve" text-anchor="start" x="430.92" y="-38" font-family="Arial" font-size="14.00" fill="#c9c9c9">POLICY_FAIL, exit code 3</text>
</g>
<!-- verificationengine&#45;&gt;policyengine -->
<g id="edge3" class="edge">
<title>verificationengine&#45;&gt;policyengine</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M998.96,-90C1093.7,-90 1213.8,-90 1310.3,-90"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="1310.17,-92.63 1317.67,-90 1310.17,-87.38 1310.17,-92.63"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1062.08,-93 1062.08,-125.8 1086.08,-125.8 1086.08,-93 1062.08,-93"/>
<text xml:space="preserve" text-anchor="start" x="1070.19" y="-106.2" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">1</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1089.08,-93 1089.08,-125.8 1257.72,-125.8 1257.72,-93 1089.08,-93"/>
<text xml:space="preserve" text-anchor="start" x="1092.08" y="-103.8" font-family="Arial" font-size="14.00" fill="#c9c9c9">Applies the rules (step 12)</text>
</g>
<!-- verificationengine&#45;&gt;policyengine -->
<g id="edge4" class="edge">
<title>verificationengine&#45;&gt;policyengine</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M1008.7,-34.02C1025.5,-30.03 1042.5,-26.62 1059,-24.2 1147.7,-11.17 1172,-11.17 1260.7,-24.2 1280.4,-27.1 1300.8,-31.4 1320.9,-36.43"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="1008.39,-31.39 1001.72,-35.72 1009.63,-36.49 1008.39,-31.39"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1095.93,-27.2 1095.93,-60 1119.93,-60 1119.93,-27.2 1095.93,-27.2"/>
<text xml:space="preserve" text-anchor="start" x="1104.03" y="-40.4" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">2</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1122.93,-27.2 1122.93,-60 1223.87,-60 1223.87,-27.2 1122.93,-27.2"/>
<text xml:space="preserve" text-anchor="start" x="1125.93" y="-38" font-family="Arial" font-size="14.00" fill="#c9c9c9">Returns a deny</text>
</g>
</g>
</svg>
`;case`errorSidecarExists`:return`<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<!DOCTYPE svg PUBLIC "-//W3C//DTD SVG 1.1//EN"
 "http://www.w3.org/Graphics/SVG/1.1/DTD/svg11.dtd">
<!-- Generated by graphviz version 16.1.0 (0)
 -->
<!-- Pages: 1 -->
<svg width="1707pt" height="790pt"
 viewBox="0.00 0.00 1707.00 790.00" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">
<g id="graph0" class="graph" transform="scale(1 1) rotate(0) translate(15.05 775.05)">
<!-- skillauthor -->
<g id="node1" class="node">
<title>skillauthor</title>
<polygon fill="#a35829" stroke="#7e451d" stroke-width="0" points="320.04,-470 0,-470 0,-290 320.04,-290 320.04,-470"/>
<text xml:space="preserve" text-anchor="start" x="109.44" y="-392" font-family="Arial" font-size="20.00" fill="#ffe0c2">Skill Author</text>
<text xml:space="preserve" text-anchor="start" x="36.22" y="-369" font-family="Arial" font-size="15.00" fill="#f9b27c">A developer or CI workflow that signs</text>
<text xml:space="preserve" text-anchor="start" x="94.58" y="-351" font-family="Arial" font-size="15.00" fill="#f9b27c">skills for distribution</text>
</g>
<!-- signingengine -->
<g id="node2" class="node">
<title>signingengine</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="991.27,-470 671.23,-470 671.23,-290 991.27,-290 991.27,-470"/>
<text xml:space="preserve" text-anchor="start" x="763.97" y="-419.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Signing Engine</text>
<text xml:space="preserve" text-anchor="start" x="811.01" y="-398.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">Python</text>
<text xml:space="preserve" text-anchor="start" x="749.53" y="-377.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">presentation/sign.py and</text>
<text xml:space="preserve" text-anchor="start" x="694.09" y="-359.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">domain/signing.py. The order of calls that</text>
<text xml:space="preserve" text-anchor="start" x="688.68" y="-341.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">signs a skill (Section 7.2.1) and the sidecar</text>
<text xml:space="preserve" text-anchor="start" x="734.96" y="-323.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">fields made from the answer.</text>
</g>
<!-- skilltree -->
<g id="node3" class="node">
<title>skilltree</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="1677.32,-760 1357.28,-760 1357.28,-580 1677.32,-580 1677.32,-760"/>
<text xml:space="preserve" text-anchor="start" x="1425.04" y="-718.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Skill Tree and Digest</text>
<text xml:space="preserve" text-anchor="start" x="1457.69" y="-697.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">SHA&#45;256, RFC 8785</text>
<text xml:space="preserve" text-anchor="start" x="1390.15" y="-676.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">domain/skill_tree.py, domain/digest.py</text>
<text xml:space="preserve" text-anchor="start" x="1401.01" y="-658.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">and infra/skill_tree.py. Walks a skill</text>
<text xml:space="preserve" text-anchor="start" x="1385.99" y="-640.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">directory without following links, hashes</text>
<text xml:space="preserve" text-anchor="start" x="1384.73" y="-622.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">every file but the sidecar, and computes</text>
<text xml:space="preserve" text-anchor="start" x="1378.16" y="-604.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">SHA&#45;256 over &quot;skillsign:v2&quot;, the canonical</text>
</g>
<!-- manifestreader -->
<g id="node4" class="node">
<title>manifestreader</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="1677.32,-470 1357.28,-470 1357.28,-290 1677.32,-290 1677.32,-470"/>
<text xml:space="preserve" text-anchor="start" x="1443.93" y="-410.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Manifest Reader</text>
<text xml:space="preserve" text-anchor="start" x="1488.76" y="-389.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">YAML 1.2</text>
<text xml:space="preserve" text-anchor="start" x="1378.48" y="-368.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">domain/manifest.py and infra/manifest.py.</text>
<text xml:space="preserve" text-anchor="start" x="1396.42" y="-350.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">Reads skill_id and skill_version from</text>
<text xml:space="preserve" text-anchor="start" x="1375.99" y="-332.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">skillsign.yaml at signing time (Section 7.3).</text>
</g>
<!-- sidecarmanager -->
<g id="node5" class="node">
<title>sidecarmanager</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="1677.32,-180 1357.28,-180 1357.28,0 1677.32,0 1677.32,-180"/>
<text xml:space="preserve" text-anchor="start" x="1441.15" y="-129.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Sidecar Manager</text>
<text xml:space="preserve" text-anchor="start" x="1488.76" y="-108.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">YAML 1.2</text>
<text xml:space="preserve" text-anchor="start" x="1386.82" y="-87.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">domain/sidecar.py and infra/sidecar.py.</text>
<text xml:space="preserve" text-anchor="start" x="1390.16" y="-69.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">Version 2 sidecars of at most 512 KiB,</text>
<text xml:space="preserve" text-anchor="start" x="1388.06" y="-51.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">accepted only as sign writes them, and</text>
<text xml:space="preserve" text-anchor="start" x="1457.7" y="-33.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">written atomically.</text>
</g>
<!-- skillauthor&#45;&gt;signingengine -->
<g id="edge1" class="edge">
<title>skillauthor&#45;&gt;signingengine</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M319.62,-380C422.39,-380 556.14,-380 660.97,-380"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="660.81,-382.63 668.31,-380 660.81,-377.38 660.81,-382.63"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="383.04,-383 383.04,-415.8 407.04,-415.8 407.04,-383 383.04,-383"/>
<text xml:space="preserve" text-anchor="start" x="391.15" y="-396.2" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">0</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="410.04,-383 410.04,-415.8 608.24,-415.8 608.24,-383 410.04,-383"/>
<text xml:space="preserve" text-anchor="start" x="413.04" y="-393.8" font-family="Arial" font-size="14.00" fill="#c9c9c9">Runs: skillsign sign ./SKILL.md</text>
</g>
<!-- skillauthor&#45;&gt;signingengine -->
<g id="edge2" class="edge">
<title>skillauthor&#45;&gt;signingengine</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M329.7,-324.02C346.56,-320.03 363.54,-316.63 380.04,-314.2 481.7,-299.26 509.57,-299.26 611.23,-314.2 630.97,-317.1 651.4,-321.4 671.49,-326.43"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="329.4,-321.39 322.73,-325.71 330.64,-326.49 329.4,-321.39"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="409.89,-317.2 409.89,-350 433.89,-350 433.89,-317.2 409.89,-317.2"/>
<text xml:space="preserve" text-anchor="start" x="417.99" y="-330.4" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">4</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="436.89,-317.2 436.89,-350 581.39,-350 581.39,-317.2 436.89,-317.2"/>
<text xml:space="preserve" text-anchor="start" x="439.89" y="-328" font-family="Arial" font-size="14.00" fill="#c9c9c9">CLI error, exit code 10</text>
</g>
<!-- signingengine&#45;&gt;skilltree -->
<g id="edge3" class="edge">
<title>signingengine&#45;&gt;skilltree</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M990.91,-447.26C1097.9,-492.62 1238.9,-552.39 1347.9,-598.6"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="1346.59,-600.89 1354.51,-601.41 1348.64,-596.06 1346.59,-600.89"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1073.36,-579.2 1073.36,-612 1097.36,-612 1097.36,-579.2 1073.36,-579.2"/>
<text xml:space="preserve" text-anchor="start" x="1081.46" y="-592.4" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">1</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1100.36,-579.2 1100.36,-612 1275.24,-612 1275.24,-579.2 1100.36,-579.2"/>
<text xml:space="preserve" text-anchor="start" x="1103.36" y="-590" font-family="Arial" font-size="14.00" fill="#c9c9c9">Reads and hashes the files</text>
</g>
<!-- signingengine&#45;&gt;manifestreader -->
<g id="edge4" class="edge">
<title>signingengine&#45;&gt;manifestreader</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M990.91,-380C1097.6,-380 1238,-380 1346.9,-380"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="1346.77,-382.63 1354.27,-380 1346.77,-377.38 1346.77,-382.63"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1054.29,-383 1054.29,-415.8 1078.29,-415.8 1078.29,-383 1054.29,-383"/>
<text xml:space="preserve" text-anchor="start" x="1062.4" y="-396.2" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">2</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1081.29,-383 1081.29,-415.8 1294.31,-415.8 1294.31,-383 1081.29,-383"/>
<text xml:space="preserve" text-anchor="start" x="1084.29" y="-393.8" font-family="Arial" font-size="14.00" fill="#c9c9c9">Reads and validates the manifest</text>
</g>
<!-- signingengine&#45;&gt;sidecarmanager -->
<g id="edge5" class="edge">
<title>signingengine&#45;&gt;sidecarmanager</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M990.91,-312.74C1097.9,-267.38 1238.9,-207.61 1347.9,-161.4"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="1348.64,-163.94 1354.51,-158.59 1346.59,-159.11 1348.64,-163.94"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1098.66,-289.2 1098.66,-322 1122.66,-322 1122.66,-289.2 1098.66,-289.2"/>
<text xml:space="preserve" text-anchor="start" x="1106.77" y="-302.4" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">3</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1125.66,-289.2 1125.66,-322 1249.94,-322 1249.94,-289.2 1125.66,-289.2"/>
<text xml:space="preserve" text-anchor="start" x="1128.66" y="-300" font-family="Arial" font-size="14.00" fill="#c9c9c9">Looks for a sidecar</text>
</g>
</g>
</svg>
`;case`errorSigningInfra`:return`<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<!DOCTYPE svg PUBLIC "-//W3C//DTD SVG 1.1//EN"
 "http://www.w3.org/Graphics/SVG/1.1/DTD/svg11.dtd">
<!-- Generated by graphviz version 16.1.0 (0)
 -->
<!-- Pages: 1 -->
<svg width="2362pt" height="790pt"
 viewBox="0.00 0.00 2362.00 790.00" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">
<g id="graph0" class="graph" transform="scale(1 1) rotate(0) translate(15.05 775.05)">
<!-- skillauthor -->
<g id="node1" class="node">
<title>skillauthor</title>
<polygon fill="#a35829" stroke="#7e451d" stroke-width="0" points="320.04,-615 0,-615 0,-435 320.04,-435 320.04,-615"/>
<text xml:space="preserve" text-anchor="start" x="109.44" y="-537" font-family="Arial" font-size="20.00" fill="#ffe0c2">Skill Author</text>
<text xml:space="preserve" text-anchor="start" x="36.22" y="-514" font-family="Arial" font-size="15.00" fill="#f9b27c">A developer or CI workflow that signs</text>
<text xml:space="preserve" text-anchor="start" x="94.58" y="-496" font-family="Arial" font-size="15.00" fill="#f9b27c">skills for distribution</text>
</g>
<!-- signingengine -->
<g id="node2" class="node">
<title>signingengine</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="991.27,-615 671.23,-615 671.23,-435 991.27,-435 991.27,-615"/>
<text xml:space="preserve" text-anchor="start" x="763.97" y="-564.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Signing Engine</text>
<text xml:space="preserve" text-anchor="start" x="811.01" y="-543.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">Python</text>
<text xml:space="preserve" text-anchor="start" x="749.53" y="-522.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">presentation/sign.py and</text>
<text xml:space="preserve" text-anchor="start" x="694.09" y="-504.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">domain/signing.py. The order of calls that</text>
<text xml:space="preserve" text-anchor="start" x="688.68" y="-486.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">signs a skill (Section 7.2.1) and the sidecar</text>
<text xml:space="preserve" text-anchor="start" x="734.96" y="-468.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">fields made from the answer.</text>
</g>
<!-- authhandler -->
<g id="node3" class="node">
<title>authhandler</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="1678.12,-760 1358.08,-760 1358.08,-580 1678.12,-580 1678.12,-760"/>
<text xml:space="preserve" text-anchor="start" x="1459.73" y="-709.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Auth Handler</text>
<text xml:space="preserve" text-anchor="start" x="1501.85" y="-688.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">OIDC</text>
<text xml:space="preserve" text-anchor="start" x="1410.96" y="-667.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">infra/auth.py. Takes the ambient</text>
<text xml:space="preserve" text-anchor="start" x="1385.52" y="-649.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">credential of a CI job if there is one, and</text>
<text xml:space="preserve" text-anchor="start" x="1396.37" y="-631.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">otherwise opens a browser to sign in</text>
<text xml:space="preserve" text-anchor="start" x="1395.95" y="-613.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">through Sigstore. No session is kept.</text>
</g>
<!-- sigstoresigner -->
<g id="node4" class="node">
<title>sigstoresigner</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="1678.12,-470 1358.08,-470 1358.08,-290 1678.12,-290 1678.12,-470"/>
<text xml:space="preserve" text-anchor="start" x="1449.73" y="-410.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Sigstore Signer</text>
<text xml:space="preserve" text-anchor="start" x="1435.01" y="-389.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">sigstore SDK, ECDSA P&#45;256</text>
<text xml:space="preserve" text-anchor="start" x="1398.89" y="-368.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">infra/signer.py. Has Fulcio certify an</text>
<text xml:space="preserve" text-anchor="start" x="1376.77" y="-350.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">ephemeral key, signs the digest with it and</text>
<text xml:space="preserve" text-anchor="start" x="1433.9" y="-332.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">logs it in Rekor version 1.</text>
</g>
<!-- sigstoredex -->
<g id="node5" class="node">
<title>sigstoredex</title>
<polygon fill="#64748b" stroke="#475569" stroke-width="0" points="2331.42,-760 2011.38,-760 2011.38,-580 2331.42,-580 2331.42,-760"/>
<text xml:space="preserve" text-anchor="start" x="2076.37" y="-709" font-family="Arial" font-size="20.00" fill="#f8fafc">Sigstore Dex (OAuth)</text>
<text xml:space="preserve" text-anchor="start" x="2047.6" y="-686" font-family="Arial" font-size="15.00" fill="#cbd5e1">Interactive identity provider: Sigstore&#45;</text>
<text xml:space="preserve" text-anchor="start" x="2103.44" y="-668" font-family="Arial" font-size="15.00" fill="#cbd5e1">hosted Dex instance</text>
<text xml:space="preserve" text-anchor="start" x="2036.32" y="-650" font-family="Arial" font-size="15.00" fill="#cbd5e1">(oauth2.sigstore.dev/auth) that federates</text>
<text xml:space="preserve" text-anchor="start" x="2037.17" y="-632" font-family="Arial" font-size="15.00" fill="#cbd5e1">to other OAuth providers, GitHub among</text>
<text xml:space="preserve" text-anchor="start" x="2033.85" y="-614" font-family="Arial" font-size="15.00" fill="#cbd5e1">them. Fulcio issues certificates with email</text>
</g>
<!-- fulcio -->
<g id="node6" class="node">
<title>fulcio</title>
<polygon fill="#64748b" stroke="#475569" stroke-width="0" points="2331.42,-470 2011.38,-470 2011.38,-290 2331.42,-290 2331.42,-470"/>
<text xml:space="preserve" text-anchor="start" x="2128.06" y="-401" font-family="Arial" font-size="20.00" fill="#f8fafc">Fulcio CA</text>
<text xml:space="preserve" text-anchor="start" x="2040.92" y="-378" font-family="Arial" font-size="15.00" fill="#cbd5e1">Sigstore certificate authority that issues</text>
<text xml:space="preserve" text-anchor="start" x="2040.09" y="-360" font-family="Arial" font-size="15.00" fill="#cbd5e1">short&#45;lived certificates binding a verified</text>
<text xml:space="preserve" text-anchor="start" x="2035.08" y="-342" font-family="Arial" font-size="15.00" fill="#cbd5e1">OIDC identity to an ephemeral public key</text>
</g>
<!-- rekor -->
<g id="node7" class="node">
<title>rekor</title>
<polygon fill="#64748b" stroke="#475569" stroke-width="0" points="2331.42,-180 2011.38,-180 2011.38,0 2331.42,0 2331.42,-180"/>
<text xml:space="preserve" text-anchor="start" x="2061.35" y="-111" font-family="Arial" font-size="20.00" fill="#f8fafc">Rekor Transparency Log</text>
<text xml:space="preserve" text-anchor="start" x="2055.49" y="-88" font-family="Arial" font-size="15.00" fill="#cbd5e1">Append&#45;only, publicly auditable log</text>
<text xml:space="preserve" text-anchor="start" x="2046.75" y="-70" font-family="Arial" font-size="15.00" fill="#cbd5e1">recording signatures, certificates, and</text>
<text xml:space="preserve" text-anchor="start" x="2147.64" y="-52" font-family="Arial" font-size="15.00" fill="#cbd5e1">digests</text>
</g>
<!-- skillauthor&#45;&gt;signingengine -->
<g id="edge1" class="edge">
<title>skillauthor&#45;&gt;signingengine</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M319.62,-525C422.39,-525 556.14,-525 660.97,-525"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="660.81,-527.63 668.31,-525 660.81,-522.38 660.81,-527.63"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="383.04,-528 383.04,-560.8 407.04,-560.8 407.04,-528 383.04,-528"/>
<text xml:space="preserve" text-anchor="start" x="391.15" y="-541.2" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">0</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="410.04,-528 410.04,-560.8 608.24,-560.8 608.24,-528 410.04,-528"/>
<text xml:space="preserve" text-anchor="start" x="413.04" y="-538.8" font-family="Arial" font-size="14.00" fill="#c9c9c9">Runs: skillsign sign ./SKILL.md</text>
</g>
<!-- skillauthor&#45;&gt;signingengine -->
<g id="edge2" class="edge">
<title>skillauthor&#45;&gt;signingengine</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M329.7,-469.02C346.56,-465.03 363.54,-461.63 380.04,-459.2 481.7,-444.26 509.57,-444.26 611.23,-459.2 630.97,-462.1 651.4,-466.4 671.49,-471.43"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="329.4,-466.39 322.73,-470.71 330.64,-471.49 329.4,-466.39"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="409.89,-462.2 409.89,-495 433.89,-495 433.89,-462.2 409.89,-462.2"/>
<text xml:space="preserve" text-anchor="start" x="417.99" y="-475.4" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">6</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="436.89,-462.2 436.89,-495 581.39,-495 581.39,-462.2 436.89,-462.2"/>
<text xml:space="preserve" text-anchor="start" x="439.89" y="-473" font-family="Arial" font-size="14.00" fill="#c9c9c9">CLI error, exit code 10</text>
</g>
<!-- signingengine&#45;&gt;authhandler -->
<g id="edge3" class="edge">
<title>signingengine&#45;&gt;authhandler</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M991.09,-558.63C1098.1,-581.29 1239.1,-611.13 1348.1,-634.22"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="1347.36,-636.75 1355.24,-635.73 1348.45,-631.61 1347.36,-636.75"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1075.7,-626.1 1075.7,-658.9 1099.7,-658.9 1099.7,-626.1 1075.7,-626.1"/>
<text xml:space="preserve" text-anchor="start" x="1083.81" y="-639.3" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">1</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1102.7,-626.1 1102.7,-658.9 1273.7,-658.9 1273.7,-626.1 1102.7,-626.1"/>
<text xml:space="preserve" text-anchor="start" x="1105.7" y="-636.9" font-family="Arial" font-size="14.00" fill="#c9c9c9">Requests an identity token</text>
</g>
<!-- signingengine&#45;&gt;sigstoresigner -->
<g id="edge4" class="edge">
<title>signingengine&#45;&gt;sigstoresigner</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M991.09,-491.37C1098.1,-468.71 1239.1,-438.87 1348.1,-415.78"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="1348.45,-418.39 1355.24,-414.27 1347.36,-413.25 1348.45,-418.39"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1054.29,-481.1 1054.29,-513.9 1078.29,-513.9 1078.29,-481.1 1054.29,-481.1"/>
<text xml:space="preserve" text-anchor="start" x="1062.4" y="-494.3" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">3</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1081.29,-481.1 1081.29,-513.9 1295.11,-513.9 1295.11,-481.1 1081.29,-481.1"/>
<text xml:space="preserve" text-anchor="start" x="1084.29" y="-491.9" font-family="Arial" font-size="14.00" fill="#c9c9c9">Has the digest signed and logged</text>
</g>
<!-- authhandler&#45;&gt;sigstoredex -->
<g id="edge5" class="edge">
<title>authhandler&#45;&gt;sigstoredex</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M1678,-670C1775.9,-670 1901.2,-670 2000.9,-670"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="2000.87,-672.63 2008.37,-670 2000.87,-667.38 2000.87,-672.63"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1780.45,-673 1780.45,-705.8 1804.45,-705.8 1804.45,-673 1780.45,-673"/>
<text xml:space="preserve" text-anchor="start" x="1788.56" y="-686.2" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">2</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1807.45,-673 1807.45,-705.8 1909.15,-705.8 1909.15,-673 1807.45,-673"/>
<text xml:space="preserve" text-anchor="start" x="1810.45" y="-683.8" font-family="Arial" font-size="14.00" fill="#c9c9c9">Sign&#45;in may fail</text>
</g>
<!-- sigstoresigner&#45;&gt;fulcio -->
<g id="edge6" class="edge">
<title>sigstoresigner&#45;&gt;fulcio</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M1678,-380C1775.9,-380 1901.2,-380 2000.9,-380"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="2000.87,-382.63 2008.37,-380 2000.87,-377.38 2000.87,-382.63"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1741.16,-383 1741.16,-415.8 1765.16,-415.8 1765.16,-383 1741.16,-383"/>
<text xml:space="preserve" text-anchor="start" x="1749.26" y="-396.2" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">4</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1768.16,-383 1768.16,-415.8 1948.44,-415.8 1948.44,-383 1768.16,-383"/>
<text xml:space="preserve" text-anchor="start" x="1771.16" y="-393.8" font-family="Arial" font-size="14.00" fill="#c9c9c9">Certificate issuance may fail</text>
</g>
<!-- sigstoresigner&#45;&gt;rekor -->
<g id="edge7" class="edge">
<title>sigstoresigner&#45;&gt;rekor</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M1678,-309.24C1776.2,-265.55 1902,-209.54 2001.8,-165.07"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="2002.85,-167.48 2008.63,-162.03 2000.71,-162.68 2002.85,-167.48"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1761.38,-280.92 1761.38,-313.72 1785.38,-313.72 1785.38,-280.92 1761.38,-280.92"/>
<text xml:space="preserve" text-anchor="start" x="1769.49" y="-294.12" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">5</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1788.38,-280.92 1788.38,-313.72 1928.22,-313.72 1928.22,-280.92 1788.38,-280.92"/>
<text xml:space="preserve" text-anchor="start" x="1791.38" y="-291.72" font-family="Arial" font-size="14.00" fill="#c9c9c9">The log entry may fail</text>
</g>
</g>
</svg>
`;case`errorSkillIdMismatch`:return`<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<!DOCTYPE svg PUBLIC "-//W3C//DTD SVG 1.1//EN"
 "http://www.w3.org/Graphics/SVG/1.1/DTD/svg11.dtd">
<!-- Generated by graphviz version 16.1.0 (0)
 -->
<!-- Pages: 1 -->
<svg width="3232pt" height="487pt"
 viewBox="0.00 0.00 3232.00 487.00" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">
<g id="graph0" class="graph" transform="scale(1 1) rotate(0) translate(15.05 471.85)">
<!-- skillconsumer -->
<g id="node1" class="node">
<title>skillconsumer</title>
<polygon fill="#a35829" stroke="#7e451d" stroke-width="0" points="320.04,-308 0,-308 0,-128 320.04,-128 320.04,-308"/>
<text xml:space="preserve" text-anchor="start" x="92.78" y="-230" font-family="Arial" font-size="20.00" fill="#ffe0c2">Skill Consumer</text>
<text xml:space="preserve" text-anchor="start" x="22.43" y="-207" font-family="Arial" font-size="15.00" fill="#f9b27c">A developer who installs and uses signed</text>
<text xml:space="preserve" text-anchor="start" x="89.99" y="-189" font-family="Arial" font-size="15.00" fill="#f9b27c">skills in Claude Code</text>
</g>
<!-- verificationengine -->
<g id="node2" class="node">
<title>verificationengine</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="1261.52,-308 941.48,-308 941.48,-128 1261.52,-128 1261.52,-308"/>
<text xml:space="preserve" text-anchor="start" x="1018.12" y="-266.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Verification Engine</text>
<text xml:space="preserve" text-anchor="start" x="1039.36" y="-245.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">ECDSA P&#45;256, X.509</text>
<text xml:space="preserve" text-anchor="start" x="1015.62" y="-224.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">presentation/verify.py and</text>
<text xml:space="preserve" text-anchor="start" x="987.7" y="-206.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">domain/verify.py. Checks the files,</text>
<text xml:space="preserve" text-anchor="start" x="965.2" y="-188.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">signature, signed entry timestamp (SET),</text>
<text xml:space="preserve" text-anchor="start" x="961.44" y="-170.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">certificate chain, signer and issuer, skill_id</text>
<text xml:space="preserve" text-anchor="start" x="998.53" y="-152.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">owner and policy (Section 8.2).</text>
</g>
<!-- sidecarmanager -->
<g id="node3" class="node">
<title>sidecarmanager</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="1926.52,-180 1606.48,-180 1606.48,0 1926.52,0 1926.52,-180"/>
<text xml:space="preserve" text-anchor="start" x="1690.35" y="-129.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Sidecar Manager</text>
<text xml:space="preserve" text-anchor="start" x="1737.96" y="-108.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">YAML 1.2</text>
<text xml:space="preserve" text-anchor="start" x="1636.02" y="-87.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">domain/sidecar.py and infra/sidecar.py.</text>
<text xml:space="preserve" text-anchor="start" x="1639.36" y="-69.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">Version 2 sidecars of at most 512 KiB,</text>
<text xml:space="preserve" text-anchor="start" x="1637.26" y="-51.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">accepted only as sign writes them, and</text>
<text xml:space="preserve" text-anchor="start" x="1706.9" y="-33.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">written atomically.</text>
</g>
<!-- skilltree -->
<g id="node4" class="node">
<title>skilltree</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="3202.12,-308 2882.08,-308 2882.08,-128 3202.12,-128 3202.12,-308"/>
<text xml:space="preserve" text-anchor="start" x="2949.84" y="-266.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Skill Tree and Digest</text>
<text xml:space="preserve" text-anchor="start" x="2982.49" y="-245.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">SHA&#45;256, RFC 8785</text>
<text xml:space="preserve" text-anchor="start" x="2914.95" y="-224.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">domain/skill_tree.py, domain/digest.py</text>
<text xml:space="preserve" text-anchor="start" x="2925.81" y="-206.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">and infra/skill_tree.py. Walks a skill</text>
<text xml:space="preserve" text-anchor="start" x="2910.79" y="-188.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">directory without following links, hashes</text>
<text xml:space="preserve" text-anchor="start" x="2909.53" y="-170.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">every file but the sidecar, and computes</text>
<text xml:space="preserve" text-anchor="start" x="2902.96" y="-152.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">SHA&#45;256 over &quot;skillsign:v2&quot;, the canonical</text>
</g>
<!-- skillfiles -->
<g id="node5" class="node">
<title>skillfiles</title>
<path fill="#3b82f6" stroke="#2563eb" stroke-width="2" d="M2574.42,-163.64C2574.42,-172.67 2502.7,-180 2414.4,-180 2326.1,-180 2254.38,-172.67 2254.38,-163.64 2254.38,-163.64 2254.38,-16.36 2254.38,-16.36 2254.38,-7.33 2326.1,0 2414.4,0 2502.7,0 2574.42,-7.33 2574.42,-16.36 2574.42,-16.36 2574.42,-163.64 2574.42,-163.64"/>
<path fill="none" stroke="#2563eb" stroke-width="2" d="M2574.42,-163.64C2574.42,-154.61 2502.7,-147.27 2414.4,-147.27 2326.1,-147.27 2254.38,-154.61 2254.38,-163.64"/>
<text xml:space="preserve" text-anchor="start" x="2350.49" y="-120.8" font-family="Arial" font-size="20.00" fill="#eff6ff">Skill File Store</text>
<text xml:space="preserve" text-anchor="start" x="2363.1" y="-99.8" font-family="Arial" font-size="13.00" fill="#bfdbfe">Local File System</text>
<text xml:space="preserve" text-anchor="start" x="2285.61" y="-78.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">Skill directories with their skillsign.yaml</text>
<text xml:space="preserve" text-anchor="start" x="2273.92" y="-60.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">manifests and .skillsign sidecars, and trust</text>
<text xml:space="preserve" text-anchor="start" x="2379.8" y="-42.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">policy files</text>
</g>
<!-- skillconsumer&#45;&gt;verificationengine -->
<g id="edge1" class="edge">
<title>skillconsumer&#45;&gt;verificationengine</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M319.85,-218C489.57,-218 757.56,-218 931.19,-218"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="931.18,-220.63 938.68,-218 931.18,-215.38 931.18,-220.63"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="383.04,-221 383.04,-311 407.04,-311 407.04,-221 383.04,-221"/>
<text xml:space="preserve" text-anchor="start" x="391.15" y="-262.8" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">0</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="410.04,-221 410.04,-311 878.46,-311 878.46,-221 410.04,-221"/>
<text xml:space="preserve" text-anchor="start" x="555.17" y="-294" font-family="Arial" font-size="14.00" fill="#c9c9c9">Runs: skillsign verify &#45;&#45;signer</text>
<text xml:space="preserve" text-anchor="start" x="413.04" y="-277.2" font-family="Arial" font-size="14.00" fill="#c9c9c9">https://github.com/acme/tools/.github/workflows/sign.yml@refs/heads/main</text>
<text xml:space="preserve" text-anchor="start" x="599.52" y="-260.4" font-family="Arial" font-size="14.00" fill="#c9c9c9">&#45;&#45;signer&#45;issuer</text>
<text xml:space="preserve" text-anchor="start" x="509.23" y="-243.6" font-family="Arial" font-size="14.00" fill="#c9c9c9">https://token.actions.githubusercontent.com</text>
<text xml:space="preserve" text-anchor="start" x="609.62" y="-226.8" font-family="Arial" font-size="14.00" fill="#c9c9c9">./SKILL.md</text>
</g>
<!-- skillconsumer&#45;&gt;verificationengine -->
<g id="edge2" class="edge">
<title>skillconsumer&#45;&gt;verificationengine</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M329.7,-162.02C346.56,-158.03 363.54,-154.63 380.04,-152.2 600.52,-119.8 660.97,-119.8 881.45,-152.2 901.19,-155.1 921.62,-159.4 941.7,-164.43"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="329.4,-159.39 322.73,-163.71 330.64,-164.49 329.4,-159.39"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="505.32,-155.2 505.32,-188 529.32,-188 529.32,-155.2 505.32,-155.2"/>
<text xml:space="preserve" text-anchor="start" x="513.43" y="-168.4" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">6</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="532.32,-155.2 532.32,-188 756.18,-188 756.18,-155.2 532.32,-155.2"/>
<text xml:space="preserve" text-anchor="start" x="535.32" y="-166" font-family="Arial" font-size="14.00" fill="#c9c9c9">SKILL_ID_MISMATCH, exit code 1</text>
</g>
<!-- verificationengine&#45;&gt;verificationengine -->
<g id="edge3" class="edge">
<title>verificationengine&#45;&gt;verificationengine</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M1043.7,-307.98C1029.4,-364.28 1048.7,-418 1101.5,-418 1151,-418 1171.1,-370.58 1161.5,-318.17"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="1164.09,-317.72 1159.94,-310.94 1158.96,-318.82 1164.09,-317.72"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1016.52,-421 1016.52,-453.8 1040.52,-453.8 1040.52,-421 1016.52,-421"/>
<text xml:space="preserve" text-anchor="start" x="1024.63" y="-434.2" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">5</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1043.52,-421 1043.52,-453.8 1186.48,-453.8 1186.48,-421 1043.52,-421"/>
<text xml:space="preserve" text-anchor="start" x="1046.52" y="-431.8" font-family="Arial" font-size="14.00" fill="#c9c9c9">Compares the owners</text>
</g>
<!-- verificationengine&#45;&gt;sidecarmanager -->
<g id="edge4" class="edge">
<title>verificationengine&#45;&gt;sidecarmanager</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M1261.3,-187.34C1362.4,-167.82 1493.3,-142.55 1596.4,-122.66"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="1596.76,-125.26 1603.63,-121.26 1595.77,-120.11 1596.76,-125.26"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1324.5,-175.94 1324.5,-208.74 1348.5,-208.74 1348.5,-175.94 1324.5,-175.94"/>
<text xml:space="preserve" text-anchor="start" x="1332.61" y="-189.14" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">1</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1351.5,-175.94 1351.5,-208.74 1543.5,-208.74 1543.5,-175.94 1351.5,-175.94"/>
<text xml:space="preserve" text-anchor="start" x="1354.5" y="-186.74" font-family="Arial" font-size="14.00" fill="#c9c9c9">Reads and parses the sidecar</text>
</g>
<!-- verificationengine&#45;&gt;skilltree -->
<g id="edge5" class="edge">
<title>verificationengine&#45;&gt;skilltree</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M1261.4,-235.04C1281.6,-236.68 1302,-238.07 1321.5,-239 1987.7,-270.86 2155.9,-270.86 2822.1,-239 2838.2,-238.23 2854.9,-237.14 2871.7,-235.86"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="2871.81,-238.48 2879.08,-235.28 2871.4,-233.25 2871.81,-238.48"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1989.56,-265.9 1989.56,-298.7 2013.56,-298.7 2013.56,-265.9 1989.56,-265.9"/>
<text xml:space="preserve" text-anchor="start" x="1997.66" y="-279.1" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">3</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="2016.56,-265.9 2016.56,-298.7 2191.44,-298.7 2191.44,-265.9 2016.56,-265.9"/>
<text xml:space="preserve" text-anchor="start" x="2019.56" y="-276.7" font-family="Arial" font-size="14.00" fill="#c9c9c9">Reads and hashes the files</text>
</g>
<!-- sidecarmanager&#45;&gt;skillfiles -->
<g id="edge6" class="edge">
<title>sidecarmanager&#45;&gt;skillfiles</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M1926.3,-90C2022.5,-90 2145.1,-90 2243.2,-90"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="2242.97,-92.63 2250.47,-90 2242.97,-87.38 2242.97,-92.63"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1994.63,-93 1994.63,-125.8 2018.63,-125.8 2018.63,-93 1994.63,-93"/>
<text xml:space="preserve" text-anchor="start" x="2002.74" y="-106.2" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">2</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="2021.63,-93 2021.63,-125.8 2186.37,-125.8 2186.37,-93 2021.63,-93"/>
<text xml:space="preserve" text-anchor="start" x="2024.63" y="-103.8" font-family="Arial" font-size="14.00" fill="#c9c9c9">Reads SKILL.md.skillsign</text>
</g>
<!-- skillfiles&#45;&gt;skilltree -->
<g id="edge7" class="edge">
<title>skillfiles&#45;&gt;skilltree</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M2585.6,-124.82C2678,-143.72 2791.5,-166.94 2882.1,-185.47"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="2586.14,-122.25 2578.27,-123.32 2585.09,-127.39 2586.14,-122.25"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="2637.49,-175.94 2637.49,-208.74 2661.49,-208.74 2661.49,-175.94 2637.49,-175.94"/>
<text xml:space="preserve" text-anchor="start" x="2645.6" y="-189.14" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">4</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="2664.49,-175.94 2664.49,-208.74 2819.11,-208.74 2819.11,-175.94 2664.49,-175.94"/>
<text xml:space="preserve" text-anchor="start" x="2667.49" y="-186.74" font-family="Arial" font-size="14.00" fill="#c9c9c9">Reads the skill directory</text>
</g>
</g>
</svg>
`;case`errorTampered`:return`<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<!DOCTYPE svg PUBLIC "-//W3C//DTD SVG 1.1//EN"
 "http://www.w3.org/Graphics/SVG/1.1/DTD/svg11.dtd">
<!-- Generated by graphviz version 16.1.0 (0)
 -->
<!-- Pages: 1 -->
<svg width="2983pt" height="338pt"
 viewBox="0.00 0.00 2983.00 338.00" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">
<g id="graph0" class="graph" transform="scale(1 1) rotate(0) translate(15.05 323.05)">
<!-- skillconsumer -->
<g id="node1" class="node">
<title>skillconsumer</title>
<polygon fill="#a35829" stroke="#7e451d" stroke-width="0" points="320.04,-308 0,-308 0,-128 320.04,-128 320.04,-308"/>
<text xml:space="preserve" text-anchor="start" x="92.78" y="-230" font-family="Arial" font-size="20.00" fill="#ffe0c2">Skill Consumer</text>
<text xml:space="preserve" text-anchor="start" x="22.43" y="-207" font-family="Arial" font-size="15.00" fill="#f9b27c">A developer who installs and uses signed</text>
<text xml:space="preserve" text-anchor="start" x="89.99" y="-189" font-family="Arial" font-size="15.00" fill="#f9b27c">skills in Claude Code</text>
</g>
<!-- verificationengine -->
<g id="node2" class="node">
<title>verificationengine</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="1012.47,-308 692.43,-308 692.43,-128 1012.47,-128 1012.47,-308"/>
<text xml:space="preserve" text-anchor="start" x="769.07" y="-266.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Verification Engine</text>
<text xml:space="preserve" text-anchor="start" x="790.31" y="-245.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">ECDSA P&#45;256, X.509</text>
<text xml:space="preserve" text-anchor="start" x="766.57" y="-224.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">presentation/verify.py and</text>
<text xml:space="preserve" text-anchor="start" x="738.65" y="-206.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">domain/verify.py. Checks the files,</text>
<text xml:space="preserve" text-anchor="start" x="716.15" y="-188.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">signature, signed entry timestamp (SET),</text>
<text xml:space="preserve" text-anchor="start" x="712.39" y="-170.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">certificate chain, signer and issuer, skill_id</text>
<text xml:space="preserve" text-anchor="start" x="749.48" y="-152.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">owner and policy (Section 8.2).</text>
</g>
<!-- sidecarmanager -->
<g id="node3" class="node">
<title>sidecarmanager</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="1677.52,-180 1357.48,-180 1357.48,0 1677.52,0 1677.52,-180"/>
<text xml:space="preserve" text-anchor="start" x="1441.35" y="-129.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Sidecar Manager</text>
<text xml:space="preserve" text-anchor="start" x="1488.96" y="-108.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">YAML 1.2</text>
<text xml:space="preserve" text-anchor="start" x="1387.02" y="-87.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">domain/sidecar.py and infra/sidecar.py.</text>
<text xml:space="preserve" text-anchor="start" x="1390.36" y="-69.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">Version 2 sidecars of at most 512 KiB,</text>
<text xml:space="preserve" text-anchor="start" x="1388.26" y="-51.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">accepted only as sign writes them, and</text>
<text xml:space="preserve" text-anchor="start" x="1457.9" y="-33.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">written atomically.</text>
</g>
<!-- skilltree -->
<g id="node4" class="node">
<title>skilltree</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="2953.12,-308 2633.08,-308 2633.08,-128 2953.12,-128 2953.12,-308"/>
<text xml:space="preserve" text-anchor="start" x="2700.84" y="-266.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Skill Tree and Digest</text>
<text xml:space="preserve" text-anchor="start" x="2733.49" y="-245.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">SHA&#45;256, RFC 8785</text>
<text xml:space="preserve" text-anchor="start" x="2665.95" y="-224.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">domain/skill_tree.py, domain/digest.py</text>
<text xml:space="preserve" text-anchor="start" x="2676.81" y="-206.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">and infra/skill_tree.py. Walks a skill</text>
<text xml:space="preserve" text-anchor="start" x="2661.79" y="-188.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">directory without following links, hashes</text>
<text xml:space="preserve" text-anchor="start" x="2660.53" y="-170.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">every file but the sidecar, and computes</text>
<text xml:space="preserve" text-anchor="start" x="2653.96" y="-152.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">SHA&#45;256 over &quot;skillsign:v2&quot;, the canonical</text>
</g>
<!-- skillfiles -->
<g id="node5" class="node">
<title>skillfiles</title>
<path fill="#3b82f6" stroke="#2563eb" stroke-width="2" d="M2325.42,-163.64C2325.42,-172.67 2253.7,-180 2165.4,-180 2077.1,-180 2005.38,-172.67 2005.38,-163.64 2005.38,-163.64 2005.38,-16.36 2005.38,-16.36 2005.38,-7.33 2077.1,0 2165.4,0 2253.7,0 2325.42,-7.33 2325.42,-16.36 2325.42,-16.36 2325.42,-163.64 2325.42,-163.64"/>
<path fill="none" stroke="#2563eb" stroke-width="2" d="M2325.42,-163.64C2325.42,-154.61 2253.7,-147.27 2165.4,-147.27 2077.1,-147.27 2005.38,-154.61 2005.38,-163.64"/>
<text xml:space="preserve" text-anchor="start" x="2101.49" y="-120.8" font-family="Arial" font-size="20.00" fill="#eff6ff">Skill File Store</text>
<text xml:space="preserve" text-anchor="start" x="2114.1" y="-99.8" font-family="Arial" font-size="13.00" fill="#bfdbfe">Local File System</text>
<text xml:space="preserve" text-anchor="start" x="2036.61" y="-78.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">Skill directories with their skillsign.yaml</text>
<text xml:space="preserve" text-anchor="start" x="2024.92" y="-60.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">manifests and .skillsign sidecars, and trust</text>
<text xml:space="preserve" text-anchor="start" x="2130.8" y="-42.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">policy files</text>
</g>
<!-- skillconsumer&#45;&gt;verificationengine -->
<g id="edge1" class="edge">
<title>skillconsumer&#45;&gt;verificationengine</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M319.85,-218C428.26,-218 571.68,-218 682.24,-218"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="681.96,-220.63 689.46,-218 681.96,-215.38 681.96,-220.63"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="383.04,-221 383.04,-294.2 407.04,-294.2 407.04,-221 383.04,-221"/>
<text xml:space="preserve" text-anchor="start" x="391.15" y="-254.4" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">0</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="410.04,-221 410.04,-294.2 629.44,-294.2 629.44,-221 410.04,-221"/>
<text xml:space="preserve" text-anchor="start" x="430.66" y="-277.2" font-family="Arial" font-size="14.00" fill="#c9c9c9">Runs: skillsign verify &#45;&#45;signer</text>
<text xml:space="preserve" text-anchor="start" x="413.04" y="-260.4" font-family="Arial" font-size="14.00" fill="#c9c9c9">you@example.com &#45;&#45;signer&#45;issuer</text>
<text xml:space="preserve" text-anchor="start" x="428.29" y="-243.6" font-family="Arial" font-size="14.00" fill="#c9c9c9">https://github.com/login/oauth</text>
<text xml:space="preserve" text-anchor="start" x="485.11" y="-226.8" font-family="Arial" font-size="14.00" fill="#c9c9c9">./SKILL.md</text>
</g>
<!-- skillconsumer&#45;&gt;verificationengine -->
<g id="edge2" class="edge">
<title>skillconsumer&#45;&gt;verificationengine</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M329.7,-162.02C346.56,-158.03 363.54,-154.63 380.04,-152.2 491.02,-135.89 521.45,-135.89 632.43,-152.2 652.17,-155.1 672.6,-159.4 692.68,-164.43"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="329.4,-159.39 322.73,-163.71 330.64,-164.49 329.4,-159.39"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="413.1,-155.2 413.1,-188 437.1,-188 437.1,-155.2 413.1,-155.2"/>
<text xml:space="preserve" text-anchor="start" x="421.21" y="-168.4" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">5</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="440.1,-155.2 440.1,-188 599.38,-188 599.38,-155.2 440.1,-155.2"/>
<text xml:space="preserve" text-anchor="start" x="443.1" y="-166" font-family="Arial" font-size="14.00" fill="#c9c9c9">TAMPERED, exit code 1</text>
</g>
<!-- verificationengine&#45;&gt;sidecarmanager -->
<g id="edge3" class="edge">
<title>verificationengine&#45;&gt;sidecarmanager</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M1012.3,-187.34C1113.4,-167.82 1244.3,-142.55 1347.3,-122.66"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="1347.66,-125.26 1354.53,-121.26 1346.67,-120.11 1347.66,-125.26"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1075.5,-175.94 1075.5,-208.74 1099.5,-208.74 1099.5,-175.94 1075.5,-175.94"/>
<text xml:space="preserve" text-anchor="start" x="1083.61" y="-189.14" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">1</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1102.5,-175.94 1102.5,-208.74 1294.5,-208.74 1294.5,-175.94 1102.5,-175.94"/>
<text xml:space="preserve" text-anchor="start" x="1105.5" y="-186.74" font-family="Arial" font-size="14.00" fill="#c9c9c9">Reads and parses the sidecar</text>
</g>
<!-- verificationengine&#45;&gt;skilltree -->
<g id="edge4" class="edge">
<title>verificationengine&#45;&gt;skilltree</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M1012.4,-235.04C1032.6,-236.68 1053,-238.07 1072.5,-239 1738.6,-270.86 1906.9,-270.86 2573.1,-239 2589.2,-238.23 2605.9,-237.14 2622.7,-235.86"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="2622.81,-238.48 2630.08,-235.28 2622.4,-233.25 2622.81,-238.48"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1740.56,-265.9 1740.56,-298.7 1764.56,-298.7 1764.56,-265.9 1740.56,-265.9"/>
<text xml:space="preserve" text-anchor="start" x="1748.66" y="-279.1" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">3</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1767.56,-265.9 1767.56,-298.7 1942.44,-298.7 1942.44,-265.9 1767.56,-265.9"/>
<text xml:space="preserve" text-anchor="start" x="1770.56" y="-276.7" font-family="Arial" font-size="14.00" fill="#c9c9c9">Reads and hashes the files</text>
</g>
<!-- sidecarmanager&#45;&gt;skillfiles -->
<g id="edge5" class="edge">
<title>sidecarmanager&#45;&gt;skillfiles</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M1677.3,-90C1773.5,-90 1896.1,-90 1994.2,-90"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="1993.97,-92.63 2001.47,-90 1993.97,-87.38 1993.97,-92.63"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1745.63,-93 1745.63,-125.8 1769.63,-125.8 1769.63,-93 1745.63,-93"/>
<text xml:space="preserve" text-anchor="start" x="1753.74" y="-106.2" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">2</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1772.63,-93 1772.63,-125.8 1937.37,-125.8 1937.37,-93 1772.63,-93"/>
<text xml:space="preserve" text-anchor="start" x="1775.63" y="-103.8" font-family="Arial" font-size="14.00" fill="#c9c9c9">Reads SKILL.md.skillsign</text>
</g>
<!-- skillfiles&#45;&gt;skilltree -->
<g id="edge6" class="edge">
<title>skillfiles&#45;&gt;skilltree</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M2336.6,-124.82C2429,-143.72 2542.5,-166.94 2633.1,-185.47"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="2337.14,-122.25 2329.27,-123.32 2336.09,-127.39 2337.14,-122.25"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="2388.39,-175.94 2388.39,-208.74 2412.39,-208.74 2412.39,-175.94 2388.39,-175.94"/>
<text xml:space="preserve" text-anchor="start" x="2396.5" y="-189.14" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">4</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="2415.39,-175.94 2415.39,-208.74 2570.01,-208.74 2570.01,-175.94 2415.39,-175.94"/>
<text xml:space="preserve" text-anchor="start" x="2418.39" y="-186.74" font-family="Arial" font-size="14.00" fill="#c9c9c9">Reads the skill directory</text>
</g>
</g>
</svg>
`;case`errorUnsigned`:return`<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<!DOCTYPE svg PUBLIC "-//W3C//DTD SVG 1.1//EN"
 "http://www.w3.org/Graphics/SVG/1.1/DTD/svg11.dtd">
<!-- Generated by graphviz version 16.1.0 (0)
 -->
<!-- Pages: 1 -->
<svg width="2303pt" height="210pt"
 viewBox="0.00 0.00 2303.00 210.00" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">
<g id="graph0" class="graph" transform="scale(1 1) rotate(0) translate(15.05 195.05)">
<!-- skillconsumer -->
<g id="node1" class="node">
<title>skillconsumer</title>
<polygon fill="#a35829" stroke="#7e451d" stroke-width="0" points="320.04,-180 0,-180 0,0 320.04,0 320.04,-180"/>
<text xml:space="preserve" text-anchor="start" x="92.78" y="-102" font-family="Arial" font-size="20.00" fill="#ffe0c2">Skill Consumer</text>
<text xml:space="preserve" text-anchor="start" x="22.43" y="-79" font-family="Arial" font-size="15.00" fill="#f9b27c">A developer who installs and uses signed</text>
<text xml:space="preserve" text-anchor="start" x="89.99" y="-61" font-family="Arial" font-size="15.00" fill="#f9b27c">skills in Claude Code</text>
</g>
<!-- verificationengine -->
<g id="node2" class="node">
<title>verificationengine</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="1012.47,-180 692.43,-180 692.43,0 1012.47,0 1012.47,-180"/>
<text xml:space="preserve" text-anchor="start" x="769.07" y="-138.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Verification Engine</text>
<text xml:space="preserve" text-anchor="start" x="790.31" y="-117.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">ECDSA P&#45;256, X.509</text>
<text xml:space="preserve" text-anchor="start" x="766.57" y="-96.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">presentation/verify.py and</text>
<text xml:space="preserve" text-anchor="start" x="738.65" y="-78.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">domain/verify.py. Checks the files,</text>
<text xml:space="preserve" text-anchor="start" x="716.15" y="-60.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">signature, signed entry timestamp (SET),</text>
<text xml:space="preserve" text-anchor="start" x="712.39" y="-42.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">certificate chain, signer and issuer, skill_id</text>
<text xml:space="preserve" text-anchor="start" x="749.48" y="-24.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">owner and policy (Section 8.2).</text>
</g>
<!-- sidecarmanager -->
<g id="node3" class="node">
<title>sidecarmanager</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="1621.42,-180 1301.38,-180 1301.38,0 1621.42,0 1621.42,-180"/>
<text xml:space="preserve" text-anchor="start" x="1385.25" y="-129.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Sidecar Manager</text>
<text xml:space="preserve" text-anchor="start" x="1432.86" y="-108.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">YAML 1.2</text>
<text xml:space="preserve" text-anchor="start" x="1330.92" y="-87.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">domain/sidecar.py and infra/sidecar.py.</text>
<text xml:space="preserve" text-anchor="start" x="1334.26" y="-69.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">Version 2 sidecars of at most 512 KiB,</text>
<text xml:space="preserve" text-anchor="start" x="1332.16" y="-51.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">accepted only as sign writes them, and</text>
<text xml:space="preserve" text-anchor="start" x="1401.8" y="-33.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">written atomically.</text>
</g>
<!-- skillfiles -->
<g id="node4" class="node">
<title>skillfiles</title>
<path fill="#3b82f6" stroke="#2563eb" stroke-width="2" d="M2272.52,-163.64C2272.52,-172.67 2200.8,-180 2112.5,-180 2024.2,-180 1952.48,-172.67 1952.48,-163.64 1952.48,-163.64 1952.48,-16.36 1952.48,-16.36 1952.48,-7.33 2024.2,0 2112.5,0 2200.8,0 2272.52,-7.33 2272.52,-16.36 2272.52,-16.36 2272.52,-163.64 2272.52,-163.64"/>
<path fill="none" stroke="#2563eb" stroke-width="2" d="M2272.52,-163.64C2272.52,-154.61 2200.8,-147.27 2112.5,-147.27 2024.2,-147.27 1952.48,-154.61 1952.48,-163.64"/>
<text xml:space="preserve" text-anchor="start" x="2048.59" y="-120.8" font-family="Arial" font-size="20.00" fill="#eff6ff">Skill File Store</text>
<text xml:space="preserve" text-anchor="start" x="2061.2" y="-99.8" font-family="Arial" font-size="13.00" fill="#bfdbfe">Local File System</text>
<text xml:space="preserve" text-anchor="start" x="1983.71" y="-78.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">Skill directories with their skillsign.yaml</text>
<text xml:space="preserve" text-anchor="start" x="1972.02" y="-60.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">manifests and .skillsign sidecars, and trust</text>
<text xml:space="preserve" text-anchor="start" x="2077.9" y="-42.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">policy files</text>
</g>
<!-- skillconsumer&#45;&gt;verificationengine -->
<g id="edge1" class="edge">
<title>skillconsumer&#45;&gt;verificationengine</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M319.85,-90C428.26,-90 571.68,-90 682.24,-90"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="681.96,-92.63 689.46,-90 681.96,-87.38 681.96,-92.63"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="383.04,-93 383.04,-166.2 407.04,-166.2 407.04,-93 383.04,-93"/>
<text xml:space="preserve" text-anchor="start" x="391.15" y="-126.4" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">0</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="410.04,-93 410.04,-166.2 629.44,-166.2 629.44,-93 410.04,-93"/>
<text xml:space="preserve" text-anchor="start" x="430.66" y="-149.2" font-family="Arial" font-size="14.00" fill="#c9c9c9">Runs: skillsign verify &#45;&#45;signer</text>
<text xml:space="preserve" text-anchor="start" x="413.04" y="-132.4" font-family="Arial" font-size="14.00" fill="#c9c9c9">you@example.com &#45;&#45;signer&#45;issuer</text>
<text xml:space="preserve" text-anchor="start" x="428.29" y="-115.6" font-family="Arial" font-size="14.00" fill="#c9c9c9">https://github.com/login/oauth</text>
<text xml:space="preserve" text-anchor="start" x="485.11" y="-98.8" font-family="Arial" font-size="14.00" fill="#c9c9c9">./SKILL.md</text>
</g>
<!-- skillconsumer&#45;&gt;verificationengine -->
<g id="edge2" class="edge">
<title>skillconsumer&#45;&gt;verificationengine</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M329.7,-34.02C346.56,-30.03 363.54,-26.62 380.04,-24.2 491.02,-7.89 521.45,-7.89 632.43,-24.2 652.17,-27.1 672.6,-31.4 692.68,-36.43"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="329.4,-31.39 322.73,-35.72 330.64,-36.49 329.4,-31.39"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="415.05,-27.2 415.05,-60 439.05,-60 439.05,-27.2 415.05,-27.2"/>
<text xml:space="preserve" text-anchor="start" x="423.15" y="-40.4" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">3</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="442.05,-27.2 442.05,-60 597.43,-60 597.43,-27.2 442.05,-27.2"/>
<text xml:space="preserve" text-anchor="start" x="445.05" y="-38" font-family="Arial" font-size="14.00" fill="#c9c9c9">UNSIGNED, exit code 2</text>
</g>
<!-- verificationengine&#45;&gt;sidecarmanager -->
<g id="edge3" class="edge">
<title>verificationengine&#45;&gt;sidecarmanager</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M1012.1,-90C1098,-90 1204,-90 1291.3,-90"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="1291.07,-92.63 1298.57,-90 1291.07,-87.38 1291.07,-92.63"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1075.42,-93 1075.42,-125.8 1099.42,-125.8 1099.42,-93 1075.42,-93"/>
<text xml:space="preserve" text-anchor="start" x="1083.53" y="-106.2" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">1</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1102.42,-93 1102.42,-125.8 1238.38,-125.8 1238.38,-93 1102.42,-93"/>
<text xml:space="preserve" text-anchor="start" x="1105.42" y="-103.8" font-family="Arial" font-size="14.00" fill="#c9c9c9">Looks for the sidecar</text>
</g>
<!-- sidecarmanager&#45;&gt;skillfiles -->
<g id="edge4" class="edge">
<title>sidecarmanager&#45;&gt;skillfiles</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M1621.2,-90C1718.2,-90 1842.1,-90 1941.1,-90"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="1940.97,-92.63 1948.47,-90 1940.97,-87.38 1940.97,-92.63"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1684.52,-93 1684.52,-125.8 1708.52,-125.8 1708.52,-93 1684.52,-93"/>
<text xml:space="preserve" text-anchor="start" x="1692.62" y="-106.2" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">2</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1711.52,-93 1711.52,-125.8 1889.48,-125.8 1889.48,-93 1711.52,-93"/>
<text xml:space="preserve" text-anchor="start" x="1714.52" y="-103.8" font-family="Arial" font-size="14.00" fill="#c9c9c9">Finds no SKILL.md.skillsign</text>
</g>
</g>
</svg>
`;case`policyVerificationFlow`:return`<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<!DOCTYPE svg PUBLIC "-//W3C//DTD SVG 1.1//EN"
 "http://www.w3.org/Graphics/SVG/1.1/DTD/svg11.dtd">
<!-- Generated by graphviz version 16.1.0 (0)
 -->
<!-- Pages: 1 -->
<svg width="2449pt" height="513pt"
 viewBox="0.00 0.00 2449.00 513.00" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">
<g id="graph0" class="graph" transform="scale(1 1) rotate(0) translate(15.05 497.85)">
<!-- skillconsumer -->
<g id="node1" class="node">
<title>skillconsumer</title>
<polygon fill="#a35829" stroke="#7e451d" stroke-width="0" points="320.04,-334 0,-334 0,-154 320.04,-154 320.04,-334"/>
<text xml:space="preserve" text-anchor="start" x="92.78" y="-256" font-family="Arial" font-size="20.00" fill="#ffe0c2">Skill Consumer</text>
<text xml:space="preserve" text-anchor="start" x="22.43" y="-233" font-family="Arial" font-size="15.00" fill="#f9b27c">A developer who installs and uses signed</text>
<text xml:space="preserve" text-anchor="start" x="89.99" y="-215" font-family="Arial" font-size="15.00" fill="#f9b27c">skills in Claude Code</text>
</g>
<!-- verificationengine -->
<g id="node2" class="node">
<title>verificationengine</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="1030.14,-334 710.1,-334 710.1,-154 1030.14,-154 1030.14,-334"/>
<text xml:space="preserve" text-anchor="start" x="786.74" y="-292.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Verification Engine</text>
<text xml:space="preserve" text-anchor="start" x="807.98" y="-271.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">ECDSA P&#45;256, X.509</text>
<text xml:space="preserve" text-anchor="start" x="784.24" y="-250.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">presentation/verify.py and</text>
<text xml:space="preserve" text-anchor="start" x="756.32" y="-232.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">domain/verify.py. Checks the files,</text>
<text xml:space="preserve" text-anchor="start" x="733.82" y="-214.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">signature, signed entry timestamp (SET),</text>
<text xml:space="preserve" text-anchor="start" x="730.06" y="-196.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">certificate chain, signer and issuer, skill_id</text>
<text xml:space="preserve" text-anchor="start" x="767.15" y="-178.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">owner and policy (Section 8.2).</text>
</g>
<!-- policyengine -->
<g id="node3" class="node">
<title>policyengine</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="1731.72,-479 1411.68,-479 1411.68,-299 1731.72,-299 1731.72,-479"/>
<text xml:space="preserve" text-anchor="start" x="1511.11" y="-437.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Policy Engine</text>
<text xml:space="preserve" text-anchor="start" x="1543.16" y="-416.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">YAML 1.2</text>
<text xml:space="preserve" text-anchor="start" x="1451.22" y="-395.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">domain/policy.py and infra/policy.py.</text>
<text xml:space="preserve" text-anchor="start" x="1431.21" y="-377.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">Rules are read in order and the first match</text>
<text xml:space="preserve" text-anchor="start" x="1432.45" y="-359.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">decides; the default is deny. A rule names</text>
<text xml:space="preserve" text-anchor="start" x="1434.55" y="-341.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">signer with issuer, signer_org or, to deny,</text>
<text xml:space="preserve" text-anchor="start" x="1437.47" y="-323.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">skill_id, and may narrow by signer_repo,</text>
</g>
<!-- rekorclient -->
<g id="node4" class="node">
<title>rekorclient</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="1731.72,-180 1411.68,-180 1411.68,0 1731.72,0 1731.72,-180"/>
<text xml:space="preserve" text-anchor="start" x="1516.68" y="-129.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Rekor Client</text>
<text xml:space="preserve" text-anchor="start" x="1529.45" y="-108.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">HTTPS, JSON</text>
<text xml:space="preserve" text-anchor="start" x="1443.31" y="-87.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">infra/rekor.py. Checks the signed entry</text>
<text xml:space="preserve" text-anchor="start" x="1434.13" y="-69.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">timestamp against the Rekor keys, and in</text>
<text xml:space="preserve" text-anchor="start" x="1445.81" y="-51.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">strict mode fetches the log entry by its</text>
<text xml:space="preserve" text-anchor="start" x="1551.69" y="-33.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">index.</text>
</g>
<!-- skillfiles -->
<g id="node5" class="node">
<title>skillfiles</title>
<path fill="#3b82f6" stroke="#2563eb" stroke-width="2" d="M2418.52,-462.64C2418.52,-471.67 2346.8,-479 2258.5,-479 2170.2,-479 2098.48,-471.67 2098.48,-462.64 2098.48,-462.64 2098.48,-315.36 2098.48,-315.36 2098.48,-306.33 2170.2,-299 2258.5,-299 2346.8,-299 2418.52,-306.33 2418.52,-315.36 2418.52,-315.36 2418.52,-462.64 2418.52,-462.64"/>
<path fill="none" stroke="#2563eb" stroke-width="2" d="M2418.52,-462.64C2418.52,-453.61 2346.8,-446.27 2258.5,-446.27 2170.2,-446.27 2098.48,-453.61 2098.48,-462.64"/>
<text xml:space="preserve" text-anchor="start" x="2194.59" y="-419.8" font-family="Arial" font-size="20.00" fill="#eff6ff">Skill File Store</text>
<text xml:space="preserve" text-anchor="start" x="2207.2" y="-398.8" font-family="Arial" font-size="13.00" fill="#bfdbfe">Local File System</text>
<text xml:space="preserve" text-anchor="start" x="2129.71" y="-377.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">Skill directories with their skillsign.yaml</text>
<text xml:space="preserve" text-anchor="start" x="2118.02" y="-359.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">manifests and .skillsign sidecars, and trust</text>
<text xml:space="preserve" text-anchor="start" x="2223.9" y="-341.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">policy files</text>
</g>
<!-- rekor -->
<g id="node6" class="node">
<title>rekor</title>
<polygon fill="#64748b" stroke="#475569" stroke-width="0" points="2418.52,-180 2098.48,-180 2098.48,0 2418.52,0 2418.52,-180"/>
<text xml:space="preserve" text-anchor="start" x="2148.45" y="-111" font-family="Arial" font-size="20.00" fill="#f8fafc">Rekor Transparency Log</text>
<text xml:space="preserve" text-anchor="start" x="2142.59" y="-88" font-family="Arial" font-size="15.00" fill="#cbd5e1">Append&#45;only, publicly auditable log</text>
<text xml:space="preserve" text-anchor="start" x="2133.85" y="-70" font-family="Arial" font-size="15.00" fill="#cbd5e1">recording signatures, certificates, and</text>
<text xml:space="preserve" text-anchor="start" x="2234.74" y="-52" font-family="Arial" font-size="15.00" fill="#cbd5e1">digests</text>
</g>
<!-- skillconsumer&#45;&gt;verificationengine -->
<g id="edge1" class="edge">
<title>skillconsumer&#45;&gt;verificationengine</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M319.93,-244C432.94,-244 584.51,-244 699.79,-244"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="699.6,-246.63 707.1,-244 699.6,-241.38 699.6,-246.63"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="410.66,-247 410.66,-303.4 434.66,-303.4 434.66,-247 410.66,-247"/>
<text xml:space="preserve" text-anchor="start" x="418.77" y="-272" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">0</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="437.66,-247 437.66,-303.4 619.48,-303.4 619.48,-247 437.66,-247"/>
<text xml:space="preserve" text-anchor="start" x="440.66" y="-286.4" font-family="Arial" font-size="14.00" fill="#c9c9c9">Runs: skillsign verify &#45;&#45;policy</text>
<text xml:space="preserve" text-anchor="start" x="443.78" y="-269.6" font-family="Arial" font-size="14.00" fill="#c9c9c9">.skillsign&#45;policy.yaml &#45;&#45;strict</text>
<text xml:space="preserve" text-anchor="start" x="493.94" y="-252.8" font-family="Arial" font-size="14.00" fill="#c9c9c9">./SKILL.md</text>
</g>
<!-- skillconsumer&#45;&gt;verificationengine -->
<g id="edge2" class="edge">
<title>skillconsumer&#45;&gt;verificationengine</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M329.71,-182.18C346.54,-177.8 363.51,-174.07 380.04,-171.4 498.53,-152.27 531.61,-152.27 650.1,-171.4 669.88,-174.59 690.28,-179.31 710.31,-184.83"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="329.32,-179.57 322.75,-184.05 330.68,-184.64 329.32,-179.57"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="383.04,-174.4 383.04,-214 407.04,-214 407.04,-174.4 383.04,-174.4"/>
<text xml:space="preserve" text-anchor="start" x="391.15" y="-191" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">7</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="410.04,-174.4 410.04,-214 647.1,-214 647.1,-174.4 410.04,-174.4"/>
<text xml:space="preserve" text-anchor="start" x="413.04" y="-197" font-family="Arial" font-size="14.00" fill="#c9c9c9">VERIFIED (0), POLICY_FAIL (3) or a</text>
<text xml:space="preserve" text-anchor="start" x="463.6" y="-180.2" font-family="Arial" font-size="14.00" fill="#c9c9c9">verification failure (1)</text>
</g>
<!-- verificationengine&#45;&gt;verificationengine -->
<g id="edge3" class="edge">
<title>verificationengine&#45;&gt;verificationengine</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M809.13,-333.98C794.12,-390.28 814.45,-444 870.12,-444 922.42,-444 943.53,-396.58 933.45,-344.17"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="936.03,-343.66 931.79,-336.93 930.91,-344.83 936.03,-343.66"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="750.9,-447 750.9,-479.8 774.9,-479.8 774.9,-447 750.9,-447"/>
<text xml:space="preserve" text-anchor="start" x="759" y="-460.2" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">3</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="777.9,-447 777.9,-479.8 989.34,-479.8 989.34,-447 777.9,-447"/>
<text xml:space="preserve" text-anchor="start" x="780.9" y="-457.8" font-family="Arial" font-size="14.00" fill="#c9c9c9">Runs the checks of the base flow</text>
</g>
<!-- verificationengine&#45;&gt;policyengine -->
<g id="edge4" class="edge">
<title>verificationengine&#45;&gt;policyengine</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M1029.9,-276.9C1140.8,-299.9 1288.7,-330.56 1401.8,-354"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="1401.16,-356.55 1409.04,-355.49 1402.22,-351.41 1401.16,-356.55"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1093.12,-345.1 1093.12,-377.9 1117.12,-377.9 1117.12,-345.1 1093.12,-345.1"/>
<text xml:space="preserve" text-anchor="start" x="1101.23" y="-358.3" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">1</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1120.12,-345.1 1120.12,-377.9 1348.68,-377.9 1348.68,-345.1 1120.12,-345.1"/>
<text xml:space="preserve" text-anchor="start" x="1123.12" y="-355.9" font-family="Arial" font-size="14.00" fill="#c9c9c9">Reads the policy before any skill file</text>
</g>
<!-- verificationengine&#45;&gt;policyengine -->
<g id="edge5" class="edge">
<title>verificationengine&#45;&gt;policyengine</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M1030.1,-210.04C1125.7,-196.36 1248.4,-190.85 1351.7,-225.2 1394.2,-239.35 1435.2,-265.35 1470,-292.53"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="1468.34,-294.56 1475.83,-297.19 1471.61,-290.46 1468.34,-294.56"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1123.08,-228.2 1123.08,-261 1147.08,-261 1147.08,-228.2 1123.08,-228.2"/>
<text xml:space="preserve" text-anchor="start" x="1131.19" y="-241.4" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">6</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1150.08,-228.2 1150.08,-261 1318.72,-261 1318.72,-228.2 1150.08,-228.2"/>
<text xml:space="preserve" text-anchor="start" x="1153.08" y="-239" font-family="Arial" font-size="14.00" fill="#c9c9c9">Applies the rules (step 12)</text>
</g>
<!-- verificationengine&#45;&gt;rekorclient -->
<g id="edge6" class="edge">
<title>verificationengine&#45;&gt;rekorclient</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M1030.1,-154.97C1049.9,-146.48 1070.2,-138.92 1090.1,-133.2 1191,-104.32 1308.1,-93.36 1401.5,-89.69"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="1401.48,-92.32 1408.87,-89.42 1401.28,-87.07 1401.48,-92.32"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1109.46,-136.2 1109.46,-169 1133.46,-169 1133.46,-136.2 1109.46,-136.2"/>
<text xml:space="preserve" text-anchor="start" x="1117.57" y="-149.4" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">4</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1136.46,-136.2 1136.46,-169 1332.34,-169 1332.34,-136.2 1136.46,-136.2"/>
<text xml:space="preserve" text-anchor="start" x="1139.46" y="-147" font-family="Arial" font-size="14.00" fill="#c9c9c9">Fetches the log entry (step 10)</text>
</g>
<!-- policyengine&#45;&gt;skillfiles -->
<g id="edge7" class="edge">
<title>policyengine&#45;&gt;skillfiles</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M1731.5,-389C1838.1,-389 1978.5,-389 2087.3,-389"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="2087.27,-391.63 2094.77,-389 2087.27,-386.38 2087.27,-391.63"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1794.72,-392 1794.72,-424.8 1818.72,-424.8 1818.72,-392 1794.72,-392"/>
<text xml:space="preserve" text-anchor="start" x="1802.82" y="-405.2" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">2</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1821.72,-392 1821.72,-424.8 2035.48,-424.8 2035.48,-392 1821.72,-392"/>
<text xml:space="preserve" text-anchor="start" x="1824.72" y="-402.8" font-family="Arial" font-size="14.00" fill="#c9c9c9">Reads the file that &#45;&#45;policy names</text>
</g>
<!-- rekorclient&#45;&gt;rekor -->
<g id="edge8" class="edge">
<title>rekorclient&#45;&gt;rekor</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M1731.5,-90C1838.4,-90 1979.2,-90 2088.2,-90"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="2088.17,-92.63 2095.67,-90 2088.17,-87.38 2088.17,-92.63"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1805.21,-93 1805.21,-125.8 1829.21,-125.8 1829.21,-93 1805.21,-93"/>
<text xml:space="preserve" text-anchor="start" x="1813.32" y="-106.2" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">5</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1832.21,-93 1832.21,-125.8 2024.99,-125.8 2024.99,-93 1832.21,-93"/>
<text xml:space="preserve" text-anchor="start" x="1835.21" y="-103.8" font-family="Arial" font-size="14.00" fill="#c9c9c9">Gets the entry at the log index</text>
</g>
</g>
</svg>
`;case`signingFlow`:return`<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<!DOCTYPE svg PUBLIC "-//W3C//DTD SVG 1.1//EN"
 "http://www.w3.org/Graphics/SVG/1.1/DTD/svg11.dtd">
<!-- Generated by graphviz version 16.1.0 (0)
 -->
<!-- Pages: 1 -->
<svg width="3192pt" height="2000pt"
 viewBox="0.00 0.00 3192.00 2000.00" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">
<g id="graph0" class="graph" transform="scale(1 1) rotate(0) translate(15.05 1985.25)">
<!-- skillauthor -->
<g id="node1" class="node">
<title>skillauthor</title>
<polygon fill="#a35829" stroke="#7e451d" stroke-width="0" points="320.04,-1477 0,-1477 0,-1297 320.04,-1297 320.04,-1477"/>
<text xml:space="preserve" text-anchor="start" x="109.44" y="-1399" font-family="Arial" font-size="20.00" fill="#ffe0c2">Skill Author</text>
<text xml:space="preserve" text-anchor="start" x="36.22" y="-1376" font-family="Arial" font-size="15.00" fill="#f9b27c">A developer or CI workflow that signs</text>
<text xml:space="preserve" text-anchor="start" x="94.58" y="-1358" font-family="Arial" font-size="15.00" fill="#f9b27c">skills for distribution</text>
</g>
<!-- signingengine -->
<g id="node2" class="node">
<title>signingengine</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="991.27,-1477 671.23,-1477 671.23,-1297 991.27,-1297 991.27,-1477"/>
<text xml:space="preserve" text-anchor="start" x="763.97" y="-1426.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Signing Engine</text>
<text xml:space="preserve" text-anchor="start" x="811.01" y="-1405.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">Python</text>
<text xml:space="preserve" text-anchor="start" x="749.53" y="-1384.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">presentation/sign.py and</text>
<text xml:space="preserve" text-anchor="start" x="694.09" y="-1366.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">domain/signing.py. The order of calls that</text>
<text xml:space="preserve" text-anchor="start" x="688.68" y="-1348.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">signs a skill (Section 7.2.1) and the sidecar</text>
<text xml:space="preserve" text-anchor="start" x="734.96" y="-1330.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">fields made from the answer.</text>
</g>
<!-- skilltree -->
<g id="node3" class="node">
<title>skilltree</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="1727.72,-1562 1407.68,-1562 1407.68,-1382 1727.72,-1382 1727.72,-1562"/>
<text xml:space="preserve" text-anchor="start" x="1475.44" y="-1520.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Skill Tree and Digest</text>
<text xml:space="preserve" text-anchor="start" x="1508.09" y="-1499.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">SHA&#45;256, RFC 8785</text>
<text xml:space="preserve" text-anchor="start" x="1440.55" y="-1478.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">domain/skill_tree.py, domain/digest.py</text>
<text xml:space="preserve" text-anchor="start" x="1451.41" y="-1460.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">and infra/skill_tree.py. Walks a skill</text>
<text xml:space="preserve" text-anchor="start" x="1436.39" y="-1442.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">directory without following links, hashes</text>
<text xml:space="preserve" text-anchor="start" x="1435.13" y="-1424.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">every file but the sidecar, and computes</text>
<text xml:space="preserve" text-anchor="start" x="1428.56" y="-1406.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">SHA&#45;256 over &quot;skillsign:v2&quot;, the canonical</text>
</g>
<!-- manifestreader -->
<g id="node4" class="node">
<title>manifestreader</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="3161.52,-1665 2841.48,-1665 2841.48,-1485 3161.52,-1485 3161.52,-1665"/>
<text xml:space="preserve" text-anchor="start" x="2928.13" y="-1605.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Manifest Reader</text>
<text xml:space="preserve" text-anchor="start" x="2972.96" y="-1584.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">YAML 1.2</text>
<text xml:space="preserve" text-anchor="start" x="2862.68" y="-1563.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">domain/manifest.py and infra/manifest.py.</text>
<text xml:space="preserve" text-anchor="start" x="2880.62" y="-1545.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">Reads skill_id and skill_version from</text>
<text xml:space="preserve" text-anchor="start" x="2860.19" y="-1527.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">skillsign.yaml at signing time (Section 7.3).</text>
</g>
<!-- sidecarmanager -->
<g id="node5" class="node">
<title>sidecarmanager</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="3161.52,-1306 2841.48,-1306 2841.48,-1126 3161.52,-1126 3161.52,-1306"/>
<text xml:space="preserve" text-anchor="start" x="2925.35" y="-1255.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Sidecar Manager</text>
<text xml:space="preserve" text-anchor="start" x="2972.96" y="-1234.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">YAML 1.2</text>
<text xml:space="preserve" text-anchor="start" x="2871.02" y="-1213.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">domain/sidecar.py and infra/sidecar.py.</text>
<text xml:space="preserve" text-anchor="start" x="2874.36" y="-1195.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">Version 2 sidecars of at most 512 KiB,</text>
<text xml:space="preserve" text-anchor="start" x="2872.26" y="-1177.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">accepted only as sign writes them, and</text>
<text xml:space="preserve" text-anchor="start" x="2941.9" y="-1159.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">written atomically.</text>
</g>
<!-- authhandler -->
<g id="node6" class="node">
<title>authhandler</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="1727.72,-1050 1407.68,-1050 1407.68,-870 1727.72,-870 1727.72,-1050"/>
<text xml:space="preserve" text-anchor="start" x="1509.33" y="-999.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Auth Handler</text>
<text xml:space="preserve" text-anchor="start" x="1551.45" y="-978.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">OIDC</text>
<text xml:space="preserve" text-anchor="start" x="1460.56" y="-957.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">infra/auth.py. Takes the ambient</text>
<text xml:space="preserve" text-anchor="start" x="1435.12" y="-939.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">credential of a CI job if there is one, and</text>
<text xml:space="preserve" text-anchor="start" x="1445.97" y="-921.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">otherwise opens a browser to sign in</text>
<text xml:space="preserve" text-anchor="start" x="1445.55" y="-903.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">through Sigstore. No session is kept.</text>
</g>
<!-- sigstoresigner -->
<g id="node7" class="node">
<title>sigstoresigner</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="1727.72,-470 1407.68,-470 1407.68,-290 1727.72,-290 1727.72,-470"/>
<text xml:space="preserve" text-anchor="start" x="1499.33" y="-410.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Sigstore Signer</text>
<text xml:space="preserve" text-anchor="start" x="1484.61" y="-389.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">sigstore SDK, ECDSA P&#45;256</text>
<text xml:space="preserve" text-anchor="start" x="1448.49" y="-368.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">infra/signer.py. Has Fulcio certify an</text>
<text xml:space="preserve" text-anchor="start" x="1426.37" y="-350.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">ephemeral key, signs the digest with it and</text>
<text xml:space="preserve" text-anchor="start" x="1483.5" y="-332.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">logs it in Rekor version 1.</text>
</g>
<!-- skillfiles -->
<g id="node8" class="node">
<title>skillfiles</title>
<path fill="#3b82f6" stroke="#2563eb" stroke-width="2" d="M2450.92,-1545.64C2450.92,-1554.67 2379.2,-1562 2290.9,-1562 2202.6,-1562 2130.88,-1554.67 2130.88,-1545.64 2130.88,-1545.64 2130.88,-1398.36 2130.88,-1398.36 2130.88,-1389.33 2202.6,-1382 2290.9,-1382 2379.2,-1382 2450.92,-1389.33 2450.92,-1398.36 2450.92,-1398.36 2450.92,-1545.64 2450.92,-1545.64"/>
<path fill="none" stroke="#2563eb" stroke-width="2" d="M2450.92,-1545.64C2450.92,-1536.61 2379.2,-1529.27 2290.9,-1529.27 2202.6,-1529.27 2130.88,-1536.61 2130.88,-1545.64"/>
<text xml:space="preserve" text-anchor="start" x="2226.99" y="-1502.8" font-family="Arial" font-size="20.00" fill="#eff6ff">Skill File Store</text>
<text xml:space="preserve" text-anchor="start" x="2239.6" y="-1481.8" font-family="Arial" font-size="13.00" fill="#bfdbfe">Local File System</text>
<text xml:space="preserve" text-anchor="start" x="2162.11" y="-1460.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">Skill directories with their skillsign.yaml</text>
<text xml:space="preserve" text-anchor="start" x="2150.42" y="-1442.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">manifests and .skillsign sidecars, and trust</text>
<text xml:space="preserve" text-anchor="start" x="2256.3" y="-1424.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">policy files</text>
</g>
<!-- github -->
<g id="node9" class="node">
<title>github</title>
<polygon fill="#64748b" stroke="#475569" stroke-width="0" points="2450.92,-1050 2130.88,-1050 2130.88,-870 2450.92,-870 2450.92,-1050"/>
<text xml:space="preserve" text-anchor="start" x="2196.43" y="-999" font-family="Arial" font-size="20.00" fill="#f8fafc">GitHub Actions OIDC</text>
<text xml:space="preserve" text-anchor="start" x="2174.18" y="-976" font-family="Arial" font-size="15.00" fill="#cbd5e1">CI identity provider: GitHub Actions</text>
<text xml:space="preserve" text-anchor="start" x="2152.5" y="-958" font-family="Arial" font-size="15.00" fill="#cbd5e1">runtime issues OIDC tokens encoding the</text>
<text xml:space="preserve" text-anchor="start" x="2156.67" y="-940" font-family="Arial" font-size="15.00" fill="#cbd5e1">exact repo, workflow, and branch. Fulcio</text>
<text xml:space="preserve" text-anchor="start" x="2184.59" y="-922" font-family="Arial" font-size="15.00" fill="#cbd5e1">verifies these tokens and issues</text>
<text xml:space="preserve" text-anchor="start" x="2184.2" y="-904" font-family="Arial" font-size="15.00" fill="#cbd5e1">certificates with URI SANs (e.g.,</text>
</g>
<!-- sigstoredex -->
<g id="node10" class="node">
<title>sigstoredex</title>
<polygon fill="#64748b" stroke="#475569" stroke-width="0" points="2450.92,-760 2130.88,-760 2130.88,-580 2450.92,-580 2450.92,-760"/>
<text xml:space="preserve" text-anchor="start" x="2195.87" y="-709" font-family="Arial" font-size="20.00" fill="#f8fafc">Sigstore Dex (OAuth)</text>
<text xml:space="preserve" text-anchor="start" x="2167.1" y="-686" font-family="Arial" font-size="15.00" fill="#cbd5e1">Interactive identity provider: Sigstore&#45;</text>
<text xml:space="preserve" text-anchor="start" x="2222.94" y="-668" font-family="Arial" font-size="15.00" fill="#cbd5e1">hosted Dex instance</text>
<text xml:space="preserve" text-anchor="start" x="2155.82" y="-650" font-family="Arial" font-size="15.00" fill="#cbd5e1">(oauth2.sigstore.dev/auth) that federates</text>
<text xml:space="preserve" text-anchor="start" x="2156.67" y="-632" font-family="Arial" font-size="15.00" fill="#cbd5e1">to other OAuth providers, GitHub among</text>
<text xml:space="preserve" text-anchor="start" x="2153.35" y="-614" font-family="Arial" font-size="15.00" fill="#cbd5e1">them. Fulcio issues certificates with email</text>
</g>
<!-- fulcio -->
<g id="node11" class="node">
<title>fulcio</title>
<polygon fill="#64748b" stroke="#475569" stroke-width="0" points="2450.92,-470 2130.88,-470 2130.88,-290 2450.92,-290 2450.92,-470"/>
<text xml:space="preserve" text-anchor="start" x="2247.56" y="-401" font-family="Arial" font-size="20.00" fill="#f8fafc">Fulcio CA</text>
<text xml:space="preserve" text-anchor="start" x="2160.42" y="-378" font-family="Arial" font-size="15.00" fill="#cbd5e1">Sigstore certificate authority that issues</text>
<text xml:space="preserve" text-anchor="start" x="2159.59" y="-360" font-family="Arial" font-size="15.00" fill="#cbd5e1">short&#45;lived certificates binding a verified</text>
<text xml:space="preserve" text-anchor="start" x="2154.58" y="-342" font-family="Arial" font-size="15.00" fill="#cbd5e1">OIDC identity to an ephemeral public key</text>
</g>
<!-- rekor -->
<g id="node12" class="node">
<title>rekor</title>
<polygon fill="#64748b" stroke="#475569" stroke-width="0" points="2450.92,-180 2130.88,-180 2130.88,0 2450.92,0 2450.92,-180"/>
<text xml:space="preserve" text-anchor="start" x="2180.85" y="-111" font-family="Arial" font-size="20.00" fill="#f8fafc">Rekor Transparency Log</text>
<text xml:space="preserve" text-anchor="start" x="2174.99" y="-88" font-family="Arial" font-size="15.00" fill="#cbd5e1">Append&#45;only, publicly auditable log</text>
<text xml:space="preserve" text-anchor="start" x="2166.25" y="-70" font-family="Arial" font-size="15.00" fill="#cbd5e1">recording signatures, certificates, and</text>
<text xml:space="preserve" text-anchor="start" x="2267.14" y="-52" font-family="Arial" font-size="15.00" fill="#cbd5e1">digests</text>
</g>
<!-- skillauthor&#45;&gt;signingengine -->
<g id="edge1" class="edge">
<title>skillauthor&#45;&gt;signingengine</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M319.62,-1387C422.39,-1387 556.14,-1387 660.97,-1387"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="660.81,-1389.63 668.31,-1387 660.81,-1384.38 660.81,-1389.63"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="383.04,-1390 383.04,-1422.8 407.04,-1422.8 407.04,-1390 383.04,-1390"/>
<text xml:space="preserve" text-anchor="start" x="391.15" y="-1403.2" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">0</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="410.04,-1390 410.04,-1422.8 608.24,-1422.8 608.24,-1390 410.04,-1390"/>
<text xml:space="preserve" text-anchor="start" x="413.04" y="-1400.8" font-family="Arial" font-size="14.00" fill="#c9c9c9">Runs: skillsign sign ./SKILL.md</text>
</g>
<!-- skillauthor&#45;&gt;signingengine -->
<g id="edge2" class="edge">
<title>skillauthor&#45;&gt;signingengine</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M329.7,-1331C346.56,-1327 363.54,-1323.6 380.04,-1321.2 481.7,-1306.3 509.57,-1306.3 611.23,-1321.2 630.97,-1324.1 651.4,-1328.4 671.49,-1333.4"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="329.4,-1328.37 322.73,-1332.69 330.64,-1333.47 329.4,-1328.37"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="415.81,-1324.2 415.81,-1357 447.39,-1357 447.39,-1324.2 415.81,-1324.2"/>
<text xml:space="preserve" text-anchor="start" x="423.81" y="-1337.4" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">15</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="450.39,-1324.2 450.39,-1357 575.47,-1357 575.47,-1324.2 450.39,-1324.2"/>
<text xml:space="preserve" text-anchor="start" x="453.39" y="-1335" font-family="Arial" font-size="14.00" fill="#c9c9c9">Signed, exit code 0</text>
</g>
<!-- signingengine&#45;&gt;skilltree -->
<g id="edge3" class="edge">
<title>signingengine&#45;&gt;skilltree</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M991.07,-1417.8C1011.3,-1421.2 1031.7,-1424.4 1051.3,-1427 1166.4,-1442.5 1296.7,-1453.8 1397.5,-1461.2"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="1397.1,-1463.8 1404.78,-1461.77 1397.51,-1458.57 1397.1,-1463.8"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1061.6,-1460.2 1061.6,-1499.8 1085.6,-1499.8 1085.6,-1460.2 1061.6,-1460.2"/>
<text xml:space="preserve" text-anchor="start" x="1069.71" y="-1476.8" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">1</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1088.6,-1460.2 1088.6,-1499.8 1337.4,-1499.8 1337.4,-1460.2 1088.6,-1460.2"/>
<text xml:space="preserve" text-anchor="start" x="1091.6" y="-1482.8" font-family="Arial" font-size="14.00" fill="#c9c9c9">Reads and hashes every file of the skill</text>
<text xml:space="preserve" text-anchor="start" x="1179.54" y="-1466" font-family="Arial" font-size="14.00" fill="#c9c9c9">(steps 1&#45;2)</text>
</g>
<!-- signingengine&#45;&gt;skilltree -->
<g id="edge4" class="edge">
<title>signingengine&#45;&gt;skilltree</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M991.14,-1356.2C1094.1,-1341.8 1230.5,-1333.2 1347.7,-1361.2 1365.3,-1365.4 1383.2,-1371.3 1400.7,-1378.2"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="1399.56,-1380.57 1407.5,-1380.96 1401.54,-1375.71 1399.56,-1380.57"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1093.12,-1364.2 1093.12,-1397 1117.12,-1397 1117.12,-1364.2 1093.12,-1364.2"/>
<text xml:space="preserve" text-anchor="start" x="1101.23" y="-1377.4" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">6</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1120.12,-1364.2 1120.12,-1397 1305.88,-1397 1305.88,-1364.2 1120.12,-1364.2"/>
<text xml:space="preserve" text-anchor="start" x="1123.12" y="-1375" font-family="Arial" font-size="14.00" fill="#c9c9c9">Computes the digest (step 5)</text>
</g>
<!-- signingengine&#45;&gt;manifestreader -->
<g id="edge5" class="edge">
<title>signingengine&#45;&gt;manifestreader</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M884.64,-1476.7C923.45,-1535.4 981.55,-1609.1 1051.3,-1653 1464.9,-1913.5 1642.4,-1843.1 2130.8,-1863 2423.2,-1874.9 2524.9,-1902.7 2781.5,-1762 2825.4,-1737.9 2868.5,-1704.1 2904.6,-1671.8"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="2906.21,-1673.88 2910.05,-1666.92 2902.71,-1669.97 2906.21,-1673.88"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1798.41,-1863.8 1798.41,-1903.4 1822.41,-1903.4 1822.41,-1863.8 1798.41,-1863.8"/>
<text xml:space="preserve" text-anchor="start" x="1806.52" y="-1880.4" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">3</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1825.41,-1863.8 1825.41,-1903.4 2060.19,-1903.4 2060.19,-1863.8 1825.41,-1863.8"/>
<text xml:space="preserve" text-anchor="start" x="1828.41" y="-1886.4" font-family="Arial" font-size="14.00" fill="#c9c9c9">Reads skill_id and skill_version (step</text>
<text xml:space="preserve" text-anchor="start" x="1936.58" y="-1869.6" font-family="Arial" font-size="14.00" fill="#c9c9c9">3)</text>
</g>
<!-- signingengine&#45;&gt;sidecarmanager -->
<g id="edge6" class="edge">
<title>signingengine&#45;&gt;sidecarmanager</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M954.08,-1476.9C984.69,-1496.5 1018.3,-1515.7 1051.3,-1530 1200.9,-1594.8 1245.8,-1597.5 1407.7,-1617 2013.9,-1689.9 2290.7,-1970.2 2781.5,-1607 2848.3,-1557.6 2802.9,-1503.6 2841.5,-1430 2862.6,-1389.9 2890.8,-1349.1 2917.6,-1314.1"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="2919.65,-1315.74 2922.15,-1308.2 2915.49,-1312.53 2919.65,-1315.74"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1799.96,-1765.9 1799.96,-1805.5 1823.96,-1805.5 1823.96,-1765.9 1799.96,-1765.9"/>
<text xml:space="preserve" text-anchor="start" x="1808.07" y="-1782.5" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">5</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1826.96,-1765.9 1826.96,-1805.5 2058.64,-1805.5 2058.64,-1765.9 1826.96,-1765.9"/>
<text xml:space="preserve" text-anchor="start" x="1829.96" y="-1788.5" font-family="Arial" font-size="14.00" fill="#c9c9c9">Refuses to replace a sidecar without</text>
<text xml:space="preserve" text-anchor="start" x="1896.9" y="-1771.7" font-family="Arial" font-size="14.00" fill="#c9c9c9">&#45;&#45;force (step 4)</text>
</g>
<!-- signingengine&#45;&gt;sidecarmanager -->
<g id="edge7" class="edge">
<title>signingengine&#45;&gt;sidecarmanager</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M990.99,-1330.2C1011.1,-1324.6 1031.5,-1319.6 1051.3,-1316 1700.6,-1196.3 2490.8,-1200.9 2831.2,-1209.9"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="2831,-1212.52 2838.57,-1210.11 2831.15,-1207.27 2831,-1212.52"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1790.74,-1230.6 1790.74,-1263.4 1822.31,-1263.4 1822.31,-1230.6 1790.74,-1230.6"/>
<text xml:space="preserve" text-anchor="start" x="1798.74" y="-1243.8" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">13</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1825.31,-1230.6 1825.31,-1263.4 2067.86,-1263.4 2067.86,-1230.6 1825.31,-1230.6"/>
<text xml:space="preserve" text-anchor="start" x="1828.31" y="-1241.4" font-family="Arial" font-size="14.00" fill="#c9c9c9">Assembles the sidecar fields (step 10)</text>
</g>
<!-- signingengine&#45;&gt;authhandler -->
<g id="edge8" class="edge">
<title>signingengine&#45;&gt;authhandler</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M877.77,-1297.2C915.58,-1231.5 975.4,-1145.2 1051.3,-1094.2 1154.2,-1025 1290.9,-991.48 1397.6,-975.24"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="1397.77,-977.87 1404.81,-974.17 1397,-972.68 1397.77,-977.87"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1074.83,-1097.2 1074.83,-1130 1098.83,-1130 1098.83,-1097.2 1074.83,-1097.2"/>
<text xml:space="preserve" text-anchor="start" x="1082.94" y="-1110.4" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">7</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1101.83,-1097.2 1101.83,-1130 1324.17,-1130 1324.17,-1097.2 1101.83,-1097.2"/>
<text xml:space="preserve" text-anchor="start" x="1104.83" y="-1108" font-family="Arial" font-size="14.00" fill="#c9c9c9">Requests an identity token (step 6)</text>
</g>
<!-- signingengine&#45;&gt;sigstoresigner -->
<g id="edge9" class="edge">
<title>signingengine&#45;&gt;sigstoresigner</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M863.13,-1297.2C899.6,-1197.9 966.22,-1035.5 1051.3,-911.4 1167.5,-741.83 1339.7,-576.71 1452.6,-476.67"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="1454.1,-478.85 1457.94,-471.9 1450.6,-474.94 1454.1,-478.85"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1054.3,-914.4 1054.3,-954 1085.87,-954 1085.87,-914.4 1054.3,-914.4"/>
<text xml:space="preserve" text-anchor="start" x="1062.3" y="-931" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">10</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1088.87,-914.4 1088.87,-954 1344.7,-954 1344.7,-914.4 1088.87,-914.4"/>
<text xml:space="preserve" text-anchor="start" x="1091.87" y="-937" font-family="Arial" font-size="14.00" fill="#c9c9c9">Has the digest signed and logged (steps</text>
<text xml:space="preserve" text-anchor="start" x="1204.34" y="-920.2" font-family="Arial" font-size="14.00" fill="#c9c9c9">7&#45;9)</text>
</g>
<!-- skilltree&#45;&gt;skillfiles -->
<g id="edge10" class="edge">
<title>skilltree&#45;&gt;skillfiles</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M1727.4,-1472C1843.6,-1472 2001,-1472 2119.7,-1472"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="2119.47,-1474.63 2126.97,-1472 2119.47,-1469.38 2119.47,-1474.63"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1838.49,-1475 1838.49,-1507.8 1862.49,-1507.8 1862.49,-1475 1838.49,-1475"/>
<text xml:space="preserve" text-anchor="start" x="1846.6" y="-1488.2" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">2</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1865.49,-1475 1865.49,-1507.8 2020.11,-1507.8 2020.11,-1475 1865.49,-1475"/>
<text xml:space="preserve" text-anchor="start" x="1868.49" y="-1485.8" font-family="Arial" font-size="14.00" fill="#c9c9c9">Reads the skill directory</text>
</g>
<!-- authhandler&#45;&gt;github -->
<g id="edge13" class="edge">
<title>authhandler&#45;&gt;github</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M1727.4,-960C1843.9,-960 2001.8,-960 2120.6,-960"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="2120.37,-962.63 2127.87,-960 2120.37,-957.38 2120.37,-962.63"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1798.82,-963 1798.82,-1002.6 1822.82,-1002.6 1822.82,-963 1798.82,-963"/>
<text xml:space="preserve" text-anchor="start" x="1806.92" y="-979.6" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">8</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1825.82,-963 1825.82,-1002.6 2059.78,-1002.6 2059.78,-963 1825.82,-963"/>
<text xml:space="preserve" text-anchor="start" x="1828.82" y="-985.6" font-family="Arial" font-size="14.00" fill="#c9c9c9">CI: ambient OIDC token from GitHub</text>
<text xml:space="preserve" text-anchor="start" x="1919.84" y="-968.8" font-family="Arial" font-size="14.00" fill="#c9c9c9">Actions</text>
</g>
<!-- authhandler&#45;&gt;sigstoredex -->
<g id="edge14" class="edge">
<title>authhandler&#45;&gt;sigstoredex</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M1727.4,-896.18C1844.1,-849.25 2002.4,-785.59 2121.3,-737.77"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="2122.11,-740.27 2128.09,-735.05 2120.15,-735.4 2122.11,-740.27"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1804.25,-869.2 1804.25,-908.8 1828.25,-908.8 1828.25,-869.2 1804.25,-869.2"/>
<text xml:space="preserve" text-anchor="start" x="1812.36" y="-885.8" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">9</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1831.25,-869.2 1831.25,-908.8 2054.35,-908.8 2054.35,-869.2 1831.25,-869.2"/>
<text xml:space="preserve" text-anchor="start" x="1834.25" y="-891.8" font-family="Arial" font-size="14.00" fill="#c9c9c9">Otherwise: browser sign&#45;in through</text>
<text xml:space="preserve" text-anchor="start" x="1902.73" y="-875" font-family="Arial" font-size="14.00" fill="#c9c9c9">Sigstore Dex</text>
</g>
<!-- sigstoresigner&#45;&gt;fulcio -->
<g id="edge15" class="edge">
<title>sigstoresigner&#45;&gt;fulcio</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M1727.4,-380C1843.9,-380 2001.8,-380 2120.6,-380"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="2120.37,-382.63 2127.87,-380 2120.37,-377.38 2120.37,-382.63"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1802.41,-383 1802.41,-422.6 1833.99,-422.6 1833.99,-383 1802.41,-383"/>
<text xml:space="preserve" text-anchor="start" x="1810.41" y="-399.6" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">11</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1836.99,-383 1836.99,-422.6 2056.19,-422.6 2056.19,-383 1836.99,-383"/>
<text xml:space="preserve" text-anchor="start" x="1839.99" y="-405.6" font-family="Arial" font-size="14.00" fill="#c9c9c9">Gets a short&#45;lived certificate for an</text>
<text xml:space="preserve" text-anchor="start" x="1900.67" y="-388.8" font-family="Arial" font-size="14.00" fill="#c9c9c9">ephemeral key</text>
</g>
<!-- sigstoresigner&#45;&gt;rekor -->
<g id="edge16" class="edge">
<title>sigstoresigner&#45;&gt;rekor</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M1727.4,-316.18C1844.1,-269.25 2002.4,-205.59 2121.3,-157.77"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="2122.11,-160.27 2128.09,-155.05 2120.15,-155.4 2122.11,-160.27"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1793.06,-289.2 1793.06,-322 1824.63,-322 1824.63,-289.2 1793.06,-289.2"/>
<text xml:space="preserve" text-anchor="start" x="1801.06" y="-302.4" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">12</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1827.63,-289.2 1827.63,-322 2065.54,-322 2065.54,-289.2 1827.63,-289.2"/>
<text xml:space="preserve" text-anchor="start" x="1830.63" y="-300" font-family="Arial" font-size="14.00" fill="#c9c9c9">Logs the signature in Rekor version 1</text>
</g>
<!-- skillfiles&#45;&gt;manifestreader -->
<g id="edge11" class="edge">
<title>skillfiles&#45;&gt;manifestreader</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M2462.1,-1496.7C2577.5,-1513.5 2728.9,-1535.5 2841.8,-1551.9"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="2462.6,-1494.12 2454.8,-1495.64 2461.84,-1499.31 2462.6,-1494.12"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="2566.29,-1544.7 2566.29,-1577.5 2590.29,-1577.5 2590.29,-1544.7 2566.29,-1544.7"/>
<text xml:space="preserve" text-anchor="start" x="2574.4" y="-1557.9" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">4</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="2593.29,-1544.7 2593.29,-1577.5 2726.11,-1577.5 2726.11,-1544.7 2593.29,-1544.7"/>
<text xml:space="preserve" text-anchor="start" x="2596.29" y="-1555.5" font-family="Arial" font-size="14.00" fill="#c9c9c9">Reads skillsign.yaml</text>
</g>
<!-- skillfiles&#45;&gt;sidecarmanager -->
<g id="edge12" class="edge">
<title>skillfiles&#45;&gt;sidecarmanager</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M2461.4,-1410.7C2576.9,-1369 2728.7,-1314.2 2841.8,-1273.3"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="2460.79,-1408.13 2454.64,-1413.16 2462.59,-1413.06 2460.79,-1408.13"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="2513.88,-1392.2 2513.88,-1431.8 2545.46,-1431.8 2545.46,-1392.2 2513.88,-1392.2"/>
<text xml:space="preserve" text-anchor="start" x="2521.88" y="-1408.8" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">14</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="2548.46,-1392.2 2548.46,-1431.8 2778.52,-1431.8 2778.52,-1392.2 2548.46,-1392.2"/>
<text xml:space="preserve" text-anchor="start" x="2551.46" y="-1414.8" font-family="Arial" font-size="14.00" fill="#c9c9c9">Writes SKILL.md.skillsign atomically</text>
<text xml:space="preserve" text-anchor="start" x="2635.86" y="-1398" font-family="Arial" font-size="14.00" fill="#c9c9c9">(step 11)</text>
</g>
</g>
</svg>
`;case`verificationFlow`:return`<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<!DOCTYPE svg PUBLIC "-//W3C//DTD SVG 1.1//EN"
 "http://www.w3.org/Graphics/SVG/1.1/DTD/svg11.dtd">
<!-- Generated by graphviz version 16.1.0 (0)
 -->
<!-- Pages: 1 -->
<svg width="3147pt" height="1048pt"
 viewBox="0.00 0.00 3147.00 1048.00" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">
<g id="graph0" class="graph" transform="scale(1 1) rotate(0) translate(15.05 1032.85)">
<!-- skillconsumer -->
<g id="node1" class="node">
<title>skillconsumer</title>
<polygon fill="#a35829" stroke="#7e451d" stroke-width="0" points="320.04,-649 0,-649 0,-469 320.04,-469 320.04,-649"/>
<text xml:space="preserve" text-anchor="start" x="92.78" y="-571" font-family="Arial" font-size="20.00" fill="#ffe0c2">Skill Consumer</text>
<text xml:space="preserve" text-anchor="start" x="22.43" y="-548" font-family="Arial" font-size="15.00" fill="#f9b27c">A developer who installs and uses signed</text>
<text xml:space="preserve" text-anchor="start" x="89.99" y="-530" font-family="Arial" font-size="15.00" fill="#f9b27c">skills in Claude Code</text>
</g>
<!-- verificationengine -->
<g id="node2" class="node">
<title>verificationengine</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="1034.6,-649 714.56,-649 714.56,-469 1034.6,-469 1034.6,-649"/>
<text xml:space="preserve" text-anchor="start" x="791.2" y="-607.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Verification Engine</text>
<text xml:space="preserve" text-anchor="start" x="812.44" y="-586.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">ECDSA P&#45;256, X.509</text>
<text xml:space="preserve" text-anchor="start" x="788.7" y="-565.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">presentation/verify.py and</text>
<text xml:space="preserve" text-anchor="start" x="760.78" y="-547.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">domain/verify.py. Checks the files,</text>
<text xml:space="preserve" text-anchor="start" x="738.28" y="-529.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">signature, signed entry timestamp (SET),</text>
<text xml:space="preserve" text-anchor="start" x="734.52" y="-511.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">certificate chain, signer and issuer, skill_id</text>
<text xml:space="preserve" text-anchor="start" x="771.61" y="-493.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">owner and policy (Section 8.2).</text>
</g>
<!-- sidecarmanager -->
<g id="node3" class="node">
<title>sidecarmanager</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="1767.32,-760 1447.28,-760 1447.28,-580 1767.32,-580 1767.32,-760"/>
<text xml:space="preserve" text-anchor="start" x="1531.15" y="-709.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Sidecar Manager</text>
<text xml:space="preserve" text-anchor="start" x="1578.76" y="-688.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">YAML 1.2</text>
<text xml:space="preserve" text-anchor="start" x="1476.82" y="-667.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">domain/sidecar.py and infra/sidecar.py.</text>
<text xml:space="preserve" text-anchor="start" x="1480.16" y="-649.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">Version 2 sidecars of at most 512 KiB,</text>
<text xml:space="preserve" text-anchor="start" x="1478.06" y="-631.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">accepted only as sign writes them, and</text>
<text xml:space="preserve" text-anchor="start" x="1547.7" y="-613.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">written atomically.</text>
</g>
<!-- skilltree -->
<g id="node4" class="node">
<title>skilltree</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="3116.82,-888 2796.78,-888 2796.78,-708 3116.82,-708 3116.82,-888"/>
<text xml:space="preserve" text-anchor="start" x="2864.54" y="-846.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Skill Tree and Digest</text>
<text xml:space="preserve" text-anchor="start" x="2897.19" y="-825.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">SHA&#45;256, RFC 8785</text>
<text xml:space="preserve" text-anchor="start" x="2829.65" y="-804.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">domain/skill_tree.py, domain/digest.py</text>
<text xml:space="preserve" text-anchor="start" x="2840.51" y="-786.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">and infra/skill_tree.py. Walks a skill</text>
<text xml:space="preserve" text-anchor="start" x="2825.49" y="-768.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">directory without following links, hashes</text>
<text xml:space="preserve" text-anchor="start" x="2824.23" y="-750.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">every file but the sidecar, and computes</text>
<text xml:space="preserve" text-anchor="start" x="2817.66" y="-732.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">SHA&#45;256 over &quot;skillsign:v2&quot;, the canonical</text>
</g>
<!-- tufclient -->
<g id="node5" class="node">
<title>tufclient</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="1767.32,-470 1447.28,-470 1447.28,-290 1767.32,-290 1767.32,-470"/>
<text xml:space="preserve" text-anchor="start" x="1559.52" y="-419.8" font-family="Arial" font-size="20.00" fill="#eef2ff">TUF Client</text>
<text xml:space="preserve" text-anchor="start" x="1569.75" y="-398.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">TUF, HTTPS</text>
<text xml:space="preserve" text-anchor="start" x="1476.41" y="-377.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">infra/tuf.py. Gets the Sigstore trust root,</text>
<text xml:space="preserve" text-anchor="start" x="1465.16" y="-359.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">with the Fulcio certificates and Rekor keys.</text>
<text xml:space="preserve" text-anchor="start" x="1470.98" y="-341.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">If it cannot be refreshed, verification fails.</text>
<text xml:space="preserve" text-anchor="start" x="1478.48" y="-323.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">Cached data is used only with &#45;&#45;offline.</text>
</g>
<!-- rekorclient -->
<g id="node6" class="node">
<title>rekorclient</title>
<polygon fill="#6366f1" stroke="#4f46e5" stroke-width="0" points="1767.32,-180 1447.28,-180 1447.28,0 1767.32,0 1767.32,-180"/>
<text xml:space="preserve" text-anchor="start" x="1552.28" y="-129.8" font-family="Arial" font-size="20.00" fill="#eef2ff">Rekor Client</text>
<text xml:space="preserve" text-anchor="start" x="1565.05" y="-108.8" font-family="Arial" font-size="13.00" fill="#c7d2fe">HTTPS, JSON</text>
<text xml:space="preserve" text-anchor="start" x="1478.91" y="-87.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">infra/rekor.py. Checks the signed entry</text>
<text xml:space="preserve" text-anchor="start" x="1469.73" y="-69.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">timestamp against the Rekor keys, and in</text>
<text xml:space="preserve" text-anchor="start" x="1481.41" y="-51.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">strict mode fetches the log entry by its</text>
<text xml:space="preserve" text-anchor="start" x="1587.29" y="-33.2" font-family="Arial" font-size="15.00" fill="#c7d2fe">index.</text>
</g>
<!-- skillfiles -->
<g id="node7" class="node">
<title>skillfiles</title>
<path fill="#3b82f6" stroke="#2563eb" stroke-width="2" d="M2489.12,-743.64C2489.12,-752.67 2417.4,-760 2329.1,-760 2240.8,-760 2169.08,-752.67 2169.08,-743.64 2169.08,-743.64 2169.08,-596.36 2169.08,-596.36 2169.08,-587.33 2240.8,-580 2329.1,-580 2417.4,-580 2489.12,-587.33 2489.12,-596.36 2489.12,-596.36 2489.12,-743.64 2489.12,-743.64"/>
<path fill="none" stroke="#2563eb" stroke-width="2" d="M2489.12,-743.64C2489.12,-734.61 2417.4,-727.27 2329.1,-727.27 2240.8,-727.27 2169.08,-734.61 2169.08,-743.64"/>
<text xml:space="preserve" text-anchor="start" x="2265.19" y="-700.8" font-family="Arial" font-size="20.00" fill="#eff6ff">Skill File Store</text>
<text xml:space="preserve" text-anchor="start" x="2277.8" y="-679.8" font-family="Arial" font-size="13.00" fill="#bfdbfe">Local File System</text>
<text xml:space="preserve" text-anchor="start" x="2200.31" y="-658.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">Skill directories with their skillsign.yaml</text>
<text xml:space="preserve" text-anchor="start" x="2188.62" y="-640.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">manifests and .skillsign sidecars, and trust</text>
<text xml:space="preserve" text-anchor="start" x="2294.5" y="-622.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">policy files</text>
</g>
<!-- tuf -->
<g id="node8" class="node">
<title>tuf</title>
<polygon fill="#64748b" stroke="#475569" stroke-width="0" points="2489.12,-470 2169.08,-470 2169.08,-290 2489.12,-290 2489.12,-470"/>
<text xml:space="preserve" text-anchor="start" x="2285.76" y="-392" font-family="Arial" font-size="20.00" fill="#f8fafc">TUF Root</text>
<text xml:space="preserve" text-anchor="start" x="2210.3" y="-369" font-family="Arial" font-size="15.00" fill="#cbd5e1">The Update Framework root of trust</text>
<text xml:space="preserve" text-anchor="start" x="2224.05" y="-351" font-family="Arial" font-size="15.00" fill="#cbd5e1">distributing Sigstore public keys</text>
</g>
<!-- tufcache -->
<g id="node9" class="node">
<title>tufcache</title>
<path fill="#3b82f6" stroke="#2563eb" stroke-width="2" d="M2489.12,-163.64C2489.12,-172.67 2417.4,-180 2329.1,-180 2240.8,-180 2169.08,-172.67 2169.08,-163.64 2169.08,-163.64 2169.08,-16.36 2169.08,-16.36 2169.08,-7.33 2240.8,0 2329.1,0 2417.4,0 2489.12,-7.33 2489.12,-16.36 2489.12,-16.36 2489.12,-163.64 2489.12,-163.64"/>
<path fill="none" stroke="#2563eb" stroke-width="2" d="M2489.12,-163.64C2489.12,-154.61 2417.4,-147.27 2329.1,-147.27 2240.8,-147.27 2169.08,-154.61 2169.08,-163.64"/>
<text xml:space="preserve" text-anchor="start" x="2254.08" y="-120.8" font-family="Arial" font-size="20.00" fill="#eff6ff">TUF Root Cache</text>
<text xml:space="preserve" text-anchor="start" x="2277.8" y="-99.8" font-family="Arial" font-size="13.00" fill="#bfdbfe">Local File System</text>
<text xml:space="preserve" text-anchor="start" x="2190.28" y="-78.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">Sigstore trust data that the sigstore library</text>
<text xml:space="preserve" text-anchor="start" x="2190.28" y="-60.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">fetches and keeps. With &#45;&#45;offline it is used</text>
<text xml:space="preserve" text-anchor="start" x="2292.82" y="-42.2" font-family="Arial" font-size="15.00" fill="#bfdbfe">unchecked</text>
</g>
<!-- skillconsumer&#45;&gt;verificationengine -->
<g id="edge1" class="edge">
<title>skillconsumer&#45;&gt;verificationengine</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M319.6,-559C433.85,-559 587.79,-559 704.39,-559"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="704.32,-561.63 711.82,-559 704.32,-556.38 704.32,-561.63"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="394.1,-562 394.1,-635.2 418.1,-635.2 418.1,-562 394.1,-562"/>
<text xml:space="preserve" text-anchor="start" x="402.21" y="-595.4" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">0</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="421.1,-562 421.1,-635.2 640.5,-635.2 640.5,-562 421.1,-562"/>
<text xml:space="preserve" text-anchor="start" x="441.72" y="-618.2" font-family="Arial" font-size="14.00" fill="#c9c9c9">Runs: skillsign verify &#45;&#45;signer</text>
<text xml:space="preserve" text-anchor="start" x="424.1" y="-601.4" font-family="Arial" font-size="14.00" fill="#c9c9c9">you@example.com &#45;&#45;signer&#45;issuer</text>
<text xml:space="preserve" text-anchor="start" x="439.35" y="-584.6" font-family="Arial" font-size="14.00" fill="#c9c9c9">https://github.com/login/oauth</text>
<text xml:space="preserve" text-anchor="start" x="496.17" y="-567.8" font-family="Arial" font-size="14.00" fill="#c9c9c9">./SKILL.md</text>
</g>
<!-- skillconsumer&#45;&gt;verificationengine -->
<g id="edge2" class="edge">
<title>skillconsumer&#45;&gt;verificationengine</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M329.71,-497.18C346.54,-492.8 363.51,-489.07 380.04,-486.4 500.49,-466.96 534.11,-466.96 654.56,-486.4 674.34,-489.59 694.74,-494.31 714.78,-499.83"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="329.32,-494.57 322.75,-499.05 330.68,-499.64 329.32,-494.57"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="383.04,-489.4 383.04,-529 414.61,-529 414.61,-489.4 383.04,-489.4"/>
<text xml:space="preserve" text-anchor="start" x="391.04" y="-506" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">12</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="417.61,-489.4 417.61,-529 651.56,-529 651.56,-489.4 417.61,-489.4"/>
<text xml:space="preserve" text-anchor="start" x="420.61" y="-512" font-family="Arial" font-size="14.00" fill="#c9c9c9">VERIFIED (exit 0) or a failure with its</text>
<text xml:space="preserve" text-anchor="start" x="506.57" y="-495.2" font-family="Arial" font-size="14.00" fill="#c9c9c9">exit code</text>
</g>
<!-- verificationengine&#45;&gt;verificationengine -->
<g id="edge3" class="edge">
<title>verificationengine&#45;&gt;verificationengine</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M853.88,-648.98C848.78,-705.28 855.68,-759 874.58,-759 892.34,-759 899.51,-711.58 896.08,-659.17"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="898.72,-659.27 895.52,-652 893.49,-659.68 898.72,-659.27"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="758.47,-762 758.47,-794.8 782.47,-794.8 782.47,-762 758.47,-762"/>
<text xml:space="preserve" text-anchor="start" x="766.58" y="-775.2" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">8</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="785.47,-762 785.47,-794.8 990.69,-794.8 990.69,-762 785.47,-762"/>
<text xml:space="preserve" text-anchor="start" x="788.47" y="-772.8" font-family="Arial" font-size="14.00" fill="#c9c9c9">Digest and signature (steps 4&#45;6)</text>
</g>
<!-- verificationengine&#45;&gt;verificationengine -->
<g id="edge4" class="edge">
<title>verificationengine&#45;&gt;verificationengine</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M841.62,-648.65C818.59,-750.93 829.57,-869 874.58,-869 918.1,-869 929.81,-758.64 909.73,-658.88"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="912.31,-658.4 908.18,-651.61 907.18,-659.49 912.31,-658.4"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="752.75,-872 752.75,-904.8 784.32,-904.8 784.32,-872 752.75,-872"/>
<text xml:space="preserve" text-anchor="start" x="760.75" y="-885.2" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">10</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="787.32,-872 787.32,-904.8 996.41,-904.8 996.41,-872 787.32,-872"/>
<text xml:space="preserve" text-anchor="start" x="790.32" y="-882.8" font-family="Arial" font-size="14.00" fill="#c9c9c9">Certificate and signer (steps 8&#45;9)</text>
</g>
<!-- verificationengine&#45;&gt;verificationengine -->
<g id="edge5" class="edge">
<title>verificationengine&#45;&gt;verificationengine</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M834.01,-648.97C788.35,-793.49 801.88,-979 874.58,-979 945.65,-979 960.18,-801.73 918.15,-658.76"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="920.75,-658.27 916.04,-651.87 915.72,-659.8 920.75,-658.27"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="782.71,-982 782.71,-1014.8 814.28,-1014.8 814.28,-982 782.71,-982"/>
<text xml:space="preserve" text-anchor="start" x="790.71" y="-995.2" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">11</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="817.28,-982 817.28,-1014.8 966.45,-1014.8 966.45,-982 817.28,-982"/>
<text xml:space="preserve" text-anchor="start" x="820.28" y="-992.8" font-family="Arial" font-size="14.00" fill="#c9c9c9">skill_id owner (step 11)</text>
</g>
<!-- verificationengine&#45;&gt;sidecarmanager -->
<g id="edge6" class="edge">
<title>verificationengine&#45;&gt;sidecarmanager</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M1034.6,-583.15C1153.5,-601.22 1315.9,-625.88 1437.2,-644.31"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="1436.5,-646.86 1444.31,-645.39 1437.29,-641.67 1436.5,-646.86"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1099.12,-637.1 1099.12,-669.9 1123.12,-669.9 1123.12,-637.1 1099.12,-637.1"/>
<text xml:space="preserve" text-anchor="start" x="1107.22" y="-650.3" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">1</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1126.12,-637.1 1126.12,-669.9 1382.68,-669.9 1382.68,-637.1 1126.12,-637.1"/>
<text xml:space="preserve" text-anchor="start" x="1129.12" y="-647.9" font-family="Arial" font-size="14.00" fill="#c9c9c9">Finds and parses the sidecar (steps 1&#45;2)</text>
</g>
<!-- verificationengine&#45;&gt;skilltree -->
<g id="edge7" class="edge">
<title>verificationengine&#45;&gt;skilltree</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M1003.3,-648.95C1032.5,-667.31 1064,-685.44 1094.6,-700 1243.5,-770.76 1284.5,-788.83 1447.3,-815 1928.1,-892.31 2506.3,-848.34 2786.8,-818.49"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="2786.82,-821.13 2793.99,-817.71 2786.25,-815.91 2786.82,-821.13"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1830.3,-861.27 1830.3,-900.87 1854.3,-900.87 1854.3,-861.27 1830.3,-861.27"/>
<text xml:space="preserve" text-anchor="start" x="1838.41" y="-877.87" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">3</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1857.3,-861.27 1857.3,-900.87 2106.1,-900.87 2106.1,-861.27 1857.3,-861.27"/>
<text xml:space="preserve" text-anchor="start" x="1860.3" y="-883.87" font-family="Arial" font-size="14.00" fill="#c9c9c9">Reads and hashes every file of the skill</text>
<text xml:space="preserve" text-anchor="start" x="1957.97" y="-867.07" font-family="Arial" font-size="14.00" fill="#c9c9c9">(step 3)</text>
</g>
<!-- verificationengine&#45;&gt;tufclient -->
<g id="edge8" class="edge">
<title>verificationengine&#45;&gt;tufclient</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M1034.6,-520.05C1153.5,-490.91 1315.9,-451.15 1437.2,-421.43"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="1437.7,-424.01 1444.36,-419.67 1436.45,-418.91 1437.7,-424.01"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1140.75,-504.1 1140.75,-536.9 1164.75,-536.9 1164.75,-504.1 1140.75,-504.1"/>
<text xml:space="preserve" text-anchor="start" x="1148.86" y="-517.3" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">5</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1167.75,-504.1 1167.75,-536.9 1341.05,-536.9 1341.05,-504.1 1167.75,-504.1"/>
<text xml:space="preserve" text-anchor="start" x="1170.75" y="-514.9" font-family="Arial" font-size="14.00" fill="#c9c9c9">Gets the Sigstore trust root</text>
</g>
<!-- verificationengine&#45;&gt;rekorclient -->
<g id="edge9" class="edge">
<title>verificationengine&#45;&gt;rekorclient</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M967.6,-469.18C1005.3,-434.64 1050.5,-396.16 1094.6,-365.4 1203.5,-289.51 1335.5,-218.91 1438.2,-168.19"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="1439.12,-170.66 1444.69,-164.99 1436.8,-165.95 1439.12,-170.66"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1097.57,-368.4 1097.57,-408 1121.57,-408 1121.57,-368.4 1097.57,-368.4"/>
<text xml:space="preserve" text-anchor="start" x="1105.67" y="-385" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">9</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1124.57,-368.4 1124.57,-408 1384.23,-408 1384.23,-368.4 1124.57,-368.4"/>
<text xml:space="preserve" text-anchor="start" x="1127.57" y="-391" font-family="Arial" font-size="14.00" fill="#c9c9c9">Checks the signed entry timestamp (step</text>
<text xml:space="preserve" text-anchor="start" x="1248.18" y="-374.2" font-family="Arial" font-size="14.00" fill="#c9c9c9">7)</text>
</g>
<!-- sidecarmanager&#45;&gt;skillfiles -->
<g id="edge10" class="edge">
<title>sidecarmanager&#45;&gt;skillfiles</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M1767.2,-670C1882.9,-670 2039.5,-670 2157.9,-670"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="2157.57,-672.63 2165.07,-670 2157.57,-667.38 2157.57,-672.63"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1872.33,-673 1872.33,-705.8 1896.33,-705.8 1896.33,-673 1872.33,-673"/>
<text xml:space="preserve" text-anchor="start" x="1880.44" y="-686.2" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">2</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1899.33,-673 1899.33,-705.8 2064.07,-705.8 2064.07,-673 1899.33,-673"/>
<text xml:space="preserve" text-anchor="start" x="1902.33" y="-683.8" font-family="Arial" font-size="14.00" fill="#c9c9c9">Reads SKILL.md.skillsign</text>
</g>
<!-- tufclient&#45;&gt;tuf -->
<g id="edge12" class="edge">
<title>tufclient&#45;&gt;tuf</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M1767.2,-380C1883.3,-380 2040.6,-380 2159.1,-380"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="2158.87,-382.63 2166.37,-380 2158.87,-377.38 2158.87,-382.63"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1873.11,-383 1873.11,-415.8 1897.11,-415.8 1897.11,-383 1873.11,-383"/>
<text xml:space="preserve" text-anchor="start" x="1881.22" y="-396.2" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">6</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1900.11,-383 1900.11,-415.8 2063.29,-415.8 2063.29,-383 1900.11,-383"/>
<text xml:space="preserve" text-anchor="start" x="1903.11" y="-393.8" font-family="Arial" font-size="14.00" fill="#c9c9c9">Refreshes TUF metadata</text>
</g>
<!-- tufclient&#45;&gt;tufcache -->
<g id="edge13" class="edge">
<title>tufclient&#45;&gt;tufcache</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M1767.2,-316C1883.2,-269.27 2040.2,-206.01 2158.6,-158.3"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="2159.32,-160.84 2165.29,-155.59 2157.36,-155.97 2159.32,-160.84"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1889.05,-289.2 1889.05,-322 1913.05,-322 1913.05,-289.2 1889.05,-289.2"/>
<text xml:space="preserve" text-anchor="start" x="1897.16" y="-302.4" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">7</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="1916.05,-289.2 1916.05,-322 2047.35,-322 2047.35,-289.2 1916.05,-289.2"/>
<text xml:space="preserve" text-anchor="start" x="1919.05" y="-300" font-family="Arial" font-size="14.00" fill="#c9c9c9">Keeps the trust data</text>
</g>
<!-- skillfiles&#45;&gt;skilltree -->
<g id="edge11" class="edge">
<title>skillfiles&#45;&gt;skilltree</title>
<path fill="none" stroke="#8d8d8d" stroke-width="2" stroke-dasharray="5,2" d="M2500.3,-704.82C2592.7,-723.72 2706.2,-746.94 2796.8,-765.47"/>
<polygon fill="#8d8d8d" stroke="#8d8d8d" stroke-width="2" points="2500.84,-702.25 2492.97,-703.32 2499.79,-707.39 2500.84,-702.25"/>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="2552.19,-755.94 2552.19,-788.74 2576.19,-788.74 2576.19,-755.94 2552.19,-755.94"/>
<text xml:space="preserve" text-anchor="start" x="2560.3" y="-769.14" font-family="Arial" font-weight="bold" font-size="14.00" fill="#c9c9c9">4</text>
<polygon fill="#18191b" fill-opacity="0.627451" stroke="none" points="2579.19,-755.94 2579.19,-788.74 2733.81,-788.74 2733.81,-755.94 2579.19,-755.94"/>
<text xml:space="preserve" text-anchor="start" x="2582.19" y="-766.74" font-family="Arial" font-size="14.00" fill="#c9c9c9">Reads the skill directory</text>
</g>
</g>
</svg>
`;default:throw Error(`Unknown viewId: `+e)}};export{e as dotSource,t as svgSource};