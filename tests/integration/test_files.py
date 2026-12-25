"""Tests for expanding the arguments of verify, on real temporary directories."""

from pathlib import Path

import pytest

from skillsign.domain.errors import SkillSignError
from skillsign.presentation.skills import expand_paths

# These touch the file system, so they are integration tests where they live
pytestmark = pytest.mark.integration


def _touch(root: Path, *names: str) -> None:
    for name in names:
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("# skill\n")


def _expand(root: Path, *args: str) -> list[str]:
    """Expand arguments given relative to root, and return relative results."""
    found = expand_paths([str(root / arg) for arg in args])
    return [Path(path).relative_to(root).as_posix() for path in found]


def _assert_exit_10(root: Path, *args: str) -> None:
    with pytest.raises(SkillSignError) as exc_info:
        _expand(root, *args)
    assert exc_info.value.exit_code == 10


def test_existing_file_is_taken_as_named(tmp_path: Path) -> None:
    _touch(tmp_path, "deploy[1]/SKILL.md", "deploy1/notes.txt")
    assert _expand(tmp_path, "deploy[1]/SKILL.md") == ["deploy[1]/SKILL.md"]


def test_existing_directory_with_glob_characters_is_not_a_pattern(
    tmp_path: Path,
) -> None:
    _touch(tmp_path, "deploy[1]/SKILL.md", "deploy1/notes.txt")
    assert _expand(tmp_path, "deploy[1]") == ["deploy[1]/SKILL.md"]


@pytest.mark.parametrize(
    ("named", "other", "arg"),
    [
        ("skills/*.md", "skills/a.md", "skills/*.md"),
        ("deploy[1]/SKILL.md", "deploy1/SKILL.md", "deploy[1]/SKILL.md"),
        ("deploy[1]/SKILL.md", "deploy1/SKILL.md", "deploy[1]"),
        ("skills/*/SKILL.md", "skills/a/SKILL.md", "skills/*"),
        ("proj[1]/*.md", "proj[1]/a.md", "proj[1]/*.md"),
        ("notes?.md", "Notes1.MD", "notes?.md"),
    ],
)
def test_existing_path_that_also_matches_other_files_raises(
    tmp_path: Path, named: str, other: str, arg: str
) -> None:
    _touch(tmp_path, named, other)
    with pytest.raises(SkillSignError, match=r"\[\*\] for \*") as exc_info:
        _expand(tmp_path, arg)
    assert exc_info.value.exit_code == 10


@pytest.mark.parametrize(
    ("arg", "expected"),
    [
        ("skills/[*].md", "skills/*.md"),
        ("skills/a.md", "skills/a.md"),
    ],
)
def test_escaping_picks_one_of_the_two_readings(
    tmp_path: Path, arg: str, expected: str
) -> None:
    _touch(tmp_path, "skills/*.md", "skills/a.md")
    assert _expand(tmp_path, arg) == [expected]


