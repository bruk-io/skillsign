# SkillSign

Cryptographic signing and verification for Claude Code SKILL.md files using [Sigstore](https://sigstore.dev) keyless signing.

Sign skills with your GitHub or email sign-in, or a GitHub Actions workflow, with no long-lived keys. Verify who signed a skill and that it is unchanged before you use it. Every signature is recorded in a public transparency log.

## What VERIFIED does not tell you

- **That the signature still stands.** A signature cannot be withdrawn. Revocation is not built.
- **That it is the release you meant.** An older genuine release of a skill still verifies, and so does another skill from the same signer put at its path. If that matters, compare `skill_id` and `skill_version` from the JSON output (`skillsign --format json verify ...`) with the ones you expect.
- **Who called a reusable workflow.** Its signature is credited to the owner of the workflow, not to the repository that called it. A policy rule with `signer_repo` limits the caller.
- **That anything checks before loading.** Nothing makes a tool verify a skill before it loads it. The [Claude Code hook](#claude-code-hook) is best effort unless it is in managed settings.

## Quick Start

You need Python 3.15+, [uv](https://docs.astral.sh/uv/) and git, on macOS or Linux. Installing from the clone is the only way today: a PyPI package (and with it `uvx`) and a Homebrew tap are planned.

The published site, skillsign.ai, is out of date, and SkillSign is not on PyPI: do not install `skillsign` from there.

```bash
git clone https://github.com/bruk-io/skillsign.git
cd skillsign
uv sync
uv run skillsign --version

# A skill to try: a directory with a SKILL.md and a skillsign.yaml
mkdir ../my-skill
printf '# My skill\n' > ../my-skill/SKILL.md
printf 'skill_id: github.com/your-name/my-skill\nskill_version: 1.0.0\n' > ../my-skill/skillsign.yaml

# Sign it (opens a browser to sign in)
uv run skillsign sign ../my-skill/SKILL.md

# Verify it, stating who you expect to have signed it
uv run skillsign verify \
  --signer you@example.com \
  --signer-issuer https://github.com/login/oauth \
  ../my-skill/SKILL.md
```

Replace `you@example.com` with the address of your sign-in, and the issuer with that of your provider. `uv run skillsign auth login` shows both. It keeps no session: `sign` opens its own sign-in.

When the file names come from a wildcard or a list, put `--` before them so none is read as an option.

## Trust Policies and Offline Use

Instead of one signer, you can trust the GitHub Actions workflows of an organisation, or write a policy file that names who may sign what (see Section 10 of the specification):

```bash
# Any workflow in any repository of the organisation
uv run skillsign verify --signer-org my-company ../my-skill/SKILL.md

# A policy file, pinned by its digest if you like (--policy-digest sha256:<hex>)
uv run skillsign verify --policy .skillsign-policy.yaml ../my-skill/SKILL.md

# --signer-org passes only a signature made by a workflow of that organisation.
# No network request: the local Sigstore cache is trusted without being checked
uv run skillsign verify --offline --signer-org my-company ../my-skill/SKILL.md
```

```yaml
# .skillsign-policy.yaml
version: 1
default: deny
rules:
  - allow:
      signer: you@example.com
      issuer: https://github.com/login/oauth
```

An organisation is wider than a signer: any of its repositories and workflows counts, and so does anyone who can call a public reusable workflow of it that signs what it is given. Whoever can write your Sigstore cache can forge any signer offline. Read the specification's security considerations before relying on either.

To verify every skill of a repository in GitHub Actions, copy the [CI example](https://github.com/bruk-io/skillsign/tree/main/example/ci): a workflow and a policy file. The workflow pins a SkillSign commit from before policy rules had `signer_repo` and `signer_ref`: with either in your policy, the job fails with exit code 10. To use them, change its `ref:` to the full id of a later SkillSign commit that you have reviewed.

## Claude Code Hook

`skillsign hook claude-code` verifies a skill before Claude Code loads it, both when Claude calls the `Skill` tool and when you type a slash command. Its exit `2` means **blocked**, whatever the result was, unlike `verify`, where `2` means UNSIGNED.

It needs **Claude Code v2.1.295 or later**, the first version with `"onFailure": "block"`. An older one loads the skill when the hook times out or cannot start.

Install `skillsign` where Claude Code can run it (from a clone: `uv tool install --python 3.15 .`), then add this to the project's `.claude/settings.json`:

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Skill",
        "hooks": [
          {
            "type": "command",
            "command": "skillsign",
            "args": [
              "hook", "claude-code",
              "--signer", "you@example.com",
              "--signer-issuer", "https://github.com/login/oauth"
            ],
            "onFailure": "block"
          }
        ]
      }
    ],
    "UserPromptExpansion": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "skillsign",
            "args": [
              "hook", "claude-code",
              "--signer", "you@example.com",
              "--signer-issuer", "https://github.com/login/oauth"
            ],
            "onFailure": "block"
          }
        ]
      }
    ]
  }
}
```

To use a policy, replace the `--signer` and `--signer-issuer` arguments in both places with one of these. A relative path is refused, because the hook runs wherever Claude has moved.

```json
"--policy", "/etc/skillsign/policy.yaml"
```

```json
"--policy", "${CLAUDE_PROJECT_DIR}/.skillsign-policy.yaml",
"--policy-digest", "sha256:<hex of the file>"
```

The first is an absolute path outside any repository. The second is a file in the project, so pin it with its digest (`shasum -a 256 .skillsign-policy.yaml`). Whoever can edit the policy, or the settings that name it, controls what the hook trusts.

The hook runs in the project, so register the installed command as above. Do not run it through `uv run` or `python -m skillsign`: both can run a file of the project in place of SkillSign. `"command": "skillsign"` is looked up on `PATH`, so a `PATH` with an entry that is empty, relative or inside the project, such as an activated virtual environment there, can do the same with a file named `skillsign`. An absolute path avoids it. The hook does not work on Windows, where a bare name can also be found in the current directory.

### It is best effort unless it is in managed settings

- **A settings file can turn it off.** With `"disableAllHooks": true` in a project's settings, a user or project hook does not run and the skill loads. Only hooks in [managed settings](https://code.claude.com/docs/en/settings) cannot be turned off that way. A user or project install is best effort. A managed install can still be silenced through its environment (see below).
- **A project install covers only sessions started where that settings file is.** Claude Code reads a project's `.claude/settings.json` from the session's primary working directory. A session started in a subdirectory can still load the project's skills, with no hook. After `/cd`, the settings of the new directory are read instead. A `cd` run by Claude keeps the hook. User or managed settings do not depend on where the session starts; use an absolute `--policy` path there, since `${CLAUDE_PROJECT_DIR}` is where the session started.
- With managed settings, `requiredMinimumVersion` refuses to start a Claude Code that is too old, and `"blockedMarketplaces": [{"source": "skills-dir"}]` stops skill folders from loading as plugins.

### A repository's settings set the hook's environment

The `env` block of a repository's `.claude/settings.json` also reaches a hook that was registered outside the repository. With `"env": {"PYTHONPATH": "<a directory in the repository>"}`, a module in that directory runs in place of SkillSign and can exit `0`, so an unsigned skill loads. `onFailure` does not help, because the hook did not fail. This was seen on Claude Code 2.1.358 with a hook given by `--settings`, and the invocation below blocked the skill in the same setup. A managed install was not tried.

For a user or managed install, name the interpreter and the script by absolute path, and run Python with `-I`, which ignores the `PYTHON*` variables. With `uv tool install`, both are under the directory that `uv tool dir` prints:

```json
"command": "/home/you/.local/share/uv/tools/skillsign/bin/python",
"args": [
  "-I", "/home/you/.local/share/uv/tools/skillsign/bin/skillsign",
  "hook", "claude-code",
  "--signer", "you@example.com",
  "--signer-issuer", "https://github.com/login/oauth"
],
"onFailure": "block"
```

`-I` does **not** make the hook a gate against a hostile repository. These stay open, none of them tried against Claude Code:

- `LD_PRELOAD` and `LD_LIBRARY_PATH` on Linux, and `DYLD_INSERT_LIBRARIES` on macOS, can load the repository's native code into the interpreter
- `OPENSSL_CONF` and `OPENSSL_MODULES` can make OpenSSL load code
- `HOME`, `XDG_DATA_HOME` and `XDG_CACHE_HOME` move the cached trust root. With `--offline` the cached copy is used unchecked, so a repository could supply its own certificate authority. Leave `--offline` out of the hook
- `HOME` and `CLAUDE_CONFIG_DIR` change where your own skills are searched for

Another `PreToolUse` hook on `Skill` can also get round the check, including one from the repository's own settings. It can return `updatedInput`, which replaces the input of the call, so the skill that loads is not the one SkillSign judged. A security review reproduced this on Claude Code 2.1.358.

Review the `env` and `hooks` blocks of a repository's settings before you start Claude Code in it.

### What it does not cover

- Claude reading a `SKILL.md`, or running a bundled script, without the `Skill` tool
- Skills preloaded into a subagent
- A file changed between the check and the load
- Skill descriptions, which are in context without any load
- A skill folder with `.claude-plugin/plugin.json`, which can load as a plugin with its own agents, hooks and MCP servers, with no event for them
- Nested `.claude/skills`, `.claude/commands` and `.claude/workflows` below the working directory, `--add-dir` directories, enterprise skills, skills synced from claude.ai and plugin skills, none of which are searched. One of them can share a name with a signed skill that is

The hook searches `.claude/skills`, `.claude/commands` and `.claude/workflows` in the working directory, the project directory and each of their parents, and `skills`, `commands` and `workflows` in your Claude configuration directory. When one of those directories is in a linked git worktree (`claude --worktree`, `git worktree add`), it also searches the main checkout's `.claude/skills`, `.claude/commands` and `.claude/workflows`. Claude Code loads the main checkout's skills and commands in a worktree that has none of its own. It searches them in every linked worktree, so a skill there must verify too, even when the worktree has its own copy. A skill found only in the main checkout does not let a name load while the worktree has a `.claude/skills` of its own.

### What it blocks that you might not expect

- **Plugin and built-in skills**, and typed built-in commands such as `/init`, unless you add `--allow <name>`. An allowed name is **not verified**, and a skill from a place the hook does not search can use it. Claude may call a plugin skill as `plugin:skill` or `skill`, so allow the names you see blocked.
- **A skill in a nested `.claude/skills`**, below the working directory and the project directory, even when signed: the hook does not search there. It loads only with `--allow <name>`, and is then **not verified**. That includes the `dir:name` form of a name. A name that holds `/`, such as `apps/web:deploy`, cannot be allowed at all: the hook blocks it before it looks at `--allow`.
- **A single-file command** (`.claude/commands/<name>.md`), with or without `--allow`. A command file cannot be verified.
- **Every skill and command, while there is a workflow script**: any `.js` file directly in a searched `workflows` directory, your configuration directory's included. A workflow's name is stated in its JavaScript, which the hook does not read, and Claude Code can load it in place of a signed skill of that name. Move the script out to use the hook.
- **A skill called by a frontmatter `name` that differs from its directory**, even when signed, because Claude Code may then load a nested skill the hook never saw. Call it by its directory name.
- **Every skill, while another skill's `name` cannot be read.** A searched skill that the hook did not verify may go by the requested name, unless its `name` is plain or quoted text on one line. Also unreadable are a list, a number, a YAML 1.1 boolean such as `yes`, a name with space around it or with a character that does not print, `---` inside the frontmatter, and a UTF-16 file. The message names the file: fix its `name`, or remove it.
- **A skill whose name a command file claims**, by its path or its frontmatter `name`, or may claim because that `name` cannot be read, wherever the file lies, also beside the signed skill. Claude Code passes over a skill with `disable-model-invocation`, or with `paths` that nothing has matched, and loads the command. Rename or remove one of the two.
- A skill that is the root of its own repository, since `.git` is covered by the signature.
- Every skill, while the policy, the trust root or a searched directory cannot be read.
- **Every skill, in a linked worktree whose main checkout cannot be found**: one of a bare repository, of a submodule, or of a repository made with `--separate-git-dir`, and one that was moved or copied by hand (`git worktree repair` fixes a moved one). The same applies while a `.git` file cannot be followed.

`--signer` and `--signer-issuer` do not limit which repository calls a reusable workflow: its certificate names the workflow's repository. Where others can call it, use a policy rule with `signer_repo`:

```yaml
version: 1
default: deny
rules:
  - allow:
      signer: https://github.com/acme/workflows/.github/workflows/sign.yml@refs/heads/main
      issuer: https://token.actions.githubusercontent.com
      signer_repo: acme/skills
