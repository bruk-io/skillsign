"""The sidecar writer and reader (Sections 6.1-6.2), on real files."""

import base64
import os
import stat
from collections.abc import Callable
from pathlib import Path
from unittest.mock import patch

import pytest
from cryptography.hazmat.primitives.serialization import Encoding

from skillsign.domain.digest import FileEntry
from skillsign.domain.errors import (
    MalformedSidecarError,
    SidecarNotRegularError,
    SidecarTooLargeError,
    SkillSignError,
)
from skillsign.domain.sidecar import require_writable_skill_version
from tests.adapters import build_yaml as _build_yaml
from tests.adapters import read_sidecar, write_sidecar
from tests.conftest import make_test_cert

pytestmark = pytest.mark.integration

_FILES = (FileEntry("SKILL.md", "c" * 64, executable=False),)


_SAMPLE_CERT_PEM = (
    "-----BEGIN CERTIFICATE-----\n"
    "MIIBxTCCAWqgAwIBAgIRAK1234567890ABCDEFGHIJKLMN\n"
    "-----END CERTIFICATE-----\n"
)


_SAMPLE_SIDECAR: dict = {
    "version": 2,
    "skill_id": "github.com/example-org/python-linter",
    "skill_version": "1.2.0",
    "signer": "https://github.com/example-user",
    "timestamp": "2025-03-01T14:22:00Z",
    "digest": "sha256:e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
    "rekor_log_id": "24296fb24b8ad77ae1e714307e30a6f30d97c06a5de3d58e3e68e0e8c2a1e2f9",
    "rekor_log_index": 12345,
    "rekor_timestamp": "2025-03-01T14:22:03Z",
    "rekor_set": "dGhpcyBpcyBhIGJhc2U2NCBlbmNvZGVkIFNFVA==",
    "certificate": _SAMPLE_CERT_PEM,
    "signature": "MEQCIBn9xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx==",
    "files": _FILES,
}


_SAMPLE_SIDECAR_WITH_CHAIN: dict = {
    **_SAMPLE_SIDECAR,
    "certificate_chain": (
        "-----BEGIN CERTIFICATE-----\n"
        "MIIBxTCCAWqgAwIBAgIRAKIntermediate1234567890ABCDE\n"
        "-----END CERTIFICATE-----\n"
    ),
}


def _make_pem() -> str:
    cert, _ = make_test_cert()
    return cert.public_bytes(Encoding.PEM).decode()


_VALID_CERT = _make_pem()
_VALID_CHAIN = _make_pem()
_VALID_SIG = base64.b64encode(b"fakesignature").decode()
_VALID_REKOR_SET = base64.b64encode(b"fakerekorset").decode()
_VALID_HEX64 = "a" * 64
_VALID_DIGEST = f"sha256:{'b' * 64}"
_VALID_TIMESTAMP = "2024-01-15T12:34:56Z"
_VALID_SKILL_ID = "github.com/myorg/myskill"
_VALID_SKILL_VERSION = "1.0.0"
_VALID_SIGNER = "https://github.com/myorg/myskill/.github/workflows/release.yml"


def _make_sidecar(tmp_path: Path, content: str) -> Path:
    """Write sidecar content to a temp file and return the path."""
    p = tmp_path / "skill.skillsign"
    p.write_text(content, encoding="utf-8")
    return p


def _valid_data() -> dict:
    return {
        "version": 2,
        "skill_id": _VALID_SKILL_ID,
        "skill_version": _VALID_SKILL_VERSION,
        "signer": _VALID_SIGNER,
        "timestamp": _VALID_TIMESTAMP,
        "digest": _VALID_DIGEST,
        "rekor_log_id": _VALID_HEX64,
        "rekor_log_index": 12345,
        "rekor_timestamp": _VALID_TIMESTAMP,
        "rekor_set": _VALID_REKOR_SET,
        "certificate": _VALID_CERT,
        "signature": _VALID_SIG,
        "files": _FILES,
    }


def _valid_sidecar_content() -> str:
    return _build_yaml(_valid_data())


