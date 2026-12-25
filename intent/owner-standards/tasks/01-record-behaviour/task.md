---
kind: task
step: 1
delivers: []
size: 5
---
# Task: Record what every command does today

## What to build

Step 1 of `intent/owner-standards/plan.md`; `spec.md` beside it holds the requirements. It starts from a `main` with the trusted-verification and whole-skill-signature intents on it. Where the code differs from the plan, follow the code.

Groundwork for R8 and R9, on unchanged code. It is a 5 because it has to drive every command through the real verification code with only third-party calls replaced, which needs a test certificate authority, signed material and faked trust root, identity and Rekor answers. It is not split: the test, its material and its expected output are one thing, and the coverage figure is measured with it.

Add `tests/integration/test_behaviour.py` (new). It runs `auth login`, `auth status`, `sign`, `verify`, `inspect`, `unsign`, `--version` and each `--help`, in text, JSON and `--quiet` modes, over success and each failure the code can report: every verification result, every exit `10` precondition, strict mode and an unavailable trust root. It compares standard output, standard error, exit code and, for `sign`, the sidecar bytes with `tests/fixtures/behaviour/expected.json` (new).

The test has to survive the later move without edits:

- Reach the CLI through the `skillsign` console-script entry point (`importlib.metadata.entry_points`), never `from skillsign...`.
- Replace only third-party calls, on the object that owns them: `sigstore.sign.ClientTrustConfig.production`, `sigstore.sign.SigningContext.from_trust_config`, `id.detect_credential` (check that `sigstore.oidc.detect_credential` calls it), the methods of `sigstore.oidc.Issuer`, and `urllib.request.urlopen`. The ambient token is a test JWT that the real `IdentityToken` accepts.
- Use relative paths inside a temporary directory, so no output holds a machine path.
- Commit certificates, signatures, SETs and the test CA and Rekor public keys in `tests/fixtures/behaviour/material.json` (new). No private key. A fixed SET time keeps the certificates valid for ever.
- The sidecar `timestamp` is the local clock. Check its format, then replace that one line before comparing bytes.

Then record the coverage figure. Add `coverage` to the `dev` group in `pyproject.toml`, update `uv.lock`, run `uv run coverage run --branch --source=src/skillsign -m pytest tests/unit tests/integration && uv run coverage json`, and write covered and total lines and branches into the pull request description. Later tasks of this intent compare against it.

Change nothing under `src/`. Never run `tests/e2e/` with `SKILLSIGN_E2E` set: it signs against real Sigstore.

## Done when

- `tests/integration/test_behaviour.py` covers every command and `--help`, in text, JSON and `--quiet` modes, with each verification result, each exit `10` precondition, strict mode and an unavailable trust root.
- It imports nothing from `skillsign` and replaces only third-party calls.
- No private key is committed.
- It passes twice in a row and makes no network call.
- `coverage` is in the `dev` group and `uv.lock` is updated.
- The pull request description gives covered and total lines and branches.
- No file under `src/` changes.
- `uv run ruff check . && uv run ruff format --check . && uv run mypy src/ && uv run pytest tests/` passes.
