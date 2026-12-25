"""What every command prints, exits with and writes, recorded case by case.

The expected values were recorded before the code was reorganised. The test
reaches the CLI only through the console-script entry point and replaces only
third-party calls, so it survives modules moving.

To record again, after a change that deliberately alters an entry, set
``SKILLSIGN_RECORD_BEHAVIOUR=1``. The run then fails, so it cannot pass by
recording.
"""

import base64
import contextlib
import io
import json
import logging
import os
import re
import urllib.error
import urllib.request
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from datetime import UTC, datetime
from importlib.metadata import entry_points
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import id as ambient_id
import jwt
import pytest
import rfc8785
import sigstore.oidc
import sigstore.sign
from click.testing import CliRunner
from cryptography import x509
from sigstore.models import TrustedRoot

from tests.sigstore_material import trusted_root

pytestmark = pytest.mark.integration

_FIXTURES = Path(__file__).parents[1] / "fixtures" / "behaviour"
_MATERIAL = json.loads((_FIXTURES / "material.json").read_text(encoding="utf-8"))
_EXPECTED_PATH = _FIXTURES / "expected.json"
_RECORD = "SKILLSIGN_RECORD_BEHAVIOUR"

_MODES: dict[str, list[str]] = {
    "text": [],
    "json": ["--format", "json"],
    "quiet": ["--quiet"],
}

_SIGNER = "https://github.com/test-org/repo"
_EMAIL = "testuser@example.com"
_ISSUER = "https://github.com/login/oauth"
_DEX = "https://oauth2.sigstore.dev/auth"
_SKILL = _MATERIAL["skill_files"]["SKILL.md"]
_RUN = _MATERIAL["skill_files"]["scripts/run.sh"]
_MANIFEST = _MATERIAL["skill_files"]["skillsign.yaml"]
_FLAGS = ["--signer", _SIGNER, "--signer-issuer", _ISSUER]


# ---------------------------------------------------------------------------
# The edge of the world, replaced
# ---------------------------------------------------------------------------


@dataclass
class World:
    """What the third-party calls do in one case."""

    ambient: str | None = None
    ambient_error: bool = False
    trust: str = "ok"
    issuer: str = "ok"
    signing: str = "ok"
    rekor: str = "ok"


def _token(**claims: Any) -> str:
    """Return an unsigned-in-effect JWT that the real IdentityToken accepts."""
    payload = {
        "iss": _DEX,
        "aud": "sigstore",
        "sub": "subject-1",
        "email": _EMAIL,
        "iat": 1_700_000_000,
        "exp": 4_102_444_800,
        "federated_claims": {"connector_id": _ISSUER},
        **claims,
    }
    return jwt.encode(payload, "k" * 64, algorithm="HS256")


class _NoAuthorities(TrustedRoot):
    """A trust root that fails when asked for its certificate authorities."""

    def get_fulcio_certs(self) -> list[x509.Certificate]:
        raise RuntimeError("no certificate authorities")


def _trusted_root(world: World) -> TrustedRoot:
    """Return the trust root the recorded signatures were made under."""
    since = {"start": "2000-01-01T00:00:00Z"}
    ca = x509.load_pem_x509_certificate(_MATERIAL["ca_certificate"].encode())
    root = trusted_root(
        authorities=[([ca], since)],
        rekor_keys=[(base64.b64decode(_MATERIAL["rekor_public_key"]), since)],
        ct_keys=[(base64.b64decode(_MATERIAL["ct_public_key"]), since)],
    )
    if world.trust == "no_certs":
        return _NoAuthorities(root._inner)
    return root


