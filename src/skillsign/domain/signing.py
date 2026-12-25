"""The decisions of the signing algorithm, Section 7.2.1 of the SkillSign spec."""

import base64
from collections.abc import Sequence
from datetime import UTC, datetime
from typing import Any

from cryptography import x509

from skillsign.domain.digest import FileEntry, escape_path
from skillsign.domain.errors import SkillSignError
from skillsign.domain.skill_tree import SkillName, SkillTree

_SIDECAR_VERSION = 2


def require_skill_file_name(name: str, shown: str) -> None:
    """Require the file asked for to be a SKILL.md.

    Raises:
        SkillSignError: It is not.
    """
    if name.casefold() != "skill.md":
        raise SkillSignError(
            f"Only a SKILL.md can be signed, not {shown}", exit_code=10
        )


def chosen_skill_name(found: SkillName, shown: str) -> str:
    """Return the name on disk of the one SKILL.md of a directory.

    Raises:
        SkillSignError: There are two, or none of that name.
    """
    if found.skill_md_count > 1:
        raise SkillSignError(
            f"Two files named SKILL.md beside {shown}; keep one", exit_code=10
        )
    if found.name is None:
        raise SkillSignError(f"Skill file not found: {shown}", exit_code=10)
    return found.name


def entries_to_sign(
    tree: SkillTree, skill_name: str, shown: str
) -> tuple[FileEntry, ...]:
    """Return the files to sign, refusing a skill that could not be verified.

    Raises:
        SkillSignError: The skill holds something refused, or is too large.
    """
    if tree.limit is not None:
        raise SkillSignError(f"Skill is too large: {tree.limit}", exit_code=10)
    if tree.refused:
        listed = ", ".join(
            f"{escape_path(entry.path)}: {entry.reason}" for entry in tree.refused
        )
        raise SkillSignError(f"Cannot sign a skill that holds {listed}", exit_code=10)
    if all(entry.path != skill_name for entry in tree.entries):
        raise SkillSignError(f"Skill file not found: {shown}", exit_code=10)
    return tree.entries


def assemble_sidecar(
    *,
    signature: bytes,
    certificate: str,
    certificate_chain: str | None,
    log_id: bytes,
    log_index: int,
    integrated_time: int,
    signed_entry_timestamp: bytes,
    skill_id: str,
    skill_version: str,
    digest_bytes: bytes,
    entries: Sequence[FileEntry],
    timestamp: str,
) -> dict[str, Any]:
    """Build the sidecar fields of Section 6.2 from what signing returned.

    ``timestamp`` is the local clock's, and informational only.

    Raises:
        SkillSignError: The Rekor log ID is not 64 hex characters.
    """
    # Signer: exact SAN from Fulcio certificate
    signer = extract_san(x509.load_pem_x509_certificate(certificate.encode()))

    rekor_log_id = log_id.hex()
    if len(rekor_log_id) != 64:
        raise SkillSignError(
            "rekor_log_id must be exactly 64 hex characters", exit_code=10
        )

    # rekor_timestamp: from integrated_time (unix timestamp) to ISO 8601 UTC
    rekor_timestamp = datetime.fromtimestamp(integrated_time, tz=UTC).strftime(
        "%Y-%m-%dT%H:%M:%SZ"
    )

    sidecar: dict[str, Any] = {
        "version": _SIDECAR_VERSION,
        "skill_id": skill_id,
        "skill_version": skill_version,
        "signer": signer,
        "timestamp": timestamp,
        "digest": f"sha256:{digest_bytes.hex()}",
        "rekor_log_id": rekor_log_id,
        "rekor_log_index": log_index,
        "rekor_timestamp": rekor_timestamp,
        "rekor_set": base64.b64encode(signed_entry_timestamp).decode("ascii"),
        "certificate": certificate,
        "signature": base64.b64encode(signature).decode("ascii"),
        "files": entries,
    }

    if certificate_chain:
        sidecar["certificate_chain"] = certificate_chain

    return sidecar


def extract_san(cert: x509.Certificate) -> str:
    """Extract the Subject Alternative Name from a Fulcio certificate.

    Tries URI SAN first (GitHub Actions OIDC), then email SAN (personal
    OAuth via Dex). Raises if neither is found.

    Raises:
        SkillSignError: The certificate has no URI or email SAN.
    """
    try:
        san_ext = cert.extensions.get_extension_for_class(x509.SubjectAlternativeName)
        uris = san_ext.value.get_values_for_type(x509.UniformResourceIdentifier)
        if uris:
            return uris[0]
        emails = san_ext.value.get_values_for_type(x509.RFC822Name)
        if emails:
            return emails[0]
    except x509.ExtensionNotFound:
        pass

    raise SkillSignError(
        "Certificate does not contain a SAN URI or email", exit_code=10
    )
