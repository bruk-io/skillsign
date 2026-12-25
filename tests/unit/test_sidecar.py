"""Unit tests for sidecar writer and parser (Sections 6.1-6.2)."""

import base64
from collections.abc import Callable
from typing import Any

import pytest
from strictyaml import load

from skillsign.domain.digest import FileEntry
from skillsign.domain.errors import (
    MalformedSidecarError,
    SidecarTooLargeError,
    SkillSignError,
)
from skillsign.domain.sidecar import (
    _literal_block,
    _scalar,
    _validate_base64,
    _validate_digest,
    _validate_pem,
    _validate_rekor_log_id,
    _validate_signer,
    _validate_timestamp,
    parse_sidecar,
    require_writable_skill_version,
)
from tests.adapters import build_yaml as _build_yaml
from tests.unit.material import SHORT_ISSUER_CERT

_FILES = (FileEntry("SKILL.md", "c" * 64, executable=False),)


_SAMPLE_CERT_PEM = (
    "-----BEGIN CERTIFICATE-----\n"
    "MIIBxTCCAWqgAwIBAgIRAK1234567890ABCDEFGHIJKLMN\n"
    "-----END CERTIFICATE-----\n"
)


def _append_scalar(lines: list[str], key: str, value: object) -> None:
    lines.append(_scalar(key, value))


def _append_literal_block(lines: list[str], key: str, pem: str) -> None:
    lines.extend(_literal_block(key, pem))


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

_VALID_CERT = SHORT_ISSUER_CERT
_VALID_SIG = base64.b64encode(b"fakesignature").decode()
_VALID_REKOR_SET = base64.b64encode(b"fakerekorset").decode()
_VALID_HEX64 = "a" * 64
_VALID_DIGEST = f"sha256:{'b' * 64}"
_VALID_TIMESTAMP = "2024-01-15T12:34:56Z"
_VALID_SKILL_ID = "github.com/myorg/myskill"
_VALID_SKILL_VERSION = "1.0.0"
_VALID_SIGNER = "https://github.com/myorg/myskill/.github/workflows/release.yml"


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


def _parse(content: str, parsed: list[str]) -> None:
    """Parse sidecar text, noting in parsed each time YAML is parsed."""

    def parser(text: str, schema: Any) -> Any:
        parsed.append(text)
        return load(text, schema)

    parse_sidecar(content.encode(), "skill.skillsign", parser=parser)


class TestAppendScalar:
    def test_plain_string_value(self) -> None:
        lines: list[str] = []
        _append_scalar(lines, "skill_id", "github.com/org/skill")
        assert lines == ["skill_id: github.com/org/skill"]

    def test_integer_value(self) -> None:
        lines: list[str] = []
        _append_scalar(lines, "version", 1)
        assert lines == ["version: 1"]

    def test_timestamp_value(self) -> None:
        lines: list[str] = []
        _append_scalar(lines, "timestamp", "2025-03-01T14:22:00Z")
        assert lines == ["timestamp: 2025-03-01T14:22:00Z"]

    def test_rejects_newline_injection(self) -> None:
        lines: list[str] = []
        with pytest.raises(SkillSignError, match="newlines"):
            _append_scalar(lines, "signer", "https://good.com\nevil_key: injected")

    def test_rejects_control_characters(self) -> None:
        lines: list[str] = []
        with pytest.raises(SkillSignError, match="control characters"):
            _append_scalar(lines, "signer", "value\x00with\x01nulls")