class _Signer:
    """Answers a signing request with the recorded signature of that digest."""

    def __init__(self, world: World) -> None:
        self.world = world

    def __enter__(self) -> _Signer:
        return self

    def __exit__(self, *args: object) -> None:
        return None

    def sign_artifact(self, hashed: Any) -> SimpleNamespace:
        if self.world.signing == "fail":
            raise RuntimeError("Fulcio refused the request")
        recorded = _MATERIAL["bundles"][hashed.digest.hex()]
        pem = recorded["certificate"]
        if self.world.signing in ("no_san", "no_names"):
            pem = _MATERIAL[f"{self.world.signing}_certificate"]
        log_id = bytes.fromhex(_MATERIAL["rekor_log_id"])
        if self.world.signing == "bad_log_id":
            log_id = b"short"
        rekor_set = base64.b64decode(recorded["rekor_set"])
        if self.world.signing == "huge_set":
            rekor_set = bytes(512 * 1024)
        inner = SimpleNamespace(
            log_id=SimpleNamespace(key_id=log_id),
            log_index=_MATERIAL["rekor_log_index"],
            integrated_time=_MATERIAL["integrated_time"],
            inclusion_promise=SimpleNamespace(signed_entry_timestamp=rekor_set),
        )
        return SimpleNamespace(
            signing_certificate=x509.load_pem_x509_certificate(pem.encode()),
            signature=base64.b64decode(recorded["signature"]),
            log_entry=SimpleNamespace(_inner=inner),
            _inner=SimpleNamespace(
                verification_material=SimpleNamespace(
                    certificate=SimpleNamespace(raw_bytes=b"leaf only"),
                    x509_certificate_chain=None,
                )
            ),
        )


def _log_entry(sidecar: str, world: World) -> dict[str, Any]:
    """Return what Rekor would hold for the signature in a sidecar's text."""
    values = dict(re.findall(r"^([a-z_]+): (?!\|)(.+)$", sidecar, re.MULTILINE))
    block = re.search(r"^certificate: \|\n((?:  .*\n)+)", sidecar, re.MULTILINE)
    assert block is not None
    pem = "".join(line[2:] + "\n" for line in block[1].splitlines())
    body = rfc8785.dumps(
        {
            "apiVersion": "0.0.1",
            "kind": "hashedrekord",
            "spec": {
                "data": {
                    "hash": {
                        "algorithm": "sha256",
                        "value": values["digest"].removeprefix("sha256:"),
                    }
                },
                "signature": {
                    "content": values["signature"],
                    "publicKey": {
                        "content": base64.b64encode(pem.encode()).decode("ascii")
                    },
                },
            },
        }
    )
    entry = {
        "body": base64.b64encode(body).decode("ascii"),
        "integratedTime": _MATERIAL["integrated_time"],
        "logID": _MATERIAL["rekor_log_id"],
        "logIndex": _MATERIAL["rekor_log_index"],
    }
    if world.rekor == "mismatch":
        entry["logIndex"] += 1
        entry["integratedTime"] += 1
    if world.rekor == "no_fields":
        return {}
    if world.rekor == "bad_body":
        entry["body"] = "!!!"
    return entry


def _replace_edge(patch: pytest.MonkeyPatch, world: World) -> None:
    """Replace every third-party call that would reach the world."""

    def production(*args: Any, offline: bool = False, **kwargs: Any) -> Any:
        if world.trust == "unavailable":
            raise OSError("TUF repository unreachable")
        return SimpleNamespace(trusted_root=_trusted_root(world))

    def from_trust_config(*args: Any, **kwargs: Any) -> Any:
        return SimpleNamespace(signer=lambda token: _Signer(world))

    def detect_credential(*args: Any, **kwargs: Any) -> str | None:
        if world.ambient_error:
            raise ambient_id.AmbientCredentialError("no credential service")
        return world.ambient

    def issuer_init(self: Any, base_url: str) -> None:
        if world.issuer == "unreachable":
            raise RuntimeError("issuer unreachable")

    def identity_token(self: Any, *args: Any, **kwargs: Any) -> Any:
        if world.issuer == "refuses":
            raise RuntimeError("login was cancelled")
        return sigstore.oidc.IdentityToken(_token(), client_id="sigstore")

    def urlopen(request: Any, *args: Any, **kwargs: Any) -> Any:
        if world.rekor == "down":
            raise urllib.error.URLError("connection refused")
        if world.rekor == "not_json":
            return io.BytesIO(b"<html>")
        if world.rekor == "empty":
            return io.BytesIO(b"{}")
        sidecar = Path("SKILL.md.skillsign").read_text(encoding="utf-8")
        answer = {"uuid": _log_entry(sidecar, world)}
        return io.BytesIO(json.dumps(answer).encode())

    patch.setattr(sigstore.sign.ClientTrustConfig, "production", production)
    patch.setattr(sigstore.sign.SigningContext, "from_trust_config", from_trust_config)
    patch.setattr(ambient_id, "detect_credential", detect_credential)
    patch.setattr(sigstore.oidc.Issuer, "__init__", issuer_init)
    patch.setattr(sigstore.oidc.Issuer, "identity_token", identity_token)
    patch.setattr(urllib.request, "urlopen", urlopen)