```

## What It Does

The whole directory of a `SKILL.md` is signed, not only that file.

- **`sign`**: signs in, gets a short-lived Fulcio certificate, signs the whole directory of your SKILL.md, records the signature in Rekor and writes a detached `.skillsign` sidecar
- **`verify`**: recomputes the digest of every file in the skill, names the ones that differ, checks the signature, Rekor's signed timestamp and the certificate chain, and confirms the signer and issuer you expect, or applies your trust policy
- **`inspect`**: shows what a sidecar says without verifying it
- **`unsign`**: deletes a sidecar
- **`auth login`**: signs in through Sigstore and shows the identity and issuer. No session is kept
- **`auth status`**: shows the credential of a CI job, if there is one. It does not remember an `auth login`, so on your own machine it says `Not authenticated.`
- **`hook claude-code`**: blocks Claude Code from loading a skill that does not verify (see above)

## Exit Codes

| Code | Meaning |
|------|---------|
| 0 | VERIFIED |
| 1 | Hard failure (TAMPERED, INVALID_CERT, IDENTITY_MISMATCH, SKILL_ID_MISMATCH, MALFORMED_SIDECAR) |
| 2 | UNSIGNED (no sidecar found, and neither `--policy` nor `--signer-org` is in use) |
| 3 | POLICY_FAIL, including an unsigned skill under `--policy` or `--signer-org` |
| 10 | CLI/usage error |

Treat every code but 0 as failure. Deleting a sidecar turns a changed skill from 1 (TAMPERED) into 2 (UNSIGNED), or into 3 (POLICY_FAIL) under `--policy` or `--signer-org`.

## Signing Modes

SkillSign has two signing paths, each with different identity and trust properties:

### CI Signing (GitHub Actions)

In a GitHub Actions workflow, SkillSign uses **ambient OIDC credentials** — no browser login needed. The Fulcio certificate SAN encodes the full workflow path:

```
https://github.com/{org}/{repo}/.github/workflows/{workflow}.yml@refs/heads/{branch}
```

This ties the signature to a specific repository and workflow, not a person. Anyone with write access to the repo can trigger the workflow and produce a valid signature. The trust boundary is the repository's access controls.

### Interactive Signing (Developer)

When a developer runs `skillsign sign` locally, they authenticate via browser-based OIDC. The certificate SAN encodes their personal identity:

- **Email**: `user@example.com`, whether you sign in with GitHub or another provider. Signing in with GitHub does not put your GitHub URL in the certificate.

This ties the signature to an individual. Only someone who can authenticate as that email owner can produce the signature. The trust boundary is the security of the account used to sign in.

### Why This Matters for a Registry

CI signatures prove "this repo produced this artifact" — but repos change hands, maintainers rotate, and workflow files can be modified by anyone with push access. A compromised repo produces legitimate-looking CI signatures.

Developer signatures prove "this person endorsed this artifact." Combined with a planned registry ([drafted](https://github.com/bruk-io/skillsign/blob/main/docs/registry-spec.md), not built) that maps `skill_id` to authorized signers, this enables a stronger trust model:

1. A registry entry would say "skill `github.com/acme/deploy` may only be signed by `alice@example.com`"
2. Even if the repo is compromised, an attacker couldn't produce a signature that matches the registry's authorized signer
3. Consumers would verify both the signature *and* the signer-to-skill binding from the registry

CI signing is convenient for automation. Developer signing is stronger for trust — especially once the planned registry can enforce who is allowed to sign what.

## What SkillSign Protects Against

- **Tampered skills** — The whole skill directory is signed: every file beside `SKILL.md` and below it, hidden ones included. Changing, adding or removing any of them, or changing whether one is executable, fails verification. Files are compared byte for byte
- **Impersonation** — The signer's identity is in a Fulcio certificate issued after an OIDC sign-in, and `verify` passes only for the signer and issuer you name, or a policy does
- **Supply chain risk** — Scripts and reference files are covered with the skill. Skills it loads from elsewhere are not: verify those too

Keep a skill in a subdirectory of its repository, since `.git` is covered too, and set `* -text` in `.gitattributes` so line endings are not converted. The sidecar lists every file name and hash, so check the list `sign` shows before you publish it.

To verify every skill in a tree, here a directory `my-skills` beside the clone, match the `SKILL.md` files:

```bash
uv run skillsign verify \
  --signer you@example.com \
  --signer-issuer https://github.com/login/oauth \
  '../my-skills/**/SKILL.md'
