"""The trust policy of Section 10 of the SkillSign spec.

A policy is a list of rules, read in order: the first that matches decides, and a
signature that no rule matches is denied. Nothing here does I/O: the policy
arrives as bytes and the current time as a value.
"""

import re
import unicodedata
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from typing import Any
from urllib.parse import unquote

from strictyaml import Map, Optional, Seq, Str, load
from strictyaml.ruamel import Loader, ScalarToken, scan

from skillsign.domain.digest import validate_skill_id
from skillsign.domain.errors import PolicyError, SkillSignError
from skillsign.domain.exit_codes import EXIT_CLI_ERROR
from skillsign.domain.identity import (
    GITHUB_PREFIX,
    is_github_owner,
    is_signer_identity,
)
from skillsign.domain.text import find_hidden_character

MAX_POLICY_SIZE = 65_536  # 64KB

_ACTIONS_ISSUER = "https://token.actions.githubusercontent.com"
_SECONDS_PER_DAY = 86_400
_DIGITS = re.compile(r"[0-9]+")
_SIGNER_REPO = re.compile(r"[a-z0-9-]+/[a-z0-9._-]+")
_REFUSED_IN_REF = frozenset(" *?[\\~^:")

_RULE_SCHEMA = Map(
    {
        Optional("signer"): Str(),
        Optional("issuer"): Str(),
        Optional("signer_org"): Str(),
        Optional("skill_id"): Str(),
        Optional("signer_repo"): Str(),
        Optional("signer_ref"): Str(),
        Optional("max_age_days"): Str(),
    }
)
_POLICY_SCHEMA = Map(
    {
        "version": Str(),
        "default": Str(),
        "rules": Seq(
            Map(
                {
                    Optional("allow"): _RULE_SCHEMA,
                    Optional("deny"): _RULE_SCHEMA,
                }
            )
        ),
        Optional("require_signer_id_match"): Str(),
    }
)


class Action(StrEnum):
    """What a rule does with a signature it matches."""

    ALLOW = "allow"
    DENY = "deny"


@dataclass(frozen=True)
class Rule:
    """One rule. It matches when every field that it has matches."""

    action: Action
    signer: str | None = None
    issuer: str | None = None
    signer_org: str | None = None
    skill_id: str | None = None
    max_age_days: int | None = None
    signer_repo: str | None = None
    signer_ref: str | None = None

    def __post_init__(self) -> None:
        """Refuse a rule that pins too little, or a value that cannot be used.

        Raises:
            PolicyError: The rule cannot be used.
        """
        if self.action is Action.ALLOW:
            pinned = self.signer is not None and self.issuer is not None
            if not pinned and self.signer_org is None:
                raise PolicyError(
                    "an allow rule needs signer with issuer, or signer_org, "
                    "so that it says who signed"
                )
        elif self.signer is None and self.signer_org is None and self.skill_id is None:
            raise PolicyError("a deny rule needs signer, signer_org or skill_id")
        if self.signer is not None and not is_signer_identity(self.signer):
            raise PolicyError(
                f"signer must be a {GITHUB_PREFIX}... URL or an email address, "
                f"got {self.signer!r}"
            )
        if self.issuer == "":
            raise PolicyError("issuer must not be empty")
        if self.signer_org is not None and not (
            is_github_owner(self.signer_org)
            and self.signer_org == self.signer_org.lower()
        ):
            raise PolicyError(
                "signer_org must be a GitHub organisation name in lowercase, "
                f"got {self.signer_org!r}"
            )
        if (
            self.skill_id is not None
            and validate_skill_id(self.skill_id) != self.skill_id
        ):
            raise PolicyError(f"skill_id has surrounding spaces: {self.skill_id!r}")
        if self.signer_repo is not None and not _is_signer_repo(self.signer_repo):
            raise PolicyError(
                "signer_repo must be owner/name of a GitHub repository in "
                f"lowercase, got {self.signer_repo!r}"
            )
        if self.signer_ref is not None and not _is_signer_ref(self.signer_ref):
            raise PolicyError(
                "signer_ref must be a full ref such as refs/heads/main, without "
                f"wildcards, got {self.signer_ref!r}"
            )
        if self.max_age_days is not None:
            if self.action is not Action.ALLOW:
                raise PolicyError("max_age_days is only for an allow rule")
            if self.max_age_days < 1:
                raise PolicyError("max_age_days must be a positive integer")


@dataclass(frozen=True)
class Policy:
    """The rules of a policy, in the order they are read. The default is deny."""

    rules: tuple[Rule, ...]
    require_signer_id_match: bool = True


