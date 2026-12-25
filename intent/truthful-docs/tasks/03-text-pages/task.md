---
kind: task
step: 3
delivers: [R1, R2, R3, R4]
depends: [02-specification]
size: 5
---
# Task: Make the text pages say what the code does

## What to build

Step 3 of the plan. In `README.md`, `site/index.html`, `site/getting-started.html`, `site/how-it-works.html`, `docs/index.md`, `docs/architecture.md`, `docs/roadmap.md`, `docs/spec.md` and `mkdocs.yml`, and in any published page an earlier intent added (for example `docs/registry-spec.md`):

- Install is `git clone` and `uv sync`, then `uv run skillsign`. `uv tool install skillsign` in `docs/index.md`, and PyPI, `uvx` by package name and Homebrew anywhere, carry the word "planned" unless the package exists when this is built.
- Every `verify` names what it requires (`--signer` with `--signer-issuer`, `--signer-org` or `--policy`, as far as each is built). Options sit where Click accepts them.
- Python is 3.15 (`site/getting-started.html` says 3.14). The version is the one in `pyproject.toml`, stated as unreleased (the site shows `0.2.0` and a `v0.2` badge).
- Sample output is copied from what the CLI prints (`src/skillsign/cli.py` today), with placeholders for digests and times. The `auth login`, `sign` and `verify` blocks on `site/getting-started.html` are invented today.
- The pages that show `auth login`, `auth status` or `sign` say that no session is kept.
- Remove or rewrite claims that no longer hold: the early-development warning, "Known Limitations", the README's project structure and roadmap table, and the roadmap statuses. Replace lists of open issues with a link to the issue tracker.
- `site_url` in `mkdocs.yml`, and the README's site links, use `https://skillsign.ai/latest/`.
- Anything not built is marked with the word "planned", where the reader meets it, or removed.

Add `tests/integration/test_docs.py`. It collects each `skillsign` command from the code blocks of these pages and from the `Runs:` strings in `architecture/`, but not from `docs/cycles/`. It skips a command marked "planned" and has Click parse the rest without running callbacks (`cli.make_context`, then `resolve_command` and `make_context` for each subcommand) in a temporary directory holding the files named. It fails if a page states a Python version other than `requires-python` or a release number other than the one in `pyproject.toml`. It compares the `--version` and `verify` sample blocks with real output (`click.testing.CliRunner`, the test trust root in `tests/integration/conftest.py`) after replacing placeholders. If a `Runs:` string does not parse, correct that string here; the rest of the diagrams belong to the step 5 task.

Take wording about behaviour from the corrected `docs/spec.md`.

This is a size 5: many pages, a new test with several kinds of check, and pages that depend on what six earlier intents delivered. It is not split because the test is the proof of the page text, and either half alone would leave unchecked pages or a failing test.

This intent is built after the other six, which move code, remove plugins and add commands. Start by reading what is on `main`; paths and names below are those of today, and where something has moved, change it where it now is. No file under `src/` changes.

## Done when

- `uv run pytest tests/integration/test_docs.py` passes, and fails when an unmarked command in a page is given an option that does not exist.
- Every install, build and CI command in these pages was run from a fresh clone, or is marked "planned"; commands needing Sigstore or a browser were checked by reading the code.
- `grep -rnE "uv tool install|pip install|uvx|brew" README.md site/*.html docs/*.md` shows no unmarked route that does not work.
- The `sign` and `auth login` sample blocks match the format strings in the CLI.
- No page states a Python version other than `requires-python` or a version other than the one in `pyproject.toml`.
- The pages showing `auth login`, `auth status` or `sign` say that no session is kept.
- No page lists open issues; each such list is a link to the tracker.
