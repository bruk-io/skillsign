"""Unit tests for the trust policy: parsing and evaluation on plain values."""

import re
from datetime import UTC, datetime, timedelta

import pytest

from skillsign.domain.errors import SkillSignError
from skillsign.domain.policy import (
    Action,
    Decision,
    Policy,
    Rule,
    decide,
    effective_mode,
    parse_policy,
    signer_org_policy,
)

_SIGNER = "https://github.com/acme/repo"
_EMAIL = "ada@example.com"
_ISSUER = "https://github.com/login/oauth"
_ACTIONS = "https://token.actions.githubusercontent.com"
_WORKFLOW = "https://github.com/Acme/repo/.github/workflows/sign.yml@refs/heads/main"
_SKILL = "github.com/acme/skill"
_NOW = datetime(2026, 6, 1, tzinfo=UTC)

_HEAD = "version: 1\ndefault: deny\n"
_RULE = f"""rules:
  - allow:
      signer: {_SIGNER}
      issuer: {_ISSUER}
"""
_VALID = _HEAD + _RULE


def _decide(
    policy: Policy,
    *,
    signer: str = _SIGNER,
    issuer: str = _ISSUER,
    skill_id: str = _SKILL,
    age: timedelta = timedelta(),
    check_age: bool = True,
    repository: str | None = None,
    ref: str | None = None,
) -> Decision:
    return decide(
        policy,
        signer=signer,
        issuer=issuer,
        skill_id=skill_id,
        signed_at=_NOW - age,
        now=_NOW,
        check_age=check_age,
        source_repository=repository,
        source_ref=ref,
    )


def _parse(text: str) -> Policy:
    return parse_policy(text.encode())


def test_parse_reads_every_field() -> None:
    policy = _parse(
        _HEAD
        + "require_signer_id_match: false\n"
        + _RULE
        + f"      skill_id: {_SKILL}\n"
        + "      max_age_days: 30\n"
        + "  - deny:\n      signer_org: acme\n"
    )

    assert policy == Policy(
        rules=(
            Rule(
                Action.ALLOW,
                signer=_SIGNER,
                issuer=_ISSUER,
                skill_id=_SKILL,
                max_age_days=30,
            ),
            Rule(Action.DENY, signer_org="acme"),
        ),
        require_signer_id_match=False,
    )


def test_require_signer_id_match_defaults_to_true() -> None:
    assert _parse(_VALID).require_signer_id_match is True


@pytest.mark.parametrize(
    "text",
    [
        "",
        "just text",
        "- a\n- b\n",
        _RULE,
        "version: 2\ndefault: deny\n" + _RULE,
        "default: deny\n" + _RULE,
        "version: 1\n" + _RULE,
        "version: 1\ndefault: maybe\n" + _RULE,
        _HEAD,
        _HEAD + "rules:\n",
        _HEAD + "rules: []\n",
        _VALID + "extra: 1\n",
        _VALID + "      extra: 1\n",
        _HEAD + "rules:\n  - permit:\n      signer_org: acme\n",
        _HEAD + "rules:\n  - allow:\n",
        _HEAD + "rules:\n  - allow: acme\n",
        _HEAD + "rules: acme\n",
        _HEAD
        + "rules:\n  - allow:\n      signer_org: acme\n"
        + "    deny:\n      signer_org: acme\n",
        _VALID + "version: 1\n",
        _VALID + f"      issuer: {_ISSUER}\n",
        _HEAD + "rules:\n  - allow: &a\n      signer_org: acme\n  - allow: *a\n",
        _HEAD + "rules:\n  - allow:\n      signer_org: !!str acme\n",
        _HEAD + "rules:\n  - allow: {signer_org: acme}\n",
        _VALID + "---\n" + _VALID,
        _VALID + "require_signer_id_match: no\n",
        _VALID + "require_signer_id_match: False\n",
        _VALID + "      max_age_days: 0\n",
        _VALID + "      max_age_days: -1\n",
        _VALID + "      max_age_days: +1\n",
        _VALID + "      max_age_days: 1.5\n",
        _VALID + "      max_age_days: 1_000\n",
        _VALID + "      max_age_days: ١\n",
        _VALID + "      max_age_days: soon\n",
        _VALID + f"      max_age_days: {'9' * 5000}\n",
        _VALID + "      skill_id: not-an-id\n",
        _VALID + '      skill_id: "github.com/acme/skill\\n"\n',
        _HEAD + "rules:\n  - deny:\n      signer_org: acme\n      max_age_days: 1\n",
        _HEAD + f"rules:\n  - allow:\n      signer: {_SIGNER}\n",
        _HEAD + f"rules:\n  - allow:\n      issuer: {_ISSUER}\n",
        _HEAD + f"rules:\n  - allow:\n      skill_id: {_SKILL}\n",
        _HEAD + f"rules:\n  - deny:\n      issuer: {_ISSUER}\n",
        _HEAD + "rules:\n  - deny:\n      signer: acme\n",
        _HEAD + f'rules:\n  - deny:\n      signer: {_SIGNER}\n      issuer: ""\n',
        _HEAD + "rules:\n  - allow:\n      signer_org: Acme\n",
        _HEAD + "rules:\n  - allow:\n      signer_org: acme/repo\n",
        _VALID + "\x00",
        _VALID + "#" * 65_536,
    ],
)
def test_parse_refuses(text: str) -> None:
    with pytest.raises(SkillSignError) as error:
        _parse(text)

    assert error.value.exit_code == 10


