"""The commands on real files, with only the edge of the world replaced."""

import json
import tempfile
from pathlib import Path
from unittest.mock import patch

import pytest
from click.testing import CliRunner

from skillsign.app import cli
from tests.adapters import write_sidecar
from tests.conftest import (
    SKILL_ID,
    SKILL_VERSION,
    file_entry,
    make_signed_sidecar,
    write_sidecar_yaml,
)
from tests.integration.fake_edges import AMBIENT, RunOutToken, fake_edges, make_jwt

pytestmark = pytest.mark.integration

_EXPECT = [
    "--signer",
    "https://github.com/test-org/repo",
    "--signer-issuer",
    "https://github.com/login/oauth",
]


@pytest.fixture
def runner() -> CliRunner:
    return CliRunner()


def _make_test_pem() -> str:
    """Generate a self-signed P-256 PEM cert with CN=SkillSign Test."""
    from datetime import UTC, datetime, timedelta

    from cryptography import x509
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.hazmat.primitives.serialization import Encoding
    from cryptography.x509.oid import NameOID

    key = ec.generate_private_key(ec.SECP256R1())
    subject = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "SkillSign Test")])
    issuer = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "SkillSign Issuer")])
    cert = (
        x509.CertificateBuilder()
        .subject_name(subject)
        .issuer_name(issuer)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(datetime.now(UTC) - timedelta(hours=1))
        .not_valid_after(datetime.now(UTC) + timedelta(hours=1))
        .sign(key, hashes.SHA256())
    )
    return cert.public_bytes(Encoding.PEM).decode()


def test_exit_10_for_sign_missing_file(runner: CliRunner) -> None:
    result = runner.invoke(cli, ["sign", "/nonexistent/does-not-exist.md"])
    assert result.exit_code == 10


def test_exit_10_for_verify_missing_file(runner: CliRunner) -> None:
    result = runner.invoke(cli, ["verify", *_EXPECT, "/nonexistent/does-not-exist.md"])
    assert result.exit_code == 10


def test_exit_10_for_inspect_missing_file(runner: CliRunner) -> None:
    result = runner.invoke(cli, ["inspect", "/nonexistent/does-not-exist.md"])
    assert result.exit_code == 10


def test_exit_10_for_unsign_missing_file(runner: CliRunner) -> None:
    result = runner.invoke(cli, ["unsign", "/nonexistent/does-not-exist.md"])
    assert result.exit_code == 10


def test_unsign_removes_sidecar_exits_zero(runner: CliRunner) -> None:
    with tempfile.TemporaryDirectory() as tmpdir:
        skill = Path(tmpdir) / "SKILL.md"
        sidecar = Path(str(skill) + ".skillsign")
        skill.write_text("# SKILL\n")
        sidecar.write_text("sidecar content")

        result = runner.invoke(cli, ["unsign", str(skill)])

        assert result.exit_code == 0
        assert "Removed:" in result.output
        assert not sidecar.exists()


def test_unsign_no_sidecar_exits_2(runner: CliRunner) -> None:
    with tempfile.TemporaryDirectory() as tmpdir:
        skill = Path(tmpdir) / "SKILL.md"
        skill.write_text("# SKILL\n")

        result = runner.invoke(cli, ["unsign", str(skill)])

        assert result.exit_code == 2
        assert "no sidecar found" in result.output


def test_unsign_oserror_exits_10(runner: CliRunner) -> None:
    with tempfile.TemporaryDirectory() as tmpdir:
        skill = Path(tmpdir) / "SKILL.md"
        sidecar = Path(str(skill) + ".skillsign")
        skill.write_text("# SKILL\n")
        sidecar.write_text("sidecar content")

        with patch("pathlib.Path.unlink", side_effect=OSError("permission denied")):
            result = runner.invoke(cli, ["unsign", str(skill)])

        assert result.exit_code == 10
        assert "Error:" in result.output


def test_unsign_json_removed(runner: CliRunner) -> None:
    with tempfile.TemporaryDirectory() as tmpdir:
        skill = Path(tmpdir) / "SKILL.md"
        sidecar = Path(str(skill) + ".skillsign")
        skill.write_text("# SKILL\n")
        sidecar.write_text("sidecar content")

        result = runner.invoke(cli, ["--format", "json", "unsign", str(skill)])

        assert result.exit_code == 0
        data = json.loads(result.output)
        assert data["file"] == str(skill)
        assert data["removed"] is True


def test_unsign_json_no_sidecar(runner: CliRunner) -> None:
    with tempfile.TemporaryDirectory() as tmpdir:
        skill = Path(tmpdir) / "SKILL.md"
        skill.write_text("# SKILL\n")

        result = runner.invoke(cli, ["--format", "json", "unsign", str(skill)])

        assert result.exit_code == 2
        data = json.loads(result.output)
        assert data["file"] == str(skill)
        assert data["removed"] is False