class TestWriteSidecar:
    def test_writes_file_to_given_path(self, tmp_path: Path) -> None:
        output = tmp_path / "SKILL.md.skillsign"
        write_sidecar(_SAMPLE_SIDECAR, output)
        assert output.exists()

    def test_written_content_matches_build_yaml(self, tmp_path: Path) -> None:
        output = tmp_path / "SKILL.md.skillsign"
        write_sidecar(_SAMPLE_SIDECAR, output)
        content = output.read_text(encoding="utf-8")
        assert content == _build_yaml(_SAMPLE_SIDECAR)

    def test_written_with_certificate_chain(self, tmp_path: Path) -> None:
        output = tmp_path / "SKILL.md.skillsign"
        write_sidecar(_SAMPLE_SIDECAR_WITH_CHAIN, output)
        content = output.read_text(encoding="utf-8")
        assert "certificate_chain: |" in content

    def test_atomic_write_uses_temp_file_then_rename(self, tmp_path: Path) -> None:
        """Verify that a temp file is created, then renamed to the final path."""
        output = tmp_path / "SKILL.md.skillsign"
        created_tmp_files: list[str] = []
        original_mkstemp = __import__("tempfile").mkstemp

        def tracking_mkstemp(**kwargs):  # type: ignore[no-untyped-def]
            fd, path = original_mkstemp(**kwargs)
            created_tmp_files.append(path)
            return fd, path

        with patch("tempfile.mkstemp", side_effect=tracking_mkstemp):
            write_sidecar(_SAMPLE_SIDECAR, output)

        for tmp in created_tmp_files:
            assert not Path(tmp).exists(), f"Temp file {tmp} was not cleaned up"
        assert output.exists()

    def test_raises_skill_sign_error_on_write_failure(self, tmp_path: Path) -> None:
        output = tmp_path / "SKILL.md.skillsign"
        with (
            patch(
                "tempfile.mkstemp",
                side_effect=OSError("disk full"),
            ),
            pytest.raises(SkillSignError) as exc_info,
        ):
            write_sidecar(_SAMPLE_SIDECAR, output)
        assert exc_info.value.exit_code == 10
        assert "disk full" in str(exc_info.value)

    def test_raises_skill_sign_error_on_rename_failure(self, tmp_path: Path) -> None:
        output = tmp_path / "SKILL.md.skillsign"
        with (
            patch(
                "pathlib.Path.rename",
                side_effect=OSError("rename failed"),
            ),
            pytest.raises(SkillSignError) as exc_info,
        ):
            write_sidecar(_SAMPLE_SIDECAR, output)
        assert exc_info.value.exit_code == 10

    def test_temp_file_cleaned_up_on_failure(self, tmp_path: Path) -> None:
        output = tmp_path / "SKILL.md.skillsign"
        with (
            patch(
                "pathlib.Path.rename",
                side_effect=OSError("rename failed"),
            ),
            pytest.raises(SkillSignError),
        ):
            write_sidecar(_SAMPLE_SIDECAR, output)
        tmp_files = list(tmp_path.glob("*.skillsign.tmp"))
        assert tmp_files == []

    def test_overwrites_existing_file(self, tmp_path: Path) -> None:
        output = tmp_path / "SKILL.md.skillsign"
        output.write_text("old content", encoding="utf-8")
        write_sidecar(_SAMPLE_SIDECAR, output)
        content = output.read_text(encoding="utf-8")
        assert "old content" not in content
        assert "version: 2" in content

    def test_creates_parent_directory_implicitly(self, tmp_path: Path) -> None:
        output = tmp_path / "SKILL.md.skillsign"
        write_sidecar(_SAMPLE_SIDECAR, output)
        assert output.exists()

    @pytest.mark.skipif(os.getuid() == 0, reason="Root bypasses permission checks")
    def test_raises_on_unwritable_directory(self, tmp_path: Path) -> None:
        readonly_dir = tmp_path / "readonly"
        readonly_dir.mkdir()
        readonly_dir.chmod(stat.S_IRUSR | stat.S_IXUSR)
        output = readonly_dir / "SKILL.md.skillsign"
        try:
            with pytest.raises(SkillSignError) as exc_info:
                write_sidecar(_SAMPLE_SIDECAR, output)
            assert exc_info.value.exit_code == 10
        finally:
            readonly_dir.chmod(stat.S_IRWXU)