def test_parse_refuses_bytes_that_are_not_utf8() -> None:
    with pytest.raises(SkillSignError) as error:
        parse_policy(b"\xff" + _VALID.encode())

    assert error.value.exit_code == 10


def test_default_allow_says_why() -> None:
    with pytest.raises(SkillSignError, match="no rule names a signer"):
        _parse("version: 1\ndefault: allow\n" + _RULE)


@pytest.mark.parametrize(
    "fields",
    [
        {"action": Action.ALLOW},
        {"action": Action.ALLOW, "signer": _SIGNER},
        {"action": Action.ALLOW, "skill_id": _SKILL},
        {"action": Action.DENY},
        {"action": Action.DENY, "issuer": _ISSUER},
        {"action": Action.DENY, "signer": "nobody"},
        {"action": Action.DENY, "signer_org": "Acme"},
        {"action": Action.DENY, "skill_id": _SKILL + "\n"},
        {"action": Action.DENY, "skill_id": _SKILL + " "},
        {"action": Action.DENY, "signer_org": "acme", "max_age_days": 1},
        {"action": Action.ALLOW, "signer_org": "acme", "max_age_days": 0},
    ],
)
def test_rule_built_in_code_is_held_to_the_same_shape(fields: dict) -> None:
    with pytest.raises(SkillSignError) as error:
        Rule(**fields)

    assert error.value.exit_code == 10


@pytest.mark.parametrize("signer", [_SIGNER, _EMAIL])
def test_both_signer_forms_are_allowed(signer: str) -> None:
    policy = Policy((Rule(Action.ALLOW, signer=signer, issuer=_ISSUER),))

    assert _decide(policy, signer=signer) == Decision(True, rule=1)


@pytest.mark.parametrize(
    "changes",
    [
        {"signer": "https://github.com/Acme/repo"},
        {"signer": _SIGNER + "/x"},
        {"issuer": _ISSUER.upper()},
    ],
)
def test_signer_and_issuer_are_exact_and_case_sensitive(changes: dict) -> None:
    policy = Policy((Rule(Action.ALLOW, signer=_SIGNER, issuer=_ISSUER),))

    assert _decide(policy, **changes) == Decision(False)


def test_first_matching_rule_decides() -> None:
    allow = Rule(Action.ALLOW, signer=_SIGNER, issuer=_ISSUER)
    deny = Rule(Action.DENY, signer=_SIGNER)

    assert _decide(Policy((allow, deny))) == Decision(True, rule=1)
    assert _decide(Policy((deny, allow))) == Decision(False, rule=1)


def test_default_denies_what_no_rule_matches() -> None:
    policy = Policy((Rule(Action.DENY, signer=_EMAIL),))

    assert _decide(policy) == Decision(False, rule=None)


def test_skill_id_rule_matches_only_that_skill() -> None:
    policy = Policy(
        (Rule(Action.ALLOW, signer=_SIGNER, issuer=_ISSUER, skill_id=_SKILL),)
    )

    assert _decide(policy).allowed
    assert not _decide(policy, skill_id="github.com/acme/other").allowed
    assert not _decide(policy, skill_id="github.com/acme/Skill").allowed


