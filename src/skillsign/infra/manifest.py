"""Read a manifest file."""

from pathlib import Path

from skillsign.infra.errors import InfraError


def read_bytes(manifest_path: Path) -> bytes:
    """Return the content of a manifest file.

    Raises:
        InfraError: The manifest is missing or cannot be read.
    """
    try:
        return manifest_path.read_bytes()
    except FileNotFoundError as e:
        raise InfraError(f"Manifest not found: {manifest_path}", 10) from e
    except OSError as e:
        raise InfraError(f"Cannot read manifest: {e}", 10) from e
