---
kind: task
step: 5
delivers: [R4]
depends: [02-move-into-parts]
size: 5
---
# Task: Add the architecture check to CI

## What to build

Step 5 of `intent/owner-standards/plan.md`; `spec.md` beside it holds the requirements. It starts from a `main` with the trusted-verification and whole-skill-signature intents on it. Where the code differs from the plan, follow the code.

Requirement R4. It builds on the parts made by task 02. It is a 5 because it brings in pypeeker, a dependency before 1.0 installed from git that passes silently without an index, and needs a rule of our own where its built-in purity rule misses I/O. It is not split: the rule, the script and the planted violations are the proof of each other.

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

The built-in purity rule does not see `urllib.request.urlopen`, `os.environ`, `os.getenv`, `os.urandom` or a `sigstore` call. So `pypeeker_rules/domain_io.py` (new, with `pypeeker_rules/__init__.py`) registers `domain-imports-no-io` with `register_dsl_rule(DslRule(...))` over `imports()`: in `skillsign.domain*` it rejects an `imported_from` of `sigstore*`, `click*`, `urllib.request*`, `os*`, `io`, `pathlib`, `pathlib.Path`, `glob`, `tempfile`, `shutil`, `subprocess`, `socket`, `http.client*`, `time`, `random`, `secrets`, `uuid` and `logging`. `pathlib.PurePosixPath` stays allowed. Where `domain` needs a rejected import for something that does no I/O, change the code or narrow the rule and say why. An exception to the purity rule is an `exclude` entry naming the function, with a comment saying why.

`scripts/check-architecture [root]` (new; bash, `set -euo pipefail`) removes `root/.pypeeker`, then runs `uv run --locked --project <repo> --directory <root> pypeeker index src` and the same with `check --strict`. `root` defaults to the repository. Without the index run, `check` exits `0` having checked nothing. `.github/workflows/ci.yml` calls the script after the type check. `.gitignore` gains `.pypeeker/`, `.coverage` and `coverage.json`.

`tests/integration/test_architecture.py` (new) copies `pyproject.toml`, `src/` and `pypeeker_rules/` to a temporary directory and runs the script on it: clean, then with `domain` importing `infra`, then with an impure function in `domain`, then with a forbidden library import. Each planted case exits non-zero and names the file.

## Done when

- `scripts/check-architecture` exits `0` on the branch, from a checkout with no `.pypeeker/`.
- `tests/integration/test_architecture.py` shows that a forbidden import between parts, an impure function in `domain` and a forbidden library import in `domain` each fail the check and name the file.
- pypeeker is pinned to the commit above and `uv.lock` is updated.
- Every exception to a rule has a comment saying why.
- `ci.yml` calls the script and the job passes on the pull request.
- `uv run ruff check . && uv run ruff format --check . && uv run mypy src/ && uv run pytest tests/` passes.
