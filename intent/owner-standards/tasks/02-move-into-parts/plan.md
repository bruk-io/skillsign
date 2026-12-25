---
kind: plan
---
# Plan: Move the code into domain, infra, presentation and the app

## Files that change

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
- src/skillsign/infra/rekor.py
- src/skillsign/presentation/__init__.py (new)
- src/skillsign/presentation/cli.py (new)
- src/skillsign/presentation/output.py (new)
- src/skillsign/presentation/edges.py (new)
- src/skillsign/presentation/errors.py (new)
- src/skillsign/presentation/sign.py (new)
- src/skillsign/presentation/verify.py (new)
- src/skillsign/presentation/skills.py (new)
- pyproject.toml
- .github/workflows/publish.yml

## Order of work

### Step 1: move and split in one change
- delivers: R1, R2, R3

`domain` holds every decision and takes what it needs as values or callables. `infra` returns tuples and its own records and raises `InfraError`. `presentation/skills.py`, not in the intent's plan, holds the short sequences both `sign` and `verify` need (find the sidecar, read and write it, walk the skill, read the manifest, expand arguments). `presentation/errors.py` turns `InfraError` into `SkillSignError`, on its own so that `auth login` imports no module that reads the open flags.

- The walk takes a `WalkRules` record: the limits, the reasons for refusing and the `domain` checks. Nothing about what a skill may hold is written twice.
- Verification is split at the Rekor query: `domain` judges up to the authenticated log entry, `presentation` fetches, and `domain` judges the answer.
- The `certificate_chain` warning travels back as a value and is logged under the name `skillsign.verify`, as before.
- `app.py` hands the group a factory for `Edges`, so a caller can still pass its own `obj`. It imports no module that reads the open flags, so `--help` and `auth` still work without them.

## Risks

A test keeps passing while its patch no longer replaces anything. Each moved patch target is the function the moved code calls. Behaviour on a path the behaviour test does not run could change.

## Proof

`tests/integration/test_behaviour.py` passes unedited, the existing tests pass with no assertion changed, and the wheel imports from outside the tree.
