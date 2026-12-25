"""Certificates, signatures and times the unit tests use, all fixed.

They were made once from a throwaway certificate authority and log key; no
private key is kept.
"""

import base64
import hashlib
from typing import Any

from cryptography import x509
from sigstore.models import TrustedRoot

from skillsign.domain.digest import FileEntry
from tests.sigstore_material import trusted_root

SIGNER_URL = "https://github.com/test-org/repo"
SIGNER_EMAIL = "testuser@gmail.com"
ISSUER = "https://github.com/login/oauth"
SKILL_ID = "github.com/test-org/my-skill"
CONTENT = b"# My Skill\n\nDoes stuff.\n"
SHORT_ISSUER_CERT = (
    "-----BEGIN CERTIFICATE-----\n"
    "MIIBxjCCAW2gAwIBAgIUJxEN34RIbF7MZhmJX7c9xKfm5VgwCgYIKoZIzj0EAwIw\n"
    "GTEXMBUGA1UEAwwOVGVzdCBGdWxjaW8gQ0EwHhcNMjYxMjI1MDU1NTM4WhcNMjYx\n"
    "MjI1MDc1NTM4WjAZMRcwFQYDVQQDDA5Ta2lsbFNpZ24gVGVzdDBZMBMGByqGSM49\n"
    "AgEGCCqGSM49AwEHA0IABK8TmDlOJcZrS4+gWq9xXov0U4sBJWMUqEA9RGM1idDj\n"
    "Jvcuxpze5JmIRQoZNFAX1U0pmbBui6Bt4VP10FHaJNSjgZIwgY8wHwYDVR0jBBgw\n"
    "FoAUQB2HbOr9y4XaSedntjaPnvnJ0HgwJwYDVR0RBCAwHoYcaHR0cHM6Ly9naXRo\n"
    "dWIuY29tL3Rlc3QtdXNlcjATBgNVHSUEDDAKBggrBgEFBQcDAzAuBgorBgEEAYO/\n"
    "MAEIBCAMHmh0dHBzOi8vZ2l0aHViLmNvbS9sb2dpbi9vYXV0aDAKBggqhkjOPQQD\n"
    "AgNHADBEAiBdXYg4TacfLIXwnubS3gKXeSfnqDJ7aE6aRxZdssLWBQIgIhlwGl1p\n"
    "/mg5+jjCw1t/1EEIYbrdcRFB9g26/tUlfLg=\n"
    "-----END CERTIFICATE-----\n"
)
LONG_ISSUER_CERT = (
    "-----BEGIN CERTIFICATE-----\n"
    "MIICjTCCAjKgAwIBAgIUcl2DQkDMH6CEZkkbX+ADrScEiKIwCgYIKoZIzj0EAwIw\n"
    "GTEXMBUGA1UEAwwOVGVzdCBGdWxjaW8gQ0EwHhcNMjYxMjI1MDU1NTM4WhcNMjYx\n"
    "MjI1MDc1NTM4WjAZMRcwFQYDVQQDDA5Ta2lsbFNpZ24gVGVzdDBZMBMGByqGSM49\n"
    "AgEGCCqGSM49AwEHA0IABAzh8c80ZDB+yrlmcLDkl3mL31TkKLqHaI4xc7hFOcND\n"
    "npRcA0lUsCL/zf6mHnwnZ0/u7YJVjRNb/qaTzA9HWqyjggFWMIIBUjAfBgNVHSME\n"
    "GDAWgBRAHYds6v3LhdpJ52e2No+e+cnQeDAnBgNVHREEIDAehhxodHRwczovL2dp\n"
    "dGh1Yi5jb20vdGVzdC11c2VyMBMGA1UdJQQMMAoGCCsGAQUFBwMDMIHwBgorBgEE\n"
    "AYO/MAEIBIHhDN9odHRwczovL2lzc3Vlci5leGFtcGxlL2FhYWFhYWFhYWFhYWFh\n"
    "YWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFh\n"
    "YWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFh\n"
    "YWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFh\n"
    "YWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhMAoGCCqG\n"
    "SM49BAMCA0kAMEYCIQCPmQj9xo7strPQsAlTFEMk7Mg6eE0GeoLT6/zmabcKewIh\n"
    "AOe0QYNVdp3DDAWgbrKoTXdf8Z5Qu1sMrOt6dr9RzL1m\n"
    "-----END CERTIFICATE-----\n"
)
OLD_ISSUER_CERT = (
    "-----BEGIN CERTIFICATE-----\n"
    "MIIBxDCCAWugAwIBAgIUChevjlgKNCDqHbBReSHXxzgwndowCgYIKoZIzj0EAwIw\n"
    "GTEXMBUGA1UEAwwOVGVzdCBGdWxjaW8gQ0EwHhcNMjYxMjI1MDU1NTM4WhcNMjYx\n"
    "MjI1MDc1NTM4WjAZMRcwFQYDVQQDDA5Ta2lsbFNpZ24gVGVzdDBZMBMGByqGSM49\n"
    "AgEGCCqGSM49AwEHA0IABOJB6jNSExTfh4ZbtyHCy9GyCnKKTG91LwCY+8RY5vQE\n"
    "9CLI2L9mn4+knHXOzsscRCAHPRGNXIOXXRuL6ny6ZfmjgZAwgY0wHwYDVR0jBBgw\n"
    "FoAUQB2HbOr9y4XaSedntjaPnvnJ0HgwJwYDVR0RBCAwHoYcaHR0cHM6Ly9naXRo\n"
    "dWIuY29tL3Rlc3QtdXNlcjATBgNVHSUEDDAKBggrBgEFBQcDAzAsBgorBgEEAYO/\n"
    "MAEBBB5odHRwczovL2dpdGh1Yi5jb20vbG9naW4vb2F1dGgwCgYIKoZIzj0EAwID\n"
    "RwAwRAIgZ93hYzYyq6nFSg+kkL92kjVcymNC9ZsQs5bHSXwUJj0CIF3iNejhQfkz\n"
    "qsT2Sp7ODv3UhnGtK7ChSHPR0G0w3UvT\n"
    "-----END CERTIFICATE-----\n"
)
NO_ISSUER_CERT = (
    "-----BEGIN CERTIFICATE-----\n"
    "MIIBlTCCATugAwIBAgIUO4qKVTW7kgMhlqtk/OanlJ1yLLYwCgYIKoZIzj0EAwIw\n"
    "GTEXMBUGA1UEAwwOVGVzdCBGdWxjaW8gQ0EwHhcNMjYxMjI1MDU1NTM4WhcNMjYx\n"
    "MjI1MDc1NTM4WjAZMRcwFQYDVQQDDA5Ta2lsbFNpZ24gVGVzdDBZMBMGByqGSM49\n"
    "AgEGCCqGSM49AwEHA0IABHoo4gav2SD7vvzRTsM2rEmy+kqSC4Tg/h/LjqixGl5F\n"
    "JMmfuPf1AGdf/3jh5L9xPkjpuFWXUMJPYMEraOmsl8GjYTBfMB8GA1UdIwQYMBaA\n"
    "FEAdh2zq/cuF2knnZ7Y2j575ydB4MCcGA1UdEQQgMB6GHGh0dHBzOi8vZ2l0aHVi\n"
    "LmNvbS90ZXN0LXVzZXIwEwYDVR0lBAwwCgYIKwYBBQUHAwMwCgYIKoZIzj0EAwID\n"
    "SAAwRQIgXbIS1iKz0qYvyvDpy4//Vs3ExTrpJHt6D3dG44qUYGICIQDbss9CPR+M\n"
    "mFLUdfRwvdOTIKrCrSiC9R8jMKyc4CJTCg==\n"
    "-----END CERTIFICATE-----\n"
)
NAMED_CERT = (
    "-----BEGIN CERTIFICATE-----\n"
    "MIIBMjCB2qADAgECAhRfUmun5jhLMDMBcC3vs0oRakPeIzAKBggqhkjOPQQDAjAb\n"
    "MRkwFwYDVQQDDBBTa2lsbFNpZ24gSXNzdWVyMB4XDTI2MDEwMTAwMDAwMFoXDTM1\n"
    "MTIzMDAwMDAwMFowGTEXMBUGA1UEAwwOU2tpbGxTaWduIFRlc3QwWTATBgcqhkjO\n"
    "PQIBBggqhkjOPQMBBwNCAATVpMb22vUfACIGZPR7PyzKbfhUoKe0SKb0FQF7WrVe\n"
    "vY5ETsYiiZfMDdNRZVO2cpIJNGEA9Qx1Is6l+1XlsnJXMAoGCCqGSM49BAMCA0cA\n"
    "MEQCIHfMv0nNDrYMjVdqONblXxtojZRQ4PXLYLryL+uzXFZ4AiBdTs6BQIC8s3xy\n"
    "wdRcy6weZt5mKnaCmvxZ/OGD34y1Ng==\n"
    "-----END CERTIFICATE-----\n"
)
NAMELESS_CERT = (
    "-----BEGIN CERTIFICATE-----\n"
    "MIIBJDCByqADAgECAhRFZxw44rBlOQKxLAUnjg6jemLlHjAKBggqhkjOPQQDAjAS\n"
    "MRAwDgYDVQQKDAdUZXN0T3JnMB4XDTI2MDEwMTAwMDAwMFoXDTM1MTIzMDAwMDAw\n"
    "MFowEjEQMA4GA1UECgwHVGVzdE9yZzBZMBMGByqGSM49AgEGCCqGSM49AwEHA0IA\n"
    "BIpiWWkJPEK/7NkkNv/TXnHUwHlgk80RR4Sarbwo7KLu9BZ+hV2i7q5/LpQO/yWK\n"
    "KwZ9Q/7m8M0jux3QCfrRlQowCgYIKoZIzj0EAwIDSQAwRgIhANBalDXRYwr0YgH9\n"
    "YtluDuYeCkwH0UppH1KaLaZDKBuMAiEA9lkWP2as4uFrKj09Hw7Hf3D7T/dORMJc\n"
    "TAkgWI5PRXw=\n"
    "-----END CERTIFICATE-----\n"
)
# Certificates whose SAN names another repository and ref than their source
# extensions, or whose extensions cannot be used
SOURCE_CERT = (
    "-----BEGIN CERTIFICATE-----\n"
    "MIIB4zCCAYqgAwIBAgIUP/qcO0KHSQx7U0G3Wix7Tq3w0MkwCgYIKoZIzj0EAwIw\n"
    "GTEXMBUGA1UEAwwOU2tpbGxTaWduIFRlc3QwHhcNMjYwMTAxMDAwMDAwWhcNMjYw\n"
    "MTAyMDAwMDAwWjAZMRcwFQYDVQQDDA5Ta2lsbFNpZ24gVGVzdDBZMBMGByqGSM49\n"
    "AgEGCCqGSM49AwEHA0IABOFRrPE/nRP3w48roRMU52TPfb7LUWjdJzQhraZdqA7C\n"
    "QT1hbk8dHjKB/ybhuF562R8cTh8PtbMIZUWtc2ZPV1qjga8wgawwVQYDVR0RBE4w\n"
    "TIZKaHR0cHM6Ly9naXRodWIuY29tL3NoYXJlZC9zaWduaW5nLy5naXRodWIvd29y\n"
    "a2Zsb3dzL3NpZ24ueW1sQHJlZnMvaGVhZHMvdjkwNQYKKwYBBAGDvzABDAQnDCVo\n"
    "dHRwczovL2dpdGh1Yi5jb20vQ2FsbGVyLU9yZy9hcHBfb25lMBwGCisGAQQBg78w\n"
    "AQ4EDgwMcmVmcy90YWdzL3YxMAoGCCqGSM49BAMCA0cAMEQCIAwUEBkmMeAhqAOC\n"
    "ZtV9oqmofHsGvUHl8nxJLrPYmw51AiARRIzU/HB7/ZFChxFT/PQkq9Xdv00pAjRA\n"
    "ytYcXtJkRQ==\n"
    "-----END CERTIFICATE-----\n"
)
OTHER_HOST_SOURCE_CERT = (
    "-----BEGIN CERTIFICATE-----\n"
    "MIIB4zCCAYmgAwIBAgIUPKaP1c1CRAjYAYCFxJ9eXRrtwxcwCgYIKoZIzj0EAwIw\n"
    "GTEXMBUGA1UEAwwOU2tpbGxTaWduIFRlc3QwHhcNMjYwMTAxMDAwMDAwWhcNMjYw\n"
    "MTAyMDAwMDAwWjAZMRcwFQYDVQQDDA5Ta2lsbFNpZ24gVGVzdDBZMBMGByqGSM49\n"
    "AgEGCCqGSM49AwEHA0IABAiY3PL84QxffcK09gu/LrcafN9vDLjNL/wDhE6AuYwG\n"
    "ncbwxIWxXD9rJbXSgEhHB+BhJsE52yfE1QZgFrtrrUujga4wgaswVQYDVR0RBE4w\n"
    "TIZKaHR0cHM6Ly9naXRodWIuY29tL3NoYXJlZC9zaWduaW5nLy5naXRodWIvd29y\n"
    "a2Zsb3dzL3NpZ24ueW1sQHJlZnMvaGVhZHMvdjkwMQYKKwYBBAGDvzABDAQjDCFo\n"
    "dHRwczovL2dpdGxhYi5jb20vY2FsbGVyLW9yZy9hcHAwHwYKKwYBBAGDvzABDgQR\n"
    "DA9yZWZzL2hlYWRzL21haW4wCgYIKoZIzj0EAwIDSAAwRQIgLqKbpZ8TDmE+O7Kd\n"
    "O6O/cSFD1RIsZDCcFRAS4VQLlUUCIQCTzYf5CN3j4HzpxDj98tRhUp1HuiivTRkQ\n"
    "50DJdbSo9w==\n"
    "-----END CERTIFICATE-----\n"
)
DEEP_PATH_SOURCE_CERT = (
    "-----BEGIN CERTIFICATE-----\n"
    "MIIB6DCCAY6gAwIBAgIUZm07k2yP6Vm21QYbIpESoKstKzAwCgYIKoZIzj0EAwIw\n"
    "GTEXMBUGA1UEAwwOU2tpbGxTaWduIFRlc3QwHhcNMjYwMTAxMDAwMDAwWhcNMjYw\n"
    "MTAyMDAwMDAwWjAZMRcwFQYDVQQDDA5Ta2lsbFNpZ24gVGVzdDBZMBMGByqGSM49\n"
    "AgEGCCqGSM49AwEHA0IABHFmHU/aE0k10aRDj4z18Tj65U2Kn6WDJ0gNP9SIS+Yq\n"
    "9udh7sfmvbBH7I/iIp7UUH85Fbgf8QcNujmoem4VrJejgbMwgbAwVQYDVR0RBE4w\n"
    "TIZKaHR0cHM6Ly9naXRodWIuY29tL3NoYXJlZC9zaWduaW5nLy5naXRodWIvd29y\n"
    "a2Zsb3dzL3NpZ24ueW1sQHJlZnMvaGVhZHMvdjkwNgYKKwYBBAGDvzABDAQoDCZo\n"
    "dHRwczovL2dpdGh1Yi5jb20vY2FsbGVyLW9yZy9hcHAvdHJlZTAfBgorBgEEAYO/\n"
    "MAEOBBEMD3JlZnMvaGVhZHMvbWFpbjAKBggqhkjOPQQDAgNIADBFAiEA+LYzraoQ\n"
    "rC4rfEEGOKpH+xZmIbxgwAqbY6FkZ5YY3LYCIFsElm6r7CHOrkbjDMOJis+xAYXr\n"
    "WP/8hWOUxvlL1P1i\n"
    "-----END CERTIFICATE-----\n"
)
BARE_SOURCE_CERT = (
    "-----BEGIN CERTIFICATE-----\n"
    "MIIB1TCCAXqgAwIBAgIUEUMazaKeRCaT84iHdyxCGuh6+d0wCgYIKoZIzj0EAwIw\n"
    "GTEXMBUGA1UEAwwOU2tpbGxTaWduIFRlc3QwHhcNMjYwMTAxMDAwMDAwWhcNMjYw\n"
    "MTAyMDAwMDAwWjAZMRcwFQYDVQQDDA5Ta2lsbFNpZ24gVGVzdDBZMBMGByqGSM49\n"
    "AgEGCCqGSM49AwEHA0IABKxClGA4bm7bThzU0A/9Kt8hL5i+Z5Jevdm07xGlTuYM\n"
    "TQ0ZHwFT1f7TN0HbDMxRfI7Sr9slF2fDxeJSST9VPz2jgZ8wgZwwVQYDVR0RBE4w\n"
    "TIZKaHR0cHM6Ly9naXRodWIuY29tL3NoYXJlZC9zaWduaW5nLy5naXRodWIvd29y\n"
    "a2Zsb3dzL3NpZ24ueW1sQHJlZnMvaGVhZHMvdjkwLwYKKwYBBAGDvzABDAQhaHR0\n"
    "cHM6Ly9naXRodWIuY29tL2NhbGxlci1vcmcvYXBwMBIGCisGAQQBg78wAQ4EBAwC\n"
    "//4wCgYIKoZIzj0EAwIDSQAwRgIhALyZCQDkrqvCK9Ya6+LDVNvRkJ8nXw2hrubd\n"
    "EW768POzAiEA2smDzo7f4QGJ7XMpbW9nBZrkRz/DqBTvU6ujcBAchck=\n"
    "-----END CERTIFICATE-----\n"
)
CA_CERT = (
    "-----BEGIN CERTIFICATE-----\n"
    "MIIBVjCB/aADAgECAhRfd1tZmWEP8slSR7oHGytp+alEajAKBggqhkjOPQQDAjAZ\n"
    "MRcwFQYDVQQDDA5UZXN0IEZ1bGNpbyBDQTAeFw0yMDAxMDEwMDAwMDBaFw00MDAx\n"
    "MDEwMDAwMDBaMBkxFzAVBgNVBAMMDlRlc3QgRnVsY2lvIENBMFkwEwYHKoZIzj0C\n"
    "AQYIKoZIzj0DAQcDQgAEICjK/iilyzHTwVmAXf0+N7D1nTwoa47ZXRYQsON68ZHU\n"
    "DFl3TKH8mRcMSVippvn4MhfpzVkp5uhPKlSVWRmI5qMjMCEwDwYDVR0TAQH/BAUw\n"
    "AwEB/zAOBgNVHQ8BAf8EBAMCAQYwCgYIKoZIzj0EAwIDSAAwRQIgN6CSE9628l6U\n"
    "zTLSv4mOM3W5iHx+UJjAE+i3P7TqQr0CIQDqIYRZLiHdjF6O5HSVxNceUtq8nxZV\n"
    "jWePtKSoy/1Gmw==\n"
    "-----END CERTIFICATE-----\n"
)
OTHER_CA_CERT = (
    "-----BEGIN CERTIFICATE-----\n"
    "MIIBVTCB/aADAgECAhRz0rV+DoAD+kwgyBpQTDaFGH9RtTAKBggqhkjOPQQDAjAZ\n"
    "MRcwFQYDVQQDDA5UZXN0IEZ1bGNpbyBDQTAeFw0yMDAxMDEwMDAwMDBaFw00MDAx\n"
    "MDEwMDAwMDBaMBkxFzAVBgNVBAMMDlRlc3QgRnVsY2lvIENBMFkwEwYHKoZIzj0C\n"
    "AQYIKoZIzj0DAQcDQgAEBDaKXz6ci8Yx4OhF5o4SG1+crehT/IVuELbo60C/Luzh\n"
    "4oGDttO7zv4tLMfuO3xmPhowbggnSHWpG5TFYWC/e6MjMCEwDwYDVR0TAQH/BAUw\n"
    "AwEB/zAOBgNVHQ8BAf8EBAMCAQYwCgYIKoZIzj0EAwIDRwAwRAIgQHXCuecwEh6g\n"
    "jXxQZOU8BJ+mvgJiDCISr/mCTVyEmM0CIDP7vLu/DgOQ5ikY5sftfnB1+fLUlNjr\n"
    "lLrNuQfDki37\n"
    "-----END CERTIFICATE-----\n"
)
_REKOR_PUBLIC_KEY = (
    "MFkwEwYHKoZIzj0CAQYIKoZIzj0DAQcDQgAEkX0Hcbqv5agxMeOcZF/RDHOVelZcYHA0"
    "tqI6REJ9pPy2Pt9Q3MRvEim7/mouHygGxOH2et3AyJRg95NynYA/LQ=="
)

