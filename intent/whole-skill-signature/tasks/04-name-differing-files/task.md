---
kind: task
step: 4
delivers: [R7, R15, R16]
depends: [03-sign-and-verify-directory]
size: 5
---
# Task: Show the files and escape what is printed

## What to build

This is step 4 of `intent/whole-skill-signature/plan.md`; `spec.md` beside it holds the requirements. It starts from a `main` that has the trusted-verification intent on it (`src/skillsign/files.py` and `src/skillsign/log_entry.py` exist).

A failed verification says which files differ (R7), `sign` and `inspect` show what is covered (R16), and nothing taken from a file name or a signed file can add or disguise a line of output (R15). It builds on step 3, where `src/skillsign/verify.py` compares the walk of `src/skillsign/skill_tree.py` with the sidecar's `files`. It is a 5 because naming files safely touches the order of the verification checks, and escaping touches every message. It is not split: all three are the output of one file list and go through the same escaping in `src/skillsign/cli.py`.

In `src/skillsign/verify.py`, build the TAMPERED message from `compare_entries` (in `src/skillsign/digest.py`) and the refused entries: one `changed:`, `added:` or `removed:` line for every path, each passed through `escape_path`, with no truncation. A refused entry is `changed` if its path is in `files` and `added` otherwise, followed by its reason. A replaced entry is not also listed as removed. The same string is the `error` field of JSON output. Past a limit of R13 the walk has stopped, so the message names the limit instead.

The sidecar's `files` is used for naming only after it is authenticated: `compute_skill_digest` of it equals `digest`, and the signature, SET, chain and signer checks pass over that digest. Put those checks in one function that both this path and the success path call. When they do not pass, the result stays TAMPERED and the message says the signed file list cannot be authenticated, so the changed files cannot be named.

Every file name and every sidecar or certificate string in text output and in error messages goes through `escape_path`, value by value so that the line breaks of the output stay. This covers result lines, `ERROR` lines, `sign`, `inspect`, `unsign`, the certificate names and the messages of `signing.py`, `sidecar.py`, `verify.py` and `files.py`. JSON values other than `error` stay as they are.

`_format_verification_output` in `src/skillsign/cli.py` passes the whole `error` through `_printable`, which would put the per-file list on one line. Escape each path and value where the message is built, and print the `error` without escaping it as a whole, keeping its line breaks. That makes every place that builds an `error` responsible for escaping what it puts in, including the text of an exception (`str(e)`), which can quote a sidecar over several lines. The existing newline tests in `tests/integration/test_cli.py` must keep passing unchanged. The other fields of the result are still escaped as they are now.

In `src/skillsign/signing.py`, `sign_skill` takes an `on_files` callback that it calls with the entries after the walk and before it asks for a token. In `src/skillsign/cli.py`, `sign` uses it to print the count, the paths and a warning naming any path with a segment that starts with `.`, to stderr unless `--quiet`, and its JSON output gains `files`, the list of paths. `inspect` lists the paths of the sidecar, as `Files:` with the count in text and `files`, the list, in JSON, and labels its timestamp line `Timestamp (unsigned):`.

## Done when

- One run with a changed, an added and a removed file lists all three in the text output and in the JSON `error` (test in `tests/integration/test_cli.py`).
- In the text output each differing path is on its own line, with a test that compares whole lines.
- A newline in a file name is printed escaped, and the existing newline tests pass unchanged.
- A file and its `files` entry altered together, with a harmless added file beside them, gives TAMPERED that names no file and says the list cannot be authenticated.
- A refused entry is listed once, as `changed` or `added`, with its reason.
- Past a limit, the message names the limit.
- A nested skill whose directory name holds a newline adds no line to the output, and U+202E and U+2028 are escaped in result lines and in `inspect`.
- `sign` prints the covered paths, their count and the hidden-file warning before the token is asked for.
- `sign` and `inspect` JSON output have `files`, and `inspect` marks the timestamp as unsigned.
- `uv run ruff check . && uv run ruff format --check . && uv run mypy src/ && uv run pytest tests/` passes.