class TestAppendLiteralBlock:
    def test_single_line_pem(self) -> None:
        lines: list[str] = []
        pem = "-----BEGIN CERTIFICATE-----\nMIIB\n-----END CERTIFICATE-----\n"
        _append_literal_block(lines, "certificate", pem)
        assert lines[0] == "certificate: |"
        assert lines[1] == "  -----BEGIN CERTIFICATE-----"
        assert lines[2] == "  MIIB"
        assert lines[3] == "  -----END CERTIFICATE-----"

    def test_empty_last_line_not_appended(self) -> None:
        """PEM ending with newline: splitlines() drops the trailing empty string."""
        lines: list[str] = []
        pem = "-----BEGIN CERTIFICATE-----\nDATA\n-----END CERTIFICATE-----\n"
        _append_literal_block(lines, "certificate", pem)
        assert not any(line == "  " for line in lines)

    def test_pem_lines_indented_by_two_spaces(self) -> None:
        lines: list[str] = []
        pem = "line1\nline2\n"
        _append_literal_block(lines, "myfield", pem)
        assert lines[1] == "  line1"
        assert lines[2] == "  line2"


class TestBuildYaml:
    def test_field_order_without_chain(self) -> None:
        yaml = _build_yaml(_SAMPLE_SIDECAR)
        lines = yaml.splitlines()
        top_level_keys = [
            line.split(":")[0]
            for line in lines
            if (": " in line or line.endswith(("|", ":"))) and not line.startswith(" ")
        ]
        expected_order = [
            "version",
            "skill_id",
            "skill_version",
            "signer",
            "timestamp",
            "digest",
            "rekor_log_id",
            "rekor_log_index",
            "rekor_timestamp",
            "rekor_set",
            "certificate",
            "signature",
            "files",
        ]
        assert top_level_keys == expected_order

    def test_field_order_with_chain(self) -> None:
        yaml = _build_yaml(_SAMPLE_SIDECAR_WITH_CHAIN)
        lines = yaml.splitlines()
        top_level_keys = [
            line.split(":")[0]
            for line in lines
            if (": " in line or line.endswith(("|", ":"))) and not line.startswith(" ")
        ]
        expected_order = [
            "version",
            "skill_id",
            "skill_version",
            "signer",
            "timestamp",
            "digest",
            "rekor_log_id",
            "rekor_log_index",
            "rekor_timestamp",
            "rekor_set",
            "certificate",
            "certificate_chain",
            "signature",
            "files",
        ]
        assert top_level_keys == expected_order

    def test_certificate_uses_literal_block(self) -> None:
        yaml = _build_yaml(_SAMPLE_SIDECAR)
        assert "certificate: |" in yaml

    def test_certificate_chain_uses_literal_block(self) -> None:
        yaml = _build_yaml(_SAMPLE_SIDECAR_WITH_CHAIN)
        assert "certificate_chain: |" in yaml

    def test_certificate_chain_absent_when_not_in_data(self) -> None:
        yaml = _build_yaml(_SAMPLE_SIDECAR)
        assert "certificate_chain" not in yaml

    def test_signature_is_single_line(self) -> None:
        yaml = _build_yaml(_SAMPLE_SIDECAR)
        sig_line = next(
            line for line in yaml.splitlines() if line.startswith("signature:")
        )
        assert not sig_line.endswith("|")
        assert "MEQCIBn9" in sig_line

    def test_rekor_set_is_single_line(self) -> None:
        yaml = _build_yaml(_SAMPLE_SIDECAR)
        set_line = next(
            line for line in yaml.splitlines() if line.startswith("rekor_set:")
        )
        assert not set_line.endswith("|")
        assert "dGhpcyBpcyBhIGJhc2U2NCBlbmNvZGVkIFNFVA==" in set_line

    def test_yaml_ends_with_newline(self) -> None:
        yaml = _build_yaml(_SAMPLE_SIDECAR)
        assert yaml.endswith("\n")

    def test_pem_content_indented(self) -> None:
        yaml = _build_yaml(_SAMPLE_SIDECAR)
        assert "  -----BEGIN CERTIFICATE-----" in yaml
        assert "  -----END CERTIFICATE-----" in yaml

    def test_certificate_chain_empty_string_not_written(self) -> None:
        """Empty string certificate_chain should be treated as absent."""
        data = {**_SAMPLE_SIDECAR, "certificate_chain": ""}
        yaml = _build_yaml(data)
        assert "certificate_chain" not in yaml

    def test_version_as_integer(self) -> None:
        yaml = _build_yaml(_SAMPLE_SIDECAR)
        assert "version: 2" in yaml


