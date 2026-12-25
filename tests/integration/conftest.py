"""Integration test configuration.

Applies pytest.mark.integration to all tests in this directory.
Provides shared fixtures for file I/O based verification tests.
"""

import base64
from collections.abc import Iterator
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock, patch

import pytest
from cryptography.hazmat.primitives.asymmetric.ec import ECDSA
from cryptography.hazmat.primitives.asymmetric.utils import Prehashed
from cryptography.hazmat.primitives.hashes import SHA256
from cryptography.hazmat.primitives.serialization import Encoding

from skillsign.app import real_edges
from skillsign.presentation.sign import sign_skill as _sign_skill
from skillsign.presentation.skills import find_sidecar, write_sidecar
from tests.conftest import (
    SIGNER_URL,
    SKILL_ID,
    SKILL_VERSION,
    TEST_LOG_ID,
    FakeTrustedRoot,
    make_signed_sidecar,
    make_test_cert,
    sign_set,
    write_sidecar_yaml,
)


def sign_skill(*args, **kwargs):
    return _sign_skill(*args, edges=real_edges(), **kwargs)


pytestmark = pytest.mark.integration


def setup_files(
    tmp_path: Path,
    skill_content: bytes = b"# My Skill\n\nDoes stuff.\n",
    **sidecar_kwargs: Any,
) -> tuple[Path, Path]:
    """Write skill file and sidecar to tmp_path. Returns (skill_path, sidecar_path)."""
    skill_path = tmp_path / "SKILL.md"
    skill_path.write_bytes(skill_content)

    sidecar, _, _ = make_signed_sidecar(skill_content, **sidecar_kwargs)
    sidecar_path = Path(str(skill_path) + ".skillsign")
    write_sidecar_yaml(sidecar, sidecar_path)

    return skill_path, sidecar_path


class _FakeSigner:
    """Signs what it is given with a test certificate, as Sigstore would."""

    def sign_artifact(self, hashed: Any) -> MagicMock:
        cert, key = make_test_cert(SIGNER_URL)
        signature = key.sign(hashed.digest, ECDSA(Prehashed(SHA256())))
        integrated_time = int(datetime.now(UTC).timestamp())
        signed_entry = {
            "certificate": cert.public_bytes(Encoding.PEM).decode(),
            "digest": f"sha256:{hashed.digest.hex()}",
            "signature": base64.b64encode(signature).decode(),
            "rekor_timestamp": datetime.fromtimestamp(integrated_time, UTC).isoformat(),
            "rekor_log_id": TEST_LOG_ID,
            "rekor_log_index": 12345,
        }
        bundle = MagicMock()
        bundle.signing_certificate = cert
        bundle.signature = signature
        inner = bundle.log_entry._inner
        inner.log_id.key_id = bytes.fromhex(TEST_LOG_ID)
        inner.log_index = 12345
        inner.integrated_time = integrated_time
        inner.inclusion_promise.signed_entry_timestamp = base64.b64decode(
            sign_set(signed_entry)
        )
        bundle._inner.verification_material.certificate.raw_bytes = b"leaf only"
        return bundle


@pytest.fixture
def sigstore() -> Iterator[MagicMock]:
    """Fake the Sigstore edge: signing and the trust root.

    Returns the mock that asks for the identity token.
    """
    context = MagicMock()
    context.signer.return_value.__enter__.return_value = _FakeSigner()
    with (
        patch("skillsign.infra.auth.get_identity_token") as token,
        patch("skillsign.infra.signer.ClientTrustConfig"),
        patch(
            "skillsign.infra.signer.SigningContext.from_trust_config",
            return_value=context,
        ),
        patch("skillsign.infra.tuf.get_trusted_root", return_value=FakeTrustedRoot()),
    ):
        yield token


def make_skill(root: Path) -> Path:
    """Create an unsigned skill with a script. Returns its SKILL.md."""
    (root / "scripts").mkdir(parents=True)
    (root / "SKILL.md").write_bytes(b"# Skill\n\nRun scripts/run.sh.\n")
    (root / "scripts" / "run.sh").write_bytes(b"#!/bin/sh\necho hello\n")
    (root / "skillsign.yaml").write_text(
        f"skill_id: {SKILL_ID}\nskill_version: {SKILL_VERSION}\n"
    )
    return root / "SKILL.md"


def sign_to_disk(skill_file: Path) -> Path:
    """Sign a skill through the real signer and writer. Returns the sidecar."""
    sidecar_path = find_sidecar(skill_file).path
    write_sidecar(sign_skill(skill_file), sidecar_path)
    return sidecar_path
