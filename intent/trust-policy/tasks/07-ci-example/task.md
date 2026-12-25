---
kind: task
step: 7
delivers: [R21]
depends: [02-verify-with-policy, 03-skill-id-warning, 04-digest-and-signer-org, 05-offline-options, 06-spec-and-readme]
size: 3
---
# Task: Add the CI verification example

## What to build

Read `intent/trust-policy/spec.md` and step 7 of `intent/trust-policy/plan.md`. Build on `main` as it is when you start: the trusted-verification, whole-skill-signature, owner-standards and hardened-delivery work lands first and moves or renames files. The paths below are those of `main` with only trusted-verification built. Where a file has moved (owner-standards splits `src/skillsign/` into `domain/`, `infra/`, `presentation/` and `app.py`), change it where it now is, keep pure decisions apart from I/O and satisfy the import and purity check.

Step 7 of the plan: the CI example. It pins a commit of `main` that holds tasks 01 to 06, so start only when they are merged.

- New `example/ci/.skillsign-policy.yaml`: `version: 1`, `default: deny`, one `allow` rule with `signer: https://github.com/my-org/my-repo/.github/workflows/sign.yml@refs/heads/main` and `issuer: https://token.actions.githubusercontent.com`, with a comment saying to replace the signer.
- New `example/ci/verify-skills.yml`: `permissions: contents: read`; `actions/checkout` and `astral-sh/setup-uv` pinned to commit SHAs with their tags in comments; `persist-credentials: false`; SkillSign run as `uvx --python 3.15 --from git+https://github.com/bruk-io/skillsign@<commit> skillsign verify --policy .skillsign-policy.yaml --policy-digest sha256:<digest of the example policy> 'skills/**/SKILL.md'`, without `--quiet` so a failure says why. Comments at its top say where each file goes, how to recompute the digest, and that a pull request changing both files changes the trust, so both need review.
- New `tests/integration/test_ci_example.py`: reads the `verify` command from the workflow file, runs it through Click in a temporary repository holding the example policy and skills signed with the test trust root as the signer the shipped policy names (the policy file is used unchanged, so its digest still matches, and the command is read from the workflow, not copied into the test), and checks that the digest in the workflow is that of the shipped policy file and that each `uses:` and the install are pinned to 40 hex characters.
- Link the example from `README.md`.

Do not copy the example into this repository's own `.github/workflows/`, and sign nothing against real Sigstore. The owner signing a skill and running the example once before a release stays with the owner.

## Done when

- The two files under `example/ci/` exist, and the policy digest in the workflow equals the SHA-256 of the shipped policy file.
- The test runs the workflow's own `verify` command: exit `0` when every `SKILL.md` under `skills/` is signed as the policy names, non-zero when one is unsigned, changed or signed by someone else.
- Each `uses:` and the SkillSign install are pinned to 40 hex characters, and the pinned SkillSign commit is on `main` and holds tasks 01 to 06.
- `uvx --python 3.15 --from git+https://github.com/bruk-io/skillsign@<commit> skillsign verify --help` lists `--policy`, `--policy-digest`, `--signer-org`, `--offline` and `--offline-age-skip`; the pull request says this was run.
- `README.md` links the example.
- `uv run ruff check . && uv run ruff format --check . && uv run mypy src/ && uv run pytest tests/unit tests/integration` passes, or `./entrypoint check` where it exists. Nothing signs against real Sigstore.
