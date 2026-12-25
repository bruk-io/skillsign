---
kind: spec
---
# Spec: The code and tests follow the owner's current standards

This is built after trusted-verification and whole-skill-signature, and before hardened-delivery. It assumes the first two are merged as their specs say, and it applies to the code on `main` when it is built.

"The owner's standards" here are the repository-architecture and python-idioms plugins: `domain`, `infra` and `presentation` parts with an app, unit tests on plain values with no mock, and pypeeker as the architecture linter.

## Requirements

### R1: every module is in domain, infra, presentation or the app

The three parts are packages under `src/skillsign/`. Outside them are only the app module and the package's own `__init__.py`.

### R2: domain imports nothing from another part, and neither does infra

Within `skillsign`, `domain` imports only `domain`, and `infra` imports only `infra`. Only `presentation` and the app join them.

### R3: domain performs no I/O

No file, network, environment, clock or randomness, and no import of `sigstore`, `click` or `urllib.request`. A value of that kind is passed in.

### R4: CI fails when R2 or R3 is broken

This holds on a fresh checkout. A forbidden import and an impure function, each added on purpose, each make the check fail and name the file.

### R5: data passed between parts is typed

The sidecar, the manifest, a verification outcome with its details and a signing result are typed values such as frozen dataclasses, not `dict[str, Any]`. An untyped mapping exists only where infra reads a source's answer.

### R6: unit tests use no mocks and no I/O

No `mock`, `patch` or `monkeypatch`, and no file, temporary directory, network, environment or clock.

### R7: integration tests fake only the edge of the world

They replace only what reaches Rekor, the trust root, the identity provider or the signing service, by passing in a fake provider or replacing the third-party call that goes to the network. A test of a failed file write or removal may also make a standard-library filesystem call fail, replacing it on the standard-library object. No test patches or mocks a `skillsign` function or a private name. Real temporary directories are allowed.

### R8: every command behaves as it did before

For the same inputs, each command in text, JSON and quiet modes gives the same standard output, standard error (log warnings included) and exit code, and `sign` writes the same sidecar bytes.

### R9: everything a test checked before is still checked

No assertion is removed or loosened, and line and branch coverage of `src/skillsign` by the unit and integration tests is not lower than before, both with and without the tests written for R8. A test may move between layers or be rewritten against the new module.

### R10: the repository has no rule that duplicates or contradicts the owner's plugins

`.claude/rules/` holds none of the files it holds today: the seven C4 rules, the three test-layer rules, the script rule and the Python 3.14 syntax rule.

## Design

### Decisions taken for the owner

The owner can override any of these.

1. The import and purity checker is pypeeker.
2. The three parts live inside the `skillsign` package, so the installed package keeps one top-level name.
3. Old module paths are removed, with no re-exporting shims.
4. No `features` folder: the tool is one surface.
5. All repository rule files are removed, not trimmed.
6. The `./entrypoint` command is left to hardened-delivery, and the plugin removals with it (`hardened-delivery.R8`, `hardened-delivery.R9`).
7. The R8 test stays in the suite after this intent. Its no-edit rule binds only this intent's own steps. A later intent changes only the expected entries that its requirement deliberately changes, adds material only for those, and names them in its pull request.
8. R7 lets a test make a standard-library filesystem call fail, so that the existing write and removal failure tests keep their assertions (R9).

### Where the code goes

All paths are under `src/skillsign/`. The sources are today's modules plus those the two earlier intents add (`log_entry.py`, `files.py`, `skill_tree.py`). `canonical.py` is gone by then.

| Part | Holds | From |
|---|---|---|
| `domain/` (new) | errors, exit codes, digest and manifest bytes, log entry construction, sidecar and `skillsign.yaml` parsing and rendering from text, the verification checks including the certificate chain and expected signer, which files a set of names selects, the skill limits | `errors.py`, `exit_codes.py`, `digest.py`, `log_entry.py`, and the pure halves of `sidecar.py`, `manifest.py`, `verify.py`, `signing.py`, `files.py`, `skill_tree.py` |
| `infra/` | Rekor, the trust root, OIDC, the signing service, reading, walking and atomically writing files, the clock | `infra/rekor.py`, `infra/tuf.py`, `auth.py`, and the I/O halves of the modules above |
| `presentation/` (new) | the Click commands, output formatting, and the order of calls for sign and verify, including the `verify_skill` entry point | `cli.py`, `verify.py`, `signing.py` |
| `app.py` (new) | binds the real providers and is the console script | `cli.py` |

