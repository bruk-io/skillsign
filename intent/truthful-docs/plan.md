---
kind: plan
---
# Plan: The docs and site say only what is true

## Files that change

- README.md
- site/index.html
- site/getting-started.html
- site/how-it-works.html
- site/vendor/likec4/likec4-views.js
- docs/index.md
- docs/architecture.md
- docs/roadmap.md
- docs/spec.md
- docs/cycles/cycle-001.md
- docs/cycles/cycle-002.md
- docs/cycles/cycle-003.md
- docs/cycles/cycle-004.md
- docs/cycles/cycle-005.md
- docs/cycles/cycle-006.md
- docs/cycles/patterns.md
- mkdocs.yml
- Makefile
- architecture/Makefile
- architecture/models/skillsign/context.likec4
- architecture/models/skillsign/containers/cli/container.likec4
- architecture/models/skillsign/containers/cli/components.likec4
- architecture/views/components/cli.likec4
- architecture/views/dynamic/error-identity-mismatch.likec4
- architecture/views/dynamic/error-invalid-cert.likec4
- architecture/views/dynamic/error-invalid-manifest.likec4
- architecture/views/dynamic/error-invalid-skill-file.likec4
- architecture/views/dynamic/error-malformed-sidecar.likec4
- architecture/views/dynamic/error-policy-fail.likec4
- architecture/views/dynamic/error-sidecar-exists.likec4
- architecture/views/dynamic/error-signing-infra.likec4
- architecture/views/dynamic/error-skill-id-mismatch.likec4
- architecture/views/dynamic/error-tampered.likec4
- architecture/views/dynamic/error-unsigned.likec4
- architecture/views/dynamic/policy-verification-flow.likec4
- architecture/views/dynamic/signing-flow.likec4
- architecture/views/dynamic/verification-flow.likec4
- CLAUDE.md
- plugins/security/skills/skillsign-security-review/SKILL.md
- scripts/deploy-pages
- .github/workflows/pages.yml
- entrypoint
- tests/integration/test_docs.py (new)
- tests/integration/test_deploy_pages.py

## Order of work

This is built after the other six intents. They move code, remove plugins, add commands and
may add pages (`docs/registry-spec.md`, `example/ci/`, `./entrypoint`). Start every step by
reading what is on `main` then. What this plan says about today's text is a starting list, not
the full list. A published page another intent added is checked like the ones listed here. No
file under `src/` changes.

### Step 1: build everything from a clean checkout, with diagrams that work under any path
- delivers: R11, R6

The hardened-delivery work, built earlier, already runs `mkdocs` with `uv run --locked --group
docs` and has `architecture/Makefile` call the pinned `../node_modules/.bin/likec4`, which
`./entrypoint setup` installs. Change neither. From a clean clone, run `./entrypoint setup`,
then `make build`.

`architecture/Makefile` builds with `--base ./ --use-hash-history` instead of
`--base "$(BASE_URL)"`, and the root `Makefile` drops `BASE_PREFIX` and the `BASE_URL` it
passes down. Today the base names one version (`/main/architecture/`), so the copy under
`latest/` points back into another directory. A relative base makes one build right under
every path. Keep the pinned LikeC4 call.

### Step 2: correct the specification and list what still differs
- delivers: R7

Compare `docs/spec.md` section by section with `src/skillsign/`. Correct the text where the
code's behaviour is sound. Where the specification states a safety rule that the code does
not follow, keep the rule and add an entry to a new section, "Differences from the reference
implementation", saying what each side does. Recheck at least: the sign output (7.4), exit
code `2` for several files (9.3), `--quiet` and `--format` working only before the subcommand
(and the 10.5 example that puts `--quiet` last), an existing sidecar blocking `sign` whatever
its version (7.2.1 step 3), a wrong algorithm in a sidecar giving MALFORMED_SIDECAR, the
individual signer's certificate identity (4.2), and `--emit-canonical` and
`--allow-id-mismatch` (9.1, unbuilt). Later steps take their wording from this one.

### Step 3: make the text pages say what the code does
- delivers: R1, R2, R3, R4

In `README.md`, `site/index.html`, `site/getting-started.html`, `site/how-it-works.html`,
`docs/index.md`, `docs/architecture.md`, `docs/roadmap.md`, `docs/spec.md` and `mkdocs.yml`:

- Install is `git clone` and `uv sync`, then `uv run skillsign`. Unless the owner has published
  the package from `bruk-io/skillsign` by then (PyPI trusted publisher or attestations, and the
  same test for a Homebrew tap), PyPI, `uvx` by package name and Homebrew appear only in prose
  marked "planned", and `uv tool install skillsign` in `docs/index.md` is removed. If someone
  else holds the name, stop and tell the owner.
- Every `verify` names what it requires (`--signer` with `--signer-issuer`, `--signer-org` or
  `--policy`). Options sit where Click accepts them.
- Python is 3.15 (`site/getting-started.html` says 3.14). The version is the one in
  `pyproject.toml`, in full (the site shows `0.2.0` and a `v0.2` badge). Do not write that it is
  released or unreleased: link to the GitHub releases page.
