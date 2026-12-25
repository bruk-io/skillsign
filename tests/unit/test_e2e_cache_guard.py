"""The e2e fixture signs only when it is allowed to."""

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

import pytest

CONFTEST = Path(__file__).resolve().parents[1] / "e2e" / "conftest.py"


def load_conftest() -> ModuleType:
    """Load the e2e conftest by its path, without registering it with pytest."""
    spec = importlib.util.spec_from_file_location("e2e_conftest_by_path", CONFTEST)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    # dataclass looks the module up by name while the class is being made
    sys.modules[spec.name] = module
    try:
        spec.loader.exec_module(module)
    finally:
        del sys.modules[spec.name]
    return module


e2e = load_conftest()


def recording_signer(calls: list[str]) -> object:
    """Return a signing function that records that it was called."""

    def sign() -> str:
        calls.append("signed")
        return "new"

    return sign


def test_cache_only_without_a_cache_fails_before_signing() -> None:
    calls: list[str] = []

    with pytest.raises(pytest.fail.Exception, match="SKILLSIGN_E2E_CACHE_ONLY"):
        e2e.cached_or_signed(None, True, recording_signer(calls))

    assert calls == []


@pytest.mark.parametrize("cache_only", [True, False])
def test_cache_is_used_without_signing(cache_only: bool) -> None:
    calls: list[str] = []

    assert e2e.cached_or_signed("cached", cache_only, recording_signer(calls)) == (
        "cached"
    )
    assert calls == []


def test_without_a_cache_signs_when_allowed() -> None:
    calls: list[str] = []

    assert e2e.cached_or_signed(None, False, recording_signer(calls)) == "new"
    assert calls == ["signed"]
