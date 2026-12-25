"""SkillSign error types."""

from skillsign.domain.exit_codes import EXIT_CLI_ERROR, EXIT_FAILURE


class SkillSignError(Exception):
    """Base error with an associated CLI exit code.

    Defaults to EXIT_FAILURE (1) — the code for hard verification failures
    (TAMPERED, INVALID_CERT, IDENTITY_MISMATCH, SKILL_ID_MISMATCH,
    MALFORMED_SIDECAR).  Subclasses or callers that produce different outcomes
    (UNSIGNED, POLICY_FAIL, CLI errors) must pass the appropriate exit code
    from ``skillsign.domain.exit_codes``.
    """

    def __init__(self, message: str, exit_code: int = EXIT_FAILURE) -> None:
        super().__init__(message)
        self.exit_code = exit_code


class SidecarNotRegularError(SkillSignError):
    """A sidecar that is a link or a special file, which is not opened."""


class SidecarTooLargeError(SkillSignError):
    """A sidecar past the size or entry limit, which is not parsed."""


class MalformedSidecarError(SkillSignError):
    """A sidecar whose content breaks the format (MALFORMED_SIDECAR)."""

    def __init__(self, message: str) -> None:
        super().__init__(f"MALFORMED_SIDECAR: {message}")


class PolicyError(SkillSignError):
    """A trust policy that cannot be used, which stops the command."""

    def __init__(self, reason: str) -> None:
        super().__init__(f"Invalid policy: {reason}", exit_code=EXIT_CLI_ERROR)
