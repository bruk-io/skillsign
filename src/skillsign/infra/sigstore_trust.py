"""The checks that read a sigstore trust root.

This is the only module that imports sigstore's private modules or reads private
state of a trust root. The package pins one exact version of sigstore for it.
"""

from typing import Any

from sigstore._internal.trust import KeyringPurpose
from sigstore._utils import KeyID

from skillsign.infra.errors import InfraError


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