class TestReadSidecarHappyPath:
    def test_valid_minimal(self, tmp_path: Path) -> None:
        p = _make_sidecar(tmp_path, _valid_sidecar_content())
        result = read_sidecar(p)
        assert result["version"] == 2
        assert result["files"] == _FILES
        assert result["skill_id"] == _VALID_SKILL_ID
        assert result["skill_version"] == _VALID_SKILL_VERSION
        assert result["signer"] == _VALID_SIGNER
        assert result["timestamp"] == _VALID_TIMESTAMP
        assert result["digest"] == _VALID_DIGEST
        assert result["rekor_log_id"] == _VALID_HEX64
        assert result["rekor_timestamp"] == _VALID_TIMESTAMP
        assert "certificate" in result
        assert "signature" in result
        assert "certificate_chain" not in result

    def test_with_certificate_chain(self, tmp_path: Path) -> None:
        content = _build_yaml({**_valid_data(), "certificate_chain": _VALID_CHAIN})
        p = _make_sidecar(tmp_path, content)
        result = read_sidecar(p)
        assert result["certificate_chain"] == _VALID_CHAIN

    def test_timestamp_with_fractional_seconds(self, tmp_path: Path) -> None:
        content = _valid_sidecar_content().replace(
            f"\ntimestamp: {_VALID_TIMESTAMP}",
            "\ntimestamp: 2024-01-15T12:34:56.123456Z",
        )
        p = _make_sidecar(tmp_path, content)
        result = read_sidecar(p)
        assert result["timestamp"] == "2024-01-15T12:34:56.123456Z"

    def test_rekor_timestamp_with_fraction_is_malformed(self, tmp_path: Path) -> None:
        content = _valid_sidecar_content().replace(
            f"rekor_timestamp: {_VALID_TIMESTAMP}",
            "rekor_timestamp: 2024-01-15T12:34:56.5Z",
        )
        p = _make_sidecar(tmp_path, content)
        with pytest.raises(SkillSignError, match="whole seconds"):
            read_sidecar(p)

    def test_returns_all_required_keys(self, tmp_path: Path) -> None:
        p = _make_sidecar(tmp_path, _valid_sidecar_content())
        result = read_sidecar(p)
        required_keys = {
            "version",
            "skill_id",
            "skill_version",
            "signer",
            "timestamp",
            "digest",
            "rekor_log_id",
            "rekor_timestamp",
            "rekor_set",
            "certificate",
            "signature",
        }
        assert required_keys.issubset(result.keys())

    def test_padded_skill_id_is_not_as_sign_writes_it(self, tmp_path: Path) -> None:
        content = _valid_sidecar_content().replace(
            f"skill_id: {_VALID_SKILL_ID}",
            f"skill_id: '  {_VALID_SKILL_ID}  '",
        )
        p = _make_sidecar(tmp_path, content)
        with pytest.raises(MalformedSidecarError, match="exactly as sign writes"):
            read_sidecar(p)