# ---------------------------------------------------------------------------
# Cases
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Case:
    """A command line, the files it finds and what the world does."""

    args: list[str]
    setup: Callable[[], None] = lambda: None
    world: World = field(default_factory=World)
    # "sensitive": a case-sensitive filesystem. "flags": open flags removed
    needs: str | None = None


def _write(path: str, content: str | bytes) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    data = content.encode() if isinstance(content, str) else content
    target.write_bytes(data)


def _skill(*, two: bool = False, manifest: str | bytes | None = _MANIFEST) -> None:
    _write("SKILL.md", _SKILL)
    if two:
        _write("scripts/run.sh", _RUN)
    if manifest is not None:
        _write("skillsign.yaml", manifest)


def _signed(name: str = "good", *, two: bool = False) -> None:
    _skill(two=two)
    _write("SKILL.md.skillsign", _MATERIAL["sidecars"][name])


def _signed_in(directory: str) -> None:
    _write(f"{directory}/SKILL.md", _SKILL)
    _write(f"{directory}/skillsign.yaml", _MANIFEST)
    _write(f"{directory}/SKILL.md.skillsign", _MATERIAL["sidecars"]["good"])


def _raw_sidecar(content: str | bytes) -> None:
    _skill()
    _write("SKILL.md.skillsign", content)


def _all(*steps: Callable[[], object]) -> Callable[[], None]:
    def every() -> None:
        for step in steps:
            step()

    return every


def _link(target: str, name: str) -> None:
    Path(name).parent.mkdir(parents=True, exist_ok=True)
    os.symlink(target, name)


def _chmod(path: str, mode: int) -> None:
    os.chmod(path, mode)


def _many_files(count: int) -> None:
    for number in range(count):
        _write(f"files/f{number:04}", "x")


def _sparse(path: str, size: int) -> None:
    _write(path, b"")
    os.truncate(path, size)


def _link_ladder(rungs: int) -> None:
    """Make directories that each hold two links to the next, so paths double."""
    for rung in range(rungs):
        for name in ("a", "b"):
            _link(f"../l{rung + 1}", f"l{rung}/{name}")
    os.mkdir(f"l{rungs}")


def _manifest_case(skill_id: str, skill_version: str = "1") -> Case:
    """Sign with a manifest whose two values are YAML double-quoted scalars."""
    manifest = f'skill_id: "{skill_id}"\nskill_version: "{skill_version}"\n'
    return Case(["sign", "SKILL.md"], lambda: _skill(manifest=manifest))


def _unlistable(args: list[str], setup: Callable[[], None] = _signed) -> Case:
    """A skill in a directory that can be entered but not listed."""
    return Case(args, _all(setup, lambda: _chmod(".", 0o111)))


def _edited(old: str, new: str) -> None:
    text = _MATERIAL["sidecars"]["good"]
    assert old in text
    _raw_sidecar(text.replace(old, new, 1))


def _verify(*extra: str, path: str = "SKILL.md") -> list[str]:
    return ["verify", path, *_FLAGS, *extra]


def _verify_case(name: str, **world: str) -> Case:
    return Case(_verify(), lambda: _signed(name), World(**world))


def _strict(rekor: str) -> Case:
    return Case(_verify("--strict"), _signed, World(rekor=rekor))


_OVERSIZED = "version: 2\n" + "x" * (512 * 1024)
_TOO_MANY_PATHS = "version: 2\nfiles:\n" + "".join(
    f'  - path: "f{number:04}"\n    sha256: {"0" * 64}\n    executable: false\n'
    for number in range(1001)
)

_AMBIENT = World(ambient=_token())

