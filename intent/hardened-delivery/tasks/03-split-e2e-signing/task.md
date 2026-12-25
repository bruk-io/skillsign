---
kind: task
step: 3
delivers: [R3]
depends: [02-pin-workflows]
size: 5
---
# Task: Split the end-to-end run by whether it signs

## What to build

Step 3 of the plan; requirement R3. It is a 5 because several parts have to agree (a marker, a fixture mode, two jobs and a hand-over of files between them) and the workflow cannot be tried before merge (area of concern C4 of the spec). It is not split: the marker and the cache-only mode have no use and no proof without the two jobs.

- `pyproject.toml`: register a `signing` marker.
- Mark `test_sign_creates_sidecar` in `tests/e2e/test_cli_e2e.py` and `test_sign_and_verify_round_trip` in `tests/e2e/test_sigstore_flow.py`, plus any other test on `main` by then that signs.
- `tests/e2e/conftest.py`: in the `signed_artifacts` fixture, when `_load_cached()` returns nothing and `SKILLSIGN_E2E_CACHE_ONLY` is set, call `pytest.fail` before anything signs. Put that decision in a plain function that the fixture calls, taking the cached artifacts, the cache-only flag and the signing function as arguments.
- `tests/unit/test_e2e_cache_guard.py` (new): load `tests/e2e/conftest.py` by path and call the function with no cache, the flag set and a signing function that records calls. It fails with `pytest.fail` and records none. No `skillsign` function is patched.
- `.github/workflows/e2e.yml`: top-level `permissions: contents: read`. Job `sign` adds `id-token: write`, sets `enable-cache: false` on `setup-uv`, runs `uv run pytest tests/e2e/ -m signing`, and uploads `tests/e2e/.cache/` with `include-hidden-files: true`, `if-no-files-found: error` and `retention-days: 1`. Job `verify` has `needs: sign`, no added permission, downloads the artifact to `tests/e2e/.cache/`, sets `SKILLSIGN_E2E_CACHE_ONLY=1` and runs `-m "not signing"`. Both jobs set `SKILLSIGN_E2E=1`. Each job keeps the pins and locked installs that the step 2 task added.

The cache holds only public material; check that is still so for what the fixture writes on `main`. Do not run the end-to-end tests: they sign against real Sigstore. The E2E Tests workflow is disabled on GitHub; do not enable or start it.

The trusted-verification, whole-skill-signature and owner-standards work is built before this. Read the files as they are on `main` first; names below are those of today.

## Done when

- `e2e.yml` gives `id-token: write` to `sign` only.
- `uv run pytest tests/e2e --collect-only -m signing` lists only the tests that sign, and `-m "not signing"` lists all the others.
- With `SKILLSIGN_E2E_CACHE_ONLY` set and no cache, the fixture fails before it calls any signing code, and `tests/unit/test_e2e_cache_guard.py` passes showing it.
- `sign` has `enable-cache: false` on `setup-uv`.
- The uploaded and downloaded path is `tests/e2e/.cache/`, with hidden files included on upload.
- Every action added is pinned to a commit SHA.
- The pull request says the workflow is unproven until, after merge, the owner enables the E2E Tests workflow and then dispatches it.