@pytest.mark.parametrize(
    "skill_id",
    [
        _SKILL,
        "github.com/acme/SKILL",
        "GitHub.com/Acme/skill",
        f" {_SKILL}",
        f"{_SKILL}\t",
    ],
)
def test_deny_of_a_skill_id_ignores_case_and_unsigned_padding(skill_id: str) -> None:
    policy = Policy(
        (
            Rule(Action.DENY, skill_id=_SKILL),
            Rule(Action.ALLOW, signer=_SIGNER, issuer=_ISSUER),
        )
    )

    assert _decide(policy, skill_id=skill_id) == Decision(False, rule=1)


@pytest.mark.parametrize(
    "signer",
    [
        _WORKFLOW,
        "https://github.com/ac%6De/repo/.github/workflows/sign.yml@refs/heads/main",
    ],
)
def test_signer_org_matches_a_workflow_of_the_organisation(signer: str) -> None:
    policy = signer_org_policy("acme")

    assert _decide(policy, signer=signer, issuer=_ACTIONS) == Decision(True, rule=1)


@pytest.mark.parametrize(
    ("signer", "issuer"),
    [
        (_WORKFLOW, _ISSUER),
        ("https://github.com/acme", _ACTIONS),
        ("https://github.com/acme/repo", _ACTIONS),
        ("https://github.com/acme/repo/.github/workflows/", _ACTIONS),
        (_EMAIL, _ACTIONS),
        (_WORKFLOW.replace("Acme", "other"), _ACTIONS),
        ("https://github.com/acme%2Fx/repo/.github/workflows/s.yml", _ACTIONS),
        ("https://github.com/acme%2Frepo/.github/workflows/s.yml", _ACTIONS),
        (_WORKFLOW.replace("github.com/", "example.com/"), _ACTIONS),
    ],
)
def test_signer_org_matches_nothing_else(signer: str, issuer: str) -> None:
    policy = signer_org_policy("acme")

    assert _decide(policy, signer=signer, issuer=issuer) == Decision(False)


def test_signer_org_refuses_a_letter_that_only_lowers_to_ascii() -> None:
    # U+212A, the Kelvin sign, lowers to "k"
    signer = "https://github.com/%E2%84%AA/repo/.github/workflows/s.yml"

    assert not _decide(signer_org_policy("k"), signer=signer, issuer=_ACTIONS).allowed


def test_signer_org_policy_refuses_an_uppercase_value() -> None:
    with pytest.raises(SkillSignError) as error:
        signer_org_policy("Acme")

    assert error.value.exit_code == 10


@pytest.mark.parametrize(
    ("age", "allowed"),
    [
        (timedelta(days=2), True),
        (timedelta(days=2, seconds=1), False),
        (timedelta(seconds=-60), True),
    ],
)
def test_max_age_days_boundary(age: timedelta, allowed: bool) -> None:
    policy = Policy((Rule(Action.ALLOW, signer_org="acme", max_age_days=2),))

    decision = _decide(policy, signer=_WORKFLOW, issuer=_ACTIONS, age=age)

    assert decision.allowed is allowed


def test_a_rule_too_old_to_match_leaves_the_next_one() -> None:
    policy = Policy(
        (
            Rule(Action.ALLOW, signer=_SIGNER, issuer=_ISSUER, max_age_days=1),
            Rule(Action.ALLOW, signer=_SIGNER, issuer=_ISSUER),
        )
    )

    assert _decide(policy, age=timedelta(days=9)) == Decision(True, rule=2)


def test_unchecked_age_is_reported() -> None:
    policy = Policy(
        (Rule(Action.ALLOW, signer=_SIGNER, issuer=_ISSUER, max_age_days=1),)
    )

    decision = _decide(policy, age=timedelta(days=9), check_age=False)

    assert decision == Decision(True, rule=1, age_skipped=True)


_PLAIN = Policy((Rule(Action.DENY, signer=_SIGNER),))
_AGED = Policy((Rule(Action.ALLOW, signer_org="acme", max_age_days=1),))


@pytest.mark.parametrize(
    ("policy", "strict", "offline", "skip", "expected"),
    [
        (None, False, False, False, (False, True)),
        (None, True, False, False, (True, True)),
        (_PLAIN, False, False, False, (False, True)),
        (_PLAIN, False, True, False, (False, True)),
        (_AGED, False, False, False, (True, True)),
        (_AGED, False, True, True, (False, False)),
    ],
)
def test_effective_mode(
    policy: Policy | None,
    strict: bool,
    offline: bool,
    skip: bool,
    expected: tuple[bool, bool],
) -> None:
    mode = effective_mode(policy, strict=strict, offline=offline, offline_age_skip=skip)

    assert mode == expected