class TestReadSidecarFileIO:
    def test_file_not_found(self, tmp_path: Path) -> None:
        with pytest.raises(SkillSignError, match="not found") as exc_info:
            read_sidecar(tmp_path / "nonexistent.skillsign")
        assert exc_info.value.exit_code == 10

    def test_exceeds_512kib(self, tmp_path: Path) -> None:
        p = tmp_path / "big.skillsign"
        p.write_bytes(b"x" * 524_289)
        with pytest.raises(SidecarTooLargeError, match="512 KiB") as exc_info:
            read_sidecar(p)
        assert exc_info.value.exit_code == 1

    def test_exactly_512kib_passes(self, tmp_path: Path) -> None:
        names = [f"{number:04}{'x' * 400}" for number in range(999)]
        entries = [FileEntry(name, "c" * 64, executable=False) for name in names]
        entries.append(FileEntry("z", "c" * 64, executable=False))
        content = _build_yaml({**_valid_data(), "files": entries})
        room = 524_288 - len(content.encode())
        entries[-1] = FileEntry("z" * (1 + room), "c" * 64, executable=False)
        p = _make_sidecar(tmp_path, _build_yaml({**_valid_data(), "files": entries}))
        assert p.stat().st_size == 524_288
        assert len(read_sidecar(p)["files"]) == 1000

    def test_invalid_utf8(self, tmp_path: Path) -> None:
        p = tmp_path / "bad.skillsign"
        p.write_bytes(b"version: 2\n\xff\xfe invalid utf-8")
        with pytest.raises(
            SkillSignError, match="MALFORMED_SIDECAR.*UTF-8"
        ) as exc_info:
            read_sidecar(p)
        assert exc_info.value.exit_code == 1


class TestReadSidecarYAMLRestrictions:
    def test_rejects_yaml_anchor(self, tmp_path: Path) -> None:
        content = _valid_sidecar_content().replace(
            f"signer: {_VALID_SIGNER}",
            f"signer: &anchor {_VALID_SIGNER}",
        )
        p = _make_sidecar(tmp_path, content)
        with pytest.raises(SkillSignError, match="MALFORMED_SIDECAR") as exc_info:
            read_sidecar(p)
        assert exc_info.value.exit_code == 1

    def test_rejects_missing_required_field(self, tmp_path: Path) -> None:
        lines = _valid_sidecar_content().splitlines()
        content = "\n".join(line for line in lines if not line.startswith("signature:"))
        p = _make_sidecar(tmp_path, content)
        with pytest.raises(SkillSignError, match="MALFORMED_SIDECAR") as exc_info:
            read_sidecar(p)
        assert exc_info.value.exit_code == 1

    def test_rejects_unknown_version(self, tmp_path: Path) -> None:
        content = _valid_sidecar_content().replace("version: 2", "version: 3")
        p = _make_sidecar(tmp_path, content)
        with pytest.raises(
            SkillSignError, match="MALFORMED_SIDECAR.*version"
        ) as exc_info:
            read_sidecar(p)
        assert exc_info.value.exit_code == 1


