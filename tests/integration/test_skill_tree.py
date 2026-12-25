"""Integration tests for the walk of a skill directory, on a real filesystem."""

import hashlib
import os
import socket
import sys
from collections.abc import Iterator
from pathlib import Path

import pytest

from skillsign.domain import skill_tree
from skillsign.domain.errors import SkillSignError
from skillsign.domain.skill_tree import RefusedEntry
from skillsign.infra import skill_tree as walking
from skillsign.presentation.skills import find_sidecar, read_skill_tree


def _write(path: Path, content: bytes = b"x") -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)
    return path


@pytest.fixture
def skill(tmp_path: Path) -> Path:
    """Return the SKILL.md of a skill directory that holds only it."""
    return _write(tmp_path / "skill" / "SKILL.md", b"# Skill\n")


def _paths(skill_file: Path) -> list[str]:
    return [entry.path for entry in read_skill_tree(skill_file).entries]


def test_every_file_is_listed_with_its_hash(skill: Path) -> None:
    root = skill.parent
    for name in (".env", ".git/config", "a/b/c.txt", "other/SKILL.md.skillsign"):
        _write(root / name, name.encode())
    _write(root / "nested.SKILL.md.skillsign")
    (root / "empty" / "deeper").mkdir(parents=True)

    tree = read_skill_tree(skill)

    assert [entry.path for entry in tree.entries] == [
        ".env",
        ".git/config",
        "SKILL.md",
        "a/b/c.txt",
        "nested.SKILL.md.skillsign",
        "other/SKILL.md.skillsign",
    ]
    assert tree.entries[0].sha256 == hashlib.sha256(b".env").hexdigest()
    assert tree.refused == ()
    assert tree.limit is None


@pytest.mark.parametrize("name", ["SKILL.md.skillsign", "skill.MD.SkillSign"])
def test_only_the_root_sidecar_is_left_out(skill: Path, name: str) -> None:
    sidecar = _write(skill.parent / name)
    assert find_sidecar(skill).path == sidecar
    assert _paths(skill) == ["SKILL.md"]


def test_missing_sidecar_is_named_after_the_file_on_disk(skill: Path) -> None:
    location = find_sidecar(skill)
    assert location.path == skill.parent / "SKILL.md.skillsign"
    assert location.matches == ()


@pytest.mark.parametrize("bits", [0o100, 0o010, 0o001])
def test_any_execute_bit_is_executable(skill: Path, bits: int) -> None:
    script = _write(skill.parent / "run.sh")
    script.chmod(0o600 | bits)
    executable = {e.path: e.executable for e in read_skill_tree(skill).entries}
    assert executable == {"SKILL.md": False, "run.sh": True}


def test_skill_reached_through_a_linked_directory_is_walked(
    skill: Path, tmp_path: Path
) -> None:
    link = tmp_path / "linked"
    link.symlink_to(skill.parent, target_is_directory=True)
    assert _paths(link / "SKILL.md") == ["SKILL.md"]


@pytest.mark.parametrize("target", ["SKILL.md", ".", "nothing"])
def test_link_is_refused_and_not_followed(skill: Path, target: str) -> None:
    (skill.parent / "link").symlink_to(target)
    tree = read_skill_tree(skill)
    assert tree.refused == (RefusedEntry("link", "symbolic link"),)
    assert [entry.path for entry in tree.entries] == ["SKILL.md"]


def test_fifo_is_refused_without_blocking(skill: Path) -> None:
    os.mkfifo(skill.parent / "pipe")
    assert read_skill_tree(skill).refused == (RefusedEntry("pipe", "special file"),)


