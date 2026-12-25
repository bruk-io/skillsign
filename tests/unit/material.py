"""Certificates, signatures and times the unit tests use, all fixed.

They were made once from a throwaway certificate authority and log key; no
private key is kept.
"""

import hashlib
from typing import Any

from cryptography import x509
from sigstore._internal.trust import Keyring, KeyringPurpose, RekorKeyring
from sigstore_models.common import v1 as common_v1

from skillsign.domain.digest import FileEntry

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
    "MIIBRjCB7aADAgECAhRXzURmybrQvE3IL9O8QEfFLobWwDAKBggqhkjOPQQDAjAZ\n"
    "MRcwFQYDVQQDDA5UZXN0IEZ1bGNpbyBDQTAeFw0yMDAxMDEwMDAwMDBaFw00MDAx\n"
    "MDEwMDAwMDBaMBkxFzAVBgNVBAMMDlRlc3QgRnVsY2lvIENBMFkwEwYHKoZIzj0C\n"
    "AQYIKoZIzj0DAQcDQgAEkZHy03LKtvY82IzBvkWgyJvffMT6OnoRNOGxlf0+5mdV\n"
    "Ph1ZkRM9cjl8FIMiw1eoLqkkXmFyegfGMv+HW1/DWqMTMBEwDwYDVR0TAQH/BAUw\n"
    "AwEB/zAKBggqhkjOPQQDAgNIADBFAiEAnV4FDoD2K1xsi1KPzHvYzQpOW1SrtfE9\n"
    "Xyv3gFqyBh0CIBAG+NxIJ68ytC/+H6bq93u3U9AJbuAKPwHsq1GL7pvm\n"
    "-----END CERTIFICATE-----\n"
)
OTHER_CA_CERT = (
    "-----BEGIN CERTIFICATE-----\n"
    "MIIBRjCB7aADAgECAhQI/t6QKUnpZxG9SfKsxExjfHIF7jAKBggqhkjOPQQDAjAZ\n"
    "MRcwFQYDVQQDDA5UZXN0IEZ1bGNpbyBDQTAeFw0yMDAxMDEwMDAwMDBaFw00MDAx\n"
    "MDEwMDAwMDBaMBkxFzAVBgNVBAMMDlRlc3QgRnVsY2lvIENBMFkwEwYHKoZIzj0C\n"
    "AQYIKoZIzj0DAQcDQgAEurEas/B4FgmjMGweLX+NWRm06VEaYaCDiG++7u3WygRl\n"
    "Bk0ZMLGb+jFGut0X3+7qyMzovaUSJvF/FNe54zCbk6MTMBEwDwYDVR0TAQH/BAUw\n"
    "AwEB/zAKBggqhkjOPQQDAgNIADBFAiB3HlKrQ0YfKNf9OWCHIhNRtn/P/RVnZOsj\n"
    "J+u7JUEObgIhAOY9tM4bAqWsxpgI24Cjfsj7B2b/nJcDza4GsyouJhip\n"
    "-----END CERTIFICATE-----\n"
)
_REKOR_PUBLIC_KEY = (
    "MFkwEwYHKoZIzj0CAQYIKoZIzj0DAQcDQgAEHjcGTJX1PMKmc7Mv+MZjH7o59hmc"
    "Gjd0oP/21TvZ+5JJhnOnZWwrvkURMzqPDWf+fWWmwFCINCtLWjvLF71AUw=="
)


def file_entry(path: str, content: bytes) -> FileEntry:
    """Return the manifest entry of a plain file with this content."""
    return FileEntry(path, hashlib.sha256(content).hexdigest(), executable=False)