_CT_PUBLIC_KEY = (
    "MFkwEwYHKoZIzj0CAQYIKoZIzj0DAQcDQgAE6E0oKBvfZzFKaWml5PyKR1Av8OiTysDf"
    "K08XrFyrxyQP9zyB6WqleJC9V/PUjfC4vXjcCriHJL/IPURiyfzegA=="
)


def file_entry(path: str, content: bytes) -> FileEntry:
    """Return the manifest entry of a plain file with this content."""
    return FileEntry(path, hashlib.sha256(content).hexdigest(), executable=False)


def fixed_trust_root(ca_pem: str = CA_CERT) -> TrustedRoot:
    """Return a trust root of one certificate authority and the test log keys."""
    since = {"start": "2000-01-01T00:00:00Z"}
    ca = x509.load_pem_x509_certificate(ca_pem.encode())
    return trusted_root(
        authorities=[([ca], since)],
        rekor_keys=[(base64.b64decode(_REKOR_PUBLIC_KEY), since)],
        ct_keys=[(base64.b64decode(_CT_PUBLIC_KEY), since)],
    )


# Signed sidecars of CONTENT as SKILL.md, without their list of files
DEFAULT_SIDECAR: dict[str, Any] = {
    "version": 2,
    "skill_id": "github.com/test-org/my-skill",
    "skill_version": "1.0.0",
    "signer": "https://github.com/test-org/repo",
    "timestamp": "2026-01-01T00:00:00Z",
    "digest": (
        "sha256:d4e74b93db5cb34b18e537caca0fdacb7e55fc672169c390bddd5360b9db228b"
    ),
    "rekor_log_id": (
        "044ccb7debb4c03a519f8b7ed5fb3f14cbeb1a0870daf7fdebe08676c400bc3d"
    ),
    "rekor_log_index": 12345,
    "rekor_timestamp": "2026-01-01T00:30:00Z",
    "certificate": (
        "-----BEGIN CERTIFICATE-----\n"
        "MIICWzCCAgGgAwIBAgIUHdc607Mqcq/4xg53WE9zdk7qia0wCgYIKoZIzj0EAwIw\n"
        "GTEXMBUGA1UEAwwOVGVzdCBGdWxjaW8gQ0EwHhcNMjYwMTAxMDAwMDAwWhcNMjYw\n"
        "MTAxMDEwMDAwWjAZMRcwFQYDVQQDDA5Ta2lsbFNpZ24gVGVzdDBZMBMGByqGSM49\n"
        "AgEGCCqGSM49AwEHA0IABJGognKs7yathJP1VN9418rI1dFv9LIeCubtpiTGQsiu\n"
        "ikuSjkXsDXKC2tfKv4OZdhUR6K6dVeIPtWr6OTP8ZkqjggElMIIBITAfBgNVHSME\n"
        "GDAWgBREwe9A+qPoUgYavpZXx+cguBZgvjArBgNVHREEJDAihiBodHRwczovL2dp\n"
        "dGh1Yi5jb20vdGVzdC1vcmcvcmVwbzATBgNVHSUEDDAKBggrBgEFBQcDAzAuBgor\n"
        "BgEEAYO/MAEIBCAMHmh0dHBzOi8vZ2l0aHViLmNvbS9sb2dpbi9vYXV0aDCBiwYK\n"
        "KwYBBAHWeQIEAgR9BHsAeQB3AL4G4z0i2g23YE1R0Pnaxnapt/qEqZUlxs4VvquO\n"
        "uIU1AAABm3baqAAAAAQDAEgwRgIhAJ7/G/Z31PHRNEavB1GN4FpO/aN3wjZk1ty8\n"
        "tamATmDTAiEArgoENQ6eUa3lgIS+SrBVDUZCZM31hLxL0ACj2RqfLyUwCgYIKoZI\n"
        "zj0EAwIDSAAwRQIhAOJfywCI0v9QHmlylw4ZjkUmu+a7TNohUve6mlHf6I0BAiA5\n"
        "s5ZORYPQRPd7zo1jflHyGll5Y6rx2Qrnpcug1Eovzw==\n"
        "-----END CERTIFICATE-----\n"
    ),
    "signature": (
        "MEQCIEhO9NgYd5uRPZirPH1bgunlXp6NqyBH9RZYJtcFx+opAiAGRfN8TW0/uPkcN53A"
        "Tfmj2bVRx1ntJtsDsmdEfZyGAw=="
    ),
    "rekor_set": (
        "MEQCIFG3Q0NunezsVj5y3SbAUeaHukXsWSfu6vOT+NGDH56iAiAWX58g/EBDIN5Q9YC7"
        "w6hz54+YzC/C9NvmmTCrvVLJVA=="
    ),
    "files": (file_entry("SKILL.md", CONTENT),),
}
EMAIL_SIGNER_SIDECAR: dict[str, Any] = {
    "version": 2,
    "skill_id": "github.com/test-org/my-skill",
    "skill_version": "1.0.0",
    "signer": "testuser@gmail.com",
    "timestamp": "2026-01-01T00:00:00Z",
    "digest": (
        "sha256:d4e74b93db5cb34b18e537caca0fdacb7e55fc672169c390bddd5360b9db228b"
    ),
    "rekor_log_id": (
        "044ccb7debb4c03a519f8b7ed5fb3f14cbeb1a0870daf7fdebe08676c400bc3d"
    ),
    "rekor_log_index": 12345,
    "rekor_timestamp": "2026-01-01T00:30:00Z",
    "certificate": (
        "-----BEGIN CERTIFICATE-----\n"
        "MIICSzCCAfGgAwIBAgIUFJ+cSsQiP8fCZu9FUQCkvPcjLiQwCgYIKoZIzj0EAwIw\n"
        "GTEXMBUGA1UEAwwOVGVzdCBGdWxjaW8gQ0EwHhcNMjYwMTAxMDAwMDAwWhcNMjYw\n"
        "MTAxMDEwMDAwWjAZMRcwFQYDVQQDDA5Ta2lsbFNpZ24gVGVzdDBZMBMGByqGSM49\n"
        "AgEGCCqGSM49AwEHA0IABLJ37KHmeKDKdOjQQbx/rxSRXZn1bvKbI+5F/Twbr8A6\n"
        "ECnu/eqahRrnK+kZQCcQVDe2LHnn8Z5dnSWoepC4I7SjggEVMIIBETAfBgNVHSME\n"
        "GDAWgBREwe9A+qPoUgYavpZXx+cguBZgvjAdBgNVHREEFjAUgRJ0ZXN0dXNlckBn\n"
        "bWFpbC5jb20wEwYDVR0lBAwwCgYIKwYBBQUHAwMwLgYKKwYBBAGDvzABCAQgDB5o\n"
        "dHRwczovL2dpdGh1Yi5jb20vbG9naW4vb2F1dGgwgYkGCisGAQQB1nkCBAIEewR5\n"
        "AHcAdQC+BuM9ItoNt2BNUdD52sZ2qbf6hKmVJcbOFb6rjriFNQAAAZt22qgAAAAE\n"
        "AwBGMEQCIH0uHAi1QhRq0Ur1GFRxvDMXgBRjSOnjP2XmxqdLrcaZAiBTSm3zDZ1j\n"
        "CWFQ/hxdcksH7E8CgeZzuZ8P+JiTZF79XzAKBggqhkjOPQQDAgNIADBFAiAnqA/h\n"
        "FBANBoeJgpnF20LB9zjpA+l9BTGqKsaWHnoDPAIhAKHF1/7qaDhiok5uXJPwaMXD\n"
        "HnlAbFC+c2g2tKAfg3hf\n"
        "-----END CERTIFICATE-----\n"
    ),
    "signature": (
        "MEYCIQChpYjm/nakGCSyMaH+a6SZkljC6+51b6BaTYEi37QX/wIhAOAvnMYv502j7JOI"
        "BOazMh2l2G8FLil4nHl+6EbWs0Co"
    ),
    "rekor_set": (
        "MEUCIBBlbKOKSMHVtQq2HSt1Q4nk4aZBFIMdkS/1XW1+7q0MAiEA1RXEqq4K8c5cHVcI"
        "ZGOcSvP1SPzworYbi48BaqCST+s="
    ),
    "files": (file_entry("SKILL.md", CONTENT),),
}
NO_ISSUER_SIDECAR: dict[str, Any] = {
    "version": 2,
    "skill_id": "github.com/test-org/my-skill",
    "skill_version": "1.0.0",
    "signer": "https://github.com/test-org/repo",
    "timestamp": "2026-01-01T00:00:00Z",
    "digest": (
        "sha256:d4e74b93db5cb34b18e537caca0fdacb7e55fc672169c390bddd5360b9db228b"
    ),
    "rekor_log_id": (
        "044ccb7debb4c03a519f8b7ed5fb3f14cbeb1a0870daf7fdebe08676c400bc3d"
    ),
    "rekor_log_index": 12345,
    "rekor_timestamp": "2026-01-01T00:30:00Z",
    "certificate": (
        "-----BEGIN CERTIFICATE-----\n"
        "MIICJzCCAc6gAwIBAgIUAbEwnZN3t2nIRpn1XDA6boHBqpEwCgYIKoZIzj0EAwIw\n"
        "GTEXMBUGA1UEAwwOVGVzdCBGdWxjaW8gQ0EwHhcNMjYwMTAxMDAwMDAwWhcNMjYw\n"
        "MTAxMDEwMDAwWjAZMRcwFQYDVQQDDA5Ta2lsbFNpZ24gVGVzdDBZMBMGByqGSM49\n"
        "AgEGCCqGSM49AwEHA0IABPA68Bs06mx1Kxb3623v5FWSfusILRDZfFZq/FqJRptm\n"
        "rwsBRYlHnmeJnl5TYqD+PwVBlugm4hWBZhLtdU9XfyqjgfMwgfAwHwYDVR0jBBgw\n"
        "FoAURMHvQPqj6FIGGr6WV8fnILgWYL4wKwYDVR0RBCQwIoYgaHR0cHM6Ly9naXRo\n"
        "dWIuY29tL3Rlc3Qtb3JnL3JlcG8wEwYDVR0lBAwwCgYIKwYBBQUHAwMwgYoGCisG\n"
        "AQQB1nkCBAIEfAR6AHgAdgC+BuM9ItoNt2BNUdD52sZ2qbf6hKmVJcbOFb6rjriF\n"
        "NQAAAZt22qgAAAAEAwBHMEUCIQCK4Mm06OZswBI5IJlYV7NcTw2xs0X0sFiFiwg3\n"
        "SJ/+jAIgeLMEPp2wBeH1rSXuVz76/JL55SduyAJdA5l/mD+3b6AwCgYIKoZIzj0E\n"
        "AwIDRwAwRAIgQn82ZEUzrh5nbT1deDJazyHUIumffv6mgPOV/kefVHMCICgUqTaX\n"
        "UfCJrlrWs2wryQQCySJ/GBnOqWrJd3tUE4i0\n"
        "-----END CERTIFICATE-----\n"
    ),
    "signature": (
        "MEYCIQC/31cobBhDynfCfs4S89wVI+DW21X/cMqu3NNaO8znmgIhAMP6EsMLo0CVFpbd"
        "/rI/lb2wK8FnBVw9LOcPwoy+Xjw8"
    ),
    "rekor_set": (
        "MEQCIDgrCybS427Ez4Hh4VOC96Q92v5yEzFrhQah/BmUTFBnAiAN175Uyh7pquxi98cd"
        "hqU6jQ9iPWrruf57IPmu6X7C5Q=="
    ),
    "files": (file_entry("SKILL.md", CONTENT),),
}
CORRUPT_SIGNATURE_SIDECAR: dict[str, Any] = {
    "version": 2,
    "skill_id": "github.com/test-org/my-skill",
    "skill_version": "1.0.0",
    "signer": "https://github.com/test-org/repo",
    "timestamp": "2026-01-01T00:00:00Z",
    "digest": (
        "sha256:d4e74b93db5cb34b18e537caca0fdacb7e55fc672169c390bddd5360b9db228b"
    ),
    "rekor_log_id": (
        "044ccb7debb4c03a519f8b7ed5fb3f14cbeb1a0870daf7fdebe08676c400bc3d"
    ),
    "rekor_log_index": 12345,
    "rekor_timestamp": "2026-01-01T00:30:00Z",
    "certificate": (
        "-----BEGIN CERTIFICATE-----\n"
        "MIICXDCCAgGgAwIBAgIUGbkVS3UK8zuS6aF7A7RAf+lqZ2kwCgYIKoZIzj0EAwIw\n"
        "GTEXMBUGA1UEAwwOVGVzdCBGdWxjaW8gQ0EwHhcNMjYwMTAxMDAwMDAwWhcNMjYw\n"
        "MTAxMDEwMDAwWjAZMRcwFQYDVQQDDA5Ta2lsbFNpZ24gVGVzdDBZMBMGByqGSM49\n"
        "AgEGCCqGSM49AwEHA0IABNWYrHB2cXFxpCKcAcnofiZY3F7NXUgStf+DXoRvh4Z4\n"
        "mVmJQ4Do0jlBu2GBAPR1WaZyzUBR0nYIGR1ueVjTnXqjggElMIIBITAfBgNVHSME\n"
        "GDAWgBREwe9A+qPoUgYavpZXx+cguBZgvjArBgNVHREEJDAihiBodHRwczovL2dp\n"
        "dGh1Yi5jb20vdGVzdC1vcmcvcmVwbzATBgNVHSUEDDAKBggrBgEFBQcDAzAuBgor\n"
        "BgEEAYO/MAEIBCAMHmh0dHBzOi8vZ2l0aHViLmNvbS9sb2dpbi9vYXV0aDCBiwYK\n"
        "KwYBBAHWeQIEAgR9BHsAeQB3AL4G4z0i2g23YE1R0Pnaxnapt/qEqZUlxs4VvquO\n"
        "uIU1AAABm3baqAAAAAQDAEgwRgIhALPmUmRDRRKYlQZYm5s3A8m7UQADNcoi8hlv\n"
        "nuQ/yiPVAiEAl0SNc5D2sTIrL3e/f5UFO1kM93w0SeGh9f19ycrm0MMwCgYIKoZI\n"
        "zj0EAwIDSQAwRgIhANZBI2nGz3Eb/3RrDNcOz+IOhbBsWw3G8GP0br/JzMd3AiEA\n"
        "jDYcJDQw2XFheKWKyyJxafJrWd3hkrGg5ZKXz586sxM=\n"
        "-----END CERTIFICATE-----\n"
    ),
    "signature": (
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAA=="
    ),
    "rekor_set": (
        "MEQCIAf38nYoVwV+cqX0F3qjBOlEAMN/DZp9KBSvQVbgTW+aAiBJIugJ0NLoet/Elm6z"
        "wgFFAIu86ENPsrTL/xYKlAoOVQ=="
    ),
    "files": (file_entry("SKILL.md", CONTENT),),
}
NO_EKU_SIDECAR: dict[str, Any] = {
    "version": 2,
    "skill_id": "github.com/test-org/my-skill",
    "skill_version": "1.0.0",
    "signer": "https://github.com/test-org/repo",
    "timestamp": "2026-01-01T00:00:00Z",
    "digest": (
        "sha256:d4e74b93db5cb34b18e537caca0fdacb7e55fc672169c390bddd5360b9db228b"
    ),
    "rekor_log_id": (
        "044ccb7debb4c03a519f8b7ed5fb3f14cbeb1a0870daf7fdebe08676c400bc3d"
    ),
    "rekor_log_index": 12345,
    "rekor_timestamp": "2026-01-01T00:30:00Z",
    "certificate": (
        "-----BEGIN CERTIFICATE-----\n"
        "MIICRTCCAeqgAwIBAgIUL3zwqjgQVu8VIuhmDyuZKdp2RHgwCgYIKoZIzj0EAwIw\n"
        "GTEXMBUGA1UEAwwOVGVzdCBGdWxjaW8gQ0EwHhcNMjYwMTAxMDAwMDAwWhcNMjYw\n"
        "MTAxMDEwMDAwWjAZMRcwFQYDVQQDDA5Ta2lsbFNpZ24gVGVzdDBZMBMGByqGSM49\n"
        "AgEGCCqGSM49AwEHA0IABDYu6pOWG6+Npt1Zy/cx3FBfKb8lylfU8cmRMrN2qT19\n"
        "uKXULJGK1HRFBasOyWdWV0AaPe8LGPeBUbUXMmiB8OujggEOMIIBCjAfBgNVHSME\n"
        "GDAWgBREwe9A+qPoUgYavpZXx+cguBZgvjArBgNVHREEJDAihiBodHRwczovL2dp\n"
        "dGh1Yi5jb20vdGVzdC1vcmcvcmVwbzAuBgorBgEEAYO/MAEIBCAMHmh0dHBzOi8v\n"
        "Z2l0aHViLmNvbS9sb2dpbi9vYXV0aDCBiQYKKwYBBAHWeQIEAgR7BHkAdwB1AL4G\n"
        "4z0i2g23YE1R0Pnaxnapt/qEqZUlxs4VvquOuIU1AAABm3baqAAAAAQDAEYwRAIg\n"
        "bamB3AEusDvdB6Zznsy9U630M1+0Vc09gs4nw3ldqJ8CIBy/1seEnWFjaC+lHRXw\n"
        "2xLd7CWsotDnBJB+AuNBTFJvMAoGCCqGSM49BAMCA0kAMEYCIQDkItCEWg5OvdC2\n"
        "yp+pWEVVWam0cjWFc+uim286oYS8EgIhAK0WPXSznznulEIGp4RlJl4YeLiF0Gvh\n"
        "D7ONpLXkfjnI\n"
        "-----END CERTIFICATE-----\n"
    ),
    "signature": (
        "MEUCIQDDj9FgoaC4t63F1FgAOOdhl9PFO+mAeyb/bdzthBhmyQIgLozrstBCh3KPpAjZ"
        "teOWjNowuf5pVlcP6PBsUFrBOEU="
    ),
    "rekor_set": (
        "MEUCIQCtTh27lDEuNqtxaNZY6pyJbzt91NKPHr5WmMSTeAof/wIgRA5hV9qhricn0W01"
        "rdaJ2UrvnmEsRdCcn0X43/56LXk="
    ),
    "files": (file_entry("SKILL.md", CONTENT),),
}
OTHER_OWNER_SIDECAR: dict[str, Any] = {
    "version": 2,
    "skill_id": "github.com/other-org/x",
    "skill_version": "1.0.0",
    "signer": "https://github.com/test-org/repo",
    "timestamp": "2026-01-01T00:00:00Z",
    "digest": (
        "sha256:0b4815cab02d5a177fc5bba27e6d240fb89210fe315a838359060e572710de9a"
    ),
    "rekor_log_id": (
        "044ccb7debb4c03a519f8b7ed5fb3f14cbeb1a0870daf7fdebe08676c400bc3d"
    ),
    "rekor_log_index": 12345,
    "rekor_timestamp": "2026-01-01T00:30:00Z",
    "certificate": (
        "-----BEGIN CERTIFICATE-----\n"
        "MIICWTCCAgCgAwIBAgIUVzSE2jnJSx7PfsJzAp4z68TZMzAwCgYIKoZIzj0EAwIw\n"
        "GTEXMBUGA1UEAwwOVGVzdCBGdWxjaW8gQ0EwHhcNMjYwMTAxMDAwMDAwWhcNMjYw\n"
        "MTAxMDEwMDAwWjAZMRcwFQYDVQQDDA5Ta2lsbFNpZ24gVGVzdDBZMBMGByqGSM49\n"
        "AgEGCCqGSM49AwEHA0IABP/Q74pxxe/txpkGwTN/gLJT6SK7vdj1p/KGCEFaMIkW\n"
        "iFiPxA3aj52vGVcAoliku3vaUFIUFfcx869elZLL/SmjggEkMIIBIDAfBgNVHSME\n"
        "GDAWgBREwe9A+qPoUgYavpZXx+cguBZgvjArBgNVHREEJDAihiBodHRwczovL2dp\n"
        "dGh1Yi5jb20vdGVzdC1vcmcvcmVwbzATBgNVHSUEDDAKBggrBgEFBQcDAzAuBgor\n"
        "BgEEAYO/MAEIBCAMHmh0dHBzOi8vZ2l0aHViLmNvbS9sb2dpbi9vYXV0aDCBigYK\n"
        "KwYBBAHWeQIEAgR8BHoAeAB2AL4G4z0i2g23YE1R0Pnaxnapt/qEqZUlxs4VvquO\n"
        "uIU1AAABm3baqAAAAAQDAEcwRQIhAJdzniS4im12R2tDwtfiFMzREEEfUcH3CHaK\n"
        "j8Xe9gb9AiB3yxnKffdYOX4cpoYGDyGOu445PfZm3xvCK049iuR5XzAKBggqhkjO\n"
        "PQQDAgNHADBEAiBRSZ7Lz9UyS7CY9kPVsDvWLvZEkiYsEDl6oK2+Bx5jGwIga/h6\n"
        "v8ahvKYjcob0DURMtT/jHmPji0v2nTMu5vKQi34=\n"
        "-----END CERTIFICATE-----\n"
    ),
    "signature": (
        "MEYCIQCjJHEUakoOz13l0eSJ11mwKqriNCnt0uhEuo2Zd0He2AIhAIxCf28ryVAsll4l"
        "qNmOx5d3Pz7/ekRRRK1UxdJs/Moc"
    ),
    "rekor_set": (
        "MEUCIFQwaV58NpuwrV/FtkgZd2lqxYgoIUDwDI6U5Uf/dMReAiEA1JMZcK73EMBd56Px"
        "IPsomeSKQ+3+7z1vmAAtcxHfPFw="
    ),
    "files": (file_entry("SKILL.md", CONTENT),),
}
OWNER_IN_OTHER_CASE_SIDECAR: dict[str, Any] = {
    "version": 2,
    "skill_id": "github.com/Test-Org/x",
    "skill_version": "1.0.0",
    "signer": "https://github.com/test-org/repo",
    "timestamp": "2026-01-01T00:00:00Z",
    "digest": (
        "sha256:da70dd4272383dba08b64dc2cbfb19b0d49c33dfe1187679157f1c39e42c3f24"
    ),
    "rekor_log_id": (
        "044ccb7debb4c03a519f8b7ed5fb3f14cbeb1a0870daf7fdebe08676c400bc3d"
    ),
    "rekor_log_index": 12345,
    "rekor_timestamp": "2026-01-01T00:30:00Z",
    "certificate": (
        "-----BEGIN CERTIFICATE-----\n"
        "MIICWjCCAgCgAwIBAgIUTNfP+L5poqlRVrsPhaF7wULWtjkwCgYIKoZIzj0EAwIw\n"
        "GTEXMBUGA1UEAwwOVGVzdCBGdWxjaW8gQ0EwHhcNMjYwMTAxMDAwMDAwWhcNMjYw\n"
        "MTAxMDEwMDAwWjAZMRcwFQYDVQQDDA5Ta2lsbFNpZ24gVGVzdDBZMBMGByqGSM49\n"
        "AgEGCCqGSM49AwEHA0IABOkBtpFgEQFCUEJmXUM8GHLI3LwgH1Rq9CxfefCXGDMc\n"
        "afugGxNOto4fsNGglMnLGQbBfyVMAjOpql53VMQWGVKjggEkMIIBIDAfBgNVHSME\n"
        "GDAWgBREwe9A+qPoUgYavpZXx+cguBZgvjArBgNVHREEJDAihiBodHRwczovL2dp\n"
        "dGh1Yi5jb20vdGVzdC1vcmcvcmVwbzATBgNVHSUEDDAKBggrBgEFBQcDAzAuBgor\n"
        "BgEEAYO/MAEIBCAMHmh0dHBzOi8vZ2l0aHViLmNvbS9sb2dpbi9vYXV0aDCBigYK\n"
        "KwYBBAHWeQIEAgR8BHoAeAB2AL4G4z0i2g23YE1R0Pnaxnapt/qEqZUlxs4VvquO\n"
        "uIU1AAABm3baqAAAAAQDAEcwRQIgUABP72Z5sSD0L8O6SEk9FaKPswGHBrlY7p2h\n"
        "PmQFdlcCIQD00x2mtzwiIdRI+rqf/GkvnOA6HCZKycaemmBWbhmH7zAKBggqhkjO\n"
        "PQQDAgNIADBFAiEA4djEsZ/CZC1M9zwohUJgS80MiOXjTenaVBZTom1iCLMCIGai\n"
        "Vqrl3nWU6+ea6IQh14lA1bfp78BcJucGBXSC5hT7\n"
        "-----END CERTIFICATE-----\n"
    ),
    "signature": (
        "MEQCIG0bgVq9jIW3A019206aJz6zSN5UCqG42cilWBW4ICiLAiAMeniUMJ7agA8vv+oG"
        "TECtLVZ8SZZYwl8P6fxsJXSe6A=="
    ),
    "rekor_set": (
        "MEUCIC7QyO+Bvvjap7tlb0qQeZFFu0jC35H7MUwFVGaVQfkiAiEAyOTSkgAUjzzJbZaT"
        "8PG4KCVxvmZtf+Wd5nGm3kfNc2Y="
    ),
    "files": (file_entry("SKILL.md", CONTENT),),
}
LOGGED_IN_EXPIRED_WINDOW_SIDECAR: dict[str, Any] = {
    "version": 2,
    "skill_id": "github.com/test-org/my-skill",
    "skill_version": "1.0.0",
    "signer": "https://github.com/test-org/repo",
    "timestamp": "2026-01-01T00:00:00Z",
    "digest": (
        "sha256:d4e74b93db5cb34b18e537caca0fdacb7e55fc672169c390bddd5360b9db228b"
    ),
    "rekor_log_id": (
        "044ccb7debb4c03a519f8b7ed5fb3f14cbeb1a0870daf7fdebe08676c400bc3d"
    ),
    "rekor_log_index": 12345,
    "rekor_timestamp": "2026-01-01T00:05:00Z",
    "certificate": (
        "-----BEGIN CERTIFICATE-----\n"
        "MIICXDCCAgGgAwIBAgIUTotKEMP/FbQJqFTdA9KvC9MVcA8wCgYIKoZIzj0EAwIw\n"
        "GTEXMBUGA1UEAwwOVGVzdCBGdWxjaW8gQ0EwHhcNMjYwMTAxMDAwMDAwWhcNMjYw\n"
        "MTAxMDAxMDAwWjAZMRcwFQYDVQQDDA5Ta2lsbFNpZ24gVGVzdDBZMBMGByqGSM49\n"
        "AgEGCCqGSM49AwEHA0IABLX2FolZ6Ytb+j4xAqLLOFuUSHKg3851geN0EAjhOxuI\n"
        "ESlR877fGqEWXxwg1RY+L5WrdqXcX+WPhCojm8vx6kKjggElMIIBITAfBgNVHSME\n"
        "GDAWgBREwe9A+qPoUgYavpZXx+cguBZgvjArBgNVHREEJDAihiBodHRwczovL2dp\n"
        "dGh1Yi5jb20vdGVzdC1vcmcvcmVwbzATBgNVHSUEDDAKBggrBgEFBQcDAzAuBgor\n"
        "BgEEAYO/MAEIBCAMHmh0dHBzOi8vZ2l0aHViLmNvbS9sb2dpbi9vYXV0aDCBiwYK\n"
        "KwYBBAHWeQIEAgR9BHsAeQB3AL4G4z0i2g23YE1R0Pnaxnapt/qEqZUlxs4VvquO\n"
        "uIU1AAABm3baqAAAAAQDAEgwRgIhANgeKHj+0AlnxPfgfWTPd00P4Fo+Z9oyWHJ3\n"
        "jmFRX5WxAiEAk5mlrgefpb3aiNYPdjyE6cQtizURZBJ87iYSpvkXDV8wCgYIKoZI\n"
        "zj0EAwIDSQAwRgIhAM0hHmnaghNeorXrDx5/MDzEpZQKg1JBaAjotaD+Xub2AiEA\n"
        "qR/BBJMTdKSF0Ay34apDXOr+UUG6m3AsKqSJXNCG39I=\n"
        "-----END CERTIFICATE-----\n"
    ),
    "signature": (
        "MEQCIEbrFeHECw0csYpg6fORuHx63KxjOC98Qi//Q3OWsJOhAiAsD4qaXeOXEJneO9kD"
        "CwWn6IPiow+EbgNrYmOFviWJHA=="
    ),
    "rekor_set": (
        "MEQCIA6MvZKz5ZCHlKxfZKxMJ4aSzXVN8CHT5ZXFPCFfSnU9AiBQByE3+d35kSG64W3s"
        "DE00hQw5uoXvHSI6YHXsP7drsw=="
    ),
    "files": (file_entry("SKILL.md", CONTENT),),
}
LOGGED_AFTER_EXPIRY_SIDECAR: dict[str, Any] = {
    "version": 2,
    "skill_id": "github.com/test-org/my-skill",
    "skill_version": "1.0.0",
    "signer": "https://github.com/test-org/repo",
    "timestamp": "2026-01-01T00:00:00Z",
    "digest": (
        "sha256:d4e74b93db5cb34b18e537caca0fdacb7e55fc672169c390bddd5360b9db228b"
    ),
    "rekor_log_id": (
        "044ccb7debb4c03a519f8b7ed5fb3f14cbeb1a0870daf7fdebe08676c400bc3d"
    ),
    "rekor_log_index": 12345,
    "rekor_timestamp": "2026-01-31T00:00:00Z",
    "certificate": (
        "-----BEGIN CERTIFICATE-----\n"
        "MIICWzCCAgGgAwIBAgIUZhFv9Yhu9JOzZNBEH3Ibz4YQnwkwCgYIKoZIzj0EAwIw\n"
        "GTEXMBUGA1UEAwwOVGVzdCBGdWxjaW8gQ0EwHhcNMjYwMTAxMDAwMDAwWhcNMjYw\n"
        "MTAxMDAxMDAwWjAZMRcwFQYDVQQDDA5Ta2lsbFNpZ24gVGVzdDBZMBMGByqGSM49\n"
        "AgEGCCqGSM49AwEHA0IABBAXK/EI13QBa9shdxsi/+LDRXH/rZ/4j0ZO1Vh/1rhp\n"
        "g7SJ8GAg1W5m0qsKbCfNh7lPoyCYw4nUk+LBssmAQtCjggElMIIBITAfBgNVHSME\n"
        "GDAWgBREwe9A+qPoUgYavpZXx+cguBZgvjArBgNVHREEJDAihiBodHRwczovL2dp\n"
        "dGh1Yi5jb20vdGVzdC1vcmcvcmVwbzATBgNVHSUEDDAKBggrBgEFBQcDAzAuBgor\n"
        "BgEEAYO/MAEIBCAMHmh0dHBzOi8vZ2l0aHViLmNvbS9sb2dpbi9vYXV0aDCBiwYK\n"
        "KwYBBAHWeQIEAgR9BHsAeQB3AL4G4z0i2g23YE1R0Pnaxnapt/qEqZUlxs4VvquO\n"
        "uIU1AAABm3baqAAAAAQDAEgwRgIhALXn8ADEpegEe7zA1197ZoE5UPMf9ECnHEVt\n"
        "z6hA3RziAiEA+oUpkoBJcoGmiwxeeHNCx+yg21JdCDLoITJ9OYrNlEQwCgYIKoZI\n"
        "zj0EAwIDSAAwRQIgUpOavQtILYX98zOk9QncJqi4kcatgaSHjq47yKA3IWUCIQC8\n"
        "vR+hlQ8QjSiBwpEOzIMvsKnugN5PET2SVBLj/tNw2A==\n"
        "-----END CERTIFICATE-----\n"
    ),
    "signature": (
        "MEUCIQCCl4RGZxU4ihszqXusNmyvBBTjvVdFiZgz1jqrqFFJyQIgNlnS0QTuftgg+lv6"
        "2ZDbi1FEoewscHrZor5H85PeCJ0="
    ),
    "rekor_set": (
        "MEUCIQCN9zR4irUFlKBJoGyXESVqWKDWmnaximOkZicLq5t3MwIgQUh5/Q3xzfv8BULM"
        "UuWvGZIU+vhTSHLcvgZkVgpRAFo="
    ),
    "files": (file_entry("SKILL.md", CONTENT),),
}