A module new since this spec is placed by what it knows, by the same rule. Because infra cannot import domain, it raises its own error type, and presentation turns it into the same message and exit code as today. Sigstore's private attributes are read only in infra, which returns plain values.

`pyproject.toml` points the console script at the app. The wheel smoke test in `.github/workflows/publish.yml` imports modules by name and changes with them. `__init__.py` keeps the version.

### The check

pypeeker ran on Python 3.15 in a trial at commit `cd78c2c` of `brukhabtu/pypeeker`, and reported a forbidden import and an impure function planted in a copy of this code. It goes in its own `arch` dependency group in `pyproject.toml`, which a plain `uv sync` does not install, pinned to a commit, with `uv.lock` updated. Only the check script asks for that group. The packages that build pypeeker are held to exact versions with `[tool.uv] build-constraint-dependencies`, since `uv.lock` does not lock them.

`[tool.pypeeker]` in `pyproject.toml` declares `import-boundaries` with root `skillsign` (R2), and `no-impure-functions` over `skillsign.domain` with `import-time-side-effects` for code at module level (R3). The trial also showed that `pypeeker check` run before any index exists exits `0` without reading the violations. So `scripts/check-architecture` (new) runs `pypeeker index src` and then `pypeeker check --strict`, and `.github/workflows/ci.yml` calls it. Where a built-in rule cannot express R3's list of forbidden libraries, a small rule in `pypeeker_rules/` (new) does. An exception to the purity rule names the function and says why.

### Order of the change

1. Before any code moves, write tests that run each command and record output, exit code and sidecar bytes, faking only the edge, and record the coverage figures, with and without these tests. They pass on the unchanged code and are not edited by the later steps of this intent (R8, R9).
2. Move and split the code, then type the data, keeping those tests passing.
3. Rework the old tests to R6 and R7. Each pull request that removes a test says where its checks now are.
4. Add the check and remove the rules.

`coverage` is added to the `dev` group to measure R9. The C4 model under `architecture/` and the text in `docs/` are not changed here; truthful-docs corrects them.

## How each constraint in the intent is met

| Constraint | Met by |
|---|---|
| Behaviour, output and exit codes do not change. | R8, proved by tests written against the unchanged code. Python import paths do change; see C1. |
| No test is weakened or dropped to make it pass. | R9, with coverage measured before and after, with and without the R8 tests, and each removed test accounted for. |

## Open questions from intent

### Q1: Which import checker is used: pypeeker or import-linter?
- answer: answered

pypeeker. The owner's python-idioms standard names it as the architecture linter, and it runs on Python 3.15. The repository-architecture reference for Python uses import-linter, which stays the fallback if pypeeker stops working. Decided for the owner, who can override it.

## Areas of concern

### C1: moving modules breaks Python imports
- owner: Bruk Habtu

A program that imports `skillsign.verify` or `skillsign.signing` stops working. The intent says behaviour does not change and also asks for a separation that moves these modules. The proposal is to treat the command line as the interface and accept new import paths, since no version with this layout is released.

### C2: the checker is young and its purity rule is a heuristic
- owner: Bruk Habtu

pypeeker is before 1.0, is installed from git, and passes silently without an index. Its purity analysis can miss I/O and can flag harmless mutation. The proposal is to pin it and what builds it, keep it out of the default dependency group, run it only through the script, and keep R4's planted violations as the test of the check.

### C3: the earlier intents are not built yet
- owner: Bruk Habtu

The module table rests on the trusted-verification and whole-skill-signature specs. If either builds differently, the plan uses the paths it finds. The proposal is to cut the plan for this intent after both are merged, or to revise it then.

### C4: contributors without the owner's plugins lose the rules
- owner: Bruk Habtu

The repository is public, and after R10 someone without the plugins has only the CI check to tell them the layout. The proposal is to accept it.

### C5: the end-to-end tests cannot be run here
- owner: Bruk Habtu

They sign against real Sigstore. Their imports are updated but not run. The E2E Tests workflow is disabled, and its job installs dependencies while it holds an identity token. The proposal is that it stays disabled until hardened-delivery's job split and pins are on `main`, and that the owner then enables the E2E Tests workflow, then dispatches it.