def test_verify_json_unsigned(runner: CliRunner) -> None:
    with tempfile.TemporaryDirectory() as tmpdir:
        skill = Path(tmpdir) / "SKILL.md"
        skill.write_text("# SKILL\n")

        result = runner.invoke(
            cli,
            ["--format", "json", "verify", *_EXPECT, str(skill)],
            obj={"edges": fake_edges()},
        )

        assert result.exit_code == 2
        data = json.loads(result.output)
        assert isinstance(data, list)
        assert len(data) == 1
        assert data[0]["file"] == str(skill)
        assert data[0]["result"] == "UNSIGNED"
        assert data[0]["exit_code"] == 2


def test_verify_json_verified(runner: CliRunner) -> None:
    with tempfile.TemporaryDirectory() as tmpdir:
        skill = Path(tmpdir) / "SKILL.md"
        skill.write_text("# SKILL\n")

        sidecar, _, _ = make_signed_sidecar(b"# SKILL\n")
        write_sidecar_yaml(sidecar, Path(str(skill) + ".skillsign"))

        result = runner.invoke(
            cli,
            ["--format", "json", "verify", *_EXPECT, str(skill)],
            obj={"edges": fake_edges()},
        )

        assert result.exit_code == 0
        data = json.loads(result.output)
        assert isinstance(data, list)
        assert len(data) == 1
        assert data[0]["result"] == "VERIFIED"
        assert data[0]["exit_code"] == 0
        assert data[0]["signer"] == "https://github.com/test-org/repo"
        assert data[0]["skill_id"] == "github.com/test-org/my-skill"
        assert data[0]["skill_version"] == "1.0.0"


def test_verify_json_multi_file(runner: CliRunner) -> None:
    with tempfile.TemporaryDirectory() as tmpdir:
        skill1 = Path(tmpdir) / "SKILL.md"
        skill2 = Path(tmpdir) / "other" / "SKILL.md"
        skill2.parent.mkdir()
        skill1.write_text("# SKILL\n")
        skill2.write_text("# SKILL\n")

        result = runner.invoke(
            cli,
            ["--format", "json", "verify", *_EXPECT, str(skill1), str(skill2)],
            obj={"edges": fake_edges()},
        )

        assert result.exit_code == 2
        data = json.loads(result.output)
        assert isinstance(data, list)
        assert len(data) == 2
        assert all(item["result"] == "UNSIGNED" for item in data)


def test_inspect_json_unsigned(runner: CliRunner) -> None:
    with tempfile.TemporaryDirectory() as tmpdir:
        skill = Path(tmpdir) / "SKILL.md"
        skill.write_text("# SKILL\n")

        result = runner.invoke(cli, ["--format", "json", "inspect", str(skill)])

        assert result.exit_code == 2
        data = json.loads(result.output)
        assert data["file"] == str(skill)
        assert data["signed"] is False


def test_inspect_json_signed(runner: CliRunner) -> None:
    with tempfile.TemporaryDirectory() as tmpdir:
        skill = Path(tmpdir) / "SKILL.md"
        sidecar = Path(str(skill) + ".skillsign")
        skill.write_text("# SKILL\n")

        pem = _make_test_pem()
        sidecar_data = {
            "version": 2,
            "signer": "https://github.com/test-org/repo",
            "skill_id": "github.com/test-org/my-skill",
            "skill_version": "1.0.0",
            "timestamp": "2026-01-01T00:00:00Z",
            "digest": "sha256:" + "a" * 64,
            "rekor_log_id": "b" * 64,
            "rekor_log_index": 12345,
            "rekor_timestamp": "2026-01-01T00:00:01Z",
            "certificate": pem,
            "signature": "c" * 64,
            "rekor_set": "d" * 64,
            "files": (file_entry("SKILL.md", b"# SKILL\n"),),
        }
        write_sidecar(sidecar_data, sidecar)
        result = runner.invoke(cli, ["--format", "json", "inspect", str(skill)])

        assert result.exit_code == 0
        data = json.loads(result.output)
        assert data["file"] == str(skill)
        assert data["signed"] is True
        assert data["signer"] == "https://github.com/test-org/repo"
        assert data["skill_id"] == "github.com/test-org/my-skill"
        assert data["skill_version"] == "1.0.0"
        assert data["cert_subject_cn"] == "SkillSign Test"
        assert data["cert_issuer_cn"] == "SkillSign Issuer"


def test_auth_status_json_not_authenticated(runner: CliRunner) -> None:
    with patch(AMBIENT, return_value=None):
        result = runner.invoke(cli, ["--format", "json", "auth", "status"])

    assert result.exit_code == 0
    data = json.loads(result.output)
    assert data["authenticated"] is False
    assert data["identity"] is None
    assert data["issuer"] is None
    assert data["expired"] is False


