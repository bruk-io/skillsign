---
kind: task
step: 6
delivers: [R10]
size: 1
---
# Task: Remove the repository rules

## What to build

Step 6 of `intent/owner-standards/plan.md`; `spec.md` beside it holds the requirements. It starts from a `main` with the trusted-verification and whole-skill-signature intents on it. Where the code differs from the plan, follow the code.

Requirement R10. Delete these twelve files under `.claude/rules/`, and nothing else: `c4-component-level.md`, `c4-container-level.md`, `c4-context-level.md`, `c4-deployment.md`, `c4-dynamic-views.md`, `c4-relationships.md`, `c4-specification.md`, `e2e-tests.md`, `integration-tests.md`, `python-scripts.md`, `python314-syntax.md` and `unit-tests.md`. The scrum plugin's mentions of the folder leave with that plugin in the hardened-delivery intent.

Deleting files under `.claude/` changes agent configuration. If the session's permissions refuse it, stop and ask the owner to delete them. Do not work around the refusal. Never commit `.claude/agent-memory/`.

## Done when

- `git ls-files .claude/rules` prints none of the twelve files.
- No other file changes.
- `uv run ruff check . && uv run ruff format --check . && uv run mypy src/ && uv run pytest tests/` passes.
