"""Read, write and remove sidecar files."""

import contextlib
import errno
import os
import stat
import tempfile
from collections.abc import Callable
from pathlib import Path

from skillsign.infra.errors import InfraError, SidecarNotRegular, SidecarTooLarge

_OPEN_FLAGS = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK


def read_bytes(path: Path, *, limit: int, escape: Callable[[str], str]) -> bytes:
    """Return the content of a regular file of at most ``limit`` bytes.

    Nothing is read from a link or a special file, and nothing blocks on one.
    ``escape`` makes a path safe to print.

    Raises:
        SidecarNotRegular: The path is not a regular file.
        SidecarTooLarge: It holds more than ``limit`` bytes.
        InfraError: The file is missing or cannot be read.
    """
    refusal = f"sidecar is not a regular file: {escape(str(path))}"
    try:
        if not stat.S_ISREG(os.lstat(path).st_mode):
            raise SidecarNotRegular(refusal, 1)
        fd = os.open(path, _OPEN_FLAGS)
        try:
            if not stat.S_ISREG(os.fstat(fd).st_mode):
                raise SidecarNotRegular(refusal, 1)
            raw = bytearray()
            while chunk := os.read(fd, limit + 1 - len(raw)):
                raw += chunk
        finally:
            os.close(fd)
    except FileNotFoundError as e:
        raise InfraError(f"Sidecar not found: {escape(str(path))}", 10) from e
    except OSError as e:
        # The file was replaced by a link since lstat
        if e.errno == errno.ELOOP:
            raise SidecarNotRegular(refusal, 1) from e
        raise InfraError(f"Cannot read sidecar: {e.strerror}", 10) from e
    if len(raw) > limit:
        raise SidecarTooLarge("sidecar exceeds the 512 KiB size limit", 1)
    return bytes(raw)


def write_atomically(content: str, output_path: Path) -> None:
    """Write text to a file through a temporary file beside it.

    Raises:
        InfraError: The file cannot be written.
    """
    tmp_path: Path | None = None
    try:
        dir_path = output_path.parent
        fd, tmp_str = tempfile.mkstemp(dir=dir_path, suffix=".skillsign.tmp")
        tmp_path = Path(tmp_str)
        try:
            with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
                f.write(content)
        except BaseException:
            # fdopen takes ownership of fd; if it fails, fd may still be open
            with contextlib.suppress(OSError):
                os.close(fd)
            raise
        tmp_path.rename(output_path)
        tmp_path = None
    except OSError as e:
        raise InfraError(f"Failed to write sidecar: {e}", 10) from e
    finally:
        if tmp_path is not None:
            with contextlib.suppress(OSError):
                tmp_path.unlink()


def remove(path: Path) -> None:
    """Delete a sidecar.

    Raises:
        InfraError: It cannot be deleted.
    """
    try:
        path.unlink()
    except OSError as e:
        raise InfraError(str(e), 10) from e
