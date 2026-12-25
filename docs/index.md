# SkillSign

Cryptographic signing and verification for Claude Code SKILL.md files using [Sigstore](https://www.sigstore.dev/) keyless signing.

## What is SkillSign?

Claude Code skills — distributed as `SKILL.md` files — are increasingly being shared via npm, GitHub repositories, and informal channels. These files aren't documentation. When loaded by Claude Code, they execute as instructions with access to the filesystem, shell, network, and any configured tools.

SkillSign establishes **authorship**, **integrity**, and a **chain of custody** for these files — without requiring authors to manage long-lived private keys.

## Quick Start

You need Python 3.15+, [uv](https://docs.astral.sh/uv/) and git, on macOS or Linux. Install from a clone: a PyPI package and a Homebrew tap are planned.

```bash
git clone https://github.com/bruk-io/skillsign.git
cd skillsign
uv sync

# A skill to try: a directory with a SKILL.md and a skillsign.yaml
mkdir ../my-skill
printf '# My skill\n' > ../my-skill/SKILL.md
printf 'skill_id: github.com/your-name/my-skill\nskill_version: 1.0.0\n' > ../my-skill/skillsign.yaml

# Sign it (opens a browser to sign in; no session is kept)
uv run skillsign sign ../my-skill/SKILL.md

# Verify it, stating who you expect to have signed it
uv run skillsign verify \
  --signer you@example.com \
  --signer-issuer https://github.com/login/oauth \
  ../my-skill/SKILL.md
```

Replace `you@example.com` and the issuer with those of your sign-in.

## How It Works

1. **Sign**: the author signs in through OIDC. SkillSign obtains a short-lived certificate from Fulcio, signs a digest of the list of every file in the skill's directory, with its `skill_id` and `skill_version`, and records the signature in Rekor's transparency log.
2. **Verify**: a consumer states whom they trust. SkillSign checks the files, the signature, the signed timestamp of the log, the certificate chain and the signer.

The signature is stored in a detached `SKILL.md.skillsign` sidecar file beside the `SKILL.md`.

A `VERIFIED` result does not say that the signature still stands (none can be withdrawn), that this is the release you meant, or who called a reusable workflow, and nothing makes a tool verify before it loads a skill. The [specification](spec.md) has the limits in Sections 11 and 12.

## Architecture

Explore the interactive [architecture diagrams](../architecture/) built with [LikeC4](https://likec4.dev/).

## Links

- [Specification](spec.md) — The full v0.2 draft specification
- [Roadmap](roadmap.md) — Development phases and deliverables
- [Releases](https://github.com/bruk-io/skillsign/releases) — Versions
- [GitHub](https://github.com/bruk-io/skillsign) — Source code