@pytest.mark.parametrize(
    ("policy", "strict", "offline", "skip"),
    [
        (None, True, True, False),
        (_PLAIN, True, True, False),
        (_AGED, False, True, False),
        (None, False, False, True),
        (_AGED, False, False, True),
    ],
)
def test_effective_mode_refuses(
    policy: Policy | None, strict: bool, offline: bool, skip: bool
) -> None:
    with pytest.raises(SkillSignError) as error:
        effective_mode(policy, strict=strict, offline=offline, offline_age_skip=skip)

    assert error.value.exit_code == 10


_BOTH = Rule(
    Action.ALLOW,
    signer=_SIGNER,
    issuer=_ISSUER,
    signer_repo="acme/repo",
    signer_ref="refs/heads/main",
)


def test_parse_reads_signer_repo_and_signer_ref() -> None:
    policy = _parse(
        _HEAD
        + _RULE
        + "      signer_repo: acme/my_repo.py\n"
        + "      signer_ref: refs/tags/v1\n"
    )

    rule = policy.rules[0]
    assert (rule.signer_repo, rule.signer_ref) == ("acme/my_repo.py", "refs/tags/v1")


@pytest.mark.parametrize(
    "value",
    [
        "Acme/repo",
        "acme/Repo",
        "acme",
        "acme/",
        "/repo",
        "acme/repo/extra",
        "acme/.",
        "acme/..",
        "ac_me/repo",
        "acme/*",
        "acme/repo ",
        "acme/repo\n",
        "https://github.com/acme/repo",
        "acme/r\u00e9po",
    ],
)
def test_malformed_signer_repo_exits_10(value: str) -> None:
    with pytest.raises(SkillSignError, match="signer_repo") as exc_info:
        Rule(Action.ALLOW, signer=_SIGNER, issuer=_ISSUER, signer_repo=value)
    assert exc_info.value.exit_code == 10


@pytest.mark.parametrize(
    "value",
    [
        "main",
        "heads/main",
        "Refs/heads/main",
        "",
        "refs/heads/*",
        "refs/heads/ma?n",
        "refs/heads/[m]ain",
        "refs/heads/a\\b",
        "refs/heads/main~1",
        "refs/heads/main^",
        "refs/heads/a:b",
        "refs/heads/a..b",
        "refs/heads/a b",
        "refs/heads/main\n",
        "refs/heads/a\x00",
        "refs/heads/a\x7f",
    ],
)
def test_malformed_signer_ref_exits_10(value: str) -> None:
    with pytest.raises(SkillSignError, match="signer_ref") as exc_info:
        Rule(Action.ALLOW, signer=_SIGNER, issuer=_ISSUER, signer_ref=value)
    assert exc_info.value.exit_code == 10


@pytest.mark.parametrize(
    "field",
    ["signer_repo: Acme/repo", "signer_ref: main", 'signer_ref: "refs/heads/*"'],
)
def test_parse_refuses_malformed_source_fields(field: str) -> None:
    with pytest.raises(SkillSignError) as exc_info:
        _parse(_HEAD + _RULE + f"      {field}\n")
    assert exc_info.value.exit_code == 10


@pytest.mark.parametrize(
    ("repository", "ref", "allowed"),
    [
        ("acme/repo", "refs/heads/main", True),
        ("Acme/Repo", "refs/heads/main", True),
        ("acme/other", "refs/heads/main", False),
        ("acme/repo", "refs/heads/Main", False),
        ("acme/repo", "refs/heads/main2", False),
        (None, "refs/heads/main", False),
        ("acme/repo", None, False),
        (None, None, False),
    ],
)
def test_source_fields_must_both_match(
    repository: str | None, ref: str | None, allowed: bool
) -> None:
    policy = Policy(rules=(_BOTH,))

    decision = _decide(policy, repository=repository, ref=ref)

    assert decision.allowed is allowed


def test_signer_repo_refuses_a_letter_that_only_lowers_to_ascii() -> None:
    rule = Rule(Action.ALLOW, signer=_SIGNER, issuer=_ISSUER, signer_repo="k/repo")

    assert not _decide(Policy(rules=(rule,)), repository="\u212a/repo").allowed