_CASES: dict[str, Case] = {
    # --version and --help
    "version": Case(["--version"]),
    "help": Case(["--help"]),
    "help-auth": Case(["auth", "--help"]),
    "help-auth-login": Case(["auth", "login", "--help"]),
    "help-auth-status": Case(["auth", "status", "--help"]),
    "help-sign": Case(["sign", "--help"]),
    "help-verify": Case(["verify", "--help"]),
    "help-inspect": Case(["inspect", "--help"]),
    "help-unsign": Case(["unsign", "--help"]),
    "help-hook": Case(["hook", "--help"]),
    "help-hook-claude-code": Case(["hook", "claude-code", "--help"]),
    # usage errors
    "no-command": Case([]),
    "auth-no-command": Case(["auth"]),
    "unknown-command": Case(["nonsense"]),
    "unknown-option": Case(["sign", "--nonsense"]),
    "bad-format": Case(["--format", "xml", "auth", "status"]),
    "missing-file-argument": Case(["sign"]),
    # auth
    "login-ambient": Case(["auth", "login"], world=_AMBIENT),
    "login-ambient-bad": Case(["auth", "login"], world=World(ambient="not-a-jwt")),
    "login-interactive": Case(["auth", "login"]),
    "login-ambient-error": Case(["auth", "login"], world=World(ambient_error=True)),
    "login-issuer-unreachable": Case(
        ["auth", "login"], world=World(issuer="unreachable")
    ),
    "login-refused": Case(["auth", "login"], world=World(issuer="refuses")),
    "status-authenticated": Case(["auth", "status"], world=_AMBIENT),
    "status-not-authenticated": Case(["auth", "status"]),
    "status-bad-token": Case(["auth", "status"], world=World(ambient="not-a-jwt")),
    "status-expired-token": Case(
        ["auth", "status"], world=World(ambient=_token(exp=1_700_000_100))
    ),
    # sign
    "sign": Case(["sign", "SKILL.md"], _skill, _AMBIENT),
    "sign-interactive": Case(["sign", "SKILL.md"], _skill),
    "sign-two-files": Case(["sign", "SKILL.md"], lambda: _skill(two=True), _AMBIENT),
    "sign-force": Case(
        ["sign", "--force", "SKILL.md"],
        lambda: _raw_sidecar("old"),
        _AMBIENT,
    ),
    "sign-hidden-file": Case(
        ["sign", "SKILL.md"],
        _all(_skill, lambda: _write(".hidden", "h")),
        _AMBIENT,
    ),
    "sign-sidecar-exists": Case(["sign", "SKILL.md"], _signed, _AMBIENT),
    "sign-no-such-file": Case(["sign", "SKILL.md"]),
    "sign-not-a-skill": Case(["sign", "README.md"], lambda: _write("README.md", "x")),
    "sign-directory": Case(["sign", "d"], lambda: _write("d/SKILL.md", "x")),
    "sign-two-skill-mds": Case(
        ["sign", "SKILL.md"],
        _all(_skill, lambda: _write("skill.MD", "x")),
        needs="sensitive",
    ),
    "sign-two-sidecars": Case(
        ["sign", "SKILL.md"],
        _all(_signed, lambda: _write("skill.md.skillsign", "x")),
        needs="sensitive",
    ),
    "sign-symlink": Case(
        ["sign", "SKILL.md"], _all(_skill, lambda: _link("SKILL.md", "link"))
    ),
    "sign-fifo": Case(["sign", "SKILL.md"], _all(_skill, lambda: os.mkfifo("pipe"))),
    "sign-control-character-name": Case(
        ["sign", "SKILL.md"], _all(_skill, lambda: _write("a\nb", "x"))
    ),
    "sign-too-many-files": Case(
        ["sign", "SKILL.md"], _all(_skill, lambda: _many_files(1001))
    ),
    "sign-too-deep": Case(
        ["sign", "SKILL.md"], _all(_skill, lambda: _write("d/" * 65 + "f", "x"))
    ),
    "sign-unreadable-file": Case(
        ["sign", "SKILL.md"],
        _all(_all(_skill, lambda: _write("secret", "x")), lambda: _chmod("secret", 0)),
    ),
    "sign-unreadable-directory": Case(
        ["sign", "SKILL.md"],
        _all(
            _all(_skill, lambda: _write("locked/f", "x")),
            lambda: _chmod("locked", 0),
        ),
    ),
    "sign-no-manifest": Case(["sign", "SKILL.md"], lambda: _skill(manifest=None)),
    "sign-manifest-is-directory": Case(
        ["sign", "SKILL.md"],
        _all(lambda: _skill(manifest=None), lambda: _write("skillsign.yaml/f", "x")),
    ),
    "sign-manifest-too-big": Case(
        ["sign", "SKILL.md"], lambda: _skill(manifest="#" * 70_000)
    ),
    "sign-manifest-not-utf8": Case(
        ["sign", "SKILL.md"], lambda: _skill(manifest=b"\xff\xfe")
    ),
    "sign-manifest-bad-yaml": Case(
        ["sign", "SKILL.md"], lambda: _skill(manifest="skill_id: [x\n")
    ),
    "sign-manifest-bad-skill-id": Case(
        ["sign", "SKILL.md"],
        lambda: _skill(manifest="skill_id: nope\nskill_version: 1\n"),
    ),
    "sign-manifest-bad-version": Case(
        ["sign", "SKILL.md"],
        lambda: _skill(manifest="skill_id: github.com/a/b\nskill_version: ''\n"),
    ),
    "sign-manifest-unwritable-version": Case(
        ["sign", "SKILL.md"],
        lambda: _skill(manifest="skill_id: github.com/a/b\nskill_version: '[1'\n"),
    ),
    "sign-login-fails": Case(["sign", "SKILL.md"], _skill, World(issuer="unreachable")),
    "sign-signing-fails": Case(
        ["sign", "SKILL.md"], _skill, World(ambient=_token(), signing="fail")
    ),
    "sign-trust-unavailable": Case(
        ["sign", "SKILL.md"], _skill, World(ambient=_token(), trust="unavailable")
    ),
    "sign-bad-log-id": Case(
        ["sign", "SKILL.md"], _skill, World(ambient=_token(), signing="bad_log_id")
    ),
    "sign-certificate-without-san": Case(
        ["sign", "SKILL.md"], _skill, World(ambient=_token(), signing="no_san")
    ),
    "sign-write-fails": Case(
        ["sign", "SKILL.md"],
        _all(_skill, lambda: _chmod(".", 0o555)),
        _AMBIENT,
    ),
    "sign-unlistable-directory": _unlistable(["sign", "SKILL.md"], _skill),
    "sign-too-many-bytes": Case(
        ["sign", "SKILL.md"],
        _all(_skill, lambda: _sparse("big", 50 * 1024 * 1024 + 1)),
    ),
    "sign-too-many-entries": Case(
        ["sign", "SKILL.md"], _all(_skill, lambda: _many_files(10_001))
    ),
    "sign-sidecar-would-be-too-big": Case(
        ["sign", "SKILL.md"], _skill, World(ambient=_token(), signing="huge_set")
    ),
    "sign-unsearchable-directory": Case(
        ["sign", "SKILL.md"],
        _all(
            _skill,
            lambda: _write("locked/f", "x"),
            lambda: _chmod("locked", 0o444),
        ),
    ),
    "sign-skill-file-is-directory": Case(
        ["sign", "SKILL.md"], lambda: _write("SKILL.md/f", "x")
    ),
    "sign-sidecar-is-directory": Case(
        ["sign", "SKILL.md"],
        _all(_skill, lambda: _write("SKILL.md.skillsign/f", "x")),
    ),
    "sign-manifest-skill-id-null": _manifest_case(r"github.com/a/b\0"),
    "sign-manifest-skill-id-not-ascii": _manifest_case(r"github.com/a/\u00e9"),
    "sign-manifest-skill-id-too-long": _manifest_case("github.com/a/" + "b" * 600),
    "sign-manifest-skill-id-bad-segment": _manifest_case("github.com/a/b c"),
    "sign-manifest-skill-id-dot-segment": _manifest_case("github.com/../b"),
    "sign-manifest-skill-id-dotless-host": _manifest_case("github/a/b"),
    "sign-manifest-version-null": _manifest_case("github.com/a/b", r"1\0"),
    "sign-manifest-version-too-long": _manifest_case("github.com/a/b", "1" * 600),
    "sign-manifest-version-not-printable": _manifest_case("github.com/a/b", r"\u00e9"),
    # verify: every result
    "verify": Case(_verify(), _signed),
    "verify-two-files": Case(_verify(), lambda: _signed("two_files", two=True)),
    "verify-email": Case(
        ["verify", "SKILL.md", "--signer", _EMAIL, "--signer-issuer", _ISSUER],
        lambda: _signed("email"),
    ),
    "verify-directory": Case(_verify(path="."), _signed),
    "verify-glob": Case(_verify(path="*.md"), _signed),
    "verify-unsigned": Case(_verify(), _skill),
    "verify-loose-file": Case(_verify(path="d"), lambda: _write("d/notes.md", "x")),
    "verify-several": Case(
        ["verify", "a", "b", "c", *_FLAGS],
        _all(
            lambda: (
                _signed_in("a"),
                _signed_in("b"),
                _write("b/SKILL.md", "other"),
                _write("c/SKILL.md", "unsigned"),
            )
        ),
    ),
    "verify-one-unreadable-among-several": Case(
        ["verify", "a", "b", *_FLAGS],
        _all(
            lambda: (
                _signed_in("a"),
                _chmod("a/SKILL.md", 0),
                _write("b/SKILL.md", "unsigned"),
            )
        ),
    ),
    "verify-changed-content": Case(
        _verify(), _all(_signed, lambda: _write("SKILL.md", "changed"))
    ),
    "verify-added-removed-refused": Case(
        _verify(),
        _all(
            lambda: _signed("two_files", two=True),
            _all(
                lambda: (
                    os.remove("scripts/run.sh"),
                    _write("new.txt", "n"),
                    _link("new.txt", "link"),
                )
            ),
        ),
    ),
    "verify-executable-bit": Case(
        _verify(),
        _all(
            lambda: _signed("two_files", two=True),
            lambda: _chmod("scripts/run.sh", 0o755),
        ),
    ),
    "verify-changed-and-unauthenticated": Case(
        _verify(),
        _all(lambda: _signed("bad_set"), lambda: _write("SKILL.md", "changed")),
    ),
    "verify-too-large": Case(_verify(), _all(_signed, lambda: _many_files(1001))),
    "verify-bad-signature": _verify_case("bad_signature"),
    "verify-digest-mismatch": Case(
        _verify(), lambda: _edited("skill_version: 1.0.0", "skill_version: 1.0.1")
    ),
    "verify-sidecar-too-big": Case(_verify(), lambda: _raw_sidecar(_OVERSIZED)),
    "verify-sidecar-too-many-paths": Case(
        _verify(), lambda: _raw_sidecar(_TOO_MANY_PATHS)
    ),
    "verify-sidecar-is-link": Case(
        _verify(), _all(_skill, lambda: _link("SKILL.md", "SKILL.md.skillsign"))
    ),
    "verify-sidecar-is-directory": Case(
        _verify(), _all(_skill, lambda: _write("SKILL.md.skillsign/f", "x"))
    ),
    "verify-sidecar-version-1": Case(_verify(), lambda: _raw_sidecar("version: 1\n")),
    "verify-sidecar-version-9": Case(_verify(), lambda: _raw_sidecar("version: 9\n")),
    "verify-sidecar-malformed": Case(
        _verify(), lambda: _raw_sidecar("version: 2\nnonsense\n")
    ),
    "verify-sidecar-not-utf8": Case(
        _verify(), lambda: _raw_sidecar(b"version: 2\n\xff\n")
    ),
    "verify-sidecar-unreadable": Case(
        _verify(), _all(_signed, lambda: _chmod("SKILL.md.skillsign", 0))
    ),
    "verify-sidecar-of-other-file": Case(
        _verify(path="notes.md"),
        _all(
            lambda: (
                _write("notes.md", _SKILL),
                _write("notes.md.skillsign", _MATERIAL["sidecars"]["good"]),
            )
        ),
    ),
    "verify-skill-file-gone": Case(
        _verify(),
        _all(
            lambda: _write("SKILL.md.skillsign", _MATERIAL["sidecars"]["good"]),
            lambda: None,
        ),
    ),
    "verify-signer-mismatch": Case(
        ["verify", "SKILL.md", "--signer", _SIGNER + "x", "--signer-issuer", _ISSUER],
        _signed,
    ),
    "verify-issuer-mismatch": Case(
        ["verify", "SKILL.md", "--signer", _SIGNER, "--signer-issuer", "other"],
        _signed,
    ),
    "verify-san-mismatch": _verify_case("sidecar_signer_differs"),
    "verify-skill-id-mismatch": _verify_case("other_owner"),
    "verify-bad-set": _verify_case("bad_set"),
    "verify-outside-validity": _verify_case("outside_validity"),
    "verify-wrong-ca": _verify_case("wrong_ca"),
    "verify-rsa-key": _verify_case("rsa_key"),
    "verify-p384-key": _verify_case("p384_key"),
    "verify-no-eku": _verify_case("no_eku"),
    "verify-wrong-eku": _verify_case("wrong_eku"),
    "verify-unparsable-chain": _verify_case("bad_intermediate"),
    "verify-trust-unavailable": _verify_case("good", trust="unavailable"),
    "verify-no-fulcio-certs": _verify_case("good", trust="no_certs"),
    # verify: strict mode
    "strict": _strict("ok"),
    "strict-rekor-down": _strict("down"),
    "strict-not-json": _strict("not_json"),
    "strict-no-entries": _strict("empty"),
    "strict-mismatch": _strict("mismatch"),
    "strict-no-fields": _strict("no_fields"),
    "strict-bad-body": _strict("bad_body"),
    # verify: preconditions
    "verify-no-signer": Case(["verify", "SKILL.md"], _signed),
    "verify-no-issuer": Case(["verify", "SKILL.md", "--signer", _SIGNER], _signed),
    "verify-bad-signer": Case(
        ["verify", "SKILL.md", "--signer", "bob", "--signer-issuer", _ISSUER], _signed
    ),
    "verify-empty-issuer": Case(
        ["verify", "SKILL.md", "--signer", _SIGNER, "--signer-issuer", ""], _signed
    ),
    "verify-signer-twice": Case(_verify("--signer", _SIGNER), _signed),
    "verify-no-match": Case(_verify(path="nothing"), _signed),
    "verify-pattern-without-match": Case(_verify(path="*.txt"), _signed),
    "verify-empty-directory-match": Case(_verify(path="d*"), lambda: os.mkdir("dir")),
    "verify-two-readings": Case(
        _verify(path="[a].md"),
        _all(lambda: _write("[a].md", "x"), lambda: _write("a.md", "x")),
    ),
    "verify-directory-two-readings": Case(
        _verify(path="[a]/*.md"),
        _all(lambda: _write("[a]/x.md", "x"), lambda: _write("a/x.md", "x")),
    ),
    "verify-broken-link": Case(_verify(path="gone"), lambda: _link("missing", "gone")),
    "verify-unsearchable": Case(
        _verify(path="d"),
        _all(lambda: _write("d/e/SKILL.md", "x"), lambda: _chmod("d/e", 0)),
    ),
    "verify-unlistable-directory": _unlistable(_verify()),
    "verify-uninspectable-path": Case(
        _verify(path="d/e/SKILL.md"),
        _all(lambda: _write("d/e/SKILL.md", "x"), lambda: _chmod("d", 0)),
    ),
    "verify-unlistable-pattern-parent": Case(
        _verify(path="d/[a]/*.md"),
        _all(lambda: _write("d/[a]/x.md", "x"), lambda: _chmod("d", 0o111)),
    ),
    "verify-unreadable-link": Case(
        _verify(path="s/*"),
        _all(
            lambda: _write("locked/x/f", "x"),
            lambda: _link("../locked/x", "s/link"),
            lambda: _chmod("locked", 0),
        ),
    ),
    "verify-too-many-links": Case(
        _verify(path="l0/**/SKILL.md"), lambda: _link_ladder(14)
    ),
    "verify-option-like-path": Case(
        ["verify", "--strict", *_FLAGS], lambda: _write("--strict", "x")
    ),
    "verify-separator-like-path": Case(
        ["verify", "--", *_FLAGS], lambda: _write("--", "x")
    ),
    # inspect
    "inspect": Case(["inspect", "SKILL.md"], _signed),
    "inspect-two-files": Case(
        ["inspect", "SKILL.md"], lambda: _signed("two_files", two=True)
    ),
    "inspect-unsigned": Case(["inspect", "SKILL.md"], _skill),
    "inspect-malformed": Case(
        ["inspect", "SKILL.md"], lambda: _raw_sidecar("version: 2\nnonsense\n")
    ),
    "inspect-too-big": Case(["inspect", "SKILL.md"], lambda: _raw_sidecar(_OVERSIZED)),
    "inspect-link": Case(
        ["inspect", "SKILL.md"],
        _all(_skill, lambda: _link("SKILL.md", "SKILL.md.skillsign")),
    ),
    "inspect-no-such-file": Case(["inspect", "SKILL.md"]),
    "inspect-unlistable-directory": _unlistable(["inspect", "SKILL.md"]),
    # unsign
    "unsign": Case(["unsign", "SKILL.md"], _signed),
    "unsign-unsigned": Case(["unsign", "SKILL.md"], _skill),
    "unsign-no-such-file": Case(["unsign", "SKILL.md"]),
    "unsign-fails": Case(
        ["unsign", "SKILL.md"], _all(_signed, lambda: _chmod(".", 0o555))
    ),
    "unsign-unlistable-directory": _unlistable(["unsign", "SKILL.md"]),
    # a platform without the open flags
    "sign-unsupported-platform": Case(["sign", "SKILL.md"], _skill, needs="flags"),
    "verify-unsupported-platform": Case(_verify(), _signed, needs="flags"),
    "inspect-unsupported-platform": Case(
        ["inspect", "SKILL.md"], _signed, needs="flags"
    ),
    "unsign-unsupported-platform": Case(["unsign", "SKILL.md"], _signed, needs="flags"),
}