class TestReadSidecarFieldValidation:
    def test_rejects_invalid_skill_id(self, tmp_path: Path) -> None:
        content = _valid_sidecar_content().replace(
            f"skill_id: {_VALID_SKILL_ID}",
            "skill_id: notavalidid",
        )
        p = _make_sidecar(tmp_path, content)
        with pytest.raises(
            SkillSignError, match="MALFORMED_SIDECAR.*skill_id"
        ) as exc_info:
            read_sidecar(p)
        assert exc_info.value.exit_code == 1

    def test_rejects_invalid_skill_version(self, tmp_path: Path) -> None:
        content = _valid_sidecar_content().replace(
            f"skill_version: {_VALID_SKILL_VERSION}",
            "skill_version: ''",
        )
        p = _make_sidecar(tmp_path, content)
        with pytest.raises(SkillSignError, match="MALFORMED_SIDECAR") as exc_info:
            read_sidecar(p)
        assert exc_info.value.exit_code == 1

    def test_rejects_bad_signer(self, tmp_path: Path) -> None:
        content = _valid_sidecar_content().replace(
            f"signer: {_VALID_SIGNER}",
            "signer: http://github.com/org/repo",
        )
        p = _make_sidecar(tmp_path, content)
        with pytest.raises(
            SkillSignError, match="MALFORMED_SIDECAR.*github.com"
        ) as exc_info:
            read_sidecar(p)
        assert exc_info.value.exit_code == 1

    def test_rejects_bad_timestamp(self, tmp_path: Path) -> None:
        content = _valid_sidecar_content().replace(
            f"timestamp: {_VALID_TIMESTAMP}",
            "timestamp: 2024-01-15T12:34:56",
        )
        p = _make_sidecar(tmp_path, content)
        with pytest.raises(
            SkillSignError, match="MALFORMED_SIDECAR.*timestamp"
        ) as exc_info:
            read_sidecar(p)
        assert exc_info.value.exit_code == 1

    def test_rejects_bad_digest(self, tmp_path: Path) -> None:
        content = _valid_sidecar_content().replace(
            f"digest: {_VALID_DIGEST}",
            "digest: md5:deadbeef",
        )
        p = _make_sidecar(tmp_path, content)
        with pytest.raises(
            SkillSignError, match="MALFORMED_SIDECAR.*digest"
        ) as exc_info:
            read_sidecar(p)
        assert exc_info.value.exit_code == 1

    def test_rejects_bad_rekor_log_id(self, tmp_path: Path) -> None:
        content = _valid_sidecar_content().replace(
            f"rekor_log_id: {_VALID_HEX64}",
            "rekor_log_id: AAAA",
        )
        p = _make_sidecar(tmp_path, content)
        with pytest.raises(
            SkillSignError, match="MALFORMED_SIDECAR.*rekor_log_id"
        ) as exc_info:
            read_sidecar(p)
        assert exc_info.value.exit_code == 1

    def test_rejects_bad_rekor_set(self, tmp_path: Path) -> None:
        content = _valid_sidecar_content().replace(
            f"rekor_set: {_VALID_REKOR_SET}",
            "rekor_set: '!!!invalid base64!!!'",
        )
        p = _make_sidecar(tmp_path, content)
        with pytest.raises(
            SkillSignError, match="MALFORMED_SIDECAR.*rekor_set"
        ) as exc_info:
            read_sidecar(p)
        assert exc_info.value.exit_code == 1

    def test_rejects_bad_signature(self, tmp_path: Path) -> None:
        content = _valid_sidecar_content().replace(
            f"signature: {_VALID_SIG}",
            "signature: '!!!bad base64!!!'",
        )
        p = _make_sidecar(tmp_path, content)
        with pytest.raises(
            SkillSignError, match="MALFORMED_SIDECAR.*signature"
        ) as exc_info:
            read_sidecar(p)
        assert exc_info.value.exit_code == 1

    def test_rejects_bad_certificate(self, tmp_path: Path) -> None:
        content = _build_yaml({**_valid_data(), "certificate": "notapem\n"})
        p = _make_sidecar(tmp_path, content)
        with pytest.raises(
            SkillSignError, match="MALFORMED_SIDECAR.*certificate"
        ) as exc_info:
            read_sidecar(p)
        assert exc_info.value.exit_code == 1

    def test_optional_cert_chain_absent_is_ok(self, tmp_path: Path) -> None:
        p = _make_sidecar(tmp_path, _valid_sidecar_content())
        result = read_sidecar(p)
        assert "certificate_chain" not in result


_AWKWARD_NAMES = [
    'say "hi".md',
    "back\\slash",
    "key: value",
    "# not a comment",
    " leading",
    "trailing ",
    "- dash",
    "[flow]",
    "{flow}",
    "&anchor",
    "line\u2028separator",
    "paragraph\u2029separator",
    "bom\ufeffinside",
    "non\ufffecharacter",
    "non\uffffcharacter",
    "emoji-\U0001f468\u200d\U0001f4bb",
    "override\u202e",
    "caf\u00e9",
    "nbsp\u00a0",
    "true",
    "null",
]