def test_auth_status_json_authenticated(runner: CliRunner) -> None:
    token = make_jwt(
        email="https://github.com/test-org/test-repo",
    )
    with patch(AMBIENT, return_value=token):
        result = runner.invoke(cli, ["--format", "json", "auth", "status"])

    assert result.exit_code == 0
    data = json.loads(result.output)
    assert data["authenticated"] is True
    assert data["identity"] == "https://github.com/test-org/test-repo"
    assert data["issuer"] == "https://accounts.google.com"
    assert data["expired"] is False


def test_auth_status_json_expired(runner: CliRunner) -> None:
    edges = fake_edges(
        ambient_credential=lambda: "raw-token",
        read_token=lambda raw_token: RunOutToken(),
    )
    result = runner.invoke(
        cli, ["--format", "json", "auth", "status"], obj={"edges": edges}
    )

    assert result.exit_code == 0
    data = json.loads(result.output)
    assert data["authenticated"] is False
    assert data["expired"] is True


def test_sign_json_output(runner: CliRunner) -> None:
    with tempfile.TemporaryDirectory() as tmpdir:
        skill = Path(tmpdir) / "SKILL.md"
        skill.write_text("# SKILL\n")

        (Path(tmpdir) / "skillsign.yaml").write_text(
            f"skill_id: {SKILL_ID}\nskill_version: {SKILL_VERSION}\n"
        )

        result = runner.invoke(
            cli,
            ["--format", "json", "sign", str(skill)],
            obj={"edges": fake_edges()},
        )

        assert result.exit_code == 0
        data = json.loads(result.stdout)
        assert data["file"] == str(skill)
        assert data["sidecar"] == str(skill) + ".skillsign"
        assert data["signer"] == "https://github.com/test-org/repo"


def test_auth_login_json_output(runner: CliRunner) -> None:
    token = make_jwt(
        iss="https://oauth2.sigstore.dev/auth",
        email="https://github.com/test-org/test-repo",
    )
    with patch(AMBIENT, return_value=token):
        result = runner.invoke(cli, ["--format", "json", "auth", "login"])

    assert result.exit_code == 0
    data = json.loads(result.output)
    assert data["identity"] == "https://github.com/test-org/test-repo"
    assert data["issuer"] == "https://oauth2.sigstore.dev/auth"


def test_format_text_is_default(runner: CliRunner) -> None:
    with tempfile.TemporaryDirectory() as tmpdir:
        skill = Path(tmpdir) / "SKILL.md"
        sidecar = Path(str(skill) + ".skillsign")
        skill.write_text("# SKILL\n")
        sidecar.write_text("sidecar content")

        result = runner.invoke(cli, ["unsign", str(skill)])

        assert result.exit_code == 0
        assert "Removed:" in result.output
        # Must not be JSON
        try:
            json.loads(result.output)
            is_json = True
        except json.JSONDecodeError:
            is_json = False
        assert not is_json


@pytest.mark.parametrize("arg", [".", "**/SKILL.md"], ids=["directory", "pattern"])
@pytest.mark.parametrize(
    ("content", "expected", "code"),
    [
        ("loop", "a/SKILL.md: TAMPERED", 1),
        ("locked", "a/SKILL.md: ERROR — cannot read", 10),
        ("not-utf8", "a/SKILL.md: TAMPERED", 1),
    ],
)
def test_unreadable_content_in_a_skill_leaves_the_others_checked(
    runner: CliRunner,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    arg: str,
    content: str,
    expected: str,
    code: int,
) -> None:
    monkeypatch.chdir(tmp_path)
    for name in ("a", "b"):
        sidecar, _, _ = make_signed_sidecar(b"# Skill\n")
        (tmp_path / name).mkdir()
        (tmp_path / name / "SKILL.md").write_bytes(b"# Skill\n")
        write_sidecar_yaml(sidecar, tmp_path / name / "SKILL.md.skillsign")
    added = tmp_path / "a" / "added"
    match content:
        case "loop":
            added.symlink_to("added")
        case "locked":
            added.mkdir(mode=0)
        case "not-utf8":
            added.write_bytes(b"\xff\xfe\x00")

    try:
        result = runner.invoke(
            cli, ["verify", *_EXPECT, arg], obj={"edges": fake_edges()}
        )
    finally:
        if content == "locked":
            added.chmod(0o700)

    assert result.exit_code == code, result.output
    assert expected in result.output
    assert "b/SKILL.md: VERIFIED" in result.output


def test_unreadable_content_in_an_unsigned_skill_still_stops_the_run(
    runner: CliRunner, tmp_path: Path
) -> None:
    (tmp_path / "SKILL.md").write_bytes(b"# Skill\n")
    (tmp_path / "loop").symlink_to("loop")

    result = runner.invoke(
        cli, ["verify", *_EXPECT, str(tmp_path)], obj={"edges": fake_edges()}
    )

    assert result.exit_code == 10
    assert "cannot search" in result.output
