---
kind: task
step: 7
delivers: [R21]
depends: [02-verify-with-policy, 03-skill-id-warning, 04-digest-and-signer-org, 05-offline-options, 06-spec-and-readme]
size: 3
---
# Task: Add the CI verification example

## What to build

Read `intent/trust-policy/spec.md` and step 7 of `intent/trust-policy/plan.md`. Build on `main` as it is when you start: the trusted-verification, whole-skill-signature, owner-standards and hardened-delivery work lands first. The paths below are those of the owner-standards layout. Where the code differs from them, follow the code, keep decisions in `domain`, I/O in `infra` and commands in `presentation`, and pass `scripts/check-architecture`.

Step 7 of the plan: the CI example. It pins a commit of `main` that holds tasks 01 to 06, so start only when they are merged.

- New `example/ci/.skillsign-policy.yaml`: `version: 1`, `default: deny`, one `allow` rule with `signer: https://github.com/my-org/my-repo/.github/workflows/sign.yml@refs/heads/main` and `issuer: https://token.actions.githubusercontent.com`, with a comment saying to replace the signer.
- New `example/ci/verify-skills.yml`: triggers `pull_request` and `push` to `main`; `permissions: contents: read`; `actions/checkout` and `astral-sh/setup-uv` pinned to commit SHAs with their tags in comments; `setup-uv` given an exact `version`, the one this repository's workflows pin. It checks out the repository with `path: repo` and `bruk-io/skillsign` at `ref: <commit>` with `path: skillsign`, both with `persist-credentials: false`, so that SkillSign's own `SKILL.md` files are not searched. A step with `working-directory: repo` runs `uv run --frozen --no-dev --python 3.15 --project ../skillsign skillsign verify --policy .skillsign-policy.yaml --policy-digest sha256:<digest of the example policy> '**/SKILL.md'`, without `--quiet` so a failure says why. `uvx` is not used, because it ignores `uv.lock`. Comments at its top say where each file goes; how to recompute the digest; that a pull request changing both files changes the trust, so both need review; that anyone able to call a reusable workflow named as signer can sign as it; and that each skill sits below the repository root, because a signature covers `.git` too.
- New `tests/integration/test_ci_example.py`: reads the `verify` command from the workflow file, runs it through Click in a temporary repository holding the example policy and skills signed with the test trust root as the signer the shipped policy names (the policy file is used unchanged, so its digest still matches, and the command is read from the workflow, not copied into the test), and checks that the digest in the workflow is that of the shipped policy file, that each `uses:` and the SkillSign ref are pinned to 40 hex characters, that the uv version is exact and that the command uses `--frozen`.
- Link the example from `README.md`.

Do not copy the example into this repository's own `.github/workflows/`, and sign nothing against real Sigstore. The owner signing a skill and running the example once before a release stays with the owner.

## Done when

- The two files under `example/ci/` exist, and the policy digest in the workflow equals the SHA-256 of the shipped policy file.
- The test runs the workflow's own `verify` command: exit `0` when every `SKILL.md` in the repository is signed as the policy names, non-zero when one is unsigned (also one under `.claude/skills/`), changed or signed by someone else.
- Each `uses:` and the SkillSign ref are pinned to 40 hex characters, the uv version is exact, the workflow runs on `pull_request` and `push`, and the pinned SkillSign commit is on `main` and holds tasks 01 to 06.
- In a checkout of `<commit>`, `uv run --frozen --no-dev --python 3.15 skillsign verify --help` lists `--policy`, `--policy-digest`, `--signer-org`, `--offline` and `--offline-age-skip`; the pull request says this was run.
- `README.md` links the example.
- `uv run ruff check . && uv run ruff format --check . && uv run mypy src/ && uv run pytest tests/unit tests/integration` passes, or `./entrypoint check` where it exists. Nothing signs against real Sigstore.
