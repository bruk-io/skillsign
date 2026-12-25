"""Sign a digest with Sigstore, and return what it answered as plain values.

This is the only module that reads the private attributes of a Sigstore bundle.
"""

from dataclasses import dataclass
from typing import Any

from cryptography import x509
from cryptography.hazmat.primitives.serialization import Encoding
from sigstore.hashes import HashAlgorithm, Hashed  # type: ignore[attr-defined]
from sigstore.sign import (  # type: ignore[attr-defined]
    ClientTrustConfig,
    SigningContext,
)

from skillsign.infra.errors import InfraError

# Verification needs the signed entry timestamp that only this version returns
_REKOR_VERSION = 1


@dataclass(frozen=True)
class Signed:
    """What the signing service answered for one digest."""

    signature: bytes
    certificate: str
    certificate_chain: str | None
    log_id: bytes
    log_index: int
    integrated_time: int
    signed_entry_timestamp: bytes


def sign_digest(identity_token: Any, digest: bytes) -> Signed:
    """Obtain a certificate, sign a SHA-256 digest and log it in Rekor.

    Raises:
        InfraError: Signing failed.
    """
    hashed = Hashed(algorithm=HashAlgorithm.SHA2_256, digest=digest)
    try:
        trust_config = ClientTrustConfig.production()
        trust_config.force_tlog_version = _REKOR_VERSION
        ctx = SigningContext.from_trust_config(trust_config)
        with ctx.signer(identity_token) as signer:
            bundle = signer.sign_artifact(hashed)
    except Exception as e:
        raise InfraError(f"Signing failed: {e}", 10) from e
    return read_bundle(bundle)


def read_bundle(bundle: Any) -> Signed:
    """Return the plain values of a Sigstore Bundle."""
    certificate = bundle.signing_certificate.public_bytes(Encoding.PEM)
    inner = bundle.log_entry._inner  # noqa: SLF001
    return Signed(
        signature=bundle.signature,
        certificate=certificate.decode("ascii"),
        certificate_chain=_extract_cert_chain(bundle),
        # ProtoBytes deserializes base64 on input, so both are raw bytes here
        log_id=inner.log_id.key_id,
        log_index=int(inner.log_index),
        integrated_time=int(inner.integrated_time),
        signed_entry_timestamp=inner.inclusion_promise.signed_entry_timestamp,
    )


def _extract_cert_chain(bundle: Any) -> str | None:
    """Extract the certificate chain PEM from the bundle, if available."""
    try:
        vm = bundle._inner.verification_material  # noqa: SLF001
        if vm.certificate and vm.certificate.raw_bytes:
            # Single cert, no chain
            return None
        if vm.x509_certificate_chain and vm.x509_certificate_chain.certificates:
            certs = vm.x509_certificate_chain.certificates
            # Skip the first cert (leaf), concatenate intermediates
            if len(certs) > 1:
                chain_pem = ""
                for cert_entry in certs[1:]:
                    cert = x509.load_der_x509_certificate(cert_entry.raw_bytes)
                    chain_pem += cert.public_bytes(Encoding.PEM).decode("ascii")
                return chain_pem
    except AttributeError, TypeError:
        pass
    return None
