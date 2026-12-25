"""Unit tests for rebuilding the Rekor log entry. Plain values only, no I/O."""

import base64
import json
from typing import Any

import pytest

from skillsign.domain.log_entry import LogEntry, set_payload
from tests.adapters import log_entry_from_sidecar, mismatched_fields

_SIDECAR: dict[str, Any] = {
    "digest": "sha256:" + "ab" * 32,
    "signature": "c2ln",
    "certificate": "-----BEGIN CERTIFICATE-----\nAAAA\n-----END CERTIFICATE-----\n",
    "rekor_timestamp": "1970-01-01T00:01:40Z",
    "rekor_log_id": "cd" * 32,
    "rekor_log_index": 7,
}

_PEM_B64 = base64.b64encode(_SIDECAR["certificate"].encode()).decode()

_BODY = (
    '{"apiVersion":"0.0.1","kind":"hashedrekord","spec":{"data":{"hash":'
    f'{{"algorithm":"sha256","value":"{"ab" * 32}"}}}},"signature":'
    f'{{"content":"c2ln","publicKey":{{"content":"{_PEM_B64}"}}}}}}}}'
).encode()


def _fetched(**changes: Any) -> dict[str, Any]:
    """Return the entry as Rekor's API gives it, with fields changed."""
    return {
        "body": base64.b64encode(_BODY).decode(),
        "integratedTime": 100,
        "logID": "cd" * 32,
        "logIndex": 7,
    } | changes


def test_log_entry_from_sidecar_builds_canonical_body() -> None:
    assert log_entry_from_sidecar(_SIDECAR) == LogEntry(
        body=_BODY, integrated_time=100, log_id="cd" * 32, log_index=7
    )


def test_set_payload_is_canonical_json_of_the_four_fields() -> None:
    payload = set_payload(log_entry_from_sidecar(_SIDECAR))
    body = base64.b64encode(_BODY).decode()
    assert (
        payload
        == (
            f'{{"body":"{body}","integratedTime":100,'
            f'"logID":"{"cd" * 32}","logIndex":7}}'
        ).encode()
    )


def test_mismatched_fields_is_empty_for_the_same_entry() -> None:
    assert mismatched_fields(log_entry_from_sidecar(_SIDECAR), _fetched()) == ()


def test_mismatched_fields_ignores_json_layout_of_the_body() -> None:
    spaced = json.dumps(json.loads(_BODY), indent=2).encode()
    fetched = _fetched(body=base64.b64encode(spaced).decode())
    assert mismatched_fields(log_entry_from_sidecar(_SIDECAR), fetched) == ()


@pytest.mark.parametrize(
    "key", ["digest", "signature", "certificate"], ids=lambda key: key
)
def test_mismatched_fields_names_body_when_signed_content_differs(key: str) -> None:
    other = log_entry_from_sidecar(_SIDECAR | {key: "sha256:" + "ee" * 32})
    assert mismatched_fields(other, _fetched()) == ("body",)


@pytest.mark.parametrize(
    ("field", "value"),
    [("integratedTime", 101), ("logID", "ee" * 32), ("logIndex", 8)],
)
def test_mismatched_fields_names_the_differing_field(field: str, value: Any) -> None:
    entry = log_entry_from_sidecar(_SIDECAR)
    assert mismatched_fields(entry, _fetched(**{field: value})) == (field,)


def test_mismatched_fields_rejects_a_body_that_is_not_json() -> None:
    entry = log_entry_from_sidecar(_SIDECAR)
    with pytest.raises(ValueError):
        mismatched_fields(entry, _fetched(body="bm90IGpzb24="))
