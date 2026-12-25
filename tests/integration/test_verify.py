"""Integration tests for the verification engine.

Real files, real cryptography. Only the edges are faked: the Sigstore trust
root and the Rekor query.
"""

import base64
import dataclasses
import hashlib
import io
import json
import os
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any
from unittest.mock import patch

import pytest
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.ec import ECDSA
from cryptography.hazmat.primitives.asymmetric.utils import Prehashed
from cryptography.hazmat.primitives.hashes import SHA256

from skillsign.domain.digest import compute_skill_digest
from skillsign.domain.errors import SkillSignError
from skillsign.domain.identity import ExpectedSigner
from skillsign.domain.verify import (
    CertificateSource,
    Trust,
    VerificationResult,
    exit_code_for,
    judge,
)
from skillsign.presentation.skills import find_sidecar, read_skill_tree
from skillsign.presentation.skills import read_sidecar as read_skill_sidecar
from skillsign.presentation.verify import as_trust_root
from tests.adapters import log_entry_from_sidecar, read_sidecar, verify_skill
from tests.conftest import (
    ISSUER,
    SIGNER_EMAIL,
    SIGNER_URL,
    SKILL_ID,
    SKILL_VERSION,
    make_signed_sidecar,
    make_trust_root,
    sign_set,
    write_sidecar_yaml,
)
from tests.integration.conftest import make_skill, setup_files, sign_to_disk
from tests.integration.fake_edges import REKOR, push_past, trust_config

_EXPECTED = ExpectedSigner(SIGNER_URL, ISSUER)


@pytest.fixture(autouse=True)
def trust_root() -> Iterator[None]:
    with trust_config():
        yield


def test_verified_happy_path(tmp_path: Path) -> None:
    skill_path, _ = setup_files(tmp_path)
    result, meta = verify_skill(skill_path, trust=Trust(_EXPECTED, None))
    assert result == VerificationResult.VERIFIED
    assert meta["signer"] == SIGNER_URL
    assert meta["skill_id"] == SKILL_ID
    assert meta["skill_version"] == SKILL_VERSION
    assert "error" not in meta


def test_unsigned_no_sidecar(tmp_path: Path) -> None:
    skill_path = tmp_path / "SKILL.md"
    skill_path.write_bytes(b"# Unsigned\n")
    result, meta = verify_skill(skill_path, trust=Trust(_EXPECTED, None))
    assert result == VerificationResult.UNSIGNED
    assert meta == {}


def test_malformed_sidecar_corrupt_yaml(tmp_path: Path) -> None:
    skill_path = tmp_path / "SKILL.md"
    skill_path.write_bytes(b"# Hello\n")
    sidecar_path = Path(str(skill_path) + ".skillsign")
    sidecar_path.write_text(
        "this is not: valid: yaml: at: all: !!!\n", encoding="utf-8"
    )
    result, meta = verify_skill(skill_path, trust=Trust(_EXPECTED, None))
    assert result == VerificationResult.MALFORMED_SIDECAR
    assert "error" in meta


def test_malformed_sidecar_missing_required_field(tmp_path: Path) -> None:
    skill_path = tmp_path / "SKILL.md"
    skill_path.write_bytes(b"# Hello\n")
    sidecar_path = Path(str(skill_path) + ".skillsign")
    sidecar_path.write_text("version: 1\nskill_id: github.com/x/y\n", encoding="utf-8")
    result, meta = verify_skill(skill_path, trust=Trust(_EXPECTED, None))
    assert result == VerificationResult.MALFORMED_SIDECAR
    assert "error" in meta


def test_tampered_digest_mismatch(tmp_path: Path) -> None:
    skill_path, _ = setup_files(tmp_path, skill_content=b"# Original\n")
    skill_path.write_bytes(b"# TAMPERED\n")
    result, meta = verify_skill(skill_path, trust=Trust(_EXPECTED, None))
    assert result == VerificationResult.TAMPERED
    assert "error" in meta
    assert "mismatch" in meta["error"].lower() or "tamper" in meta["error"].lower()


