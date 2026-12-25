"""The calls that reach the world, gathered so a caller can give its own."""

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass(frozen=True)
class Edges:
    """What sign, verify and the commands call to reach beyond this process.

    ``trust_root(offline=...)`` returns the Sigstore trust root or None,
    ``rekor_entry(log_index)`` what Rekor holds there, ``identity_token()``,
    ``ambient_credential()`` and ``read_token(raw_token)`` the signer's identity,
    ``sign(token, digest)`` the signing service's answer and ``now()`` the clock.
    """

    trust_root: Callable[..., Any]
    rekor_entry: Callable[[int], Any]
    identity_token: Callable[[], Any]
    ambient_credential: Callable[[], str | None]
    read_token: Callable[[str], Any]
    sign: Callable[[Any, bytes], Any]
    now: Callable[[], datetime]