@pytest.mark.parametrize(
    "version", ["1.0 # beta", "1.0: x", "[1]", "{a}", "@x", "'1'", "- 1", "&a", "1:"]
)
def test_version_that_would_not_read_back_is_refused(version: str) -> None:
    with pytest.raises(SkillSignError, match="cannot be written") as exc_info:
        require_writable_skill_version(version)
    assert exc_info.value.exit_code == 10


def test_many_items_are_refused_before_parsing() -> None:
    content = _valid_sidecar_content() + "- x\n" * 100_000
    parsed: list[str] = []
    with pytest.raises(MalformedSidecarError):
        _parse(content, parsed)
    assert parsed == []


def test_too_many_files_are_refused_before_parsing() -> None:
    files = [FileEntry(f"{n:04}", "c" * 64, executable=False) for n in range(1001)]
    content = _build_yaml({**_valid_data(), "files": files})
    parsed: list[str] = []
    with pytest.raises(SidecarTooLargeError, match="1000 files"):
        _parse(content, parsed)
    assert parsed == []


@pytest.mark.parametrize(
    ("old", "new"),
    [
        # One line to a split on newlines, many lines to YAML
        ('path: "SKILL.md"', 'path: "a"' + "\r  - x" * 2000 + '\r  - "x"'),
        ('path: "SKILL.md"', 'path: "a"' + "\x85  - x" * 2000 + '\x85  - "x"'),
        ('path: "SKILL.md"', 'path: "a"' + "\u2028  - x" * 2000),
        (f"signer: {_VALID_SIGNER}", "signer: a" + "\rx: y" * 2000),
        ("-----END CERTIFICATE-----\n", "-----END CERTIFICATE-----\r  x: y\n"),
    ],
    ids=["path-cr", "path-nel", "path-ls", "scalar-cr", "pem-cr"],
)
def test_hidden_line_breaks_are_refused_before_parsing(old: str, new: str) -> None:
    content = _valid_sidecar_content()
    assert old in content
    content = content.replace(old, new, 1)
    parsed: list[str] = []
    with pytest.raises(MalformedSidecarError):
        _parse(content, parsed)
    assert parsed == []


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ('path: "SKILL.md"', 'path: "a", "b": "c"'),
        ('path: "SKILL.md"', 'path: "a" - "b"'),
        ('path: "SKILL.md"', 'path: "SKILL.md\\"'),
        ("files:\n", "files:\n" + f"    sha256: {'c' * 64}\n" * 3000),
        ("files:\n", "files:\n" + "    executable: true\n" * 3000),
    ],
    ids=["two-strings", "trailing-text", "unclosed", "many-sha256", "many-executable"],
)
def test_file_lines_out_of_shape_are_refused_before_parsing(old: str, new: str) -> None:
    content = _valid_sidecar_content()
    assert old in content
    content = content.replace(old, new, 1)
    parsed: list[str] = []
    with pytest.raises(MalformedSidecarError):
        _parse(content, parsed)
    assert parsed == []


def test_honest_sidecar_is_parsed_once() -> None:
    parsed: list[str] = []
    _parse(_valid_sidecar_content(), parsed)
    assert len(parsed) == 1