def test_tampered_corrupt_signature(tmp_path: Path) -> None:
    skill_path, _ = setup_files(tmp_path, corrupt_signature=True)
    result, meta = verify_skill(skill_path, trust=Trust(_EXPECTED, None))
    assert result == VerificationResult.TAMPERED
    assert "error" in meta


def test_tampered_wrong_key_signature(tmp_path: Path) -> None:
    content = b"# My Skill\n\nDoes stuff.\n"
    skill_path = tmp_path / "SKILL.md"
    skill_path.write_bytes(content)
    sidecar, _, _ = make_signed_sidecar(content)
    wrong_key = ec.generate_private_key(ec.SECP256R1())
    digest = compute_skill_digest(sidecar["files"], SKILL_ID, SKILL_VERSION)
    wrong_signature = wrong_key.sign(digest, ECDSA(Prehashed(SHA256())))
    sidecar["signature"] = base64.b64encode(wrong_signature).decode()
    # Rekor logged this very signature, so only the signature check can fail
    sidecar["rekor_set"] = sign_set(sidecar)
    write_sidecar_yaml(sidecar, Path(str(skill_path) + ".skillsign"))

    result, meta = verify_skill(skill_path, trust=Trust(_EXPECTED, None))

    assert result == VerificationResult.TAMPERED
    assert meta["error"] == "ECDSA signature verification failed"


def test_unreadable_skill_file_raises_error(tmp_path: Path) -> None:

    skill_path, _ = setup_files(tmp_path)
    skill_path.unlink()

    with pytest.raises(SkillSignError) as exc_info:
        verify_skill(skill_path, trust=Trust(_EXPECTED, None))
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

    with patch(REKOR) as query:
        result, _meta = verify_skill(
            skill_path, trust=Trust(_EXPECTED, None), strict=strict
        )

    assert result == VerificationResult.INVALID_CERT
    query.assert_not_called()


def test_wrong_signer_is_identity_mismatch(tmp_path: Path) -> None:
    skill_path, _ = setup_files(tmp_path)
    result, _meta = verify_skill(
        skill_path,
        trust=Trust(ExpectedSigner("https://github.com/other", ISSUER), None),
    )
    assert result == VerificationResult.IDENTITY_MISMATCH


def test_signer_who_is_not_the_owner_is_skill_id_mismatch(tmp_path: Path) -> None:
    skill_path, _ = setup_files(tmp_path, skill_id="github.com/other-org/x")
    result, _meta = verify_skill(skill_path, trust=Trust(_EXPECTED, None))
    assert result == VerificationResult.SKILL_ID_MISMATCH


def test_verified_email_signer(tmp_path: Path) -> None:
    skill_path, _ = setup_files(tmp_path, signer=SIGNER_EMAIL)
    result, meta = verify_skill(
        skill_path, trust=Trust(ExpectedSigner(SIGNER_EMAIL, ISSUER), None)
    )
    assert result == VerificationResult.VERIFIED, meta


# ---------------------------------------------------------------------------
# Trust root
# ---------------------------------------------------------------------------


def test_failed_refresh_fails_without_reading_offline_data(tmp_path: Path) -> None:
    skill_path, _ = setup_files(tmp_path)
    asked: list[bool] = []

    def source(offline: bool) -> Any:
        asked.append(offline)
        return make_trust_root() if offline else None

    with trust_config(source):
        result, meta = verify_skill(skill_path, trust=Trust(_EXPECTED, None))

    assert result == VerificationResult.INVALID_CERT
    assert "trust root unavailable" in meta["error"]
    assert asked == [False]