@pytest.fixture
def unix_socket(skill: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """Put a socket named ``sock`` in the skill."""
    # A socket's path has a short length limit, so bind it by a relative name
    monkeypatch.chdir(skill.parent)
    with socket.socket(socket.AF_UNIX) as server:
        server.bind("sock")
        yield


def test_socket_is_refused(skill: Path, unix_socket: None) -> None:
    assert read_skill_tree(skill).refused == (RefusedEntry("sock", "special file"),)


def test_name_with_a_newline_is_refused(skill: Path) -> None:
    _write(skill.parent / "a\nb")
    _write(skill.parent / "dir\n" / "f")
    assert [entry.path for entry in read_skill_tree(skill).refused] == [
        "a\nb",
        "dir\n/f",
    ]


@pytest.mark.parametrize("kind", ["link", "dangling", "fifo", "directory"])
def test_sidecar_that_is_not_a_regular_file_is_refused(skill: Path, kind: str) -> None:
    sidecar = skill.parent / "SKILL.md.skillsign"
    if kind == "link":
        sidecar.symlink_to("SKILL.md")
    elif kind == "dangling":
        sidecar.symlink_to("nothing")
    elif kind == "fifo":
        os.mkfifo(sidecar)
    else:
        sidecar.mkdir()
    assert read_skill_tree(skill).refused == (
        RefusedEntry("SKILL.md.skillsign", "sidecar that is not a regular file"),
    )


def test_two_sidecar_names_are_refused(skill: Path) -> None:
    _write(skill.parent / "SKILL.md.skillsign")
    second = skill.parent / "skill.md.skillsign"
    if second.exists():
        pytest.skip("filesystem ignores case")
    _write(second)
    assert [entry.path for entry in read_skill_tree(skill).refused] == [
        "SKILL.md.skillsign",
        "skill.md.skillsign",
    ]


def test_file_limit(skill: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(skill_tree, "MAX_FILES", 3)
    _write(skill.parent / "a")
    _write(skill.parent / "b")
    _write(skill.parent / "SKILL.md.skillsign")
    assert read_skill_tree(skill).limit is None
    _write(skill.parent / "c")
    assert read_skill_tree(skill).limit == "more than 3 files"


@pytest.mark.parametrize("kind", ["directory", "link"])
def test_entry_limit_counts_every_kind(
    skill: Path, monkeypatch: pytest.MonkeyPatch, kind: str
) -> None:
    monkeypatch.setattr(skill_tree, "MAX_ENTRIES", 20)
    for number in range(19):
        entry = skill.parent / f"e{number:02}"
        if kind == "directory":
            entry.mkdir()
        else:
            entry.symlink_to("nothing")
    assert read_skill_tree(skill).limit is None
    (skill.parent / "one-more").mkdir()
    assert read_skill_tree(skill).limit == "more than 20 entries"


def test_depth_limit(skill: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(skill_tree, "MAX_DEPTH", 3)
    _write(skill.parent / "1" / "2" / "3" / "f")
    assert read_skill_tree(skill).limit is None
    (skill.parent / "1" / "2" / "3" / "4").mkdir()
    assert read_skill_tree(skill).limit == "more than 3 directories below the skill"


def test_content_limit_stops_reading(
    skill: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(skill_tree, "MAX_BYTES", 1000)
    _write(skill.parent / "a.bin", b"a" * 600)
    _write(skill.parent / "b.bin", b"b" * 100_000)
    read: list[int] = []
    real_read = os.read

    def counting_read(fd: int, size: int) -> bytes:
        chunk = real_read(fd, size)
        read.append(len(chunk))
        return chunk

    monkeypatch.setattr(walking.os, "read", counting_read)
    assert read_skill_tree(skill).limit == "more than 1000 bytes of content"
    assert sum(read) == 1001


@pytest.mark.skipif(
    sys.platform == "win32" or os.geteuid() == 0, reason="permissions do not apply"
)
@pytest.mark.parametrize("kind", ["file", "directory"])
def test_unreadable_entry_raises_with_exit_10(skill: Path, kind: str) -> None:
    locked = skill.parent / "locked"
    if kind == "file":
        _write(locked)
    else:
        locked.mkdir()
    locked.chmod(0)
    try:
        with pytest.raises(SkillSignError) as exc_info:
            read_skill_tree(skill)
    finally:
        locked.chmod(0o700)
    assert exc_info.value.exit_code == 10