- Sample output is copied from what `src/skillsign/cli.py` prints, with placeholders for
  digests and times. Today the `auth login`, `sign` and `verify` blocks on
  `site/getting-started.html` are invented.
- The pages that show `auth login`, `auth status` or `sign` say that no session is kept.
- Replace the early-development warning in `README.md` and `site/getting-started.html` with a
  short section, "What VERIFIED does not tell you", with each of these that still holds: a
  signature cannot be withdrawn; an older genuine skill still verifies, also at another path
  under the same signer; a reusable workflow is credited to its owner and not its caller; and
  nothing makes a tool verify before it loads a skill.
- Check these against the code and reword what does not hold: "Proceed — skill is trusted"
  (`getting-started.html`), "caught automatically" and "before execution" (`index.html`,
  `README.md`), and `https://github.com/{username}` as the identity of an interactive GitHub
  sign-in (`how-it-works.html`; the certificate carries an email address).
- In `docs/roadmap.md`, replace "Short-lived certs make this unnecessary" for signature
  revocation with a statement that it is not built and a signature cannot be withdrawn (spec
  C5). Keep the dedicated exit code for a malformed sidecar recorded as dropped.
- Remove or rewrite claims that no longer hold: "Known
  Limitations", the README's project structure and roadmap table, and the roadmap statuses.
  Replace lists of open issues with a link to the issue tracker, so they cannot go stale.
- `mkdocs.yml` `site_url` is `https://skillsign.ai/latest/docs/`, where the root `Makefile`
  puts the docs. The README links the site at `latest/`, the docs at `latest/docs/` and the
  diagrams at `latest/architecture/`.

Add `tests/integration/test_docs.py`. It collects each `skillsign` command from the code
blocks of these pages, `docs/registry-spec.md` if present, and the `Runs:` strings in
`architecture/`, but not `docs/cycles/`. It skips a command marked "planned" and has Click
parse the rest without running callbacks: `cli.make_context`, then `resolve_command` and
`make_context` for each subcommand, in a temporary directory holding the files named. Click
does not require trust, so each collected `verify` must also name `--policy`, `--signer-org`,
or both `--signer` and `--signer-issuer`; negative cases show that a bare `verify` and a lone
`--signer` fail. The test also fails if a page states a Python version other than
`requires-python`, or if `skillsign X.Y.Z` in a `--version` sample or the site's version badge
differs from the three-part version in `pyproject.toml`. Specification draft versions (`v0.1`,
`v0.2 draft`), milestone names, `skill_version` values and format versions are not checked. It
compares the `--version` and `verify` sample
blocks with real output (`click.testing.CliRunner`, the test trust root in
`tests/integration/conftest.py`), after replacing placeholders.

### Step 4: make the CI example run as written
- delivers: R5

The trust-policy intent adds `example/ci/verify-skills.yml`, its policy file and a test that
runs its `verify` command. Make the CI example in `site/getting-started.html` that same text,
say that the policy file goes with it, and point `docs/spec.md` 10.5 at it with the same
command. Add a test to `tests/integration/test_docs.py` that the block on the page equals the
file. If the example is not on `main`, write the block to the shape that
`trust-policy.R21` describes and prove it the same way.

### Step 5: correct the diagrams
- delivers: R1, R2

In the models and views under `architecture/`, match the code: what is built loses "Phase 2,
not yet implemented", what is not built says "planned", and component names, notes and flow
steps follow the modules then in `src/skillsign/` (the directory signature, sidecar version 2,
the SET check and the required signer replace the current text). Every `Runs: skillsign ...`
string gets a command that parses. Then correct the counts of components and flows in
`docs/architecture.md`, run `make -C architecture validate`, and rebuild the vendored file
that the Makefile does not:

`npm ci --ignore-scripts`, then
`cd architecture && ../node_modules/.bin/likec4 gen webcomponent -w likec4 -o ../site/vendor/likec4/likec4-views.js`

`site/how-it-works.html` uses the views `signingFlow` and `verificationFlow`; keep those ids.

### Step 6: fix the links and date the retrospective notes
- delivers: R6, R10

`docs/index.md` links to the diagrams as `../architecture/` and `docs/architecture.md` as
`../../architecture/`, because MkDocs serves it from `docs/architecture/`. Add to the top of
each file in `docs/cycles/`: "Dated record: this note describes the project at the time it was
written." Change nothing else in them, and leave them published (C1).