def test_offline_reads_offline_data(tmp_path: Path) -> None:
    skill_path, _ = setup_files(tmp_path)

    def source(offline: bool) -> Any:
        return make_trust_root() if offline else None

    with trust_config(source):
        result, meta = verify_skill(
            skill_path, trust=Trust(_EXPECTED, None), offline=True
        )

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
    """Verify with --strict, Rekor answering as told."""
    if "return_value" in rekor:
        answer = json.dumps({"uuid": rekor["return_value"]}).encode()
        rekor["return_value"] = io.BytesIO(answer)
    with patch(REKOR, **rekor):
        return verify_skill(skill_path, trust=Trust(_EXPECTED, None), strict=True)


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
    result, meta = _strict(skill_path, side_effect=OSError("refused"))
    assert result == VerificationResult.INVALID_CERT
    assert "failed" in meta["error"]


# ---------------------------------------------------------------------------
# The signature covers the whole skill directory
# ---------------------------------------------------------------------------


def _verify(skill_file: Path) -> tuple[VerificationResult, dict]:
    return verify_skill(skill_file, trust=Trust(_EXPECTED, None))


@pytest.fixture
def signed_skill(tmp_path: Path, sigstore: object) -> Path:
    """Return the SKILL.md of a signed skill with a script."""
    skill_file = make_skill(tmp_path / "skill")
    sign_to_disk(skill_file)
    result, meta = _verify(skill_file)
    assert result == VerificationResult.VERIFIED, meta
    return skill_file


def _append(path: Path, content: bytes) -> None:
    path.write_bytes(path.read_bytes() + content)


@pytest.mark.parametrize(
    "change",
    [
        lambda root: _append(root / "SKILL.md", b"x"),
        lambda root: _append(root / "scripts" / "run.sh", b"x"),
        lambda root: (root / "SKILL.md").write_bytes(
            (root / "SKILL.md").read_bytes().replace(b"\n", b"\r\n")
        ),
        lambda root: _append(root / "SKILL.md", b" "),
        lambda root: (root / "added.md").write_text("new"),
        lambda root: (root / ".hidden").write_text("new"),
        lambda root: (root / "scripts" / "run.sh").unlink(),
        lambda root: (root / "scripts" / "run.sh").rename(root / "run.sh"),
        lambda root: (root / "scripts" / "run.sh").chmod(0o755),
    ],
    ids=[
        "skill-byte",
        "script-byte",
        "crlf",
        "trailing-space",
        "added",
        "added-hidden",
        "removed",
        "renamed",
        "executable-set",
    ],
)
def test_changed_skill_is_tampered(
    signed_skill: Path, change: Callable[[Path], object]
) -> None:
    change(signed_skill.parent)
    result, meta = _verify(signed_skill)
    assert result == VerificationResult.TAMPERED, meta
    assert exit_code_for(result) == 1


def test_cleared_execute_bit_is_tampered(tmp_path: Path, sigstore: object) -> None:
    skill_file = make_skill(tmp_path / "skill")
    script = skill_file.parent / "scripts" / "run.sh"
    script.chmod(0o755)
    sign_to_disk(skill_file)
    assert _verify(skill_file)[0] == VerificationResult.VERIFIED

    script.chmod(0o644)

    assert _verify(skill_file)[0] == VerificationResult.TAMPERED


def test_empty_directory_is_not_covered(signed_skill: Path) -> None:
    (signed_skill.parent / "empty").mkdir()
    assert _verify(signed_skill)[0] == VerificationResult.VERIFIED


@pytest.mark.parametrize("target", ["SKILL.md", "scripts", "nothing", None])
def test_link_or_fifo_added_to_a_skill_is_tampered(
    signed_skill: Path, target: str | None
) -> None:
    added = signed_skill.parent / "added"
    if target is None:
        os.mkfifo(added)
    else:
        added.symlink_to(target)
    result, meta = _verify(signed_skill)
    assert result == VerificationResult.TAMPERED
    assert "added" in meta["error"]


def test_skill_reached_through_a_link_verifies(
    signed_skill: Path, tmp_path: Path
) -> None:
    link = tmp_path / "linked"
    link.symlink_to(signed_skill.parent, target_is_directory=True)
    assert _verify(link / "SKILL.md")[0] == VerificationResult.VERIFIED


