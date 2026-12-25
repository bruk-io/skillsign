---
kind: task
step: 3
delivers: [R5, R8]
depends: [02-move-into-parts]
size: 3
---
# Task: Type the data passed between parts

## What to build

Step 3 of `intent/owner-standards/plan.md`; `spec.md` beside it holds the requirements. It starts from a `main` with the trusted-verification and whole-skill-signature intents on it. Where the code differs from the plan, follow the code.

Requirements R5 and R8. It builds on the `domain`, `infra` and `presentation` packages of task 02, all under `src/skillsign/`.

Replace `dict[str, Any]` with frozen dataclasses:

- `Sidecar` (with its file entries) in `domain/sidecar.py` and `Manifest` in `domain/manifest.py`;
- `Outcome(result, details)` in `domain/verify.py`, where `details` is a typed record with optional signer, issuer, skill id, version and error;
- `SignedEntry` in `domain/signing.py`;
- the CLI's per-file row in `presentation/output.py`.

Carry every other detail the code on `main` puts in these mappings as a typed field too. The only untyped mapping left is what `infra` reads from a source (the Rekor JSON). `infra/rekor.py` turns it at once into its own frozen record of the four fields as read (a missing `body` as `""`, the others as `None`), and `presentation` converts that to `FetchedEntry` in `domain/log_entry.py`, which `mismatched_fields` takes. `log_entry_from_sidecar` takes `Sidecar`. JSON output keeps its keys, their order and its `null` values. Update the existing tests to the new types without loosening an assertion. `tests/integration/test_behaviour.py` and `tests/fixtures/behaviour/` are not edited. Never run `tests/e2e/` with `SKILLSIGN_E2E` set: it signs against real Sigstore.

## Done when

- The sidecar, the manifest, a verification outcome with its details and a signing result are typed values.
- `grep -rnE "(dict|Mapping)\[str, (Any|object)\]" src/skillsign/domain src/skillsign/presentation` prints nothing.
- `tests/integration/test_behaviour.py` passes unedited.
- No assertion is removed or loosened.
- `uv run ruff check . && uv run ruff format --check . && uv run mypy src/ && uv run pytest tests/` passes.
