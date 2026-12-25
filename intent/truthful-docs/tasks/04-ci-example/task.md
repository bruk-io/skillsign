---
kind: task
step: 4
delivers: [R5]
depends: [03-text-pages]
size: 2
---
# Task: Make the CI example run as written

## What to build

Step 4 of the plan. The trust-policy intent adds `example/ci/verify-skills.yml`, its policy file `example/ci/.skillsign-policy.yaml` and `tests/integration/test_ci_example.py`, which runs the workflow's `verify` command. Make the CI example in `site/getting-started.html` that same workflow text, say on the page that the policy file goes with it, and point section 10.5 of `docs/spec.md` at it with the same `verify` command. Do not change the files under `example/ci/`.

Add a test to `tests/integration/test_docs.py` (built by the step 3 task) that the block on the page equals the file, after undoing HTML escaping and markup.

If the example is not on `main`, write the block to the shape that requirement R21 of `intent/trust-policy/spec.md` describes and prove it the same way: a test that runs its `verify` command through Click against skills signed with the test trust root.

This intent is built after the other six, which move code, remove plugins and add commands. Start by reading what is on `main`; paths and names below are those of today, and where something has moved, change it where it now is. No file under `src/` changes.

## Done when

- The CI block in `site/getting-started.html` has the same text as `example/ci/verify-skills.yml`, and a test fails when they differ. If that file does not exist, a test runs the block's `verify` command and it succeeds.
- The page says the policy file goes with the workflow and where each file goes.
- `docs/spec.md` 10.5 points at the example and shows the same `verify` command.
