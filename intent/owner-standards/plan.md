---
kind: plan
---
# Plan: The code and tests follow the owner's current standards

## Files that change

- src/skillsign/errors.py
- src/skillsign/exit_codes.py
- src/skillsign/digest.py
- src/skillsign/log_entry.py
- src/skillsign/sidecar.py
- src/skillsign/manifest.py
- src/skillsign/verify.py
- src/skillsign/signing.py
- src/skillsign/files.py
- src/skillsign/skill_tree.py
- src/skillsign/auth.py
- src/skillsign/cli.py
- src/skillsign/infra/__init__.py
- src/skillsign/infra/rekor.py
- src/skillsign/infra/tuf.py
- src/skillsign/app.py (new)
- src/skillsign/domain/__init__.py (new)
- src/skillsign/domain/errors.py (new)
- src/skillsign/domain/exit_codes.py (new)
- src/skillsign/domain/digest.py (new)
- src/skillsign/domain/log_entry.py (new)
- src/skillsign/domain/sidecar.py (new)
- src/skillsign/domain/manifest.py (new)
- src/skillsign/domain/verify.py (new)
- src/skillsign/domain/signing.py (new)
- src/skillsign/domain/files.py (new)
- src/skillsign/domain/skill_tree.py (new)
- src/skillsign/infra/errors.py (new)
- src/skillsign/infra/auth.py (new)
- src/skillsign/infra/signer.py (new)
- src/skillsign/infra/sidecar.py (new)
- src/skillsign/infra/manifest.py (new)
- src/skillsign/infra/files.py (new)
- src/skillsign/infra/skill_tree.py (new)
- src/skillsign/infra/clock.py (new)
- src/skillsign/presentation/__init__.py (new)
- src/skillsign/presentation/cli.py (new)
- src/skillsign/presentation/output.py (new)
- src/skillsign/presentation/edges.py (new)
- src/skillsign/presentation/sign.py (new)
- src/skillsign/presentation/verify.py (new)
- pyproject.toml
- uv.lock
- .gitignore
- .github/workflows/ci.yml
- .github/workflows/publish.yml
- scripts/check-architecture (new)
- pypeeker_rules/__init__.py (new)
- pypeeker_rules/domain_io.py (new)
- tests/conftest.py
- tests/unit/conftest.py
- tests/unit/test_auth.py
- tests/unit/test_cli.py
- tests/unit/test_digest.py
- tests/unit/test_files.py
- tests/unit/test_helpers.py
- tests/unit/test_infra_tuf.py
- tests/unit/test_log_entry.py
- tests/unit/test_manifest.py
- tests/unit/test_sidecar.py
- tests/unit/test_skill_tree.py
- tests/unit/test_verify.py
- tests/integration/conftest.py
- tests/integration/test_cli.py
- tests/integration/test_integration.py
- tests/integration/test_signing.py
- tests/integration/test_skill_tree.py
- tests/integration/test_verify.py
- tests/e2e/conftest.py
- tests/e2e/test_cli_e2e.py
- tests/e2e/test_sigstore_flow.py
- tests/unit/material.py (new)
- tests/integration/test_behaviour.py (new)
- tests/fixtures/behaviour/material.json (new)
- tests/fixtures/behaviour/expected.json (new)
- tests/integration/test_auth.py (new)
- tests/integration/test_infra_tuf.py (new)
- tests/integration/test_files.py (new)
- tests/integration/test_manifest.py (new)
- tests/integration/test_sidecar.py (new)
- tests/integration/test_architecture.py (new)
- .claude/rules/c4-component-level.md
- .claude/rules/c4-container-level.md
- .claude/rules/c4-context-level.md
- .claude/rules/c4-deployment.md
- .claude/rules/c4-dynamic-views.md
- .claude/rules/c4-relationships.md
- .claude/rules/c4-specification.md
- .claude/rules/e2e-tests.md
- .claude/rules/integration-tests.md
- .claude/rules/python-scripts.md
- .claude/rules/python314-syntax.md
- .claude/rules/unit-tests.md

