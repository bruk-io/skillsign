"""The sequences that reading and writing a skill take.

Each calls ``infra`` for what is on disk and ``domain`` for what it means, and
turns an ``InfraError`` into the ``SkillSignError`` the user sees.
"""

import contextlib
import os
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from skillsign.domain import sidecar as sidecar_format
from skillsign.domain import skill_tree as rules
from skillsign.domain.digest import FileEntry, escape_path, is_valid_path
from skillsign.domain.errors import (
    SidecarNotRegularError,
    SidecarTooLargeError,
    SkillSignError,
)
from skillsign.domain.files import select_skill_files
from skillsign.domain.manifest import parse_manifest
from skillsign.domain.sidecar import parse_sidecar, render_sidecar
from skillsign.domain.skill_tree import RefusedEntry, SkillTree
from skillsign.infra import files, manifest, sidecar, skill_tree
from skillsign.infra.errors import InfraError, SidecarNotRegular, SidecarTooLarge


@dataclass(frozen=True)
class SidecarLocation:
    """Where a skill's sidecar is, or would be written.

    ``matches`` holds every name in the directory that matches the sidecar's.
    Only a case-sensitive filesystem can hold more than one.
    """

    path: Path
    matches: tuple[str, ...]


@contextlib.contextmanager
def translated() -> Iterator[None]:
    """Raise what ``infra`` refuses as the error the user sees.

    Raises:
        SidecarNotRegularError: A sidecar is a link or a special file.
        SidecarTooLargeError: A sidecar is past the size limit.
        SkillSignError: A source failed in another way.
    """
    try:
        yield
    except SidecarNotRegular as e:
        raise SidecarNotRegularError(str(e), exit_code=e.exit_code) from e
    except SidecarTooLarge as e:
        raise SidecarTooLargeError(str(e), exit_code=e.exit_code) from e
    except InfraError as e:
        raise SkillSignError(str(e), exit_code=e.exit_code) from e


def expand_paths(args: Sequence[str], **limits: int) -> list[str]:
    """Return the files that the arguments of ``verify`` name.

    It raises SkillSignError when an argument yields no file, or has two readings.
    """
    with translated():
        return files.expand_paths(args, select=select_skill_files, **limits)


def find_sidecar(skill_file: Path) -> SidecarLocation:
    """Return where the sidecar of a skill file is.

    Raises:
        SkillSignError: The directory cannot be listed.
    """
    directory = skill_file.parent
    try:
        names = skill_tree.names_in(directory)
    except OSError as e:
        raise SkillSignError(
            skill_tree.cannot_read(str(directory), e, escape_path), exit_code=10
        ) from e
    name, matches = rules.match_sidecar(names, skill_file.name)
    return SidecarLocation(directory / name, matches)


def sidecar_exists(location: SidecarLocation) -> bool:
    """Return True if there is an entry of any kind where the sidecar is.

    A link to nothing counts, so a skill with one is not taken as unsigned.
    """
    return bool(location.matches) or files.exists(location.path)


def read_skill_tree(skill_file: Path) -> SkillTree:
    """Walk the directory of ``skill_file`` and hash every file a signature covers.

    It raises SkillSignError when a directory or file cannot be read.
    """
    location = find_sidecar(skill_file)
    walk_rules = skill_tree.WalkRules(
        max_files=rules.MAX_FILES,
        max_bytes=rules.MAX_BYTES,
        max_entries=rules.MAX_ENTRIES,
        max_depth=rules.MAX_DEPTH,
        refused_kind=rules.refused_kind,
        is_valid_path=is_valid_path,
        escape=escape_path,
        symlink=rules.SYMLINK,
        special=rules.SPECIAL,
        invalid_name=rules.INVALID_NAME,
        sidecar_not_regular=rules.SIDECAR_NOT_REGULAR,
        sidecar_twice=rules.SIDECAR_TWICE,
    )
    with translated():
        walk = skill_tree.walk(skill_file.parent, location.matches, walk_rules)
    entries = (FileEntry(*entry) for entry in walk.entries)
    refused = (RefusedEntry(*entry) for entry in walk.refused)
    return SkillTree(
        entries=tuple(sorted(entries, key=lambda entry: entry.path)),
        refused=tuple(sorted(refused, key=lambda entry: entry.path)),
        limit=walk.limit,
    )


def read_sidecar(sidecar_path: Path) -> dict[str, Any]:
    """Read and validate a .skillsign sidecar file.

    It raises SidecarNotRegularError when it is a link or a special file.
    It raises SidecarTooLargeError when it is past the size or file limit.
    It raises MalformedSidecarError when its content is invalid.
    It raises SkillSignError when it is missing or cannot be read.
    """
    with translated():
        raw = sidecar.read_bytes(
            sidecar_path, limit=sidecar_format.MAX_SIDECAR_SIZE, escape=escape_path
        )
    return parse_sidecar(raw, sidecar_path.name)


def write_sidecar(sidecar_data: dict[str, Any], output_path: Path) -> None:
    """Write sidecar data to a .skillsign file atomically.

    It raises SkillSignError when the sidecar cannot be written.
    """
    content = render_sidecar(sidecar_data)
    with translated():
        sidecar.write_atomically(content, output_path)


def remove_sidecar(path: Path) -> None:
    """Delete a sidecar.

    It raises SkillSignError when it cannot be deleted.
    """
    with translated():
        sidecar.remove(path)


def read_manifest(manifest_path: Path) -> tuple[str, str]:
    """Read and validate skillsign.yaml, returning (skill_id, skill_version).

    It raises SkillSignError when the manifest is missing, unreadable or invalid.
    """
    with translated():
        raw = manifest.read_bytes(manifest_path)
    return parse_manifest(raw)


def shown(path: Path) -> str:
    """Return a path as it is safe to print."""
    return escape_path(os.fspath(path))
