"""skillsign.infra.tuf, with only the fetch of the trust root replaced."""

from unittest.mock import MagicMock, patch

import pytest
from sigstore.errors import NetworkError, TUFError

from skillsign.infra.tuf import get_trusted_root

pytestmark = pytest.mark.integration

# Building the production trust configuration fetches it over TUF
_PRODUCTION = "sigstore.sign.ClientTrustConfig.production"


def test_get_trusted_root_returns_trusted_root() -> None:
    mock_root = MagicMock()
    mock_config = MagicMock()
    mock_config.trusted_root = mock_root

    with patch(_PRODUCTION, return_value=mock_config):
        result = get_trusted_root()
    assert result is mock_root


def test_get_trusted_root_offline_flag_passed() -> None:
    mock_root = MagicMock()
    mock_config = MagicMock()
    mock_config.trusted_root = mock_root

    with patch(_PRODUCTION, return_value=mock_config) as production:
        result = get_trusted_root(offline=True)
    assert result is mock_root
    production.assert_called_once_with(offline=True)


def test_get_trusted_root_returns_none_on_tuf_error() -> None:
    with patch(_PRODUCTION, side_effect=TUFError("unavailable")):
        result = get_trusted_root()
    assert result is None


def test_get_trusted_root_returns_none_on_network_error() -> None:
    with patch(_PRODUCTION, side_effect=NetworkError("timeout")):
        result = get_trusted_root()
    assert result is None


def test_get_trusted_root_returns_none_on_os_error() -> None:
    with patch(_PRODUCTION, side_effect=OSError("disk error")):
        result = get_trusted_root()
    assert result is None


def test_get_trusted_root_returns_none_on_timeout_error() -> None:
    with patch(_PRODUCTION, side_effect=TimeoutError("timeout")):
        result = get_trusted_root()
    assert result is None


def test_get_trusted_root_propagates_attribute_error() -> None:
    """AttributeError (programming error) must NOT be swallowed."""
    with (
        patch(_PRODUCTION, side_effect=AttributeError("bad")),
        pytest.raises(AttributeError),
    ):
        get_trusted_root()


def test_get_trusted_root_propagates_type_error() -> None:
    """TypeError (programming error) must NOT be swallowed."""
    with (
        patch(_PRODUCTION, side_effect=TypeError("wrong type")),
        pytest.raises(TypeError),
    ):
        get_trusted_root()