Build this after whole-skill-signature is on `main` (trusted-verification already is, C3), and before hardened-delivery. `src/skillsign/skill_tree.py` and the two `test_skill_tree.py` files are not marked new but do not exist yet: whole-skill-signature adds them. It also removes `canonical.py` and its test. If the code differs from that plan, follow the code. A module those intents or a later change added that is not listed here is placed by the same rule: decisions in `domain`, I/O in `infra`, commands and order of calls in `presentation`.

Every step ends with `uv run ruff check . && uv run ruff format --check . && uv run mypy src/ && uv run pytest tests/` passing. Never run `tests/e2e/` with `SKILLSIGN_E2E` set: it signs against real Sigstore. No step waits on a concern.

## Order of work

### Step 1: record what every command does today

Groundwork for R8 and R9 (steps 3 and 4), on unchanged code.

`tests/integration/test_behaviour.py` runs every command (`auth login`, `auth status`, `sign`, `verify`, `inspect`, `unsign`, `--version` and each `--help`) in text, JSON and `--quiet` modes, over success and each failure the code can report: every verification result, every exit-10 precondition, strict mode and an unavailable trust root. It compares standard output, standard error, exit code and, for `sign`, the sidecar bytes with `tests/fixtures/behaviour/expected.json`.

The test must survive the move without edits:

- Reach the CLI through the `skillsign` console-script entry point (`importlib.metadata.entry_points`), never `from skillsign...`.
- Replace only third-party calls, on the object that owns them: `sigstore.sign.ClientTrustConfig.production`, `sigstore.sign.SigningContext.from_trust_config`, `id.detect_credential` (check that `sigstore.oidc.detect_credential` calls it), the methods of `sigstore.oidc.Issuer`, and `urllib.request.urlopen`. The ambient token is a test JWT that the real `IdentityToken` accepts.
- Use relative paths inside a temporary directory, so no output holds a machine path.
- Commit certificates, signatures, SETs and the test CA and Rekor public keys in `tests/fixtures/behaviour/material.json`. No private key. A fixed SET time keeps the certificates valid for ever.
- The sidecar `timestamp` is the local clock. Check its format, then replace that one line before comparing bytes.

Then record the coverage figure. Add `coverage` to the `dev` group in `pyproject.toml`, update `uv.lock`, run `uv run coverage run --branch --source=src/skillsign -m pytest tests/unit tests/integration && uv run coverage json`, and write covered and total lines and branches into the pull request description.

### Step 2: move the code into domain, infra, presentation and the app
- delivers: R1, R2, R3

All under `src/skillsign/`. Move, with no re-exporting shim; delete the old modules.

