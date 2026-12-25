"""Unit tests for the pure parts of the skill directory walk."""

import stat

import pytest

from skillsign.domain.digest import is_valid_path
from skillsign.domain.skill_tree import SkillName, find_skill_name, refused_kind


def test_find_skill_name_prefers_the_exact_name() -> None:
    found = find_skill_name(["SKILL.md", "skill.md"], "skill.md")
    assert found == SkillName("skill.md", skill_md_count=2)


def test_find_skill_name_ignores_case_when_only_one_matches() -> None:
    found = find_skill_name(["SKILL.md", "other.md"], "skill.md")
    assert found == SkillName("SKILL.md", skill_md_count=1)


def test_find_skill_name_with_two_that_match_names_neither() -> None:
    found = find_skill_name(["SKILL.md", "Skill.md"], "skill.md")
    assert found == SkillName(None, skill_md_count=2)


def test_find_skill_name_that_is_not_there() -> None:
    assert find_skill_name(["other.md"], "SKILL.md") == SkillName(None, 0)


@pytest.mark.parametrize(
    ("mode", "kind"),
    [
        (stat.S_IFREG, None),
        (stat.S_IFDIR, None),
        (stat.S_IFLNK, "symbolic link"),
        (stat.S_IFIFO, "special file"),
        (stat.S_IFSOCK, "special file"),
        (stat.S_IFCHR, "special file"),
        (stat.S_IFBLK, "special file"),
    ],
)
def test_refused_kind_of_each_file_type(mode: int, kind: str | None) -> None:
    assert refused_kind(mode | 0o644) == kind


@pytest.mark.parametrize("name", ["new\nline", "bell\x07", "not-utf-8-\udcff"])
def test_names_that_cannot_be_signed(name: str) -> None:
    assert not is_valid_path(f"scripts/{name}")