def test_other_fields_must_match_beside_the_source_fields() -> None:
    decision = _decide(
        Policy(rules=(_BOTH,)),
        signer=_EMAIL,
        repository="acme/repo",
        ref="refs/heads/main",
    )

    assert not decision.allowed


@pytest.mark.parametrize(
    ("repository", "ref", "allowed"),
    [
        ("acme/repo", "refs/heads/main", False),
        ("acme/repo", "refs/heads/dev", True),
        ("acme/other", "refs/heads/main", True),
        (None, None, True),
    ],
)
def test_deny_rule_with_source_fields_needs_every_field(
    repository: str | None, ref: str | None, allowed: bool
) -> None:
    deny = Rule(
        Action.DENY,
        signer=_SIGNER,
        signer_repo="acme/repo",
        signer_ref="refs/heads/main",
    )
    allow = Rule(Action.ALLOW, signer=_SIGNER, issuer=_ISSUER)

    decision = _decide(Policy(rules=(deny, allow)), repository=repository, ref=ref)

    assert decision.allowed is allowed


@pytest.mark.parametrize("action", [Action.ALLOW, Action.DENY])
@pytest.mark.parametrize(
    "fields",
    [{"signer_repo": "acme/repo"}, {"signer_ref": "refs/heads/main"}],
)
def test_source_fields_alone_do_not_make_a_rule(
    action: Action, fields: dict[str, str]
) -> None:
    with pytest.raises(SkillSignError) as exc_info:
        Rule(action, **fields)
    assert exc_info.value.exit_code == 10


_HIDING = [
    ("\r", "U+000D"),
    ("\x85", "U+0085"),
    ("\u2028", "U+2028"),
    ("\u2029", "U+2029"),
]


@pytest.mark.parametrize(("break_", "code"), _HIDING)
def test_parse_refuses_an_allow_rule_hidden_in_a_comment(
    break_: str, code: str
) -> None:
    hidden = f"# old{break_}  - allow:{break_}      signer_org: evil\n"

    with pytest.raises(
        SkillSignError, match=f"line 7 holds {re.escape(code)}"
    ) as error:
        _parse(_VALID + hidden)

    assert error.value.exit_code == 10


@pytest.mark.parametrize(("break_", "code"), _HIDING)
def test_parse_refuses_a_deny_rule_narrowed_by_a_comment(
    break_: str, code: str
) -> None:
    text = (
        _HEAD
        + "rules:\n  - deny:\n      signer_org: acme\n"
        + f"# was{break_}      skill_id: {_SKILL}\n"
    )

    with pytest.raises(SkillSignError, match=f"line 6 holds {re.escape(code)}"):
        _parse(text)


@pytest.mark.parametrize(
    "character", ["\x00", "\x0b", "\x0c", "\x1b", "\x7f", "\u200b", "\u202e", "\ufeff"]
)
def test_parse_refuses_other_hidden_characters(character: str) -> None:
    code = f"U\\+{ord(character):04X}"

    with pytest.raises(SkillSignError, match=f"line 7 holds {code}"):
        _parse(_VALID + f"# a{character}b\n")


@pytest.mark.parametrize(
    "text",
    [
        _VALID.replace("\n", "\r\n"),
        "\ufeff" + _VALID,
        _VALID + "#\ta tab, and an accent: caf\u00e9\n",
    ],
)
def test_parse_accepts_what_editors_write(text: str) -> None:
    assert _parse(text) == _parse(_VALID)


@pytest.mark.parametrize(
    "issuer",
    [
        '"https://x\n  - deny:\n      skill_id: github.com/a/b\n      end"',
        "'https://x\n  - deny:\n      skill_id: github.com/a/b\n      end'",
        "https://x\n        - deny\n",
        "|\n        https://x\n",
        ">-\n        https://x\n",
    ],
    ids=["double", "single", "plain", "literal", "folded"],
)
def test_value_over_several_lines_is_refused(issuer: str) -> None:
    text = _VALID + f"  - deny:\n      signer_org: evil\n      issuer: {issuer}\n"

    with pytest.raises(SkillSignError, match="starts on line 9 does not end on it"):
        parse_policy(text.encode())


@pytest.mark.parametrize("end", ["\n", "\r\n"])
def test_quoted_and_commented_single_line_values_are_read(end: str) -> None:
    text = "\ufeffversion: \"1\"  # one\ndefault: 'deny'\n\n" + _RULE + "\n\n# end\n"

    assert parse_policy(text.replace("\n", end).encode()).rules