# ---------------------------------------------------------------------------
# Running and comparing
# ---------------------------------------------------------------------------


def _cli() -> Any:
    (script,) = entry_points(group="console_scripts", name="skillsign")
    return script.load()


@contextlib.contextmanager
def _bare_root_logger() -> Iterator[None]:
    """Let log warnings reach standard error, as they do outside pytest."""
    root = logging.getLogger()
    saved = root.handlers[:]
    root.handlers.clear()
    try:
        yield
    finally:
        root.handlers[:] = saved


def _restore_permissions(top: Path) -> None:
    for parent, directories, files in os.walk(top):
        for name in [*directories, *files]:
            path = os.path.join(parent, name)
            if not os.path.islink(path):
                os.chmod(path, 0o755)
    os.chmod(top, 0o755)


def _sidecar_after(*, written: bool) -> str | None:
    """Return the sidecar, with a newly written one's clock line replaced."""
    path = Path("SKILL.md.skillsign")
    if not path.is_file():
        return None
    text = path.read_bytes().decode("utf-8")
    if not written:
        return text
    line = re.search(r"^timestamp: (.+)$", text, re.MULTILINE)
    assert line is not None
    stamp = datetime.strptime(line[1], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=UTC)
    assert abs((datetime.now(UTC) - stamp).total_seconds()) < 300
    return text.replace(line[0], "timestamp: <now>", 1)