class TestValidateSigner:
    def test_valid(self) -> None:
        _validate_signer("https://github.com/org/repo/.github/workflows/ci.yml")

    def test_valid_minimal_path(self) -> None:
        _validate_signer("https://github.com/org/repo")

    def test_rejects_http(self) -> None:
        with pytest.raises(SkillSignError, match="MALFORMED_SIDECAR.*github.com"):
            _validate_signer("http://github.com/org/repo")

    def test_rejects_non_github(self) -> None:
        with pytest.raises(SkillSignError, match="MALFORMED_SIDECAR.*github.com"):
            _validate_signer("https://gitlab.com/org/repo")

    def test_rejects_query_params(self) -> None:
        with pytest.raises(SkillSignError, match="MALFORMED_SIDECAR.*query"):
            _validate_signer("https://github.com/org/repo?ref=main")

    def test_rejects_fragment(self) -> None:
        with pytest.raises(SkillSignError, match="MALFORMED_SIDECAR.*fragment"):
            _validate_signer("https://github.com/org/repo#section")

    def test_rejects_userinfo(self) -> None:
        with pytest.raises(SkillSignError, match="MALFORMED_SIDECAR.*userinfo"):
            _validate_signer("https://user@github.com/org/repo")

    def test_rejects_port(self) -> None:
        with pytest.raises(SkillSignError, match="MALFORMED_SIDECAR.*port"):
            _validate_signer("https://github.com:443/org/repo")

    @pytest.mark.parametrize("port", ["abc", "99999"])
    def test_rejects_unreadable_port(self, port: str) -> None:
        with pytest.raises(SkillSignError, match="MALFORMED_SIDECAR.*invalid"):
            _validate_signer(f"https://github.com:{port}/org/repo")

    def test_rejects_too_long(self) -> None:
        long_path = "a" * 2030
        with pytest.raises(SkillSignError, match="MALFORMED_SIDECAR.*2048"):
            _validate_signer(f"https://github.com/{long_path}")

    def test_rejects_ftp_scheme(self) -> None:
        with pytest.raises(SkillSignError, match="MALFORMED_SIDECAR.*github.com"):
            _validate_signer("ftp://github.com/org/repo")


class TestValidateTimestamp:
    def test_valid_basic(self) -> None:
        _validate_timestamp("2024-01-15T12:34:56Z")

    def test_valid_fractional(self) -> None:
        _validate_timestamp("2024-01-15T12:34:56.123Z")
        _validate_timestamp("2024-01-15T12:34:56.123456Z")

    def test_rejects_no_z(self) -> None:
        with pytest.raises(SkillSignError, match="MALFORMED_SIDECAR.*timestamp"):
            _validate_timestamp("2024-01-15T12:34:56")

    def test_rejects_offset(self) -> None:
        with pytest.raises(SkillSignError, match="MALFORMED_SIDECAR.*timestamp"):
            _validate_timestamp("2024-01-15T12:34:56+00:00")

    def test_rejects_date_only(self) -> None:
        with pytest.raises(SkillSignError, match="MALFORMED_SIDECAR.*timestamp"):
            _validate_timestamp("2024-01-15")

    def test_rejects_empty(self) -> None:
        with pytest.raises(SkillSignError, match="MALFORMED_SIDECAR.*timestamp"):
            _validate_timestamp("")

    def test_rejects_impossible_month(self) -> None:
        with pytest.raises(SkillSignError, match="MALFORMED_SIDECAR.*timestamp"):
            _validate_timestamp("2024-13-15T12:34:56Z")

    def test_rejects_impossible_day(self) -> None:
        with pytest.raises(SkillSignError, match="MALFORMED_SIDECAR.*timestamp"):
            _validate_timestamp("2024-02-30T12:34:56Z")

    def test_rejects_impossible_hour(self) -> None:
        with pytest.raises(SkillSignError, match="MALFORMED_SIDECAR.*timestamp"):
            _validate_timestamp("2024-01-15T25:00:00Z")


@pytest.mark.parametrize(
    ("validate", "value"),
    [
        (_validate_digest, f"sha256:{'a' * 64}\n"),
        (_validate_rekor_log_id, "a" * 64 + "\n"),
        (_validate_timestamp, "2024-01-15T12:34:56Z\n"),
    ],
)
def test_trailing_newline_is_refused(
    validate: Callable[[str], None], value: str
) -> None:
    with pytest.raises(MalformedSidecarError):
        validate(value)