@dataclass(frozen=True)
class Decision:
    """What a policy says about one signature.

    ``rule`` is the position of the rule that decided, counted from 1, or None
    when none matched. ``age_skipped`` says that the rule has an age limit that
    was not checked.
    """

    allowed: bool
    rule: int | None = None
    age_skipped: bool = False


def parse_policy(data: bytes) -> Policy:
    """Return the policy that the bytes of a policy file state.

    Raises:
        PolicyError: The file is not exactly in the policy format.
    """
    if len(data) > MAX_POLICY_SIZE:
        raise PolicyError("the file exceeds the 64KB size limit")
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as e:
        raise PolicyError(f"the file is not UTF-8: {e}") from e
    # Before parsing: a line that reads as a comment could hold a live rule
    if hidden := find_hidden_character(text):
        raise PolicyError(hidden)
    # strictyaml refuses duplicate keys, anchors, aliases, tags, several
    # documents and unknown fields. Deep nesting and some characters escape it as
    # other exceptions.
    try:
        document: Mapping[str, Any] = load(text, _POLICY_SCHEMA).data
    except Exception as e:
        raise PolicyError(f"invalid YAML: {e}") from e
    if line := _find_multiline_value(text):
        raise PolicyError(
            f"a value that starts on line {line} does not end on it. It would take "
            "in the lines below it, rules among them"
        )

    if document["version"] != "1":
        raise PolicyError(f"version must be 1, got {document['version']!r}")
    if document["default"] == "allow":
        raise PolicyError(
            "default: allow is not supported: a policy cannot allow a skill that "
            "no rule names a signer for. Use default: deny with allow rules"
        )
    if document["default"] != "deny":
        raise PolicyError(f"default must be deny, got {document['default']!r}")

    match document.get("require_signer_id_match", "true"):
        case "true":
            require_match = True
        case "false":
            require_match = False
        case other:
            raise PolicyError(
                f"require_signer_id_match must be true or false, got {other!r}"
            )

    if not document["rules"]:
        raise PolicyError("rules must hold at least one rule")
    return Policy(
        rules=tuple(_parse_rule(entry) for entry in document["rules"]),
        require_signer_id_match=require_match,
    )


def _find_multiline_value(text: str) -> int | None:
    """Return the line of a key or value written over several lines, or None.

    YAML joins such lines into one value, quoted or not, so a line that reads as
    a rule can be part of the value above it. ``text`` has already parsed.
    """
    return next(
        (
            token.start_mark.line + 1
            for token in scan(text, Loader)
            if isinstance(token, ScalarToken)
            and token.start_mark.line != token.end_mark.line
        ),
        None,
    )


def signer_org_policy(org: str) -> Policy:
    """Return the policy that allows the workflows of one organisation only.

    It raises PolicyError when the organisation name cannot be used.
    """
    return Policy(rules=(Rule(Action.ALLOW, signer_org=org),))


def decide(
    policy: Policy,
    *,
    signer: str,
    issuer: str,
    skill_id: str,
    signed_at: datetime,
    now: datetime,
    check_age: bool,
    source_repository: str | None,
    source_ref: str | None,
) -> Decision:
    """Return what the policy says about a signature whose checks have passed.

    ``signer`` and ``issuer`` are those of the certificate, ``skill_id`` the
    signed one and ``signed_at`` the time that the signed entry timestamp
    authenticates. ``source_repository`` (``owner/name``) and ``source_ref`` are
    what the certificate records of the run that signed, or None where it
    records nothing, which no rule that names the field matches. It raises
    SkillSignError when the skill_id is malformed.
    """
    # The digest covers the trimmed skill_id, so padding in a sidecar is not signed
    skill_id = validate_skill_id(skill_id)
    age = (now - signed_at).total_seconds()
    for position, rule in enumerate(policy.rules, start=1):
        if not (
            _matches(rule, signer=signer, issuer=issuer, skill_id=skill_id)
            and _matches_source(rule, repository=source_repository, ref=source_ref)
        ):
            continue
        limit = rule.max_age_days
        if limit is not None and check_age and age > limit * _SECONDS_PER_DAY:
            continue
        return Decision(
            allowed=rule.action is Action.ALLOW,
            rule=position,
            age_skipped=limit is not None and not check_age,
        )
    return Decision(allowed=False)