@pytest.mark.parametrize("with_digest", [False, True])
def test_editing_the_file_list_does_not_verify(
    signed_skill: Path, with_digest: bool
) -> None:
    script = signed_skill.parent / "scripts" / "run.sh"
    sidecar_path = signed_skill.parent / "SKILL.md.skillsign"
    old = hashlib.sha256(script.read_bytes()).hexdigest()
    script.write_bytes(b"#!/bin/sh\necho evil\n")
    new = hashlib.sha256(script.read_bytes()).hexdigest()
    sidecar_path.write_text(sidecar_path.read_text().replace(old, new))
    if with_digest:
        digest = compute_skill_digest(
            read_skill_tree(signed_skill).entries, SKILL_ID, SKILL_VERSION
        )
        _edit(sidecar_path, "digest", f"sha256:{digest.hex()}")

    result, meta = _verify(signed_skill)

    assert result == VerificationResult.TAMPERED, meta


@pytest.mark.parametrize(
    ("field", "value"),
    [("skill_id", "github.com/test-org/other"), ("skill_version", "9.9.9")],
)
def test_editing_id_or_version_is_tampered(
    signed_skill: Path, field: str, value: str
) -> None:
    _edit(signed_skill.parent / "SKILL.md.skillsign", field, value)
    assert _verify(signed_skill)[0] == VerificationResult.TAMPERED


def test_sidecar_beside_another_file_is_malformed(signed_skill: Path) -> None:
    other = signed_skill.parent / "other.md"
    other.write_text("# other\n")
    Path(f"{other}.skillsign").write_bytes(
        (signed_skill.parent / "SKILL.md.skillsign").read_bytes()
    )
    assert _verify(other)[0] == VerificationResult.MALFORMED_SIDECAR


def test_lower_case_skill_file_verifies(tmp_path: Path, sigstore: object) -> None:
    skill_file = make_skill(tmp_path / "skill")
    lower = skill_file.rename(skill_file.parent / "skill.md")
    sign_to_disk(lower)
    assert _verify(lower)[0] == VerificationResult.VERIFIED


def test_signed_by_another_spelling_verifies_by_the_name_on_disk(
    tmp_path: Path, sigstore: object
) -> None:
    skill_file = make_skill(tmp_path / "skill")
    spelled = skill_file.parent / "skill.md"
    if not spelled.exists():
        pytest.skip("filesystem is case sensitive")
    assert sign_to_disk(spelled).name == "SKILL.md.skillsign"
    assert _verify(skill_file)[0] == VerificationResult.VERIFIED


@pytest.mark.parametrize("kind", ["link", "dangling", "fifo"])
def test_sidecar_that_is_not_a_file_is_tampered(tmp_path: Path, kind: str) -> None:
    skill_file = make_skill(tmp_path / "skill")
    sidecar_path = skill_file.parent / "SKILL.md.skillsign"
    if kind == "fifo":
        os.mkfifo(sidecar_path)
    else:
        sidecar_path.symlink_to("SKILL.md" if kind == "link" else "nothing")
    assert _verify(skill_file)[0] == VerificationResult.TAMPERED


@pytest.mark.parametrize(
    "limit", ["MAX_FILES", "MAX_BYTES", "MAX_ENTRIES", "MAX_DEPTH"]
)
def test_skill_past_a_limit_is_tampered(signed_skill: Path, limit: str) -> None:
    push_past(signed_skill.parent, limit)
    result, meta = _verify(signed_skill)
    assert result == VerificationResult.TAMPERED
    assert "more than" in meta["error"]


def test_sidecar_past_the_size_limit_is_tampered(signed_skill: Path) -> None:
    (signed_skill.parent / "SKILL.md.skillsign").write_bytes(b"x" * 524_289)
    assert _verify(signed_skill)[0] == VerificationResult.TAMPERED


# ---------------------------------------------------------------------------
# A failed verification names the files, once the list is authenticated
# ---------------------------------------------------------------------------