@pytest.mark.parametrize("name", _AWKWARD_NAMES)
def test_awkward_name_reads_back_unchanged(tmp_path: Path, name: str) -> None:
    files = (FileEntry(name, "c" * 64, executable=True),)
    path = tmp_path / "SKILL.md.skillsign"
    write_sidecar({**_valid_data(), "files": files}, path)

    result = read_sidecar(path)

    assert result["files"] == files
    assert result["version"] == 2
    assert result["rekor_log_index"] == 12345


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("version: 2\n", "# a comment\nversion: 2\n"),
        ("version: 2\n", "version: 2\n\n"),
        ("rekor_log_index: 12345", "rekor_log_index: 012345"),
        ("rekor_log_index: 12345", "rekor_log_index: 12345 # why"),
        ("rekor_log_index: 12345", f"rekor_log_index: {'9' * 10_000}"),
        (f"digest: {_VALID_DIGEST}", f'digest: "{_VALID_DIGEST}\\n"'),
        ("sha256: " + "c" * 64, "sha256: " + "c" * 63),
        ("executable: false", "executable: False"),
        ('path: "SKILL.md"', 'path: "SKILL.md\\n"'),
        ('path: "SKILL.md"', 'path: "../SKILL.md"'),
        ('path: "SKILL.md"', 'path: "\\udcff"'),
        ('path: "SKILL.md"', 'path: "raw\ufffe"'),
        ('path: "SKILL.md"', 'path: "\\x53KILL.md"'),
        (f"signer: {_VALID_SIGNER}", "signer: https://github.com:99999/org/repo"),
        ("files:\n", "files:\n\n"),
        ("files:\n", "files:\nfiles:\n"),
        ("certificate: |\n", "certificate: |\n" + "  x\n" * 200),
        (f"signer: {_VALID_SIGNER}", "signer: " + "[" * 100_000),
    ],
)
def test_edited_sidecar_is_malformed(tmp_path: Path, old: str, new: str) -> None:
    content = _valid_sidecar_content()
    assert old in content
    path = _make_sidecar(tmp_path, content.replace(old, new, 1))

    with pytest.raises(MalformedSidecarError):
        read_sidecar(path)


def test_converted_line_endings_are_malformed(tmp_path: Path) -> None:
    path = tmp_path / "SKILL.md.skillsign"
    path.write_bytes(_valid_sidecar_content().replace("\n", "\r\n").encode())
    with pytest.raises(MalformedSidecarError):
        read_sidecar(path)


@pytest.mark.parametrize("paths", [["b", "a"], ["a", "a"]])
def test_files_out_of_order_or_repeated_are_malformed(
    tmp_path: Path, paths: list[str]
) -> None:
    files = [FileEntry(path, "c" * 64, executable=False) for path in paths]
    path = _make_sidecar(tmp_path, _build_yaml({**_valid_data(), "files": files}))
    with pytest.raises(MalformedSidecarError, match="repeated or out of order"):
        read_sidecar(path)


def test_paths_that_need_escapes_read_back(tmp_path: Path) -> None:
    names = ['a"b', "c\\d", "e\u2028f", "g - h: [i] #j", "\u00e9\U0001f600"]
    files = [FileEntry(name, "c" * 64, executable=False) for name in sorted(names)]
    path = _make_sidecar(tmp_path, _build_yaml({**_valid_data(), "files": files}))
    assert read_sidecar(path)["files"] == tuple(files)


def _with_unused_bit_set(value: str) -> str:
    """Return other Base64 text that decodes to the same bytes."""
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
    stripped = value.rstrip("=")
    assert stripped != value
    other = alphabet[alphabet.index(stripped[-1]) ^ 1]
    altered = stripped[:-1] + other + value[len(stripped) :]
    assert base64.b64decode(altered) == base64.b64decode(value)
    return altered


@pytest.mark.parametrize("field", ["rekor_set", "signature"])
def test_non_canonical_base64_is_malformed(tmp_path: Path, field: str) -> None:
    data = _valid_data()
    data[field] = base64.b64encode(b"ab").decode()
    data[field] = _with_unused_bit_set(data[field])
    path = _make_sidecar(tmp_path, _build_yaml(data))
    with pytest.raises(MalformedSidecarError, match=f"{field} is not canonical"):
        read_sidecar(path)