class TestValidateDigest:
    def test_valid(self) -> None:
        _validate_digest(f"sha256:{'a' * 64}")

    def test_rejects_missing_prefix(self) -> None:
        with pytest.raises(SkillSignError, match="MALFORMED_SIDECAR.*digest"):
            _validate_digest("a" * 64)

    def test_rejects_uppercase_hex(self) -> None:
        with pytest.raises(SkillSignError, match="MALFORMED_SIDECAR.*digest"):
            _validate_digest(f"sha256:{'A' * 64}")

    def test_rejects_short_hex(self) -> None:
        with pytest.raises(SkillSignError, match="MALFORMED_SIDECAR.*digest"):
            _validate_digest(f"sha256:{'a' * 63}")

    def test_rejects_long_hex(self) -> None:
        with pytest.raises(SkillSignError, match="MALFORMED_SIDECAR.*digest"):
            _validate_digest(f"sha256:{'a' * 65}")

    def test_rejects_wrong_algo(self) -> None:
        with pytest.raises(SkillSignError, match="MALFORMED_SIDECAR.*digest"):
            _validate_digest(f"sha512:{'a' * 64}")


class TestValidateRekorLogId:
    def test_valid(self) -> None:
        _validate_rekor_log_id("a" * 64)

    def test_valid_mixed_hex(self) -> None:
        _validate_rekor_log_id("0123456789abcdef" * 4)

    def test_rejects_uppercase(self) -> None:
        with pytest.raises(SkillSignError, match="MALFORMED_SIDECAR.*rekor_log_id"):
            _validate_rekor_log_id("A" * 64)

    def test_rejects_too_short(self) -> None:
        with pytest.raises(SkillSignError, match="MALFORMED_SIDECAR.*rekor_log_id"):
            _validate_rekor_log_id("a" * 63)

    def test_rejects_too_long(self) -> None:
        with pytest.raises(SkillSignError, match="MALFORMED_SIDECAR.*rekor_log_id"):
            _validate_rekor_log_id("a" * 65)

    def test_rejects_non_hex(self) -> None:
        with pytest.raises(SkillSignError, match="MALFORMED_SIDECAR.*rekor_log_id"):
            _validate_rekor_log_id("g" * 64)


class TestValidateBase64:
    def test_valid(self) -> None:
        _validate_base64(base64.b64encode(b"hello").decode(), "test_field")

    def test_valid_padded(self) -> None:
        _validate_base64(base64.b64encode(b"hi").decode(), "test_field")

    def test_rejects_empty_string(self) -> None:
        with pytest.raises(SkillSignError, match="MALFORMED_SIDECAR.*test_field"):
            _validate_base64("", "test_field")

    def test_rejects_invalid_chars(self) -> None:
        with pytest.raises(SkillSignError, match="MALFORMED_SIDECAR.*test_field"):
            _validate_base64("not valid base64!!!", "test_field")

    def test_field_name_in_error(self) -> None:
        with pytest.raises(SkillSignError, match="my_field"):
            _validate_base64("", "my_field")


class TestValidatePem:
    def test_valid(self) -> None:
        pem = "-----BEGIN CERTIFICATE-----\nMIIBtest\n-----END CERTIFICATE-----\n"
        _validate_pem(pem, "certificate")

    def test_rejects_missing_header(self) -> None:
        pem = "MIIBtest\n-----END CERTIFICATE-----\n"
        with pytest.raises(
            SkillSignError, match="MALFORMED_SIDECAR.*certificate.*header"
        ):
            _validate_pem(pem, "certificate")

    def test_rejects_missing_footer(self) -> None:
        pem = "-----BEGIN CERTIFICATE-----\nMIIBtest\n"
        with pytest.raises(
            SkillSignError, match="MALFORMED_SIDECAR.*certificate.*footer"
        ):
            _validate_pem(pem, "certificate")

    def test_rejects_empty(self) -> None:
        with pytest.raises(SkillSignError, match="MALFORMED_SIDECAR.*certificate"):
            _validate_pem("", "certificate")

    def test_field_name_in_error(self) -> None:
        with pytest.raises(SkillSignError, match="certificate_chain"):
            _validate_pem("", "certificate_chain")