- `domain/`: `SkillSignError` and `MalformedSidecarError`; exit codes; digest and manifest bytes; log entry construction; `skillsign.yaml` and sidecar parsing and rendering from `bytes` or text (`_build_yaml` and the validators); `VerificationResult`, `ExpectedSigner` and every verification check, including the certificate chain, SAN, EKU, owner path and strict-entry comparison; assembling a sidecar from plain values; which names a directory or pattern selects; the skill limits, name lookup, `stat` mode classification and path validity.
- `infra/`: `rekor.py` (query and SET check), `tuf.py`, `auth.py` (OIDC), `signer.py` (the Sigstore signing call; it returns signature bytes, PEM strings, log id, index, integrated time and SET as plain values, and is the only reader of `_inner`), `sidecar.py` (bounded read, atomic write), `manifest.py` (read), `files.py` (path tests, listing and walking for expansion, which is most of today's `files.py`, with its refusals as `InfraError`), `skill_tree.py` (the walk and hashing; limits are passed in), `clock.py` (now).
- `presentation/`: `cli.py` (the Click commands), `output.py` (formatting), `sign.py` and `verify.py` (order of calls, with `sign_skill` and `verify_skill`), `edges.py` (a frozen dataclass of the callables that reach the world: trust root, Rekor query, identity token, ambient credential, sign, now).
- `app.py`: builds the real `Edges`, passes it to the CLI through the click context, and is the console script. `verify_skill` and `sign_skill` take `edges` as a required keyword argument (C1).

Rules that keep the parts apart:

- `infra` cannot import `domain`. `infra/errors.py` defines `InfraError(message, exit_code)`, and `presentation` turns it into `SkillSignError` with the same text and code. Where `infra` needs a domain type, it returns tuples or its own record and `presentation` converts.
- `domain` does not log. The warning for an unparsable `certificate_chain` becomes a returned value that `presentation` logs, with the same text on standard error.
- A logger name that reaches output keeps its text.

In `pyproject.toml`, the console script becomes `skillsign.app:cli`. The wheel smoke test in `.github/workflows/publish.yml` imports `skillsign.app` and `skillsign.presentation.verify`. Run `uv sync` so the entry point is reinstalled. Update imports and patch targets in the existing tests, including `tests/e2e/`, and change no assertion. The step 1 test passes unedited.

### Step 3: type the data passed between parts
- delivers: R5, R8

Replace `dict[str, Any]` with frozen dataclasses: `Sidecar` (with its file entries) and `Manifest` in `domain/sidecar.py` and `domain/manifest.py`; `Outcome(result, details)`, where `details` is a typed record with optional signer, issuer, skill id, version and error, in `domain/verify.py`; `SignedEntry` in `domain/signing.py`; the CLI's per-file row in `presentation/output.py`. The only untyped mapping left is what `infra` reads from a source (the Rekor JSON), which `presentation` or `domain` parses into a type at once. JSON output keeps its keys, their order and its `null` values. The step 1 test passes unedited.

### Step 4: rework the tests to the two layers
- delivers: R6, R7, R9

- `tests/unit/` uses plain values only: no `mock`, `patch`, `monkeypatch`, `tmp_path`, key generation or clock. Certificates, signatures and times are constants in `tests/unit/material.py`. The cases of `test_files.py` use real directories and are integration-marked, so the file moves.
- Every test that needs a file moves to `tests/integration/`: the I/O cases of `test_sidecar.py`, `test_manifest.py`, `test_cli.py` and `test_files.py`. `test_auth.py` and `test_infra_tuf.py` move there too and replace only the third-party calls.
- `tests/integration/` passes a fake `Edges`, or replaces a third-party call that goes to the network. It patches no `skillsign` function and no private name; the `_verify_cert_chain` skips become a test trust root that the fixtures chain to.
- Move the `MagicMock` helpers out of `tests/conftest.py`. `patch_signing_infra` patches functions that do not exist and has no callers: check with `grep -rn patch_signing_infra tests`, then delete it.
- The pull request description has a table: each removed or moved test, and the test that now makes its assertions. No assertion is loosened.
- Run the step 1 coverage command. Lines and branches covered, as a share, are not below the step 1 figure.

### Step 5: add the architecture check
- delivers: R4

In `pyproject.toml` add to the `dev` group `pypeeker @ git+https://github.com/brukhabtu/pypeeker@cd78c2cde2ca2a956e99ba24bf398b22bad6c940`, update `uv.lock`, and add:

```toml
[tool.pypeeker]
src = ["src"]
rules = ["import-boundaries", "no-impure-functions", "domain-imports-no-io"]
plugins = ["pypeeker_rules.domain_io"]

[tool.pypeeker.import-boundaries]
root = "skillsign"
strict = true
unconstrained = ["app"]

[tool.pypeeker.import-boundaries.allow]
domain = []
infra = []
presentation = ["domain", "infra", "__version__"]

[tool.pypeeker.no-impure-functions]
include = ["skillsign.domain*"]
```

`__version__` is listed because pypeeker treats the package's own attribute as a unit, and `presentation/cli.py` imports it.

The built-in purity rule does not see `urllib.request.urlopen`, `os.environ`, `os.getenv`, `os.urandom` or a `sigstore` call (tried at that commit). So `pypeeker_rules/domain_io.py` registers `domain-imports-no-io` with `register_dsl_rule(DslRule(...))` over `imports()`: in `skillsign.domain*` it rejects an `imported_from` of `sigstore*`, `click*`, `urllib.request*`, `os*`, `io`, `pathlib`, `pathlib.Path`, `glob`, `tempfile`, `shutil`, `subprocess`, `socket`, `http.client*`, `time`, `random`, `secrets`, `uuid` and `logging`. `pathlib.PurePosixPath` stays allowed. An exception to the purity rule is an `exclude` entry naming the function, with a comment saying why.

`scripts/check-architecture [root]` (bash, `set -euo pipefail`) removes `root/.pypeeker`, then runs `uv run --locked --project <repo> --directory <root> pypeeker index src` and the same with `check --strict`. `root` defaults to the repository. Without the index run, `check` exits `0` having checked nothing. `.github/workflows/ci.yml` calls the script after the type check, `.gitignore` gains `.pypeeker/`, and `.coverage` and `coverage.json`.

`tests/integration/test_architecture.py` copies `pyproject.toml`, `src/` and `pypeeker_rules/` to a temporary directory and runs the script on it: clean, then with `domain` importing `infra`, then with an impure function in `domain`, then with a forbidden library import. Each planted case exits non-zero and names the file.

### Step 6: remove the repository rules
- delivers: R10

Delete the twelve files under `.claude/rules/` listed above. Nothing else: the scrum plugin's mentions of the folder leave with that plugin in hardened-delivery.

## Risks

Step 2 is the riskiest. It moves every module and every patch target at once, so a test can keep passing while it no longer replaces or checks anything. The step 1 test guards behaviour, and it guards only the paths it runs.

- **Broken imports** (C1): a program importing `skillsign.verify` or `skillsign.signing` stops working, and library callers must pass `edges`.
- **The checker** (C2): pypeeker is before 1.0, comes from git, passes with no index, and reads a file with a syntax error without complaint (ruff catches that one). The planted cases in step 5 are the test of the check.
- **Moving ground** (C3): the module list rests on two intents that are not built.
- **Rules gone** (C4): a contributor without the owner's plugins has only the check.
- **Not run** (C5): the end-to-end tests get new imports and are not run. The owner starts that workflow once after the merge.
- **Later plans**: the trust-policy and skill-ecosystem plans name today's paths. Their new modules (`identity.py`, `policy.py`, `claude_code.py`) must go into these parts, or the step 5 check and R1 fail.
- Deleting files under `.claude/` may be refused by a session's permissions. The owner would then delete them.

## Proof

- R1: `find src/skillsign -maxdepth 1 -name '*.py'` prints only `__init__.py` and `app.py`.
- R2, R3: `scripts/check-architecture` exits 0.
- R4: `tests/integration/test_architecture.py`, and the CI job passing on a fresh checkout.
- R5: `uv run mypy src/` passes, and `grep -rn "dict\[str, Any\]" src/skillsign/domain src/skillsign/presentation` prints nothing.
- R6: `grep -rnE "mock|patch|tmp_path|tempfile|datetime\.now|generate_private_key" tests/unit` prints nothing.
- R7: `grep -rnE "patch(\.object)?\(\s*['\"]skillsign|['\"]skillsign\.[a-z_.]*\._|setattr\(.*skillsign" tests/integration` prints nothing, and a reader checks each remaining replacement is a third-party network call.
- R8: `tests/integration/test_behaviour.py` passes, and `git log -p` shows no edit to it or to `expected.json` after step 1.
- R9: the coverage command of step 1 gives shares no lower than recorded, and the table of step 4 accounts for every removed test.
- R10: `ls .claude/rules` finds none of the twelve files.
