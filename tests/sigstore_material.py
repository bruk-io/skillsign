"""Certificate transparency and trust roots for test material.

Sigstore publishes neither a way to make an SCT nor a way to make a trust root,
so tests build both here: an SCT as RFC 6962 describes it, and a trust root from
the JSON that Sigstore distributes. Every key given here is a throwaway one.
"""

import base64
import hashlib
import json
import struct
from collections.abc import Mapping, Sequence
from datetime import datetime

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from sigstore.models import TrustedRoot
from sigstore_models.trustroot import v1 as trustroot_v1

_SCT_LIST_OID = x509.ObjectIdentifier("1.3.6.1.4.1.11129.2.4.2")
_PRECERTIFICATE = 1

# A validity period: ``start`` and ``end``, either of which may be left out
type Period = Mapping[str, str]


def public_der(key: ec.EllipticCurvePublicKey) -> bytes:
    """Return a public key as DER SubjectPublicKeyInfo."""
    return key.public_bytes(
        serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo
    )


def log_id(public_key: bytes) -> bytes:
    """Return the ID of a transparency log with this DER public key."""
    return hashlib.sha256(public_key).digest()


def with_sct(
    cert: x509.Certificate,
    issuer_key: ec.EllipticCurvePrivateKey,
    ct_key: ec.EllipticCurvePrivateKey,
    *,
    logged_at: datetime | None = None,
    copies: int = 1,
) -> x509.Certificate:
    """Issue a certificate again with an embedded SCT as its last extension.

    The SCT covers the certificate as it is now, so the one returned has the
    same serial number, validity and other extensions. ``copies`` lists the SCT
    that many times.
    """
    timestamp = int((logged_at or cert.not_valid_before_utc).timestamp() * 1000)
    tbs = cert.tbs_certificate_bytes
    signed = b"".join(
        [
            struct.pack("!BBQH", 0, 0, timestamp, _PRECERTIFICATE),
            hashlib.sha256(public_der(issuer_key.public_key())).digest(),
            len(tbs).to_bytes(3, "big"),
            tbs,
            struct.pack("!H", 0),
        ]
    )
    signature = ct_key.sign(signed, ec.ECDSA(hashes.SHA256()))
    sct = b"".join(
        [
            struct.pack("!B", 0),
            log_id(public_der(ct_key.public_key())),
            struct.pack("!QHBBH", timestamp, 0, 4, 3, len(signature)),
            signature,
        ]
    )
    entries = (struct.pack("!H", len(sct)) + sct) * copies
    listed = struct.pack("!H", len(entries)) + entries

    builder = (
        x509.CertificateBuilder()
        .subject_name(cert.subject)
        .issuer_name(cert.issuer)
        .public_key(cert.public_key())
        .serial_number(cert.serial_number)
        .not_valid_before(cert.not_valid_before_utc)
        .not_valid_after(cert.not_valid_after_utc)
    )
    for extension in cert.extensions:
        builder = builder.add_extension(extension.value, extension.critical)
    builder = builder.add_extension(
        x509.UnrecognizedExtension(_SCT_LIST_OID, _octet_string(listed)),
        critical=False,
    )
    return builder.sign(issuer_key, hashes.SHA256())


def _octet_string(content: bytes) -> bytes:
    """Return a DER OCTET STRING."""
    size = len(content)
    if size < 0x80:
        return bytes([0x04, size]) + content
    length = size.to_bytes((size.bit_length() + 7) // 8, "big")
    return bytes([0x04, 0x80 | len(length)]) + length + content


def trusted_root(
    *,
    authorities: Sequence[tuple[Sequence[x509.Certificate], Period | None]],
    rekor_keys: Sequence[tuple[bytes, Period | None]],
    ct_keys: Sequence[tuple[bytes, Period | None]],
) -> TrustedRoot:
    """Build a trust root as sigstore reads one.

    An authority is its certificate chain and validity period, and a log key is
    its DER public key and validity period. A period of None is left out.
    """
    document = {
        "mediaType": "application/vnd.dev.sigstore.trustedroot+json;version=0.1",
        "certificateAuthorities": [
            {
                "subject": {"organization": "test", "commonName": "test"},
                "uri": "https://fulcio.invalid",
                "certChain": {
                    "certificates": [
                        {"rawBytes": _b64(c.public_bytes(serialization.Encoding.DER))}
                        for c in chain
                    ]
                },
            }
            | ({} if period is None else {"validFor": dict(period)})
            for chain, period in authorities
        ],
        "tlogs": [_log(key, period) for key, period in rekor_keys],
        "ctlogs": [_log(key, period) for key, period in ct_keys],
    }
    return TrustedRoot(trustroot_v1.TrustedRoot.from_json(json.dumps(document)))


def _log(public_key: bytes, period: Period | None) -> dict[str, object]:
    key: dict[str, object] = {
        "rawBytes": _b64(public_key),
        "keyDetails": "PKIX_ECDSA_P256_SHA_256",
    }
    if period is not None:
        key["validFor"] = dict(period)
    return {
        "baseUrl": "https://log.invalid",
        "hashAlgorithm": "SHA2_256",
        "publicKey": key,
        "logId": {"keyId": _b64(log_id(public_key))},
    }


def _b64(data: bytes) -> str:
    return base64.b64encode(data).decode("ascii")
