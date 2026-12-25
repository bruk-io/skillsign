"""What infra raises. Presentation turns it into the error the user sees."""


class InfraError(Exception):
    """A source that failed, with the message and exit code to report."""

    def __init__(self, message: str, exit_code: int) -> None:
        super().__init__(message)
        self.exit_code = exit_code


class SidecarNotRegular(InfraError):
    """A sidecar that is a link or a special file, which is not opened."""


class SidecarTooLarge(InfraError):
    """A sidecar past the size limit, which is not parsed."""