def _case_insensitive(directory: Path) -> bool:
    (directory / "probe").write_bytes(b"")
    try:
        return (directory / "PROBE").exists()
    finally:
        (directory / "probe").unlink()


def _run(
    case: Case, mode: list[str], directory: Path, patch: pytest.MonkeyPatch
) -> dict[str, Any]:
    directory.mkdir()
    patch.chdir(directory)
    _replace_edge(patch, case.world)
    cli = _cli()
    try:
        case.setup()
        if case.needs == "flags":
            patch.delattr(os, "O_NOFOLLOW")
        with _bare_root_logger():
            result = CliRunner().invoke(
                cli, [*mode, *case.args], prog_name="skillsign", terminal_width=80
            )
        assert result.exception is None or isinstance(result.exception, SystemExit)
    finally:
        _restore_permissions(directory)
    here = os.path.realpath(directory)
    stderr = result.stderr.replace(here, "<dir>")
    record: dict[str, Any] = {
        "exit": result.exit_code,
        "stdout": result.stdout.replace(here, "<dir>"),
        "stderr": re.sub(r"tmp[a-z0-9_]{8}\.skillsign\.tmp", "<tmp>", stderr),
    }
    if case.args[:1] in (["sign"], ["unsign"]) and "--help" not in case.args:
        signed = case.args[0] == "sign" and result.exit_code == 0
        record["sidecar"] = _sidecar_after(written=signed)
    return record


def _expected() -> dict[str, Any]:
    if not _EXPECTED_PATH.exists():
        return {}
    return json.loads(_EXPECTED_PATH.read_text(encoding="utf-8"))


def test_every_recorded_case_is_still_run() -> None:
    assert sorted(_expected()) == sorted(_CASES)


@pytest.mark.parametrize("name", list(_CASES))
def test_behaves_as_recorded(
    name: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    case = _CASES[name]
    if case.needs == "sensitive" and _case_insensitive(tmp_path):
        pytest.skip("needs a case-sensitive filesystem")

    records: dict[str, Any] = {}
    for mode, flags in _MODES.items():
        with monkeypatch.context() as patch:
            records[mode] = _run(case, flags, tmp_path / mode, patch)

    if os.environ.get(_RECORD):
        everything = _expected()
        everything[name] = records
        _EXPECTED_PATH.write_text(
            json.dumps(everything, indent=1, sort_keys=True) + "\n", encoding="utf-8"
        )
        pytest.fail(f"recorded {name}; unset {_RECORD} and run again")
    assert records == _expected()[name]
