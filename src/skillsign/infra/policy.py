"""Read a trust policy file, and no more of it than a policy may hold."""

import os
import stat
from pathlib import Path

from skillsign.infra.errors import InfraError


def read_bytes(path: Path, *, limit: int) -> bytes:
    """Return at most one byte more than ``limit`` of a regular file.

    The extra byte lets the caller see that the file is past the limit.

    Raises:
        InfraError: The path is not a regular file or cannot be read.
    """
    try:
        # Non-blocking, so that opening a pipe does not wait for a writer
        descriptor = os.open(path, os.O_RDONLY | os.O_NONBLOCK)
        with os.fdopen(descriptor, "rb") as handle:
            if not stat.S_ISREG(os.fstat(descriptor).st_mode):
                raise InfraError(
                    f"Cannot read policy file {path}: not a regular file", 10
                )
            return handle.read(limit + 1)
    except (OSError, ValueError) as e:
        raise InfraError(f"Cannot read policy file {path}: {e}", 10) from e
