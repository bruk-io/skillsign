"""Rebuild the Rekor log entry that a sidecar describes.

A ``hashedrekord`` 0.0.1 entry is fully determined by the digest, the signature
and the certificate, so the bytes that Rekor signed (the SET payload) can be
rebuilt from the sidecar. Everything here is pure.
"""

import base64
import binascii
import datetime
import json
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

import rfc8785


@dataclass(frozen=True)
class LogEntry:
    """The fields of a Rekor log entry that the SET covers."""

    body: bytes
    integrated_time: int
    log_id: str
    log_index: int


def log_entry_from_sidecar(sidecar: Mapping[str, Any]) -> LogEntry:
    """Build the log entry for the signature in a validated sidecar.

    A timestamp that cannot be parsed, or a value that canonical JSON cannot
    hold, raises a ValueError.
    """
    public_key = base64.b64encode(sidecar["certificate"].encode()).decode("ascii")
    body = rfc8785.dumps(
        {
            "apiVersion": "0.0.1",
            "kind": "hashedrekord",
            "spec": {
                "data": {
                    "hash": {
                        "algorithm": "sha256",
                        "value": sidecar["digest"].removeprefix("sha256:"),
                    }
                },
                "signature": {
                    "content": sidecar["signature"],
                    "publicKey": {"content": public_key},
                },
            },
        }
    )
    integrated_time = datetime.datetime.fromisoformat(sidecar["rekor_timestamp"])
    return LogEntry(
        body=body,
        integrated_time=int(integrated_time.timestamp()),
        log_id=sidecar["rekor_log_id"],
        log_index=sidecar["rekor_log_index"],
    )


def set_payload(entry: LogEntry) -> bytes:
    """Return the canonical JSON that Rekor signs as the SET.

    A value that canonical JSON cannot hold raises a ValueError.
    """
    return rfc8785.dumps(
        {
            "body": base64.b64encode(entry.body).decode("ascii"),
            "integratedTime": entry.integrated_time,
            "logID": entry.log_id,
            "logIndex": entry.log_index,
        }
    )


def mismatched_fields(entry: LogEntry, fetched: Mapping[str, Any]) -> tuple[str, ...]:
    """Name the fields of a fetched Rekor entry that differ from the rebuilt one.

    Raises:
        ValueError: The fetched body is not Base64 JSON.
    """
    try:
        body = rfc8785.dumps(json.loads(base64.b64decode(fetched.get("body", ""))))
    except (TypeError, binascii.Error) as e:
        raise ValueError(f"entry body cannot be decoded: {e}") from e

    pairs = (
        ("body", body, entry.body),
        ("integratedTime", fetched.get("integratedTime"), entry.integrated_time),
        ("logID", fetched.get("logID"), entry.log_id),
        ("logIndex", fetched.get("logIndex"), entry.log_index),
    )
    return tuple(name for name, found, expected in pairs if found != expected)
