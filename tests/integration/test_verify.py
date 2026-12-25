"""Integration tests for the verification engine.

Real files, real cryptography. Only the edges are faked: the Sigstore trust
root and the Rekor query.
"""

import base64
import json
from collections.abc import Iterator
from pathlib import Path
from typing import Any
from unittest.mock import patch

import pytest
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.ec import ECDSA
from cryptography.hazmat.primitives.asymmetric.utils import Prehashed
from cryptography.hazmat.primitives.hashes import SHA256

from skillsign.canonical import canonicalize
from skillsign.digest import compute_digest
from skillsign.errors import SkillSignError
from skillsign.log_entry import log_entry_from_sidecar
from skillsign.sidecar import read_sidecar
from skillsign.verify import ExpectedSigner, VerificationResult, verify_skill
from tests.conftest import (
    ISSUER,
    SIGNER_EMAIL,
    SIGNER_URL,
    SKILL_ID,
    SKILL_VERSION,
    FakeTrustedRoot,
    make_signed_sidecar,
    sign_set,
    write_sidecar_yaml,
)
from tests.integration.conftest import setup_files

_EXPECTED = ExpectedSigner(SIGNER_URL, ISSUER)


@pytest.fixture(autouse=True)
def trust_root() -> Iterator[None]:
    with patch("skillsign.verify._get_trusted_root", return_value=FakeTrustedRoot()):
        yield


def test_verified_happy_path(tmp_path: Path) -> None:
    skill_path, _ = setup_files(tmp_path)
    result, meta = verify_skill(skill_path, expected_signer=_EXPECTED)
    assert result == VerificationResult.VERIFIED
    assert meta["signer"] == SIGNER_URL
    assert meta["skill_id"] == SKILL_ID
    assert meta["skill_version"] == SKILL_VERSION
    assert "error" not in meta


def test_unsigned_no_sidecar(tmp_path: Path) -> None:
    skill_path = tmp_path / "SKILL.md"
    skill_path.write_bytes(b"# Unsigned\n")
    result, meta = verify_skill(skill_path, expected_signer=_EXPECTED)
    assert result == VerificationResult.UNSIGNED
    assert meta == {}


def test_malformed_sidecar_corrupt_yaml(tmp_path: Path) -> None:
    skill_path = tmp_path / "SKILL.md"
    skill_path.write_bytes(b"# Hello\n")
    sidecar_path = Path(str(skill_path) + ".skillsign")
    sidecar_path.write_text(
        "this is not: valid: yaml: at: all: !!!\n", encoding="utf-8"
    )
    result, meta = verify_skill(skill_path, expected_signer=_EXPECTED)
    assert result == VerificationResult.MALFORMED_SIDECAR
    assert "error" in meta


def test_malformed_sidecar_missing_required_field(tmp_path: Path) -> None:
    skill_path = tmp_path / "SKILL.md"
    skill_path.write_bytes(b"# Hello\n")
    sidecar_path = Path(str(skill_path) + ".skillsign")
    sidecar_path.write_text("version: 1\nskill_id: github.com/x/y\n", encoding="utf-8")
    result, meta = verify_skill(skill_path, expected_signer=_EXPECTED)
    assert result == VerificationResult.MALFORMED_SIDECAR
    assert "error" in meta


def test_tampered_digest_mismatch(tmp_path: Path) -> None:
    skill_path, _ = setup_files(tmp_path, skill_content=b"# Original\n")
    skill_path.write_bytes(b"# TAMPERED\n")
    result, meta = verify_skill(skill_path, expected_signer=_EXPECTED)
    assert result == VerificationResult.TAMPERED
    assert "error" in meta
    assert "mismatch" in meta["error"].lower() or "tamper" in meta["error"].lower()


def test_tampered_corrupt_signature(tmp_path: Path) -> None:
    skill_path, _ = setup_files(tmp_path, corrupt_signature=True)
    result, meta = verify_skill(skill_path, expected_signer=_EXPECTED)
    assert result == VerificationResult.TAMPERED
    assert "error" in meta


def test_tampered_wrong_key_signature(tmp_path: Path) -> None:
    content = b"# My Skill\n\nDoes stuff.\n"
    skill_path = tmp_path / "SKILL.md"
    skill_path.write_bytes(content)
    sidecar, _, _ = make_signed_sidecar(content)
    wrong_key = ec.generate_private_key(ec.SECP256R1())
    digest = compute_digest(canonicalize(content), SKILL_ID, SKILL_VERSION)
    wrong_signature = wrong_key.sign(digest, ECDSA(Prehashed(SHA256())))
    sidecar["signature"] = base64.b64encode(wrong_signature).decode()
    # Rekor logged this very signature, so only the signature check can fail
    sidecar["rekor_set"] = sign_set(sidecar)
    write_sidecar_yaml(sidecar, Path(str(skill_path) + ".skillsign"))

    result, meta = verify_skill(skill_path, expected_signer=_EXPECTED)

    assert result == VerificationResult.TAMPERED
    assert meta["error"] == "ECDSA signature verification failed"


def test_unreadable_skill_file_raises_error(tmp_path: Path) -> None:
    from skillsign.errors import SkillSignError

    skill_path, _ = setup_files(tmp_path)
    skill_path.unlink()

    with pytest.raises(SkillSignError) as exc_info:
        verify_skill(skill_path, expected_signer=_EXPECTED)
    assert exc_info.value.exit_code == 10


# ---------------------------------------------------------------------------
# Signed entry timestamp, in both modes
# ---------------------------------------------------------------------------


