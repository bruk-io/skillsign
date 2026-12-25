"""The order of calls that signs a skill, Section 7.2.1 of the SkillSign spec."""

from collections.abc import Callable, Sequence
from pathlib import Path

from skillsign.domain.digest import FileEntry, compute_skill_digest, escape_path
from skillsign.domain.errors import SkillSignError
from skillsign.domain.sidecar import Sidecar, require_writable_skill_version
from skillsign.domain.signing import (
    SignedEntry,
    assemble_sidecar,
    chosen_skill_name,
    entries_to_sign,
    require_skill_file_name,
)
from skillsign.domain.skill_tree import find_skill_name
from skillsign.infra import skill_tree
from skillsign.presentation.edges import Edges
from skillsign.presentation.errors import translated
from skillsign.presentation.skills import (
    find_sidecar,
    read_manifest,
    read_skill_tree,
    shown,
    sidecar_exists,
)


def sign_skill(
    skill_file: Path,
    *,
    edges: Edges,
    force: bool = False,
    on_files: Callable[[Sequence[FileEntry]], None] | None = None,
) -> Sidecar:
    """Execute the full signing algorithm per Section 7.2.1.

    Returns all sidecar fields (Section 6.2).
    Does NOT write the sidecar file — that is the sidecar writer's job.

    When force=False (the default), raises SkillSignError if a sidecar
    already exists (Section 7.2.1 step 3). When force=True, the existing
    sidecar check is skipped and the caller is responsible for overwriting.

    on_files is called with the files to be signed before a token is asked for,
    so that the signer can be shown what the signature will cover.

    Raises:
        SkillSignError: Signing or any of its preconditions fails.
    """
    # Step 1: Only a SKILL.md can be signed, and only one per directory
    skill_name = _require_skill_file(skill_file)

    # Step 2: Read every covered file, before anything else is asked of anyone
    tree = read_skill_tree(skill_file)
    entries = entries_to_sign(tree, skill_name, shown(skill_file))

    # Step 3: Read and validate manifest
    manifest = read_manifest(skill_file.parent / "skillsign.yaml")
    require_writable_skill_version(manifest.skill_version)

    # Step 4: Check for existing sidecar (skipped when --force is set)
    location = find_sidecar(skill_file)
    if not force and sidecar_exists(location):
        raise SkillSignError(
            f"Sidecar already exists: {escape_path(str(location.path))} "
            "(use --force to overwrite)",
            exit_code=10,
        )

    # Step 5: Compute digest
    digest_bytes = compute_skill_digest(
        entries, manifest.skill_id, manifest.skill_version
    )

    if on_files is not None:
        on_files(entries)

    # Step 6-9: Authenticate, obtain a certificate, sign and log
    with translated():
        identity_token = edges.identity_token()
        answer = edges.sign(identity_token, digest_bytes)

    # Step 10: Assemble sidecar data
    return assemble_sidecar(
        SignedEntry(**vars(answer)),
        manifest=manifest,
        digest_bytes=digest_bytes,
        entries=entries,
        timestamp=edges.now().strftime("%Y-%m-%dT%H:%M:%SZ"),
    )


def _require_skill_file(skill_file: Path) -> str:
    """Return the name on disk of the SKILL.md that was asked to be signed.

    Raises:
        SkillSignError: It is not a SKILL.md, or its directory has two.
    """
    path = shown(skill_file)
    require_skill_file_name(skill_file.name, path)
    try:
        names = skill_tree.names_in(skill_file.parent)
    except FileNotFoundError as e:
        raise SkillSignError(f"Skill file not found: {path}", exit_code=10) from e
    except OSError as e:
        raise SkillSignError(f"Cannot read skill file: {e}", exit_code=10) from e
    return chosen_skill_name(find_skill_name(names, skill_file.name), path)