class FixedTrustedRoot:
    """A trust root holding one certificate authority and the test log key."""

    def __init__(self, ca_pem: str = CA_CERT) -> None:
        self.ca_cert = x509.load_pem_x509_certificate(ca_pem.encode())

    def get_fulcio_certs(self) -> list[x509.Certificate]:
        return [self.ca_cert]

    def rekor_keyring(self, purpose: KeyringPurpose) -> RekorKeyring:
        public_key = common_v1.PublicKey(
            raw_bytes=_REKOR_PUBLIC_KEY.encode(),
            key_details=common_v1.PublicKeyDetails.PKIX_ECDSA_P256_SHA_256,
        )
        return RekorKeyring(Keyring([public_key]))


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
        "9ebb7bff8f24158050666d866cec47dc6782cc80aabe22dbf57be441c3be55a4"
    ),
    "rekor_log_index": 12345,
    "rekor_timestamp": "2026-01-01T00:30:00Z",
    "certificate": (
        "-----BEGIN CERTIFICATE-----\n"
        "MIIByjCCAXGgAwIBAgIUbUvsksWMSKQt2IgDlHGxWzzvchIwCgYIKoZIzj0EAwIw\n"
        "GTEXMBUGA1UEAwwOVGVzdCBGdWxjaW8gQ0EwHhcNMjYwMTAxMDAwMDAwWhcNMjYw\n"
        "MTAxMDEwMDAwWjAZMRcwFQYDVQQDDA5Ta2lsbFNpZ24gVGVzdDBZMBMGByqGSM49\n"
        "AgEGCCqGSM49AwEHA0IABJBvQ1Rqkt6IPI3MWCgUtaJdyfOc7NFwzfltn8W2yNzP\n"
        "bc6XROHMkn7dtpnkrvecKMjC4yG393D9yLwM2oo6kpijgZYwgZMwHwYDVR0jBBgw\n"
        "FoAUQB2HbOr9y4XaSedntjaPnvnJ0HgwKwYDVR0RBCQwIoYgaHR0cHM6Ly9naXRo\n"
        "dWIuY29tL3Rlc3Qtb3JnL3JlcG8wEwYDVR0lBAwwCgYIKwYBBQUHAwMwLgYKKwYB\n"
        "BAGDvzABCAQgDB5odHRwczovL2dpdGh1Yi5jb20vbG9naW4vb2F1dGgwCgYIKoZI\n"
        "zj0EAwIDRwAwRAIgEH/wt/GpBR0mEtwdQ4tGdbykAJQsXqBNHWnotjk+HbkCIGrx\n"
        "wAjaq9/56NcysxU5qjBwvSaSE/WeE1xyNsURds6z\n"
        "-----END CERTIFICATE-----\n"
    ),
    "signature": (
        "MEUCIFferucPAsx0rKMeA1Wgm9CyYydrJ2sBJnP6qjV7tc7UAiEAgP44TGbbfEYQLWz9"
        "ln+Q0ChMIXOU2mYhdLxRDib9hEo="
    ),
    "rekor_set": (
        "MEYCIQC/tDS2oQU7kNMfk13x9CYwEA1Z4k3RrAOWHGR7Ny4kMQIhAMPQfGztgFCbzKJg"
        "4EHiut22cHYl6yn5mfbfeovje748"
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
        "9ebb7bff8f24158050666d866cec47dc6782cc80aabe22dbf57be441c3be55a4"
    ),
    "rekor_log_index": 12345,
    "rekor_timestamp": "2026-01-01T00:30:00Z",
    "certificate": (
        "-----BEGIN CERTIFICATE-----\n"
        "MIIBvjCCAWOgAwIBAgIUbKsNcxXQ0nwH4lG+DODhyLpYrSgwCgYIKoZIzj0EAwIw\n"
        "GTEXMBUGA1UEAwwOVGVzdCBGdWxjaW8gQ0EwHhcNMjYwMTAxMDAwMDAwWhcNMjYw\n"
        "MTAxMDEwMDAwWjAZMRcwFQYDVQQDDA5Ta2lsbFNpZ24gVGVzdDBZMBMGByqGSM49\n"
        "AgEGCCqGSM49AwEHA0IABGKy4sq79dnWGl1lBPY6WvtiEeDdzo+Alc2xO9/MLh2t\n"
        "jCwdP2aOBS4MlJWF8DEUFmMOGiYVet5TaBTFImB8opCjgYgwgYUwHwYDVR0jBBgw\n"
        "FoAUQB2HbOr9y4XaSedntjaPnvnJ0HgwHQYDVR0RBBYwFIESdGVzdHVzZXJAZ21h\n"
        "aWwuY29tMBMGA1UdJQQMMAoGCCsGAQUFBwMDMC4GCisGAQQBg78wAQgEIAweaHR0\n"
        "cHM6Ly9naXRodWIuY29tL2xvZ2luL29hdXRoMAoGCCqGSM49BAMCA0kAMEYCIQCg\n"
        "YRq/Rx8bYYlE3jWwGgaQtrQsekdquaU3CXgR71UtQQIhAOZ4bfMnqJsb0MCPfPQ6\n"
        "u97VKemx7CSTe2aTcapSSHR4\n"
        "-----END CERTIFICATE-----\n"
    ),
    "signature": (
        "MEUCIBdDhG8Jrp66wJi8I3ur+BR0ZUpNZvqR2OLYjFpmvasjAiEAxtQ4LXcy6SMp9Vwc"
        "b3wKBJjAtkZYIHGK+LiTIHkJlsw="
    ),
    "rekor_set": (
        "MEUCIA8Dpmk4g3HggcSoejcs6f8lSod+g7qUGukRPhWEvracAiEAiRhSpKoM12ckKpK7"
        "Ikv/SII2f/jWQsho5t/hOD0W9MQ="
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
        "9ebb7bff8f24158050666d866cec47dc6782cc80aabe22dbf57be441c3be55a4"
    ),
    "rekor_log_index": 12345,
    "rekor_timestamp": "2026-01-01T00:30:00Z",
    "certificate": (
        "-----BEGIN CERTIFICATE-----\n"
        "MIIBmTCCAT+gAwIBAgIUOJjnLKjI5HDbJqo8hZ1HhRMYuTEwCgYIKoZIzj0EAwIw\n"
        "GTEXMBUGA1UEAwwOVGVzdCBGdWxjaW8gQ0EwHhcNMjYwMTAxMDAwMDAwWhcNMjYw\n"
        "MTAxMDEwMDAwWjAZMRcwFQYDVQQDDA5Ta2lsbFNpZ24gVGVzdDBZMBMGByqGSM49\n"
        "AgEGCCqGSM49AwEHA0IABDAYCwvCA+Uj+gqtoVOZPVNduzK8cLK/igQSh4ifhMwO\n"
        "Zdo3OcyVHwYg6TqWD3YspKAyG4FTgNZ7ZkdrPLq1nn+jZTBjMB8GA1UdIwQYMBaA\n"
        "FEAdh2zq/cuF2knnZ7Y2j575ydB4MCsGA1UdEQQkMCKGIGh0dHBzOi8vZ2l0aHVi\n"
        "LmNvbS90ZXN0LW9yZy9yZXBvMBMGA1UdJQQMMAoGCCsGAQUFBwMDMAoGCCqGSM49\n"
        "BAMCA0gAMEUCIQDvNxpa0LB3/0/vdBMp6ccZLwl9mNQ7JY3fWlo7GRcOIwIgZ5kb\n"
        "+/+ttAGOVHd2XUC7E4ayy/bdAUa6OO/+2AGyugQ=\n"
        "-----END CERTIFICATE-----\n"
    ),
    "signature": (
        "MEQCIH+XzgcVEHh/v3NQzI+bXcWH+OS4YNBYZL7KbTLsDMxMAiBed8bHfu2hEP+tWPC5"
        "qGRwZ5/GtAFMpgqiLhreMsvU+A=="
    ),
    "rekor_set": (
        "MEQCICD2yH8KGRbY3pt99O2i3aFIuX2p0PyUO+5ChX3JYK1RAiAjGhXC8IC1CioPb5lD"
        "o7rQaAiFDhpXaUh3kCgub3NnfA=="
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
        "9ebb7bff8f24158050666d866cec47dc6782cc80aabe22dbf57be441c3be55a4"
    ),
    "rekor_log_index": 12345,
    "rekor_timestamp": "2026-01-01T00:30:00Z",
    "certificate": (
        "-----BEGIN CERTIFICATE-----\n"
        "MIIBzDCCAXGgAwIBAgIUSD7y+N2ThSTp6lPZWvMPtnVI5f4wCgYIKoZIzj0EAwIw\n"
        "GTEXMBUGA1UEAwwOVGVzdCBGdWxjaW8gQ0EwHhcNMjYwMTAxMDAwMDAwWhcNMjYw\n"
        "MTAxMDEwMDAwWjAZMRcwFQYDVQQDDA5Ta2lsbFNpZ24gVGVzdDBZMBMGByqGSM49\n"
        "AgEGCCqGSM49AwEHA0IABEnAUPZrcuhc9eWberk1wHpDq4wctnEcl1CTHBzujUq1\n"
        "bPTyg2iSUiK4DLHecCPMbknMsNwZAk+H2uEVqaRVH1yjgZYwgZMwHwYDVR0jBBgw\n"
        "FoAUQB2HbOr9y4XaSedntjaPnvnJ0HgwKwYDVR0RBCQwIoYgaHR0cHM6Ly9naXRo\n"
        "dWIuY29tL3Rlc3Qtb3JnL3JlcG8wEwYDVR0lBAwwCgYIKwYBBQUHAwMwLgYKKwYB\n"
        "BAGDvzABCAQgDB5odHRwczovL2dpdGh1Yi5jb20vbG9naW4vb2F1dGgwCgYIKoZI\n"
        "zj0EAwIDSQAwRgIhAOwl3TZJKjh5jlXjIkh5BIQW41h5++LpFPMNSTOd6UyvAiEA\n"
        "2Bbx7Lyz2RBNagXM4UIePG3BHJnChLZX+uWu0cNe04c=\n"
        "-----END CERTIFICATE-----\n"
    ),
    "signature": (
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAA=="
    ),
    "rekor_set": (
        "MEQCIBkOUrO0n+vVlYdJgLHUou+l+TOG9L6HVc0tb8dmzOXfAiAi/eHkiqNZMJwVZdm0"
        "F6Hua3zeZ9/lunEmU2cN2FLjBQ=="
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
        "9ebb7bff8f24158050666d866cec47dc6782cc80aabe22dbf57be441c3be55a4"
    ),
    "rekor_log_index": 12345,
    "rekor_timestamp": "2026-01-01T00:30:00Z",
    "certificate": (
        "-----BEGIN CERTIFICATE-----\n"
        "MIIBtjCCAVugAwIBAgIUKEV5wc/7JazXgYNvTZGs4wBu0qUwCgYIKoZIzj0EAwIw\n"
        "GTEXMBUGA1UEAwwOVGVzdCBGdWxjaW8gQ0EwHhcNMjYwMTAxMDAwMDAwWhcNMjYw\n"
        "MTAxMDEwMDAwWjAZMRcwFQYDVQQDDA5Ta2lsbFNpZ24gVGVzdDBZMBMGByqGSM49\n"
        "AgEGCCqGSM49AwEHA0IABIW9pwR4LYX5ZUj8jWDwW9ia2yEnMKIthq0WnbpM7ro9\n"
        "vcOx3T9xa2hnZVAOL1PKVoHLz6X14xEdPKSNm25MPCyjgYAwfjAfBgNVHSMEGDAW\n"
        "gBRAHYds6v3LhdpJ52e2No+e+cnQeDArBgNVHREEJDAihiBodHRwczovL2dpdGh1\n"
        "Yi5jb20vdGVzdC1vcmcvcmVwbzAuBgorBgEEAYO/MAEIBCAMHmh0dHBzOi8vZ2l0\n"
        "aHViLmNvbS9sb2dpbi9vYXV0aDAKBggqhkjOPQQDAgNJADBGAiEA92KQLfxnlruY\n"
        "SaOEUc4sWvueuFUFJ+JJfw+FYAXSffoCIQDNTPQQUnFEynkFZ3cNSkyCKfelBU9L\n"
        "Kw8IEzRfnjpNCg==\n"
        "-----END CERTIFICATE-----\n"
    ),
    "signature": (
        "MEQCIFGOITHCpQqQEVI7g8diclx0C/fTuGUgifNOS0NfhuWmAiAjaDHYUzQYcmv35BzV"
        "zLWLoqBC0uS8V1169cXs++opDg=="
    ),
    "rekor_set": (
        "MEYCIQDKVucrcgE33+8/izHKOUfcvE+frIZOx5hADRvEqEje9gIhAJsQA/bR9CT297jk"
        "aKT/7Wnu8gV7WKHztLBQO2pvxDNB"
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
        "9ebb7bff8f24158050666d866cec47dc6782cc80aabe22dbf57be441c3be55a4"
    ),
    "rekor_log_index": 12345,
    "rekor_timestamp": "2026-01-01T00:30:00Z",
    "certificate": (
        "-----BEGIN CERTIFICATE-----\n"
        "MIIByzCCAXGgAwIBAgIUMLeqCRsSu38X2crEiQbFemXi65QwCgYIKoZIzj0EAwIw\n"
        "GTEXMBUGA1UEAwwOVGVzdCBGdWxjaW8gQ0EwHhcNMjYwMTAxMDAwMDAwWhcNMjYw\n"
        "MTAxMDEwMDAwWjAZMRcwFQYDVQQDDA5Ta2lsbFNpZ24gVGVzdDBZMBMGByqGSM49\n"
        "AgEGCCqGSM49AwEHA0IABNMYfIBQffraDLn/R2263wd7k6StggNuEJYuOKOnqqHM\n"
        "B84iW3/t3ofXeigw50PTyQ6dvYhUzCQMWuiy0kOxccmjgZYwgZMwHwYDVR0jBBgw\n"
        "FoAUQB2HbOr9y4XaSedntjaPnvnJ0HgwKwYDVR0RBCQwIoYgaHR0cHM6Ly9naXRo\n"
        "dWIuY29tL3Rlc3Qtb3JnL3JlcG8wEwYDVR0lBAwwCgYIKwYBBQUHAwMwLgYKKwYB\n"
        "BAGDvzABCAQgDB5odHRwczovL2dpdGh1Yi5jb20vbG9naW4vb2F1dGgwCgYIKoZI\n"
        "zj0EAwIDSAAwRQIhAOKjQuTA7x6s+znAw8v30VhjH76VKZaKnMl2GctKXlQHAiA7\n"
        "TYz+Q/ShcatzimVhMbuTwMY4YN47zuvDbyeAQiELzw==\n"
        "-----END CERTIFICATE-----\n"
    ),
    "signature": (
        "MEUCIHkMHrO7arvYwpT1TYYSLNXXY8/DpCE796Ve5OY6nqlBAiEAhOYB8fx6PYs/WnGT"
        "M/4Wvp0sMn0TRL2oVO3rw+nZ8Zc="
    ),
    "rekor_set": (
        "MEUCIQCag/pIgMdZ4s5JjweCQ4Ekk+a45k3Sfjt6CGDgbmpRtwIgbu3wVpFA8RugWOKX"
        "chb9do2AQJsSZ7KHQtIlfnamXII="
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
        "9ebb7bff8f24158050666d866cec47dc6782cc80aabe22dbf57be441c3be55a4"
    ),
    "rekor_log_index": 12345,
    "rekor_timestamp": "2026-01-01T00:30:00Z",
    "certificate": (
        "-----BEGIN CERTIFICATE-----\n"
        "MIIByzCCAXGgAwIBAgIUf3Lcn1MXYa8KAgqVDeRLy0NrWWgwCgYIKoZIzj0EAwIw\n"
        "GTEXMBUGA1UEAwwOVGVzdCBGdWxjaW8gQ0EwHhcNMjYwMTAxMDAwMDAwWhcNMjYw\n"
        "MTAxMDEwMDAwWjAZMRcwFQYDVQQDDA5Ta2lsbFNpZ24gVGVzdDBZMBMGByqGSM49\n"
        "AgEGCCqGSM49AwEHA0IABCqZ1gBzsbmWet+kXgrbcxGLI49aXclvYOuNnRz0dHju\n"
        "dOxHffX5Ed7VgZ35vqRHJVy0/qrTni3QsgMKZrIBYDujgZYwgZMwHwYDVR0jBBgw\n"
        "FoAUQB2HbOr9y4XaSedntjaPnvnJ0HgwKwYDVR0RBCQwIoYgaHR0cHM6Ly9naXRo\n"
        "dWIuY29tL3Rlc3Qtb3JnL3JlcG8wEwYDVR0lBAwwCgYIKwYBBQUHAwMwLgYKKwYB\n"
        "BAGDvzABCAQgDB5odHRwczovL2dpdGh1Yi5jb20vbG9naW4vb2F1dGgwCgYIKoZI\n"
        "zj0EAwIDSAAwRQIhAO56X2D3fMrlXsBk2dcc0f79G8i30GcXwewwH461rS0tAiBU\n"
        "FNMuvPvb04HmlnEqXvD0ZSmCZiluQzZL+t4IIPzQtQ==\n"
        "-----END CERTIFICATE-----\n"
    ),
    "signature": (
        "MEUCIQCtdWwS1SLeKdRRhZ5hVfAkxBYk1WiHO8ypZsJWFmW68QIgFBDnykFhboxN++ke"
        "ISdCsw+KD7BAf1e14sgEIvrkwQc="
    ),
    "rekor_set": (
        "MEQCIFO8oxMARCb9oDyMbKA1GblRy1zvqFDP1Rv1y+zHOItNAiBxqZIwCQ9/E9EBwbbZ"
        "CaTRwfWj95B9YZqC6uCRy5E2hA=="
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
        "9ebb7bff8f24158050666d866cec47dc6782cc80aabe22dbf57be441c3be55a4"
    ),
    "rekor_log_index": 12345,
    "rekor_timestamp": "2026-01-01T00:05:00Z",
    "certificate": (
        "-----BEGIN CERTIFICATE-----\n"
        "MIIBzDCCAXGgAwIBAgIUL3RHEz4bGsriwCGfV+ACjpKVvzIwCgYIKoZIzj0EAwIw\n"
        "GTEXMBUGA1UEAwwOVGVzdCBGdWxjaW8gQ0EwHhcNMjYwMTAxMDAwMDAwWhcNMjYw\n"
        "MTAxMDAxMDAwWjAZMRcwFQYDVQQDDA5Ta2lsbFNpZ24gVGVzdDBZMBMGByqGSM49\n"
        "AgEGCCqGSM49AwEHA0IABDrjZvW3aRwPwGSxyh5hoWY0nbBXP5xf47qygk7ZA7ZS\n"
        "d+scRhf7ZU99bDSTzw5resOuYJihd1X9+wjjdeMkpaqjgZYwgZMwHwYDVR0jBBgw\n"
        "FoAUQB2HbOr9y4XaSedntjaPnvnJ0HgwKwYDVR0RBCQwIoYgaHR0cHM6Ly9naXRo\n"
        "dWIuY29tL3Rlc3Qtb3JnL3JlcG8wEwYDVR0lBAwwCgYIKwYBBQUHAwMwLgYKKwYB\n"
        "BAGDvzABCAQgDB5odHRwczovL2dpdGh1Yi5jb20vbG9naW4vb2F1dGgwCgYIKoZI\n"
        "zj0EAwIDSQAwRgIhANwiS2jEbFJV5KSmUeXqEOWrlV0ApFpJ/dckyaSp80reAiEA\n"
        "oWYACQBsOnzQFpPaARPDEHCfFU9nHp3XAq6TbI7MQac=\n"
        "-----END CERTIFICATE-----\n"
    ),
    "signature": (
        "MEYCIQCBuY07iRVQepE667QevIpwVz+oFhVzZWvCTJWikpfTdwIhAPkaPCFi2S9dXs4X"
        "SlpslU8lxlhSCvH8IsPmIHCZMS+c"
    ),
    "rekor_set": (
        "MEUCIQCDZ9f/GyHTtp5wAZqg+A2ZBhEIxkqrHePniX3fAsJOUgIgaJQ6cqx+REuPGGCU"
        "15UL+UXEpiKTucZHeYvtcoc6IYE="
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
        "9ebb7bff8f24158050666d866cec47dc6782cc80aabe22dbf57be441c3be55a4"
    ),
    "rekor_log_index": 12345,
    "rekor_timestamp": "2026-01-31T00:00:00Z",
    "certificate": (
        "-----BEGIN CERTIFICATE-----\n"
        "MIIByzCCAXGgAwIBAgIUEzwH2zqJifmW2RBlYv22OsrcOeMwCgYIKoZIzj0EAwIw\n"
        "GTEXMBUGA1UEAwwOVGVzdCBGdWxjaW8gQ0EwHhcNMjYwMTAxMDAwMDAwWhcNMjYw\n"
        "MTAxMDAxMDAwWjAZMRcwFQYDVQQDDA5Ta2lsbFNpZ24gVGVzdDBZMBMGByqGSM49\n"
        "AgEGCCqGSM49AwEHA0IABBlLYpC2iU5aVpHsMjHn4lqu2nV6X/IN2wwnjEZ1pOey\n"
        "DzDtTp19wLtkV1wWk7tWeqxpCkJl1Pq6WO40wlhFUSejgZYwgZMwHwYDVR0jBBgw\n"
        "FoAUQB2HbOr9y4XaSedntjaPnvnJ0HgwKwYDVR0RBCQwIoYgaHR0cHM6Ly9naXRo\n"
        "dWIuY29tL3Rlc3Qtb3JnL3JlcG8wEwYDVR0lBAwwCgYIKwYBBQUHAwMwLgYKKwYB\n"
        "BAGDvzABCAQgDB5odHRwczovL2dpdGh1Yi5jb20vbG9naW4vb2F1dGgwCgYIKoZI\n"
        "zj0EAwIDSAAwRQIgaJbEc2ZiFk1SwVMwTl6CtJ3+kPzP/pos8cl0czU+BCMCIQDo\n"
        "mcFelOlEBZ+JcQbu3TAmp5Fw0tMvZZKmYFMyU6DSDw==\n"
        "-----END CERTIFICATE-----\n"
    ),
    "signature": (
        "MEYCIQCEgOyTWEIge9L3HQAluwmX+0tIGzNxpXhlVbs8S6TgfgIhALjhNZFQiqzJreyF"
        "5y9WQSoURbgY66hP9DyA+2Fy8g4L"
    ),
    "rekor_set": (
        "MEUCIHCqIkWXuZ7L4YYY+06XU3U8dr/GrtBMj5tcnZNWluNMAiEArZOPWVnx2rKx9wa7"
        "ZBnjuymgsQPxZy+hQOziaHobrmA="
    ),
    "files": (file_entry("SKILL.md", CONTENT),),
}
