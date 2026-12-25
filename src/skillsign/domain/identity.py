"""Who can be named as a signer: a GitHub URL or an email address.

Verification and the trust policy both accept these forms and no other. Nothing
here does I/O.
"""

import re
from dataclasses import dataclass

from skillsign.domain.errors import SkillSignError
from skillsign.domain.exit_codes import EXIT_CLI_ERROR

GITHUB_PREFIX = "https://github.com/"
# "_" is in the logins of GitHub Enterprise Managed Users, as in "octocat_corp"
_GITHUB_OWNER = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]*")

# A local part of dot-separated atoms, without the "/" that would let a URL
# pass, then a domain of two or more labels that ends in a top-level domain
_ATOM = r"[A-Za-z0-9!#$%&'*+=?^_`{|}~-]+"
_LABEL = r"[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?"
_EMAIL = re.compile(
    rf"{_ATOM}(?:\.{_ATOM})*@(?:{_LABEL}\.)+(?:[A-Za-z]{{2,}}|[Xx][Nn]--[A-Za-z0-9-]+)"
)


@dataclass(frozen=True)
class ExpectedSigner:
    """The identity and OIDC issuer that the caller of verify trusts."""

    identity: str
    issuer: str

    def __post_init__(self) -> None:
        """Reject anything but a GitHub URL or an email address, and no issuer.

        Raises:
            SkillSignError: The identity or the issuer cannot be used.
        """
        if not is_signer_identity(self.identity):
            raise SkillSignError(
                f"--signer must be a {GITHUB_PREFIX}... URL or an email address, "
                f"got {self.identity!r}",
                exit_code=EXIT_CLI_ERROR,
            )
        if not self.issuer:
            raise SkillSignError(
                "--signer-issuer must not be empty", exit_code=EXIT_CLI_ERROR
            )


def is_signer_identity(identity: str) -> bool:
    """Return True if the identity is a GitHub URL or an email address."""
    return _is_github_identity(identity) or _is_email_identity(identity)


def is_github_owner(owner: str) -> bool:
    """Return True if the text can be the name of a GitHub user or organisation."""
    return bool(_GITHUB_OWNER.fullmatch(owner))


def _is_github_identity(identity: str) -> bool:
    """Return True for a GitHub URL with a path, and no query or fragment."""
    path = identity.removeprefix(GITHUB_PREFIX)
    if path == identity or not (identity.isascii() and identity.isprintable()):
        return False
    if any(c in " ?#" for c in path):
        return False
    owner, *rest = path.split("/")
    return is_github_owner(owner) and all(
        segment not in ("", ".", "..") for segment in rest
    )


def _is_email_identity(identity: str) -> bool:
    """Return True for a single address with a plausible local part and domain."""
    return bool(_EMAIL.fullmatch(identity))
