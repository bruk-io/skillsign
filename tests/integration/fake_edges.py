"""Stand-ins for what reaches beyond the process, for tests of the commands."""

import base64
import dataclasses
import json
import time
from collections.abc import Callable
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from unittest.mock import patch

from cryptography.hazmat.primitives.asymmetric.ec import ECDSA
from cryptography.hazmat.primitives.asymmetric.utils import Prehashed
from cryptography.hazmat.primitives.hashes import SHA256
from cryptography.hazmat.primitives.serialization import Encoding

from skillsign.app import real_edges
from skillsign.domain.skill_tree import MAX_BYTES, MAX_DEPTH, MAX_ENTRIES, MAX_FILES
from skillsign.infra.signer import Signed
from skillsign.presentation.edges import Edges
from tests.conftest import SIGNER_URL, TEST_LOG_ID, FakeTrustedRoot, make_test_cert

# The third-party calls that go to the network, or ask the provider or CI
AMBIENT = "id.detect_credential"
TRUST_CONFIG = "sigstore.sign.ClientTrustConfig.production"
SIGNING_CONTEXT = "sigstore.sign.SigningContext.from_trust_config"
REKOR = "urllib.request.urlopen"


def trust_config(
    source: Callable[[bool], Any] = lambda offline: FakeTrustedRoot(),
) -> Any:
    """Replace the fetch of Sigstore's trust configuration.

    ``source(offline)`` gives the trust root, or None where there is none.
    """

    def production(offline: bool = False) -> SimpleNamespace:
        return SimpleNamespace(trusted_root=source(offline))

    return patch(TRUST_CONFIG, side_effect=production)


def push_past(skill_dir: Path, limit: str) -> None:
    """Add to a skill directory until it is past one of the skill limits.

    A name that is not a limit is a ValueError.

    Raises:
        ValueError: There is no such limit.
    """
    big = skill_dir / "past-the-limit"
    big.mkdir()
    if limit == "MAX_FILES":
        for number in range(MAX_FILES + 1):
            (big / f"{number}").touch()
    elif limit == "MAX_BYTES":
        with (big / "large").open("wb") as handle:
            handle.truncate(MAX_BYTES + 1)
    elif limit == "MAX_ENTRIES":
        for number in range(MAX_ENTRIES + 1):
            (big / f"{number}").mkdir()
    elif limit == "MAX_DEPTH":
        big.joinpath(*["d"] * MAX_DEPTH).mkdir(parents=True)
    else:
        raise ValueError(limit)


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


class RunOutToken:
    """A token that was read, then ran out before its validity was asked.

    sigstore refuses to read a token that has already expired, so no real
    token reaches this.
    """

    identity = "https://github.com/test-org/test-repo"
    federated_issuer = "https://accounts.google.com"

    def in_validity_period(self) -> bool:
        """Report that the token is no longer valid."""
        return False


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
