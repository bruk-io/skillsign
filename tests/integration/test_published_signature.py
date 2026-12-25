"""A published production signature passes the checks of the trust root.

The signature is real and so is the trust root, a committed copy. Nothing here
signs or asks Sigstore for anything. See the README beside the fixtures.
"""

import base64
import json
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest
from cryptography import x509
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.utils import Prehashed
from cryptography.hazmat.primitives.hashes import SHA256
from sigstore.models import TrustedRoot
from sigstore_models.trustroot import v1 as trustroot_v1

from skillsign.domain.log_entry import LogEntry
from skillsign.domain.sidecar import Sidecar
from skillsign.domain.verify import (
    Details,
    Outcome,
    VerificationResult,
    _verify_cert_chain,
    _verify_signed_timestamp,
)
from skillsign.presentation.verify import as_trust_root
from tests.adapters import as_sidecar, log_entry_from_sidecar

_FIXTURES = Path(__file__).parents[1] / "fixtures" / "sigstore"


def _read(name: str) -> dict[str, Any]:
    return json.loads((_FIXTURES / name).read_text(encoding="utf-8"))


_MATERIAL = _read("cosign-darwin-arm64.sigstore.json")["verificationMaterial"]
_SIGNATURE = _read("cosign-darwin-arm64.sigstore.json")["messageSignature"]
(_ENTRY,) = _MATERIAL["tlogEntries"]
_DIGEST = base64.b64decode(_SIGNATURE["messageDigest"]["digest"])
_CERT = x509.load_der_x509_certificate(
    base64.b64decode(_MATERIAL["certificate"]["rawBytes"])
)
_LOG_ID = _ENTRY["logId"]["keyId"]
_SIGNED_AT = datetime.fromtimestamp(int(_ENTRY["integratedTime"]), UTC)


def _sidecar_values() -> dict[str, Any]:
    """Return the published signature as the fields of a sidecar."""
    return {
        "digest": f"sha256:{_DIGEST.hex()}",
        "signature": _SIGNATURE["signature"],
        "certificate": _CERT.public_bytes(serialization.Encoding.PEM).decode(),
        "rekor_log_id": base64.b64decode(_LOG_ID).hex(),
        "rekor_log_index": int(_ENTRY["logIndex"]),
        "rekor_timestamp": _SIGNED_AT.isoformat(),
        "rekor_set": _ENTRY["inclusionPromise"]["signedEntryTimestamp"],
    }


_SIDECAR: Sidecar = as_sidecar(_sidecar_values())


def _verify(document: dict[str, Any]) -> Outcome | None:
    """Run the SET and certificate checks against a trust root.

    Returns the failure, or None when both pass.
    """
    inner = trustroot_v1.TrustedRoot.from_json(json.dumps(document))
    root = as_trust_root(TrustedRoot(inner))
    assert root is not None
    entry = _verify_signed_timestamp(_SIDECAR, root, Details())
    if not isinstance(entry, LogEntry):
        return entry
    failure, _ = _verify_cert_chain(
        _CERT, Details(), _SIDECAR, root=root, signed_at=_SIGNED_AT
    )
    return failure


def test_the_rebuilt_log_entry_is_the_published_one() -> None:
    entry = log_entry_from_sidecar(_sidecar_values())

    assert entry.body == base64.b64decode(_ENTRY["canonicalizedBody"])


def test_the_signature_verifies() -> None:
    public_key = _CERT.public_key()
    assert isinstance(public_key, ec.EllipticCurvePublicKey)

    public_key.verify(
        base64.b64decode(_SIGNATURE["signature"]),
        _DIGEST,
        ec.ECDSA(Prehashed(SHA256())),
    )


def test_the_set_chain_and_sct_verify() -> None:
    assert _verify(_read("trusted_root.json")) is None


def _ended() -> str:
    moment = _SIGNED_AT - timedelta(days=1)
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


def _named_log(document: dict[str, Any]) -> dict[str, Any]:
    (log,) = [t for t in document["tlogs"] if t["logId"]["keyId"] == _LOG_ID]
    return log


def _end_authorities(document: dict[str, Any]) -> None:
    for authority in document["certificateAuthorities"]:
        authority["validFor"]["end"] = _ended()


def _end_rekor_key(document: dict[str, Any]) -> None:
    _named_log(document)["publicKey"]["validFor"]["end"] = _ended()


def _rename_log(document: dict[str, Any]) -> None:
    _named_log(document)["logId"]["keyId"] = base64.b64encode(bytes(32)).decode()


def _remove_ct_logs(document: dict[str, Any]) -> None:
    document["ctlogs"] = []


@pytest.mark.parametrize(
    ("edit", "message"),
    [
        (_end_authorities, "No Fulcio certificate authority"),
        (_end_rekor_key, "Rekor key was not valid"),
        (_rename_log, "has log ID"),
        (_remove_ct_logs, "(SCT) does not verify"),
    ],
)
def test_an_edited_trust_root_refuses_it(
    edit: Callable[[dict[str, Any]], None], message: str
) -> None:
    document = _read("trusted_root.json")
    edit(document)

    failure = _verify(document)

    assert failure is not None
    assert failure.result is VerificationResult.INVALID_CERT
    assert message in str(failure.details.error)
