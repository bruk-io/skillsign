"""Rekor: signed entry timestamp checks, and log queries for strict mode.

This is the only module that imports sigstore's private key types.
"""

import json
import logging
import urllib.request
from dataclasses import dataclass
from typing import Any

from sigstore._internal.trust import KeyringPurpose
from sigstore._utils import KeyID

from skillsign.infra.errors import InfraError

_logger = logging.getLogger(__name__)

_REKOR_BASE_URL = "https://rekor.sigstore.dev"


@dataclass(frozen=True)
class RekorRecord:
    """The four fields of a log entry, as Rekor answered them."""

    body: Any
    integratedTime: Any  # noqa: N815
    logID: Any  # noqa: N815
    logIndex: Any  # noqa: N815


def verify_set(
    trusted_root: Any, log_id: str, payload: bytes, signature: bytes
) -> None:
    """Check a signed entry timestamp against the Rekor keys in the trust root.

    Raises:
        InfraError: No Rekor key in the trust root verifies the signature.
    """
    try:
        keyring = trusted_root.rekor_keyring(KeyringPurpose.VERIFY)
        keyring.verify(
            key_id=KeyID(bytes.fromhex(log_id)), signature=signature, data=payload
        )
    except Exception as e:
        raise InfraError(f"Signed entry timestamp does not verify: {e}", 1) from e


def query_rekor_entry(log_index: int) -> RekorRecord:
    """Fetch a Rekor log entry by its log index.

    Uses the Rekor lookup-by-index API to retrieve the entry.
    Returns the entry's fields, a missing body as empty.

    Raises:
        InfraError: The query fails or returns no usable entry.
    """
    lookup_url = f"{_REKOR_BASE_URL}/api/v1/log/entries?logIndex={log_index}"

    req = urllib.request.Request(
        lookup_url,
        headers={"Accept": "application/json"},
        method="GET",
    )

    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            entries = json.loads(resp.read())
    except (urllib.error.URLError, OSError, TimeoutError) as e:
        raise InfraError(
            f"Rekor query failed for log_index {log_index}: {e}",
            1,
        ) from e
    except (json.JSONDecodeError, ValueError) as e:
        raise InfraError(
            f"Rekor returned invalid JSON for log_index {log_index}: {e}",
            1,
        ) from e

    # Response is a dict keyed by entry UUID
    if not entries or not isinstance(entries, dict):
        raise InfraError(
            f"Rekor returned no entries for log_index {log_index}",
            1,
        )

    entry_uuid = next(iter(entries))
    entry = entries[entry_uuid]
    return RekorRecord(
        body=entry.get("body", ""),
        integratedTime=entry.get("integratedTime"),
        logID=entry.get("logID"),
        logIndex=entry.get("logIndex"),
    )
