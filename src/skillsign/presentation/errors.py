"""Turn what ``infra`` refuses into the error the user sees.

A module of its own, so that ``auth login`` can use it without importing the
modules that open files, which cannot be imported on every platform.
"""

import contextlib
from collections.abc import Iterator

from skillsign.domain.errors import (
    SidecarNotRegularError,
    SidecarTooLargeError,
    SkillSignError,
)
from skillsign.infra.errors import InfraError, SidecarNotRegular, SidecarTooLarge


@contextlib.contextmanager
def translated() -> Iterator[None]:
    """Raise what ``infra`` refuses as the error the user sees.

    Raises:
        SidecarNotRegularError: A sidecar is a link or a special file.
        SidecarTooLargeError: A sidecar is past the size limit.
        SkillSignError: A source failed in another way.
    """
    try:
        yield
    except SidecarNotRegular as e:
        raise SidecarNotRegularError(str(e), exit_code=e.exit_code) from e
    except SidecarTooLarge as e:
        raise SidecarTooLargeError(str(e), exit_code=e.exit_code) from e
    except InfraError as e:
        raise SkillSignError(str(e), exit_code=e.exit_code) from e