Add a link check to `tests/integration/test_docs.py`: for each HTML file under `_build/`
(leaving out the LikeC4 app's own files), every relative `href`, `src` and
`window.location.href` names a file or directory index that exists in `_build/`, and every
link into `https://github.com/bruk-io/skillsign/blob/main/` or `https://skillsign.ai/latest/`
names a path in the tree or the build. A root-absolute link under `/latest/` resolves from
`_build/`. The same is checked for the links in `README.md`: relative ones against the tree,
and the two prefixes as above. The check of built pages skips without `_build/`, and fails
instead of skipping when `SKILLSIGN_DOCS_BUILT=1`. In `entrypoint`, `check` runs this file with
that variable after its `make build`, so CI does on each pull request. Check other external
links by hand.

### Step 7: clear stale instructions for agents
- delivers: R8

In `CLAUDE.md`: remove the knowhere checkout path (say how the marketplace is installed, or
drop the section), name no removed plugin, agent or rule, and correct the layout (it says
flat; the package is in `src/skillsign/`), the view and file counts and the specification
summary. In `plugins/security/skills/skillsign-security-review/SKILL.md`: replace
`SkillSignSpec1.0.md` with `docs/spec.md` and give the skills their full names
(`skillsign-sigstore-protocol` and the rest). Then read every file under `.claude/`,
`plugins/` and `.claude-plugin/` for a path, command, agent, skill or rule that does not
exist, and fix it. Never touch or commit `.claude/agent-memory/`.

### Step 8: publish main as latest while its version is unreleased
- delivers: R9

`scripts/deploy-pages`, when the version is `main`, and only after the version check that
hardened-delivery adds: fetch `gh-pages`, then tags, from `origin` if there is one (failing if
that fetch fails), read the version from `pyproject.toml` (`python3` with `tomllib`, so the
publishing job installs nothing), and if `git tag -l "v<version>"` is empty also replace
`latest/` with the build. After any deploy that writes `latest/`, exactly one entry in
`versions.json` holds the `latest` alias. A release deploys as it does today otherwise.

In `.github/workflows/pages.yml`:

- Add `push: branches: [main]`.
- When the version is `main`, job `build` runs `./entrypoint setup` and `./entrypoint check`
  (which runs `make build`) before uploading `_build`, so nothing is published from a commit
  that fails them.
- Add `concurrency` with group `pages-${{ github.ref }}` and `cancel-in-progress: false`. A
  release runs on its tag's ref, so a push to `main` cannot replace a waiting release deploy.
- Because a release and a `main` deploy can then run at once, a rejected push of `gh-pages` is
  retried: fetch, reset the local `gh-pages` to `origin/gh-pages`, run the script again with
  `env -u GH_TOKEN`, and push.

Keep the job split, pins, permissions and `fetch-depth: 0` that hardened-delivery adds.

Extend `tests/integration/test_deploy_pages.py`, which hardened-delivery creates: keep its
cases for accepted and refused versions, give its throwaway repository a `pyproject.toml`, and
add a `main` deploy with and without the tag, starting from a `versions.json` with several
`latest` aliases. Nothing is pushed or released. `main` is unprotected today (C3): the pull
request says so and asks for it to be protected, with CI required, before the merge.

## Risks

- Step 5 is the largest and least checkable: nothing but reading shows that a diagram note
  matches the code. The vendored viewer is a generated file, so a LikeC4 version other than
  the pinned one can change much of it.
- Step 8 is the riskiest once merged: it publishes on every merge to `main` (C3), and it can
  only be seen working on the live site. A bad `main` build reaches readers at once.
- A waiting `main` deploy can still be replaced by a newer one, which publishes newer text.
- A signature cannot be withdrawn (C5) and the package name is unclaimed (C6). The text says
  what is true of both and builds neither.
- Hash history changes the address of each diagram view. No page links to one today.
- Old release paths keep their false claims (C2). The retrospective notes stay published
  under a date line (C1). `auth login` and the sign output are documented, not fixed (C4).
- The pages describe what six earlier intents deliver. If one of them lands differently or
  not at all, the text follows the code, and unbuilt features are marked "planned".

## Proof

- R1: `tests/integration/test_docs.py` parses every unmarked `skillsign` command. Install,
  build and CI commands are run by hand from a fresh clone, and commands that need Sigstore or
  a browser are read against `src/skillsign/cli.py`. The negative cases show that a `verify`
  naming no trust fails the test.
- R2: the version tests in that file, and a person reading each published page and each
  diagram view against the code and the issue tracker, including the "What VERIFIED does not
  tell you" section and specification 4.3.
- R3: the `--version` and `verify` output tests in that file. The `sign` and `auth login`
  blocks are read against the format strings in `src/skillsign/cli.py`.
- R4: `grep -rnE "uv tool install|pip install|uvx|brew" README.md site/*.html docs/*.md` shows
  no command that installs `skillsign` by package name unless the owner has published it. A
  fresh clone plus `uv sync` then `uv run skillsign
  --version` prints the version.
- R5: the trust-policy test of the workflow's `verify` command, and the test that the page's
  block equals the file.
- R6: the link check after `make build`, the `README.md` link check, and by hand after the first deploy: the site, docs
  and diagrams open under `latest/` and `main/`.
- R7: a person reads `docs/spec.md` against `src/skillsign/`, starting with the list in step 2.
- R8: each path, command, agent, skill and rule named under `CLAUDE.md`, `.claude/`,
  `plugins/` and `.claude-plugin/` is looked up.
- R9: `tests/integration/test_deploy_pages.py`, a reading of `pages.yml` for the check before
  upload and the concurrency group, and after merge the site root shows the
  commit's text.
- R10: `head -5 docs/cycles/*.md` shows the line in every file.
- R11: `git clone` into an empty directory, then `./entrypoint setup` and `make build`, both
  exit 0.