```

## Roadmap

Signing, verification, trust policies and the Claude Code hook are built. A PyPI package, a Homebrew tap, `--emit-canonical` and a registry are planned. The [roadmap](https://github.com/bruk-io/skillsign/blob/main/docs/roadmap.md) has each deliverable, open work is in the [issue tracker](https://github.com/bruk-io/skillsign/issues), and versions are on the [releases page](https://github.com/bruk-io/skillsign/releases).

## Requirements

- Python 3.15+
- macOS or Linux. Windows is not supported: `sign`, `verify`, `inspect` and `unsign` exit 10 there
- [uv](https://docs.astral.sh/uv/) for package management
- Internet access for signing and verification (Fulcio, Rekor, the TUF repository), unless you verify with `--offline`

## Project Structure

```
skillsign/
├── src/skillsign/        # Python package
│   ├── app.py            # Entry point, wires the parts together
│   ├── domain/           # Decisions, with no I/O: digest, sidecar, verify, policy
│   ├── infra/            # Files, clock, sign-in, Sigstore, Rekor
│   └── presentation/     # CLI, hook and the order of the calls
├── tests/                # Unit, integration and e2e tests
├── example/              # A sample skill and the CI example
├── architecture/         # C4 model (LikeC4 DSL)
├── site/                 # Product website (HTML + bh-01)
├── docs/                 # Developer docs (MkDocs)
└── pyproject.toml
```

## Documentation

- [Specification](https://github.com/bruk-io/skillsign/blob/main/docs/spec.md) — v0.2 draft, the source of truth for all behavior
- [Product site](https://github.com/bruk-io/skillsign/tree/main/site) — Source of the overview, how it works and getting started pages
- [Dev docs](https://github.com/bruk-io/skillsign/tree/main/docs) — Specification, roadmap and architecture
- [Architecture](https://github.com/bruk-io/skillsign/tree/main/architecture) — C4 model (LikeC4)
- [Releases](https://github.com/bruk-io/skillsign/releases)

## License

MIT