def _edit(sidecar_path: Path, field: str, value: str) -> None:
    lines = sidecar_path.read_text().splitlines()
    edited = [
        f"{field}: {value}" if line.startswith(f"{field}: ") else line for line in lines
    ]
    sidecar_path.write_text("\n".join(edited) + "\n")


@pytest.mark.parametrize("strict", [False, True], ids=["default", "strict"])
@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("rekor_set", "anVuaw=="),
        ("rekor_timestamp", "2026-01-01T00:00:00Z"),
        ("rekor_log_index", "99"),
        ("rekor_log_id", "b" * 64),
    ],
)
def test_changed_log_entry_is_invalid_cert(
    tmp_path: Path, strict: bool, field: str, value: str
) -> None:
    skill_path, sidecar_path = setup_files(tmp_path)
    _edit(sidecar_path, field, value)

    with patch("skillsign.verify.query_rekor_entry") as query:
        result, _meta = verify_skill(
            skill_path, expected_signer=_EXPECTED, strict=strict
        )

    assert result == VerificationResult.INVALID_CERT
    query.assert_not_called()


def test_wrong_signer_is_identity_mismatch(tmp_path: Path) -> None:
    skill_path, _ = setup_files(tmp_path)
    result, _meta = verify_skill(
        skill_path,
        expected_signer=ExpectedSigner("https://github.com/other", ISSUER),
    )
    assert result == VerificationResult.IDENTITY_MISMATCH


def test_verified_email_signer(tmp_path: Path) -> None:
    skill_path, _ = setup_files(tmp_path, signer=SIGNER_EMAIL)
    result, meta = verify_skill(
        skill_path, expected_signer=ExpectedSigner(SIGNER_EMAIL, ISSUER)
    )
    assert result == VerificationResult.VERIFIED, meta


# ---------------------------------------------------------------------------
# Trust root
# ---------------------------------------------------------------------------


def test_failed_refresh_fails_without_reading_offline_data(tmp_path: Path) -> None:
    skill_path, _ = setup_files(tmp_path)
    asked: list[bool] = []

    def source(offline: bool = False) -> Any:
        asked.append(offline)
        return FakeTrustedRoot() if offline else None

    with patch("skillsign.verify._get_trusted_root", source):
        result, meta = verify_skill(skill_path, expected_signer=_EXPECTED)

    assert result == VerificationResult.INVALID_CERT
    assert "trust root unavailable" in meta["error"]
    assert asked == [False]


def test_offline_reads_offline_data(tmp_path: Path) -> None:
    skill_path, _ = setup_files(tmp_path)

    def source(offline: bool = False) -> Any:
        return FakeTrustedRoot() if offline else None

    with patch("skillsign.verify._get_trusted_root", source):
        result, meta = verify_skill(skill_path, expected_signer=_EXPECTED, offline=True)

    assert result == VerificationResult.VERIFIED, meta


# ---------------------------------------------------------------------------
# Strict mode (faked Rekor query)
# ---------------------------------------------------------------------------


def _rekor_entry(sidecar_path: Path) -> dict[str, Any]:
    """Return what Rekor would hold for the sidecar's signature."""
    entry = log_entry_from_sidecar(read_sidecar(sidecar_path))
    return {
        "body": base64.b64encode(entry.body).decode(),
        "integratedTime": entry.integrated_time,
        "logID": entry.log_id,
        "logIndex": entry.log_index,
    }


def _strict(skill_path: Path, **rekor: Any) -> tuple[VerificationResult, dict]:
    with patch("skillsign.verify.query_rekor_entry", **rekor):
        return verify_skill(skill_path, expected_signer=_EXPECTED, strict=True)


def test_strict_verified(tmp_path: Path) -> None:
    skill_path, sidecar_path = setup_files(tmp_path)
    result, meta = _strict(skill_path, return_value=_rekor_entry(sidecar_path))
    assert result == VerificationResult.VERIFIED, meta


@pytest.mark.parametrize(
    "path",
    [
        ("spec", "signature", "publicKey", "content"),
        ("spec", "signature", "content"),
        ("spec", "data", "hash", "value"),
        ("kind",),
    ],
    ids=["certificate", "signature", "digest", "kind"],
)
def test_strict_rejects_another_entry_body(
    tmp_path: Path, path: tuple[str, ...]
) -> None:
    skill_path, sidecar_path = setup_files(tmp_path)
    entry = _rekor_entry(sidecar_path)
    body = json.loads(base64.b64decode(entry["body"]))
    node = body
    for key in path[:-1]:
        node = node[key]
    node[path[-1]] = "something-else"
    entry["body"] = base64.b64encode(json.dumps(body).encode()).decode()

    result, meta = _strict(skill_path, return_value=entry)

    assert result == VerificationResult.INVALID_CERT
    assert "body" in meta["error"]


@pytest.mark.parametrize(
    ("field", "value"),
    [("logIndex", 1), ("logID", "b" * 64), ("integratedTime", 1)],
)
def test_strict_rejects_another_entry_field(
    tmp_path: Path, field: str, value: Any
) -> None:
    skill_path, sidecar_path = setup_files(tmp_path)
    entry = _rekor_entry(sidecar_path) | {field: value}

    result, meta = _strict(skill_path, return_value=entry)

    assert result == VerificationResult.INVALID_CERT
    assert field in meta["error"]


def test_strict_query_failure_is_invalid_cert(tmp_path: Path) -> None:
    skill_path, _ = setup_files(tmp_path)
    result, meta = _strict(skill_path, side_effect=SkillSignError("refused"))
    assert result == VerificationResult.INVALID_CERT
    assert "failed" in meta["error"]