def test_relative_existing_path_that_matches_other_files_raises(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _touch(tmp_path, "*.md", "a.md")
    monkeypatch.chdir(tmp_path)
    with pytest.raises(SkillSignError):
        expand_paths(["./*.md"])


def test_missing_literal_file_raises(tmp_path: Path) -> None:
    _assert_exit_10(tmp_path, "missing.md")


def test_unmatched_argument_raises_even_when_another_matches(tmp_path: Path) -> None:
    _touch(tmp_path, "a.md")
    _assert_exit_10(tmp_path, "a.md", "skills/*.md")


def test_directory_takes_direct_md_and_every_nested_skill_md(tmp_path: Path) -> None:
    _touch(
        tmp_path,
        "other.MD",
        "readme.txt",
        "a/b/skill.md",
        "a/notes.md",
        ".hidden/SKILL.md",
        "c/Skill.Md",
    )
    assert _expand(tmp_path, ".") == [
        ".hidden/SKILL.md",
        "a/b/skill.md",
        "c/Skill.Md",
        "other.MD",
    ]


@pytest.mark.parametrize("name", ["n/\u017fkill.md", "n/S\u212aILL.MD"])
def test_directory_takes_a_nested_skill_md_spelled_with_a_folding_letter(
    tmp_path: Path, name: str
) -> None:
    # macOS opens either of these for a reader that asks for n/SKILL.md
    _touch(tmp_path, "SKILL.md", name)
    assert sorted(_expand(tmp_path, ".")) == sorted(["SKILL.md", name])


def test_directory_follows_symlinked_directories_and_ends_loops(
    tmp_path: Path,
) -> None:
    _touch(tmp_path, "elsewhere/SKILL.md", "skills/own/SKILL.md")
    (tmp_path / "skills" / "linked").symlink_to(tmp_path / "elsewhere")
    (tmp_path / "skills" / "own" / "loop").symlink_to(tmp_path / "skills")
    assert _expand(tmp_path, "skills") == [
        "skills/linked/SKILL.md",
        "skills/own/SKILL.md",
    ]


def test_directory_without_skill_files_raises(tmp_path: Path) -> None:
    _touch(tmp_path, "a/notes.md")
    _assert_exit_10(tmp_path, ".")


def test_unlistable_directory_raises(tmp_path: Path) -> None:
    _touch(tmp_path, "SKILL.md", "locked/SKILL.md")
    (tmp_path / "locked").chmod(0)
    try:
        _assert_exit_10(tmp_path, ".")
        _assert_exit_10(tmp_path, "**/*.md")
    finally:
        (tmp_path / "locked").chmod(0o755)


def test_dotdot_does_not_hide_an_unlistable_directory_behind_a_signed_skill(
    tmp_path: Path,
) -> None:
    _touch(tmp_path, "a/SKILL.md", "b/SKILL.md", "b/hidden/SKILL.md")
    (tmp_path / "a" / "SKILL.md.skillsign").write_text("signed\n")
    (tmp_path / "b" / "hidden").chmod(0)
    try:
        _assert_exit_10(tmp_path, "a", "a/../b")
    finally:
        (tmp_path / "b" / "hidden").chmod(0o755)


def test_link_into_an_unreadable_directory_raises(tmp_path: Path) -> None:
    _touch(tmp_path, "skills/SKILL.md", "locked/inner/SKILL.md")
    (tmp_path / "skills" / "linked").symlink_to(tmp_path / "locked" / "inner")
    (tmp_path / "locked").chmod(0)
    try:
        _assert_exit_10(tmp_path, "skills")
    finally:
        (tmp_path / "locked").chmod(0o755)


def test_recursive_pattern_matches_hidden_directories_and_ignores_case(
    tmp_path: Path,
) -> None:
    _touch(tmp_path, ".claude/skills/x/SKILL.MD", "root.md", "sub/nested.md", "a.txt")
    assert _expand(tmp_path, "**/*.md") == [
        ".claude/skills/x/SKILL.MD",
        "root.md",
        "sub/nested.md",
    ]


def test_pattern_ignores_case_in_parts_after_the_first_wildcard(
    tmp_path: Path,
) -> None:
    _touch(tmp_path, "skills/a/SKILL.md", "skills/b/c/SKILL.md")
    assert _expand(tmp_path, "skills/*/skill.md") == ["skills/a/SKILL.md"]


def test_recursive_pattern_follows_symlinked_directories(tmp_path: Path) -> None:
    _touch(tmp_path, "elsewhere/SKILL.md", "skills/keep.txt")
    (tmp_path / "skills" / "linked").symlink_to(tmp_path / "elsewhere")
    assert _expand(tmp_path, "skills/**/*.md") == ["skills/linked/SKILL.md"]


def test_matched_directory_is_expanded_as_a_directory(tmp_path: Path) -> None:
    _touch(tmp_path, "skills/a/deep/SKILL.md", "skills/a/notes.md")
    assert _expand(tmp_path, "skills/*") == [
        "skills/a/deep/SKILL.md",
        "skills/a/notes.md",
    ]


def test_pattern_with_a_trailing_separator_matches_directories_only(
    tmp_path: Path,
) -> None:
    _touch(tmp_path, "skills/a/SKILL.md", "skills/loose.md")
    found = expand_paths([f"{tmp_path}/skills/*/"])
    assert found == [f"{tmp_path}/skills/a/SKILL.md"]


def test_relative_pattern_keeps_relative_paths(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _touch(tmp_path, "z.md", "a.md", "skills/m.md")
    monkeypatch.chdir(tmp_path)
    assert expand_paths(["*.md"]) == ["a.md", "z.md"]
    assert expand_paths(["skills/*.md"]) == ["skills/m.md"]


def test_results_keep_argument_order_without_duplicates(tmp_path: Path) -> None:
    _touch(tmp_path, "a.md", "b.md")
    assert _expand(tmp_path, "b.md", "*.md") == ["b.md", "a.md"]


def test_pattern_searches_a_linked_path_whose_target_does_not_match(
    tmp_path: Path,
) -> None:
    _touch(tmp_path, "a1/SKILL.md", "zreal/SKILL.md")
    (tmp_path / "a2").symlink_to(tmp_path / "zreal")
    assert _expand(tmp_path, "a*/SKILL.md") == ["a1/SKILL.md", "a2/SKILL.md"]


def test_recursive_pattern_searches_a_linked_path_below_a_matched_one(
    tmp_path: Path,
) -> None:
    _touch(tmp_path, "skills/a/SKILL.md", "skills/b/deep/SKILL.md")
    (tmp_path / "skills" / "a" / "link").symlink_to(tmp_path / "skills" / "b")
    assert _expand(tmp_path, "skills/a*/**/SKILL.md") == [
        "skills/a/SKILL.md",
        "skills/a/link/deep/SKILL.md",
    ]


def test_recursive_pattern_ends_a_symlink_loop(tmp_path: Path) -> None:
    _touch(tmp_path, "skills/own/SKILL.md")
    (tmp_path / "skills" / "own" / "loop").symlink_to(tmp_path / "skills")
    assert _expand(tmp_path, "skills/**/SKILL.md") == ["skills/own/SKILL.md"]


def test_pattern_of_fixed_depth_goes_through_a_link_to_its_own_parent(
    tmp_path: Path,
) -> None:
    _touch(tmp_path, "a1/SKILL.md")
    (tmp_path / "a1" / "self").symlink_to(tmp_path / "a1")
    assert _expand(tmp_path, "a*/self/SKILL.md") == ["a1/self/SKILL.md"]


def test_pattern_over_too_many_linked_paths_raises(tmp_path: Path) -> None:
    names = [f"d{i}" for i in range(8)]
    _touch(tmp_path, *(f"{name}/SKILL.md" for name in names))
    for name in names:
        for other in names:
            if other != name:
                (tmp_path / name / f"to-{other}").symlink_to(tmp_path / other)
    with pytest.raises(SkillSignError) as exc_info:
        expand_paths([f"{tmp_path}/**/SKILL.md"], max_repeats=20)
    assert exc_info.value.exit_code == 10


@pytest.mark.parametrize("pattern", ["skills/**/*.md", "skills/*/SKILL.md"])
def test_existing_directory_above_a_pattern_is_searched_as_typed(
    tmp_path: Path, pattern: str
) -> None:
    _touch(tmp_path, "proj[1]/skills/x/SKILL.md")
    assert _expand(tmp_path, f"proj[1]/{pattern}") == ["proj[1]/skills/x/SKILL.md"]


@pytest.mark.parametrize(
    "arg",
    [
        "proj[1]/skills/**/*.md",
        "proj[1]/skills/*/SKILL.md",
        "proj[1]/skills/x/SKILL.md",
        "proj[1]/skills/x/missing.md",
    ],
)
def test_directory_name_that_also_matches_another_directory_raises(
    tmp_path: Path, arg: str
) -> None:
    _touch(tmp_path, "proj[1]/skills/x/notes.txt", "proj1/skills/x/SKILL.md")
    (tmp_path / "proj1" / "skills" / "x" / "missing.md").write_text("# skill\n")
    _assert_exit_10(tmp_path, arg)


def test_missing_file_below_a_bracketed_directory_raises(tmp_path: Path) -> None:
    _touch(tmp_path, "proj[1]/skills/x/notes.txt")
    _assert_exit_10(tmp_path, "proj[1]/skills/x/SKILL.md")


def test_escaped_directory_name_picks_it_over_the_other_match(tmp_path: Path) -> None:
    _touch(tmp_path, "proj[1]/skills/x/SKILL.md", "proj1/skills/x/SKILL.md")
    assert _expand(tmp_path, "proj[[]1]/skills/*/SKILL.md") == [
        "proj[1]/skills/x/SKILL.md"
    ]


@pytest.mark.parametrize("name", ["*", "?"])
def test_directory_named_as_a_wildcard_does_not_narrow_the_search(
    tmp_path: Path, name: str
) -> None:
    _touch(tmp_path, f"skills/{name}/SKILL.md", "skills/a/SKILL.md")
    _assert_exit_10(tmp_path, f"skills/{name}/SKILL.md.bak")
    _assert_exit_10(tmp_path, f"skills/{name}/*.md")


def test_directory_named_double_star_does_not_narrow_the_search(
    tmp_path: Path,
) -> None:
    _touch(tmp_path, "skills/**/SKILL.md", "skills/loose.md", "skills/a/SKILL.md")
    assert _expand(tmp_path, "skills/**/*.md") == [
        "skills/**/SKILL.md",
        "skills/a/SKILL.md",
        "skills/loose.md",
    ]


@pytest.mark.parametrize("link", ["deploy[1]/SKILL.md", "deploy[1]"])
def test_link_to_nothing_is_not_read_as_a_pattern(tmp_path: Path, link: str) -> None:
    _touch(tmp_path, "deploy1/SKILL.md")
    (tmp_path / link).parent.mkdir(exist_ok=True)
    (tmp_path / link).symlink_to(tmp_path / "gone")
    _assert_exit_10(tmp_path, "deploy[1]/SKILL.md")


def test_path_behind_an_unsearchable_directory_is_not_read_as_a_pattern(
    tmp_path: Path,
) -> None:
    _touch(tmp_path, "deploy[1]/SKILL.md", "deploy1/SKILL.md")
    (tmp_path / "deploy[1]").chmod(0)
    try:
        _assert_exit_10(tmp_path, "deploy[1]/SKILL.md")
    finally:
        (tmp_path / "deploy[1]").chmod(0o755)


@pytest.mark.parametrize("pattern", ["skills/*", "skills/*/"])
def test_matched_directory_without_a_skill_file_raises(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, pattern: str
) -> None:
    _touch(tmp_path, "skills/a/SKILL.md", "skills/b/notes.txt")
    monkeypatch.chdir(tmp_path)

    with pytest.raises(SkillSignError, match="no skill file in 'skills/b'"):
        expand_paths([pattern])


def test_matched_directory_inside_a_matched_skill_may_hold_none(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _touch(tmp_path, "skills/a/SKILL.md", "skills/a/scripts/x.sh")
    monkeypatch.chdir(tmp_path)

    assert "skills/a/SKILL.md" in expand_paths(["skills/**/*"])


@pytest.mark.parametrize("skill", ["SKILL.md", "skill.md", "Skill.MD"])
def test_directory_with_a_skill_md_is_one_skill(tmp_path: Path, skill: str) -> None:
    _touch(
        tmp_path,
        skill,
        "reference.md",
        "docs/notes.md",
        ".hidden/SKILL.md",
        "docs/inner/SKILL.md",
    )
    assert _expand(tmp_path, ".") == sorted(
        [".hidden/SKILL.md", "docs/inner/SKILL.md", skill]
    )


def test_skill_directory_matched_by_a_pattern_is_one_skill(tmp_path: Path) -> None:
    _touch(tmp_path, "skills/a/SKILL.md", "skills/a/reference.md")
    assert _expand(tmp_path, "skills/*") == ["skills/a/SKILL.md"]


def test_skill_directory_still_follows_a_symlinked_directory(tmp_path: Path) -> None:
    _touch(tmp_path, "skill/SKILL.md", "elsewhere/SKILL.md")
    (tmp_path / "skill" / "linked").symlink_to(tmp_path / "elsewhere")
    assert _expand(tmp_path, "skill") == ["skill/SKILL.md", "skill/linked/SKILL.md"]
