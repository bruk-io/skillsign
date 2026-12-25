---
kind: task
step: 6
delivers: [R11]
size: 3
---
# Task: Write the draft registry specification

## What to build

Step 6 of the plan in `intent/skill-ecosystem/plan.md`; requirement R11 of the spec. The trusted-verification, whole-skill-signature, owner-standards, hardened-delivery and trust-policy intents must be on `main` first; do not start before they are, because the draft describes the version 2 sidecar.

Write `docs/registry-spec.md` (new), a draft that says:

- how a registry proves who owns a namespace;
- how it stops an old sidecar being served again (rollback);
- how it stops a version or format downgrade.

A statement at the top says that nothing in it is implemented. Start from the limitations M1 and M2 in section 12 of `docs/spec.md` and from the sidecar format as it is on `main` (version 2, covering the whole skill directory). Add the page to `nav` in `mkdocs.yml`. Write no code.

## Done when

- `docs/registry-spec.md` covers namespace ownership, sidecar rollback and version or format downgrade.
- A statement at its top says nothing in it is implemented.
- It is in `nav` in `mkdocs.yml`, and `make build-docs` succeeds.
