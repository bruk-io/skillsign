"""Manifest format per Section 7.3 of the SkillSign spec."""

from dataclasses import dataclass

from strictyaml import Map, Str, YAMLError, load

from skillsign.domain.digest import validate_skill_id, validate_skill_version
from skillsign.domain.errors import SkillSignError
from skillsign.domain.text import find_hidden_character, find_multiline_value

_MAX_MANIFEST_SIZE = 65_536  # 64KB
_MANIFEST_SCHEMA = Map({"skill_id": Str(), "skill_version": Str()})


@dataclass(frozen=True)
class Manifest:
    """What skillsign.yaml says about a skill."""

    skill_id: str
    skill_version: str


def parse_manifest(raw: bytes) -> Manifest:
    """Validate the bytes of skillsign.yaml, returning its Manifest.

    Parse with YAML 1.2 semantics and Section 6.1 restrictions:
    no duplicate keys, no anchors/aliases, no tags, no multi-document streams,
    every key and value on one line, max 64KB file size. Validate skill_id and
    skill_version per spec.

    Raises:
        SkillSignError: The manifest is invalid.
    """
    # Size check
    if len(raw) > _MAX_MANIFEST_SIZE:
        raise SkillSignError(
            f"Manifest exceeds 64KB size limit ({len(raw)} bytes)", exit_code=10
        )

    # Decode as UTF-8
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as e:
        raise SkillSignError(
            f"Manifest contains invalid UTF-8: {e}", exit_code=10
        ) from e

    # Before parsing: a line that reads as a comment could set the skill_id
    if hidden := find_hidden_character(text):
        raise SkillSignError(f"Invalid manifest: {hidden}", exit_code=10)

    # Parse with strictyaml (enforces YAML 1.2, rejects duplicates,
    # anchors, aliases, tags, and multi-document streams)
    try:
        parsed = load(text, _MANIFEST_SCHEMA)
    except YAMLError as e:
        raise SkillSignError(f"Invalid manifest YAML: {e}", exit_code=10) from e
    if line := find_multiline_value(text):
        raise SkillSignError(
            f"Invalid manifest: a value that starts on line {line} does not end on it. "
            "It would take in the lines below it",
            exit_code=10,
        )

    data = parsed.data
    skill_id = validate_skill_id(data["skill_id"])
    skill_version = validate_skill_version(data["skill_version"])

    return Manifest(skill_id, skill_version)