def test_every_difference_is_named(signed_skill: Path) -> None:
    root = signed_skill.parent
    _append(signed_skill, b"x")
    (root / "added.md").write_text("new")
    (root / "scripts" / "run.sh").unlink()

    _, meta = _verify(signed_skill)

    assert meta["error"].splitlines()[1:] == [
        "  changed: SKILL.md",
        "  added: added.md",
        "  removed: scripts/run.sh",
    ]


def test_replaced_entry_is_listed_once(signed_skill: Path) -> None:
    script = signed_skill.parent / "scripts" / "run.sh"
    script.unlink()
    script.symlink_to("nothing")

    _, meta = _verify(signed_skill)

    assert meta["error"].splitlines()[1:] == [
        "  changed: scripts/run.sh (symbolic link)"
    ]


def test_altered_list_names_no_file(signed_skill: Path) -> None:
    script = signed_skill.parent / "scripts" / "run.sh"
    sidecar_path = signed_skill.parent / "SKILL.md.skillsign"
    old = hashlib.sha256(script.read_bytes()).hexdigest()
    script.write_bytes(b"#!/bin/sh\necho evil\n")
    new = hashlib.sha256(script.read_bytes()).hexdigest()
    sidecar_path.write_text(sidecar_path.read_text().replace(old, new))
    (signed_skill.parent / "decoy.md").write_text("harmless")

    result, meta = _verify(signed_skill)

    assert result == VerificationResult.TAMPERED
    assert "cannot be authenticated" in meta["error"]
    assert "decoy" not in meta["error"]
    assert "run.sh" not in meta["error"]


def test_another_signer_gets_no_file_names(signed_skill: Path) -> None:
    (signed_skill.parent / "added.md").write_text("new")

    result, meta = verify_skill(
        signed_skill,
        trust=Trust(ExpectedSigner("https://github.com/other", ISSUER), None),
    )

    assert result == VerificationResult.TAMPERED
    assert "added.md" not in meta["error"]


def test_certificate_source_reaches_the_judgement(tmp_path: Path) -> None:
    skill_path, _ = setup_files(
        tmp_path,
        source_repository_uri="https://github.com/caller-org/app",
        source_ref="refs/heads/main",
    )
    sidecar = read_skill_sidecar(find_sidecar(skill_path).path)

    judged = judge(
        read_skill_tree(skill_path),
        sidecar,
        None,
        as_trust_root(make_trust_root()),
        Trust(_EXPECTED, None),
    )

    assert judged.source == CertificateSource("caller-org/app", "refs/heads/main")


@pytest.mark.parametrize("call", ["fulcio_certs", "check_set", "check_sct"])
@pytest.mark.parametrize("error", [RuntimeError, SkillSignError, KeyError, OSError])
def test_an_error_from_the_trust_root_is_invalid_cert(
    tmp_path: Path, call: str, error: type[Exception]
) -> None:
    def fail(*_: object) -> None:
        raise error("the check broke")

    skill_path, _ = setup_files(tmp_path)
    root = as_trust_root(make_trust_root())
    assert root is not None

    judged = judge(
        read_skill_tree(skill_path),
        read_skill_sidecar(find_sidecar(skill_path).path),
        None,
        dataclasses.replace(root, **{call: fail}),
        Trust(_EXPECTED, None),
    )

    assert judged.entry is None
    assert judged.outcome.result is VerificationResult.INVALID_CERT
    assert "the check broke" in str(judged.outcome.details.error)


def test_an_error_while_building_the_chain_is_invalid_cert(tmp_path: Path) -> None:
    # What is no certificate fails in pyOpenSSL with a TypeError, not with the
    # error that a chain that does not verify raises
    skill_path, _ = setup_files(tmp_path)
    root = as_trust_root(make_trust_root())
    assert root is not None

    judged = judge(
        read_skill_tree(skill_path),
        read_skill_sidecar(find_sidecar(skill_path).path),
        None,
        dataclasses.replace(root, fulcio_certs=lambda _: [object()]),
        Trust(_EXPECTED, None),
    )

    assert judged.entry is None
    assert judged.outcome.result is VerificationResult.INVALID_CERT
    assert "Certificate chain validation failed" in str(judged.outcome.details.error)
