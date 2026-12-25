"""The OIDC auth flow (Section 4.1), with only the identity provider replaced."""

from unittest.mock import patch

import pytest
from sigstore.oidc import IdentityToken, Issuer

from skillsign.infra.auth import get_identity_token
from skillsign.infra.errors import InfraError
from tests.integration.fake_edges import make_jwt

pytestmark = pytest.mark.integration

# The ambient credential comes from the environment or the CI provider
_DETECT = "id.detect_credential"

# --- Happy path: ambient credential (CI) ---


def test_ambient_credential_detected() -> None:
    """When ambient OIDC credential is available, use it directly."""
    raw = make_jwt()
    with patch(_DETECT, return_value=raw) as detect:
        result = get_identity_token()

    assert isinstance(result, IdentityToken)
    assert str(result) == raw
    detect.assert_called_once_with("sigstore")


def test_ambient_credential_invalid_token() -> None:
    """When ambient credential exists but token is invalid, fail."""
    with (
        patch(_DETECT, return_value="bad.jwt.token"),
        pytest.raises(InfraError, match="ambient OIDC") as exc_info,
    ):
        get_identity_token()
    assert exc_info.value.exit_code == 10


def test_ambient_token_for_another_client_is_refused() -> None:
    """The token is read for the sigstore client and no other."""
    token_for_other = make_jwt(aud="someone-else")
    with (
        patch(_DETECT, return_value=token_for_other),
        pytest.raises(InfraError, match="ambient OIDC"),
    ):
        get_identity_token()


# --- Happy path: interactive flow ---


def test_interactive_flow_when_no_ambient() -> None:
    """When no ambient credential, fall back to interactive browser flow."""
    token = object()
    with (
        patch(_DETECT, return_value=None),
        patch.object(Issuer, "__init__", autospec=True, return_value=None) as init,
        patch.object(Issuer, "identity_token", return_value=token) as login,
    ):
        result = get_identity_token()

    assert result is token
    init.assert_called_once()
    assert init.call_args.args[1:] == ("https://oauth2.sigstore.dev/auth",)
    login.assert_called_once_with(client_id="sigstore")


def test_interactive_flow_when_detect_raises() -> None:
    """When detect_credential raises (network error), fall back to interactive."""
    token = object()
    with (
        patch(_DETECT, side_effect=Exception("network error")),
        patch.object(Issuer, "__init__", autospec=True, return_value=None),
        patch.object(Issuer, "identity_token", return_value=token),
    ):
        result = get_identity_token()

    assert result is token


# --- Error paths ---


def test_issuer_connection_failure() -> None:
    """When OIDC issuer connection fails, exit code 10."""
    with (
        patch(_DETECT, return_value=None),
        patch.object(
            Issuer, "__init__", side_effect=ConnectionError("cannot reach issuer")
        ),
        pytest.raises(InfraError, match="OIDC issuer") as exc_info,
    ):
        get_identity_token()
    assert exc_info.value.exit_code == 10


def test_interactive_auth_failure() -> None:
    """When interactive OIDC flow fails, exit code 10."""
    with (
        patch(_DETECT, return_value=None),
        patch.object(Issuer, "__init__", autospec=True, return_value=None),
        patch.object(
            Issuer, "identity_token", side_effect=RuntimeError("user cancelled")
        ),
        pytest.raises(InfraError, match="authentication failed") as exc_info,
    ):
        get_identity_token()
    assert exc_info.value.exit_code == 10
