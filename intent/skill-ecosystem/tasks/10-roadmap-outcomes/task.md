---
kind: task
step: 9
delivers: [R1]
depends: [02-malformed-exit-4, 03-policy-repo-ref, 06-hook-command, 08-registry-spec]
size: 1
---
# Task: Record each Phase 4 outcome in the roadmap

## What to build

Step 9 of the plan in `intent/skill-ecosystem/plan.md`; requirement R1 of the spec.

In `docs/roadmap.md`, mark Phase 4 deliverables 38 to 45 as the table in R1 of `intent/skill-ecosystem/spec.md` says: 39, 40 and 44 built (44 as hooks), 43 specified (`docs/registry-spec.md`), and 38, 41, 42 and 45 dropped, each with the reason copied from that table. Update the Phase 4 row of the roadmap table in `README.md` to match, without co-signing or other identity providers.

## Done when

- Deliverables 38 to 45 each carry the outcome in spec R1, and each dropped one has its reason.
- The Phase 4 row in `README.md` names neither co-signing nor other identity providers.
