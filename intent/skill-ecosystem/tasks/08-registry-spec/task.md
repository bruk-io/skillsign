---
kind: task
step: 7
delivers: [R13]
size: 3
---
# Task: Write the draft registry specification

## What to build

Step 7 of the plan in `intent/skill-ecosystem/plan.md`; requirement R13 of the spec.

Write `docs/registry-spec.md` (new), a draft that says:

- how a registry proves who owns a namespace;
- how it stops an old sidecar being served again (rollback);
- how it stops a version or format downgrade.

A statement at the top says that nothing in it is implemented. Start from the limitations M1 and M2 in section 12 of `docs/spec.md` and from the sidecar format as it is on `main` (version 2, covering the whole skill directory, with `rekor_log_index`). Add the page to `nav` in `mkdocs.yml`. Write no code.

## Done when

- `docs/registry-spec.md` covers namespace ownership, sidecar rollback and version or format downgrade.
- A statement at its top says nothing in it is implemented.
- It is in `nav` in `mkdocs.yml`, and `make build-docs` succeeds.
