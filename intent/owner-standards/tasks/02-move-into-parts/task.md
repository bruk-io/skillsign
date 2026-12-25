---
kind: task
step: 2
delivers: [R1, R2, R3]
depends: [01-record-behaviour]
size: 8
---
# Task: Move the code into domain, infra, presentation and the app

## What to build

Step 2 of `intent/owner-standards/plan.md`; `spec.md` beside it holds the requirements. It starts from a `main` with the trusted-verification and whole-skill-signature intents on it. Where the code differs from the plan, follow the code.

Requirements R1, R2 and R3. It is an 8 because it moves every module and every patch target at once, so a test can keep passing while it no longer replaces or checks anything. It is not split: there are no re-exporting shims, `verify.py` and `signing.py` are divided across all three parts, and a half-moved layout would need translation code that is written only to be thrown away. The first commit is a plan of its own, started with `asdlc plan new owner-standards/02-move-into-parts`. The risk it talks through: a test that silently stops covering what it did, and behaviour changing on a path `tests/integration/test_behaviour.py` does not run.

All under `src/skillsign/`. Move, with no shim, and delete the old modules.

- `domain/`: `SkillSignError` and `MalformedSidecarError`; exit codes; digest and manifest bytes; log entry construction; `skillsign.yaml` and sidecar parsing and rendering from `bytes` or text (`_build_yaml` and the validators); `VerificationResult`, `ExpectedSigner` and every verification check, including the certificate chain, SAN, EKU, owner path and strict-entry comparison; assembling a sidecar from plain values; which names a directory or pattern selects; the skill limits, name lookup, `stat` mode classification and path validity.
- `infra/`: `rekor.py` (query and SET check), `tuf.py`, `auth.py` (OIDC), `signer.py` (the Sigstore signing call; it returns signature bytes, PEM strings, log id, index, integrated time and SET as plain values, and is the only reader of `_inner`), `sidecar.py` (bounded read, atomic write), `manifest.py` (read), `files.py` (path tests, listing and walking for expansion, with its refusals as `InfraError`), `skill_tree.py` (the walk and hashing; limits and the `domain` checks are passed in), `clock.py` (now).
- `presentation/`: `cli.py` (the Click commands), `output.py` (formatting), `sign.py` and `verify.py` (order of calls, with `sign_skill` and `verify_skill`), `edges.py` (a frozen dataclass of the callables that reach the world: trust root, Rekor query, identity token, ambient credential, sign, now).
- `app.py`: builds the real `Edges`, passes it to the CLI through the click context, and is the console script. `verify_skill` and `sign_skill` take `edges` as a required keyword argument.

A module not listed here is placed by the same rule: decisions in `domain`, I/O in `infra`, commands and order of calls in `presentation`.

Rules that keep the parts apart:

- `infra` cannot import `domain`. `infra/errors.py` defines `InfraError(message, exit_code)`, and `presentation` turns it into `SkillSignError` with the same text and code. Where `infra` needs a domain type, it returns tuples or its own record and `presentation` converts.
- Where an `infra` walk or expansion needs a `domain` decision (name lookup, mode classification, path validity, name selection), `presentation` passes the `domain` function in as a callable. The decision is never copied into `infra`.
- In the walk, the open, the `fstat`, the type check, the byte counting and the hashing stay in one `infra` function on one descriptor, with the same open flags and bounded reads as before. No file is checked by path and then reopened.
- A sidecar that is too large or not a regular file stays `TAMPERED` with the same text. `infra/errors.py` has a distinct `InfraError` subclass for each, and `presentation` maps both to `TAMPERED`, not to `SkillSignError`. The `- path:` line limit is checked in `domain`, which raises its own error for `presentation` to map the same way.
- `domain` does not log. The warning for an unparsable `certificate_chain` becomes a returned value that `presentation` logs, with the same text on standard error.
- A logger name that reaches output keeps its text.

In `pyproject.toml` the console script becomes `skillsign.app:cli`. The wheel smoke test in `.github/workflows/publish.yml` imports `skillsign.app` and `skillsign.presentation.verify`. Run `uv sync` so the entry point is reinstalled. That smoke test runs only on a release, so run its two commands (`uv build`, then the `python -c` import with `--no-project --with <wheel>` from outside the tree) locally. Update imports and patch targets in the existing tests, including `tests/e2e/`, and change no assertion. `tests/integration/test_behaviour.py` and `tests/fixtures/behaviour/` are not edited. Never run `tests/e2e/` with `SKILLSIGN_E2E` set: it signs against real Sigstore.

## Done when

- The task's own plan is the first commit of the branch.
- `find src/skillsign -maxdepth 1 -name '*.py'` prints only `__init__.py` and `app.py`.
- `domain` imports only `domain` from `skillsign`, `infra` imports only `infra`, and no re-exporting shim is left.
- `domain` does no file, network, environment, clock or randomness access and imports no `sigstore`, `click` or `urllib.request`.
- Only `infra` reads Sigstore's private attributes.
- No `domain` decision is copied into `infra`, and each file is still opened, checked with `fstat` and read on one descriptor with the same flags and limits.
- The oversized and non-regular sidecar cases still report `TAMPERED`.
- `tests/integration/test_behaviour.py` passes and neither it nor `tests/fixtures/behaviour/` is edited.
- No assertion in an existing test is changed, and each patch target that moved still replaces what it did.
- The console script and the wheel smoke test use the new module names, and the pull request says the smoke test commands passed locally.
- `uv run ruff check . && uv run ruff format --check . && uv run mypy src/ && uv run pytest tests/` passes, and no end-to-end test was run against real Sigstore.
