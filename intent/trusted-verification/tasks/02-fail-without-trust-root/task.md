---
kind: task
step: 2
delivers: [R9]
size: 2
---
# Task: Fail when the trust root cannot be refreshed

## What to build

Step 2 of the plan. In `src/skillsign/verify.py`, `verify_skill` and `_verify_cert_chain` each retry `get_trusted_root(offline=True)` when the online refresh returns nothing. Remove both, so cached data is read only when the caller passes `offline=True`. The result for a signed file is INVALID_CERT with an error saying the Sigstore trust root is unavailable, exit 1. `src/skillsign/infra/tuf.py` needs no change: it returns None when a refresh fails.

## Done when

- With a trust root source that fails online and answers offline, verify gives INVALID_CERT and never asks for offline data.
- verify_skill(offline=True) still reads offline data.
- ruff check, ruff format --check, mypy src/ and pytest tests/ pass.
