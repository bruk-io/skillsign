"""Tests for expanding the arguments of verify, on real temporary directories."""

from pathlib import Path

import pytest

from skillsign.errors import SkillSignError
from skillsign.files import expand_paths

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
    _touch(tmp_path, "deploy[1]/SKILL.md", "deploy1/SKILL.md")
    assert _expand(tmp_path, "deploy[1]/SKILL.md") == ["deploy[1]/SKILL.md"]


def test_existing_directory_with_glob_characters_is_not_a_pattern(
    tmp_path: Path,
) -> None:
    _touch(tmp_path, "deploy[1]/SKILL.md", "deploy1/SKILL.md")
    assert _expand(tmp_path, "deploy[1]") == ["deploy[1]/SKILL.md"]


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
