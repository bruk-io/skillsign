"""The text the commands print."""

from collections.abc import Sequence
from dataclasses import dataclass

from skillsign.domain.digest import FileEntry, escape_path
from skillsign.domain.sidecar import Sidecar
from skillsign.domain.verify import Details


@dataclass(frozen=True)
class VerifyRow:
    """One file's entry in the JSON output of ``verify``, in key order."""

    file: str
    result: str
    exit_code: int
    signer: str | None = None
    issuer: str | None = None
    skill_id: str | None = None
    skill_version: str | None = None
    error: str | None = None
    warnings: tuple[str, ...] = ()


def error_lines(details: Details) -> list[str]:
    """Return the lines of a result's error, each one escaped.

    Only a message built from lines has more than one, so that no file name or
    signed value can add a line.
    """
    if details.error is None:
        return []
    lines = details.error_lines or (details.error,)
    return [escape_path(line) for line in lines]


def format_verification_output(file: str, result_value: str, details: Details) -> str:
    """Format a single file's verification result for display."""
    file = escape_path(file)
    warnings = [f"  Warning: {escape_path(text)}" for text in details.warnings or ()]
    if result_value == "VERIFIED":
        lines = [
            f"{file}: VERIFIED",
            f"  Signer: {escape_path(str(details.signer))}",
            f"  Issuer: {escape_path(str(details.issuer))}",
            f"  Skill:  {escape_path(str(details.skill_id))} "
            f"v{escape_path(str(details.skill_version))}",
        ]
    elif result_value == "UNSIGNED":
        lines = [f"{file}: UNSIGNED (no sidecar found)"]
    else:
        lines = [
            f"{file}: {result_value}",
            *(f"  {line}" for line in error_lines(details)),
        ]
    return "\n".join([*lines, *warnings])


def format_files_to_sign(entries: Sequence[FileEntry]) -> str:
    """Format what a signature is about to cover, warning of hidden files."""
    paths = [entry.path for entry in entries]
    lines = [f"Files to sign ({len(paths)}):"]
    lines += [f"  {escape_path(path)}" for path in paths]
    hidden = [p for p in paths if any(s.startswith(".") for s in p.split("/"))]
    if hidden:
        listed = ", ".join(escape_path(path) for path in hidden)
        lines.append(f"Warning: hidden files are included: {listed}")
    return "\n".join(lines)


def format_sign_output(skill_path: str, sidecar_path: str, signer: str) -> str:
    """Format sign command output for display."""
    return (
        f"Signed: {escape_path(skill_path)}\n"
        f"Sidecar: {escape_path(sidecar_path)}\n"
        f"Signer: {escape_path(signer)}"
    )


def format_inspect_output(
    file: str, data: Sidecar, subject_cn: str, issuer_cn: str
) -> str:
    """Format inspect metadata for display."""
    file = escape_path(file)
    paths = [escape_path(entry.path) for entry in data.files]
    subject_cn, issuer_cn = escape_path(subject_cn), escape_path(issuer_cn)
    lines = [
        f"{file}: SIGNED",
        f"  Signer:                {escape_path(data.signer)}",
        f"  Skill ID:              {escape_path(data.skill_id)}",
        f"  Skill Version:         {escape_path(data.skill_version)}",
        f"  Timestamp (unsigned):  {escape_path(data.timestamp)}",
        f"  Digest:                {escape_path(data.digest)}",
        f"  Rekor Log ID:          {escape_path(data.rekor_log_id)}",
        f"  Rekor Timestamp:       {escape_path(data.rekor_timestamp)}",
        f"  Cert Subject CN:       {subject_cn}",
        f"  Cert Issuer CN:        {issuer_cn}",
        f"  Files:                 {len(paths)}",
        *(f"    {path}" for path in paths),
    ]
    return "\n".join(lines)
