"""Plain-dictionary views of the typed values, for tests that compare fields.

A field that is None is left out, so ``"error" not in meta`` still says that
there is no error.
"""

import dataclasses
from pathlib import Path
from typing import Any

from skillsign.app import real_edges
from skillsign.domain import log_entry, sidecar, verify
from skillsign.presentation import output, sign, skills
from skillsign.presentation import verify as verifying


def fields(value: Any) -> dict[str, Any]:
    """Return the fields of a dataclass that are not None."""
    return {
        field.name: getattr(value, field.name)
        for field in dataclasses.fields(value)
        if getattr(value, field.name) is not None
    }


def as_sidecar(data: dict[str, Any]) -> sidecar.Sidecar:
    """Return a Sidecar of these fields, with any that are left out empty."""
    empty = {field.name: "" for field in dataclasses.fields(sidecar.Sidecar)}
    empty |= {"version": 2, "rekor_log_index": 0, "files": ()}
    empty["certificate_chain"] = None
    return sidecar.Sidecar(**(empty | data))


def as_meta(outcome: verify.Outcome) -> tuple[verify.VerificationResult, dict]:
    """Return an outcome as its result and a dictionary of its details."""
    return outcome.result, fields(outcome.details)


def as_outcome(result: verify.VerificationResult, meta: dict) -> verify.Outcome:
    """Return the outcome that says this about a skill."""
    return verify.Outcome(result, verify.Details(**meta))


def build_yaml(data: dict[str, Any]) -> str:
    return sidecar._build_yaml(as_sidecar(data))


def read_sidecar(path: Path) -> dict[str, Any]:
    return fields(skills.read_sidecar(path))


def write_sidecar(data: dict[str, Any], path: Path) -> None:
    skills.write_sidecar(as_sidecar(data), path)


def read_manifest(path: Path) -> tuple[str, str]:
    manifest = skills.read_manifest(path)
    return manifest.skill_id, manifest.skill_version


def sign_skill(skill_file: Path, **kwargs: Any) -> dict[str, Any]:
    return fields(sign.sign_skill(skill_file, edges=real_edges(), **kwargs))


def verify_skill(skill_file: Path, **kwargs: Any) -> tuple:
    return as_meta(verifying.verify_skill(skill_file, edges=real_edges(), **kwargs))


def log_entry_from_sidecar(data: dict[str, Any]) -> log_entry.LogEntry:
    return log_entry.log_entry_from_sidecar(as_sidecar(data))


def mismatched_fields(
    entry: log_entry.LogEntry, fetched: dict[str, Any]
) -> tuple[str, ...]:
    record = log_entry.FetchedEntry(
        body=fetched.get("body", ""),
        integrated_time=fetched.get("integratedTime"),
        log_id=fetched.get("logID"),
        log_index=fetched.get("logIndex"),
    )
    return log_entry.mismatched_fields(entry, record)


def format_verification_output(file: str, result: str, meta: dict[str, Any]) -> str:
    return output.format_verification_output(file, result, verify.Details(**meta))


def format_inspect_output(
    file: str, data: dict[str, Any], subject_cn: str, issuer_cn: str
) -> str:
    return output.format_inspect_output(file, as_sidecar(data), subject_cn, issuer_cn)
