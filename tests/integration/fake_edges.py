"""Stand-ins for what reaches beyond the process, for tests of the commands."""

import base64
import dataclasses
import json
import time
from typing import Any

from cryptography.hazmat.primitives.asymmetric.ec import ECDSA
from cryptography.hazmat.primitives.asymmetric.utils import Prehashed
from cryptography.hazmat.primitives.hashes import SHA256
from cryptography.hazmat.primitives.serialization import Encoding

from skillsign.app import real_edges
from skillsign.infra.signer import Signed
from skillsign.presentation.edges import Edges
from tests.conftest import SIGNER_URL, TEST_LOG_ID, FakeTrustedRoot, make_test_cert


def make_jwt(**claims: Any) -> str:
    """Return an identity token that reads as one, signed by nobody."""
    now = int(time.time())
    body = {
        "aud": "sigstore",
        "iss": "https://accounts.google.com",
        "sub": "subject",
        "email": "testuser@gmail.com",
        "iat": now,
        "exp": now + 600,
    } | claims
    parts = [{"alg": "HS256", "typ": "JWT"}, body]
    encoded = [
        base64.urlsafe_b64encode(json.dumps(part).encode()).rstrip(b"=").decode()
        for part in parts
    ]
    return ".".join([*encoded, "c2ln"])


def _sign(token: object, digest: bytes) -> Signed:
    """Sign a digest with a test certificate, as the signing service would."""
    cert, key = make_test_cert(SIGNER_URL)
    return Signed(
        signature=key.sign(digest, ECDSA(Prehashed(SHA256()))),
        certificate=cert.public_bytes(Encoding.PEM).decode(),
        certificate_chain=None,
        log_id=bytes.fromhex(TEST_LOG_ID),
        log_index=12345,
        integrated_time=int(time.time()),
        signed_entry_timestamp=b"set",
    )


def fake_edges(**changes: Any) -> Edges:
    """Return edges that reach nothing: a test trust root and a test signer."""
    edges = dataclasses.replace(
        real_edges(),
        trust_root=lambda *, offline: FakeTrustedRoot(),
        identity_token=object,
        sign=_sign,
    )
    return dataclasses.replace(edges, **changes)
