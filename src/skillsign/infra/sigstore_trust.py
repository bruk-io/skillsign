"""The checks that read a sigstore trust root.

This is the only module that imports sigstore's private modules or reads private
state of a trust root. The package pins one exact version of sigstore for it.

An authority or key is used only at times its validity period contains. One with
no period, or no start, is not used.
"""

from datetime import datetime
from typing import Any

from cryptography import x509
from cryptography.exceptions import InvalidSignature
from sigstore._internal import sct
from sigstore._internal.trust import CertificateAuthority, Key, KeyringPurpose

from skillsign.infra.errors import InfraError


def _holds(period: Any, moment: datetime) -> bool:
    """Say whether a validity period contains a moment, its ends included."""
    if period is None or period.start is None:
        return False
    return period.start <= moment and (period.end is None or moment <= period.end)


def fulcio_certs(trusted_root: Any, signed_at: datetime) -> list[x509.Certificate]:
    """Return the certificates of the Fulcio authorities valid at a time.

    Raises:
        InfraError: No authority in the trust root was valid then.
    """
    certs: list[x509.Certificate] = []
    for inner in trusted_root._inner.certificate_authorities:
        if _holds(inner.valid_for, signed_at):
            certs.extend(CertificateAuthority(inner).certificates(allow_expired=True))
    if not certs:
        raise InfraError(
            f"No Fulcio certificate authority in the trust root was valid at "
            f"{signed_at.isoformat()}",
            1,
        )
    return certs


def verify_set(
    trusted_root: Any,
    log_id: str,
    payload: bytes,
    signature: bytes,
    signed_at: datetime,
) -> None:
    """Check a signed entry timestamp with the Rekor key that its log ID names.

    ``signed_at`` is the integrated time inside ``payload``, so it is
    authenticated exactly when the signature verifies.

    Raises:
        InfraError: The log ID names no key, that key was not valid at
            ``signed_at``, or it does not verify the signature.
    """
    try:
        wanted = bytes.fromhex(log_id)
        named = [
            log.public_key
            for log in trusted_root._inner.tlogs
            if log.log_id.key_id == wanted
        ]
        if not named:
            raise InfraError(f"no Rekor key in the trust root has log ID {log_id}", 1)
        valid = [key for key in named if _holds(key.valid_for, signed_at)]
        if not valid:
            raise InfraError(
                f"the Rekor key was not valid at {signed_at.isoformat()}", 1
            )
        # Not Keyring.verify, which tries every key when the ID matches none
        Key(valid[0]).verify(signature, payload)
    except InvalidSignature as e:
        raise InfraError(
            "Signed entry timestamp does not verify: invalid signature", 1
        ) from e
    except Exception as e:
        raise InfraError(f"Signed entry timestamp does not verify: {e}", 1) from e


def verify_sct(
    trusted_root: Any, cert: x509.Certificate, issuers: list[x509.Certificate]
) -> None:
    """Check the certificate's one SCT against the trust root's CT log keys.

    ``issuers`` is the verified chain above the certificate, its issuer first.
    The validity periods of CT log keys are not applied.

    Raises:
        InfraError: The certificate has no SCT or more than one, or no CT log
            key in the trust root verifies it.
    """
    try:
        sct.verify_sct(cert, issuers, trusted_root.ct_keyring(KeyringPurpose.VERIFY))
    except Exception as e:
        raise InfraError(
            f"Signed certificate timestamp (SCT) does not verify: {e}", 1
        ) from e
