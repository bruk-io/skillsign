---
kind: spec
---
# Spec: The docs and site say only what is true

## Requirements

"Published pages" below means `README.md`, the pages built from `site/`, the MkDocs pages built from `docs/` and the diagrams built from `architecture/`. "Marked as planned" means the word "planned" stands with the command or claim, where the reader meets it.

### R1: every command in the published pages runs as written or is marked as planned

A reader with the stated prerequisites can paste it and it does what the text around it says. This covers `skillsign`, install, build and CI commands, including where an option is placed.

### R2: every claim in the published pages is true or is marked as planned

This covers features, roadmap status, version numbers, required Python version, the project layout, lists of open issues and what the diagrams show as existing. A limitation that no longer holds is a false claim.

### R3: sample output shown for a command is what that command prints

Values that differ from run to run, such as digests and times, may be placeholders.

### R4: the install instructions use only an install route that works today

PyPI, `uvx` by package name and Homebrew appear only marked as planned, in prose with no command to run, unless the owner has by then published the package from `bruk-io/skillsign`. A package or tap under that name that someone else holds does not count.

### R5: the CI workflow example runs as written

In a repository that holds signed skills, the example installs SkillSign and verifies them, naming what `verify` requires.

### R6: every link in the published pages leads to a page that exists

This includes the links between the site, the docs and the diagrams under each deployed version path.

### R7: every known difference between the specification and the code is written down in the specification

`docs/spec.md` either states what the code does, or lists the difference in a section of differences from the reference implementation, saying what each one does.

### R8: instructions for agents name only tools and paths that exist

This covers `CLAUDE.md`, `.claude/`, `plugins/` and `.claude-plugin/`: files, directories, commands, agents, skills and rules. A tool that comes from outside the repository is named by how it is installed, never by a path on one machine.

### R9: a reader arriving at skillsign.ai sees the build of main while main's version is unreleased

The site root and `latest/` serve what was built from the newest commit on `main` that passes the repository's checks, as long as no release tag exists for the version in `pyproject.toml`.

### R10: each published retrospective note says at its top that it is a dated record

It says the note describes the project at the time it was written. A note that is not published needs nothing.

### R11: `make build` builds the site, docs and diagrams from a clean clone after `./entrypoint setup`

`./entrypoint setup` is the hardened-delivery work's command that installs the locked tools.

## Design

### Order

This intent is built after the other six, so the text is written against what they delivered. Nothing here assumes a feature exists: each command and claim is checked against the code on `main` when the work is built, and what is missing is marked as planned or removed.

### Which side gives way

The owner can override this. Where the specification and the code differ, the document is corrected to what the code does when that behaviour is sound. Where the specification states a safety rule the code does not follow, the rule stays and the difference is listed (R7). No code under `src/` changes.

Differences seen today, to be rechecked when built: the sign output (7.4); exit code `2` for several files (9.3); `--quiet` and `--format`, which work only before the subcommand, against the example in 10.5; an existing sidecar, which blocks signing whatever its version (7.2.1 step 3); and options and policy behaviour that are not built (9.1, 9.2, 10). Those the trusted-verification, whole-skill-signature and trust-policy intents remove need no entry. `auth login` keeping no session for `auth status` or `sign` is stated in the pages that show those commands (R2).

### Decisions carried from other intents

The owner can override either. `MALFORMED_SIDECAR` stays exit `1`: no page or specification text introduces an exit `4`, and the roadmap keeps a dedicated exit code recorded as dropped for that reason. `.git` stays covered by the skill signature, and the text says so wherever it lists what is signed. No code under `src/` changes here, so the owner-standards behaviour test and its recorded entries do not change.

### Pages

`README.md`, `site/index.html`, `site/getting-started.html`, `site/how-it-works.html`, `docs/index.md`, `docs/architecture.md`, `docs/roadmap.md`, `docs/spec.md`, `mkdocs.yml` and the models and views under `architecture/` are corrected. `site/vendor/likec4/likec4-views.js` is a built copy of the diagrams that the Makefile does not regenerate, so it is rebuilt from the corrected model.

The link in `docs/index.md` and `docs/architecture.md` to `architecture/` resolves inside `docs/` and ends in a page that does not exist. Each is changed to reach the diagrams built beside the docs.

The retrospective notes under `docs/cycles/` get the dated-record line and are otherwise unchanged (R10).

The README and the getting-started page replace the early-development warning with a short section, "What VERIFIED does not tell you", naming each limit that still holds when built: a signature cannot be withdrawn, an older genuine skill still verifies, a reusable workflow is credited to its owner and not its caller, and nothing makes a tool verify before it loads a skill. Specification 4.3 says that a signature cannot be withdrawn and what a consumer can do instead.

