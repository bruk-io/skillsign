"""E2E test configuration — skips unless SKILLSIGN_E2E=1.

Provides a session-scoped ``signed_artifacts`` fixture that performs ONE
real Sigstore signing, then caches the artifacts to disk for 24 hours.
Subsequent test runs within 24h reuse the cache — no browser prompt needed.
With SKILLSIGN_E2E_CACHE_ONLY set, a missing cache fails instead of signing.
"""

import json
import os
import time
from collections.abc import Callable
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

import pytest
from cryptography import x509

from skillsign.domain.identity import ExpectedSigner
from skillsign.domain.verify import (
    certificate_issuer,
)
from tests.adapters import read_sidecar, sign_skill, write_sidecar

SKILL_CONTENT = """\
# E2E Test Skill

This skill exists solely for automated end-to-end testing.
"""

SKILL_ID = "github.com/bruk-io/skillsign-e2e-test"
SKILL_VERSION = "0.0.1"
MANIFEST_CONTENT = f"skill_id: {SKILL_ID}\nskill_version: {SKILL_VERSION}\n"

_CACHE_DIR = Path(__file__).resolve().parent / ".cache"
_CACHE_FILE = _CACHE_DIR / "signed_artifacts.json"
_CACHE_MAX_AGE = 24 * 60 * 60  # 24 hours


def pytest_collection_modifyitems(
    config: pytest.Config, items: list[pytest.Item]
) -> None:
    if not os.getenv("SKILLSIGN_E2E"):
        skip = pytest.mark.skip(reason="Set SKILLSIGN_E2E=1 to run e2e tests")
        for item in items:
            if "e2e" in item.keywords:
                item.add_marker(skip)


@dataclass(frozen=True)
class SignedArtifacts:
    """Real Sigstore-signed artifacts for e2e test reuse."""

    skill_content: str
    manifest_content: str
    sidecar_text: str
    signer: str
    sidecar_fields: dict[str, Any] = field(default_factory=dict)

    @property
    def expected_signer(self) -> ExpectedSigner:
        """Return the signer of the sidecar and the issuer of its certificate."""
        pem = self.sidecar_fields["certificate"].encode()
        issuer = certificate_issuer(x509.load_pem_x509_certificate(pem))
        return ExpectedSigner(self.signer, issuer or "")

    @property
    def verify_options(self) -> list[str]:
        """Return the CLI options that name the expected signer."""
        expected = self.expected_signer
        return ["--signer", expected.identity, "--signer-issuer", expected.issuer]


def _load_cached() -> SignedArtifacts | None:
    """Load cached artifacts if they exist and are fresh enough."""
    if not _CACHE_FILE.exists():
        return None
    try:
        raw = json.loads(_CACHE_FILE.read_text())
        if time.time() - raw["timestamp"] > _CACHE_MAX_AGE:
            return None
        if raw["sidecar_fields"]["version"] != 2:
            return None
        return SignedArtifacts(
            skill_content=raw["skill_content"],
            manifest_content=raw["manifest_content"],
            sidecar_text=raw["sidecar_text"],
            signer=raw["signer"],
            sidecar_fields=raw["sidecar_fields"],
        )
    except json.JSONDecodeError, KeyError, OSError:
        return None


def _save_cache(artifacts: SignedArtifacts) -> None:
    """Save artifacts to disk cache."""
    _CACHE_DIR.mkdir(parents=True, exist_ok=True)
    # The file list is dataclasses, which JSON cannot hold
    fields = artifacts.sidecar_fields | {
        "files": [asdict(entry) for entry in artifacts.sidecar_fields["files"]]
    }
    _CACHE_FILE.write_text(
        json.dumps(
            {
                "timestamp": time.time(),
                "skill_content": artifacts.skill_content,
                "manifest_content": artifacts.manifest_content,
                "sidecar_text": artifacts.sidecar_text,
                "signer": artifacts.signer,
                "sidecar_fields": fields,
            },
            indent=2,
        )
    )


def cached_or_signed(
    cached: SignedArtifacts | None,
    cache_only: bool,
    sign: Callable[[], SignedArtifacts],
) -> SignedArtifacts:
    """Return the cached artifacts, or sign when that is allowed.

    Without a cache and with signing forbidden, the test fails before anything
    signs.

    Args:
        cached: The artifacts from the cache, or None without a usable cache.
        cache_only: Whether signing is forbidden.
        sign: Signs new artifacts.

    Returns:
        The cached artifacts, or those that sign returns.
    """
    if cached is not None:
        return cached
    if cache_only:
        pytest.fail("SKILLSIGN_E2E_CACHE_ONLY is set and there is no usable cache")
    return sign()


def _sign_artifacts(base: Path) -> SignedArtifacts:
    """Sign a SKILL.md in base with real Sigstore and cache the result."""
    skill_file = base / "SKILL.md"
    skill_file.write_text(SKILL_CONTENT)
    manifest = base / "skillsign.yaml"
    manifest.write_text(MANIFEST_CONTENT)

    sidecar_data = sign_skill(skill_file, force=True)
    sidecar_path = Path(str(skill_file) + ".skillsign")
    write_sidecar(sidecar_data, sidecar_path)

    parsed = read_sidecar(sidecar_path)

    artifacts = SignedArtifacts(
        skill_content=SKILL_CONTENT,
        manifest_content=MANIFEST_CONTENT,
        sidecar_text=sidecar_path.read_text(),
        signer=sidecar_data["signer"],
        sidecar_fields=parsed,
    )

    _save_cache(artifacts)
    return artifacts


@pytest.fixture(scope="session")
def signed_artifacts(
    tmp_path_factory: pytest.TempPathFactory,
) -> SignedArtifacts:
    """Sign a SKILL.md once, cached to disk for 24 hours.

    First run: signs with real Sigstore (browser prompt), caches result.
    Subsequent runs within 24h: loads from cache, no auth needed.
    """
    return cached_or_signed(
        _load_cached(),
        bool(os.getenv("SKILLSIGN_E2E_CACHE_ONLY")),
        lambda: _sign_artifacts(tmp_path_factory.mktemp("signed")),
    )


def setup_signed_copy(signed: SignedArtifacts, dest: Path) -> Path:
    """Copy signed artifacts to dest directory. Returns skill file path."""
    skill_file = dest / "SKILL.md"
    skill_file.write_text(signed.skill_content)
    (dest / "skillsign.yaml").write_text(signed.manifest_content)
    sidecar_path = Path(str(skill_file) + ".skillsign")
    sidecar_path.write_text(signed.sidecar_text)
    return skill_file