def effective_mode(
    policy: Policy | None, *, strict: bool, offline: bool, offline_age_skip: bool
) -> tuple[bool, bool]:
    """Return whether to query Rekor and whether to check age limits.

    A policy with an age limit queries Rekor unless the run is offline.

    Raises:
        SkillSignError: The options cannot be honoured together.
    """
    if offline and strict:
        raise SkillSignError(
            "--offline and --strict are mutually exclusive", exit_code=EXIT_CLI_ERROR
        )
    if offline_age_skip and not offline:
        raise SkillSignError(
            "--offline-age-skip needs --offline", exit_code=EXIT_CLI_ERROR
        )
    limits_age = policy is not None and any(
        rule.max_age_days is not None for rule in policy.rules
    )
    if offline and limits_age and not offline_age_skip:
        raise SkillSignError(
            "the policy uses max_age_days, which needs Rekor: with --offline, "
            "give --offline-age-skip to leave the age unchecked",
            exit_code=EXIT_CLI_ERROR,
        )
    return strict or (limits_age and not offline), not offline_age_skip


def _parse_rule(entry: Mapping[str, Mapping[str, str]]) -> Rule:
    """Return the rule that one entry of ``rules`` states.

    Raises:
        PolicyError: The entry is not one allow or one deny rule.
    """
    if len(entry) != 1:
        raise PolicyError("each rule has exactly one of allow and deny")
    [(action, fields)] = entry.items()
    skill_id = fields.get("skill_id")
    max_age_days = fields.get("max_age_days")
    return Rule(
        action=Action(action),
        signer=fields.get("signer"),
        issuer=fields.get("issuer"),
        signer_org=fields.get("signer_org"),
        skill_id=None if skill_id is None else validate_skill_id(skill_id),
        signer_repo=fields.get("signer_repo"),
        signer_ref=fields.get("signer_ref"),
        max_age_days=None if max_age_days is None else _parse_days(max_age_days),
    )


def _parse_days(text: str) -> int:
    """Return the number that max_age_days holds.

    Raises:
        PolicyError: The value is not written as ASCII digits.
    """
    # int() alone would also take signs, spaces, "_" and other scripts' digits,
    # and it refuses more digits than any age needs
    if not _DIGITS.fullmatch(text) or len(text) > 9:
        raise PolicyError(f"max_age_days must be a positive integer, got {text!r}")
    return int(text)


def _is_signer_repo(value: str) -> bool:
    """Return True if a signer_repo value names one repository."""
    return bool(_SIGNER_REPO.fullmatch(value)) and value.split("/")[1] not in (
        ".",
        "..",
    )


def _is_signer_ref(value: str) -> bool:
    """Return True if a signer_ref value is a full ref with no pattern in it."""
    return (
        value.startswith("refs/")
        and ".." not in value
        and not any(
            char in _REFUSED_IN_REF or unicodedata.category(char) == "Cc"
            for char in value
        )
    )


def _matches_source(rule: Rule, *, repository: str | None, ref: str | None) -> bool:
    """Return True if the rule's signer_repo and signer_ref both match.

    A rule that names one does not match a certificate without it, whether the
    rule allows or denies.
    """
    if rule.signer_repo is not None and (
        repository is None
        # Outside ASCII, lower() can turn another letter into an ASCII one
        or not repository.isascii()
        or repository.lower() != rule.signer_repo
    ):
        return False
    return rule.signer_ref is None or rule.signer_ref == ref


def _matches(rule: Rule, *, signer: str, issuer: str, skill_id: str) -> bool:
    """Return True if every field of the rule but the age limit matches."""
    if rule.signer is not None and rule.signer != signer:
        return False
    if rule.issuer is not None and rule.issuer != issuer:
        return False
    if rule.signer_org is not None and not (
        issuer == _ACTIONS_ISSUER and _workflow_org(signer) == rule.signer_org
    ):
        return False
    if rule.skill_id is None:
        return True
    # A deny ignores case, so that a change of case does not slip past it
    if rule.action is Action.DENY:
        return rule.skill_id.lower() == skill_id.lower()
    return rule.skill_id == skill_id


def _workflow_org(identity: str) -> str | None:
    """Return the organisation of a GitHub Actions workflow identity, or None."""
    path = identity.removeprefix(GITHUB_PREFIX)
    if path == identity:
        return None
    # Split first, so that a percent-encoded "/" cannot move the boundary
    match path.split("/"):
        case [org, repo, ".github", "workflows", workflow, *_] if repo and workflow:
            decoded = unquote(org)
            # Outside ASCII, lower() can turn another letter into an ASCII one
            return decoded.lower() if decoded.isascii() else None
        case _:
            return None