Page text does not say whether a version is released, because a release build publishes the same text. It shows the version and links to the GitHub releases page. `site_url` is `https://skillsign.ai/latest/docs/`, where the docs are served.

### Agent instructions

`CLAUDE.md` loses the path to a local knowhere checkout and anything that names a removed plugin, rule or agent. `plugins/security/` stops naming `SkillSignSpec1.0.md`, which is `docs/spec.md`. Whatever plugins remain match `.claude-plugin/marketplace.json`. Removing plugins and rules is not this intent's work: it only clears what still points at them.

### Deploying

`scripts/deploy-pages`, when deploying `main`, also writes `latest/` if there is no `v<version>` tag, here or on `origin`, for the version in `pyproject.toml`. The root already redirects to `latest/`. After any deploy that writes `latest/`, one entry in `versions.json` holds the `latest` alias. `.github/workflows/pages.yml` also runs on a push to `main`, and a `main` build publishes only after `./entrypoint check` passes on the same commit. A push to `main` can never cancel a waiting release deploy. A release build behaves as today. No version is changed and nothing is released.

### Keeping it true

`tests/integration/test_docs.py` (new) takes each `skillsign` command from the published pages that is not marked as planned and has Click parse it without running it. It also requires each `verify` to name its trust, since Click alone accepts one that names none, and checks the links in the built pages and in `README.md`. CI builds the site and runs these checks on each pull request, through `./entrypoint check`. Commands that need Sigstore or a browser are checked by reading them against the code, since nothing is signed here.

## How each constraint in the intent is met

| Constraint | Met by |
|---|---|
| The site keeps building and deploying. | R11 and the CI build for building; the Pages workflow keeps its release and manual triggers and gains a push trigger (R9, Deploying). |

## Open questions from intent

### Q1: Should the retrospective notes stay published?
- answer: carried

Neither the intent nor the code says. Carried to C1. Until the owner decides, they stay published, marked as dated records (R10).

## Areas of concern

### C1: the retrospective notes cannot be both unchanged history and true in every claim
- owner: Bruk Habtu

The intent asks that every claim in the docs works as written or is marked as planned. The notes under `docs/cycles/` are published docs that describe commands, versions and gaps as they were. Rewriting them would falsify the record. R10 treats a claim in a dated record as a claim about that date. The proposal is to stop publishing them and keep them in the repository, which `exclude_docs` in `mkdocs.yml` does in one line. That removes the tension, but it is the owner's call.

### C2: old release builds stay online with the false claims
- owner: Bruk Habtu

`skillsign.ai/v0.1.0/`, `v0.1.1/` and `v0.2.0/` hold the site as it was released, including `--policy` shown as working. The intent asks that the site say only true things; these pages are part of the site and are records of releases. R9 moves readers off them but does not remove them, so for those paths R2 is not met. The proposal is to leave them. The alternative is deleting them from `gh-pages` or adding a banner to each.

This is a security matter as well as one of accuracy. Those releases predate the trusted-verification fixes, so their `verify` can report VERIFIED for a forged or replaced skill, and `v0.2.0` is still marked Latest on GitHub. The proposal is therefore a "superseded" banner on the old paths and a note or advisory on the old GitHub releases. Both are owner actions that no step here builds.

### C3: the site would be deployed on every merge to main
- owner: Bruk Habtu

Without a release, `latest/` changes only if a `main` build writes it. R9 and the push trigger make each merge public at once. The owner can instead keep manual deploys, and then corrections reach readers only when the workflow is run.

`main` has no branch protection and no ruleset today, so anyone who can push to it can publish. The check gate in R9 stops a failing commit, not a deliberate one. The proposal is to protect `main` with CI required before the push trigger is merged. That is a repository setting and the owner's to change.

### C4: some differences are written down and not fixed
- owner: Bruk Habtu

No intent is known to fix the unkept `auth login` session or the sign output. This spec documents them (R2, R7). If the owner wants them fixed, that is a new intent.

### C5: a signature cannot be withdrawn
- owner: Bruk Habtu

No intent builds revocation. A policy `deny` rule blocks a signer or a `skill_id`, not one bad signature. This intent only says so truthfully (specification 4.3 and the roadmap). Whether to build a signed, expiring revocation list or a local denylist is the owner's call.

### C6: the package name and some roadmap items have no owner
- owner: Bruk Habtu

The name `skillsign` was not registered on PyPI when this was written, while the site and docs announce it. No intent claims it, builds Homebrew (roadmap #37) or builds `--emit-canonical` (#33). The pages mark them "planned". The proposal is that the owner releases or otherwise claims the name, after creating the `pypi` environment (hardened-delivery C3), and decides whether to build or drop #33 and #37.
