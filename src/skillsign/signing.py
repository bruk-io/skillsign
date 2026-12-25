"""Signing engine per Section 7.2.1 of the SkillSign spec.

Orchestrates the 11-step signing algorithm using the Sigstore SDK
for key generation, Fulcio certificate issuance, and Rekor submission.
"""

import base64
import os
from collections.abc import Callable, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from cryptography import x509
from cryptography.hazmat.primitives.serialization import Encoding
from sigstore.hashes import HashAlgorithm, Hashed  # type: ignore[attr-defined]
from sigstore.sign import (  # type: ignore[attr-defined]
    ClientTrustConfig,
    SigningContext,
)

from skillsign.auth import get_identity_token
from skillsign.digest import FileEntry, compute_skill_digest, escape_path
from skillsign.errors import SkillSignError
from skillsign.manifest import read_manifest
from skillsign.sidecar import require_writable_skill_version
from skillsign.skill_tree import (
    find_sidecar,
    find_skill_name,
    read_skill_tree,
    sidecar_exists,
)

_SIDECAR_VERSION = 2
# Verification needs the signed entry timestamp that only this version returns
_REKOR_VERSION = 1


def sign_skill(
    skill_file: Path,
    *,
    force: bool = False,
    on_files: Callable[[Sequence[FileEntry]], None] | None = None,
) -> dict[str, Any]:
    """Execute the full signing algorithm per Section 7.2.1.

    Returns a dict containing all sidecar fields (Section 6.2).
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
    entries = _read_entries(skill_file, skill_name)

    # Step 3: Read and validate manifest
    skill_id, skill_version = read_manifest(skill_file.parent / "skillsign.yaml")
    require_writable_skill_version(skill_version)

    # Step 4: Check for existing sidecar (skipped when --force is set)
    location = find_sidecar(skill_file)
    if not force and sidecar_exists(location):
        raise SkillSignError(
            f"Sidecar already exists: {escape_path(str(location.path))} "
            "(use --force to overwrite)",
            exit_code=10,
        )

    # Step 5: Compute digest
    digest_bytes = compute_skill_digest(entries, skill_id, skill_version)

    if on_files is not None:
        on_files(entries)

    # Step 6-7: Authenticate and obtain Fulcio certificate
    identity_token = get_identity_token()

    # Step 8-9: Sign digest and submit to Rekor via Sigstore SDK
    hashed = Hashed(algorithm=HashAlgorithm.SHA2_256, digest=digest_bytes)

    try:
        trust_config = ClientTrustConfig.production()
        trust_config.force_tlog_version = _REKOR_VERSION
        ctx = SigningContext.from_trust_config(trust_config)
        with ctx.signer(identity_token) as signer:
            bundle = signer.sign_artifact(hashed)
    except Exception as e:
        raise SkillSignError(f"Signing failed: {e}", exit_code=10) from e

    # Step 10: Assemble sidecar data
    return _assemble_sidecar(
        bundle=bundle,
        skill_id=skill_id,
        skill_version=skill_version,
        digest_bytes=digest_bytes,
        entries=entries,
    )


def _require_skill_file(skill_file: Path) -> str:
    """Return the name on disk of the SKILL.md that was asked to be signed.

    Raises:
        SkillSignError: It is not a SKILL.md, or its directory has two.
    """
    shown = escape_path(str(skill_file))
    if skill_file.name.casefold() != "skill.md":
        raise SkillSignError(
            f"Only a SKILL.md can be signed, not {shown}", exit_code=10
        )
    try:
        names = os.listdir(skill_file.parent)
    except FileNotFoundError as e:
        raise SkillSignError(f"Skill file not found: {shown}", exit_code=10) from e
    except OSError as e:
        raise SkillSignError(f"Cannot read skill file: {e}", exit_code=10) from e
    found = find_skill_name(names, skill_file.name)
    if found.skill_md_count > 1:
        raise SkillSignError(
            f"Two files named SKILL.md beside {shown}; keep one", exit_code=10
        )
    if found.name is None:
        raise SkillSignError(f"Skill file not found: {shown}", exit_code=10)
    return found.name


def _read_entries(skill_file: Path, skill_name: str) -> tuple[FileEntry, ...]:
    """Return the files to sign, refusing a skill that could not be verified.

    Raises:
        SkillSignError: The skill holds something refused, or is too large.
    """
    tree = read_skill_tree(skill_file)
    if tree.limit is not None:
        raise SkillSignError(f"Skill is too large: {tree.limit}", exit_code=10)
    if tree.refused:
        listed = ", ".join(
            f"{escape_path(entry.path)}: {entry.reason}" for entry in tree.refused
        )
        raise SkillSignError(f"Cannot sign a skill that holds {listed}", exit_code=10)
    if all(entry.path != skill_name for entry in tree.entries):
        raise SkillSignError(
            f"Skill file not found: {escape_path(str(skill_file))}", exit_code=10
        )
    return tree.entries


def _assemble_sidecar(
    *,
    bundle: Any,
    skill_id: str,
    skill_version: str,
    digest_bytes: bytes,
    entries: tuple[FileEntry, ...],
    timestamp: str | None = None,
) -> dict[str, Any]:
    """Extract sidecar fields from a Sigstore Bundle per Section 6.2.

    Raises:
        SkillSignError: The Rekor log ID is not 64 hex characters.
    """
    cert = bundle.signing_certificate
    log_entry = bundle.log_entry

    # Signature: DER-encoded ECDSA, Base64 with no line breaks
    signature_b64 = base64.b64encode(bundle.signature).decode("ascii")

    # Certificate: PEM-encoded leaf cert
    cert_pem = cert.public_bytes(Encoding.PEM).decode("ascii")

    # Certificate chain: extract from verification material if available
    cert_chain_pem = _extract_cert_chain(bundle)

    # Signer: exact SAN from Fulcio certificate
    signer = _extract_san(cert)

    # Digest: sha256: prefixed lowercase hex
    digest_hex = f"sha256:{digest_bytes.hex()}"

    # Rekor fields from log entry inner object
    inner = log_entry._inner  # noqa: SLF001

    # rekor_log_id: lowercase hex of key_id.
    # ProtoBytes deserializes base64 on input, so key_id is already raw bytes.
    rekor_log_id = inner.log_id.key_id.hex()
    if len(rekor_log_id) != 64:
        raise SkillSignError(
            "rekor_log_id must be exactly 64 hex characters", exit_code=10
        )

    # rekor_log_index: integer log index for entry lookup in strict mode
    rekor_log_index = int(inner.log_index)

    # rekor_timestamp: from integrated_time (unix timestamp) to ISO 8601 UTC
    integrated_time = int(inner.integrated_time)
    rekor_timestamp = datetime.fromtimestamp(integrated_time, tz=UTC).strftime(
        "%Y-%m-%dT%H:%M:%SZ"
    )

    # rekor_set: Signed Entry Timestamp.
    # ProtoBytes deserializes base64 on input, so signed_entry_timestamp
    # is raw bytes at runtime — encode to base64 for the sidecar.
    rekor_set = base64.b64encode(inner.inclusion_promise.signed_entry_timestamp).decode(
        "ascii"
    )

    # Signing timestamp: local system clock, informational only
    if timestamp is None:
        timestamp = datetime.now(tz=UTC).strftime("%Y-%m-%dT%H:%M:%SZ")

    sidecar: dict[str, Any] = {
        "version": _SIDECAR_VERSION,
        "skill_id": skill_id,
        "skill_version": skill_version,
        "signer": signer,
        "timestamp": timestamp,
        "digest": digest_hex,
        "rekor_log_id": rekor_log_id,
        "rekor_log_index": rekor_log_index,
        "rekor_timestamp": rekor_timestamp,
        "rekor_set": rekor_set,
        "certificate": cert_pem,
        "signature": signature_b64,
        "files": entries,
    }

    if cert_chain_pem:
        sidecar["certificate_chain"] = cert_chain_pem

    return sidecar


def _extract_san(cert: x509.Certificate) -> str:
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


def _extract_cert_chain(bundle: Any) -> str | None:
    """Extract the certificate chain PEM from the bundle, if available."""
    try:
        vm = bundle._inner.verification_material  # noqa: SLF001
        if vm.certificate and vm.certificate.raw_bytes:
            # Single cert, no chain
            return None
        if vm.x509_certificate_chain and vm.x509_certificate_chain.certificates:
            certs = vm.x509_certificate_chain.certificates
            # Skip the first cert (leaf), concatenate intermediates
            if len(certs) > 1:
                chain_pem = ""
                for cert_entry in certs[1:]:
                    cert = x509.load_der_x509_certificate(cert_entry.raw_bytes)
                    chain_pem += cert.public_bytes(Encoding.PEM).decode("ascii")
                return chain_pem
    except AttributeError, TypeError:
        pass
    return None