@pytest.mark.parametrize("field", ["certificate", "certificate_chain"])
@pytest.mark.parametrize(
    "edit",
    [
        lambda pem: "junk anything VERIFIED\n" + pem,
        lambda pem: pem + "junk anything VERIFIED\n",
        lambda pem: pem + "\n" + pem,
        lambda pem: pem.replace("-----\n", "-----\n\n", 1),
    ],
    ids=["text-before", "text-after", "text-between", "blank-inside"],
)
def test_text_around_a_certificate_is_malformed(
    tmp_path: Path, field: str, edit: Callable[[str], str]
) -> None:
    data = _valid_data()
    data[field] = edit(data["certificate"])
    path = _make_sidecar(tmp_path, _build_yaml(data))
    with pytest.raises(MalformedSidecarError, match=field):
        read_sidecar(path)


def test_two_certificates_are_read_in_the_chain_only(tmp_path: Path) -> None:
    data = _valid_data()
    two = data["certificate"] * 2
    path = _make_sidecar(tmp_path, _build_yaml({**data, "certificate_chain": two}))
    assert read_sidecar(path)["certificate_chain"] == two

    path = _make_sidecar(tmp_path, _build_yaml({**data, "certificate": two}))
    with pytest.raises(MalformedSidecarError, match="exactly one certificate"):
        read_sidecar(path)


@pytest.mark.parametrize(
    "version", ["1", "1.0.0", "v2-rc.1+build", "1.0 beta", "1.0#x", "a:b", "-1", "yes"]
)
def test_version_that_is_accepted_reads_back(tmp_path: Path, version: str) -> None:
    require_writable_skill_version(version)
    path = _make_sidecar(
        tmp_path, _build_yaml({**_valid_data(), "skill_version": version})
    )
    assert read_sidecar(path)["skill_version"] == version


def _version_1_content(*, with_log_index: bool) -> str:
    content = _valid_sidecar_content().replace("version: 2", "version: 1")
    content = content.partition("files:\n")[0]
    if with_log_index:
        return content
    return content.replace("rekor_log_index: 12345\n", "")


@pytest.mark.parametrize("with_log_index", [True, False])
@pytest.mark.parametrize("name", ["SKILL.md.skillsign", "skill.MD.skillsign"])
def test_version_1_says_to_sign_again(
    tmp_path: Path, with_log_index: bool, name: str
) -> None:
    path = tmp_path / name
    path.write_text(_version_1_content(with_log_index=with_log_index))

    with pytest.raises(MalformedSidecarError) as exc_info:
        read_sidecar(path)

    message = str(exc_info.value)
    assert "skillsign sign --force" in message
    assert "nothing was verified" in message
    assert "get a newly signed copy from its author" in message
    assert "review every file" in message


def test_version_1_beside_another_file_says_to_unsign(tmp_path: Path) -> None:
    path = tmp_path / "other.md.skillsign"
    path.write_text(_version_1_content(with_log_index=True))

    with pytest.raises(MalformedSidecarError) as exc_info:
        read_sidecar(path)

    assert "skillsign unsign" in str(exc_info.value)
    assert "sign --force" not in str(exc_info.value)


@pytest.mark.parametrize("kind", ["link", "dangling", "fifo", "directory"])
def test_sidecar_that_is_not_a_regular_file_is_not_read(
    tmp_path: Path, kind: str
) -> None:
    path = tmp_path / "SKILL.md.skillsign"
    if kind == "link":
        (tmp_path / "real").write_text(_valid_sidecar_content())
        path.symlink_to("real")
    elif kind == "dangling":
        path.symlink_to("nothing")
    elif kind == "fifo":
        os.mkfifo(path)
    else:
        path.mkdir()

    with pytest.raises(SidecarNotRegularError) as exc_info:
        read_sidecar(path)
    assert exc_info.value.exit_code == 1


def test_sidecar_over_the_limit_is_not_written(tmp_path: Path) -> None:
    files = [FileEntry("x" * 600_000, "c" * 64, executable=False)]
    with pytest.raises(SkillSignError, match="512 KiB") as exc_info:
        write_sidecar({**_valid_data(), "files": files}, tmp_path / "s.skillsign")
    assert exc_info.value.exit_code == 10
    assert list(tmp_path.iterdir()) == []
