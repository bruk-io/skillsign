"""Run scripts/check-pins on temporary workflow directories."""

import subprocess
from pathlib import Path

import pytest

pytestmark = pytest.mark.integration

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "check-pins"
SHA = "0123456789abcdef0123456789abcdef01234567"
DIGEST = "sha256:" + "ab" * 32
HEADER = "jobs:\n  a:\n    steps:\n"


def run(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    """Run the script from the directory that local references start at."""
    return subprocess.run(
        [str(SCRIPT), *args], cwd=root, check=False, capture_output=True, text=True
    )


def write(root: Path, name: str, text: str) -> None:
    """Write a file below the root."""
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode())


def workflow(root: Path, step: str) -> subprocess.CompletedProcess[str]:
    """Check a workflow whose only step, on line 4, is the one given."""
    write(root, ".github/workflows/ci.yml", HEADER + step + "\n")
    return run(root)


@pytest.mark.parametrize(
    "step",
    [
        f"      - uses: actions/checkout@{SHA}",
        f"      - uses: actions/checkout@{SHA} # v7.0.1",
        f'      - uses: "actions/checkout@{SHA}" # v7.0.1',
        f"      - uses: 'actions/checkout@{SHA}'",
        f"        uses: owner/repo/path@{SHA}\r",
        f"      - uses: docker://alpine@{DIGEST}",
        "      # - uses: actions/checkout@v4",
        "      - run: make # uses: nothing",
        "      - run: 'echo statuses: write'",
        "      - name: Bruk's build [1",
        "      - name: 'it''s # {'",
        """      - name: "a \\" # [" # "unclosed""",
        "      - with: {branches: [main, 'a}b'], n: \"]\"}",
        '      - run: |\n          echo "a\n\n          x: {',
        "      - run: >- # folded\n          echo 'a",
        '      - |\n        "a',
    ],
)
def test_pinned_or_irrelevant_line_passes(tmp_path: Path, step: str) -> None:
    result = workflow(tmp_path, step)

    assert (result.returncode, result.stdout, result.stderr) == (0, "", "")


@pytest.mark.parametrize(
    "step",
    [
        "      - uses: actions/checkout@v4",
        "      - uses: actions/checkout@main",
        "      - uses: actions/checkout@0123456",
        "      - uses: actions/checkout",
        f"      - uses: actions/checkout@{SHA}8",
        f"      - uses: actions/checkout@{SHA}-rc",
        f"      - uses: actions/checkout@{SHA}#v4",
        '      - uses: "actions/checkout@v4"',
        "      - uses: docker://alpine:3",
        f"      - uses: docker://alpine@{SHA}",
    ],
)
def test_unpinned_reference_fails(tmp_path: Path, step: str) -> None:
    result = workflow(tmp_path, step)

    assert result.returncode == 1
    assert result.stdout.startswith(".github/workflows/ci.yml:4: ")


@pytest.mark.parametrize(
    "step",
    [
        "      - {uses: actions/checkout@v4}",
        "      - {name: 'a #', uses: actions/checkout@v4}",
        '      - "uses": actions/checkout@v4',
        "      - 'uses' : actions/checkout@v4",
        "      - uses : actions/checkout@v4",
        "      - Uses: actions/checkout@v4",
        "      - uses:\n          actions/checkout@v4",
        "      - ? uses\n        : actions/checkout@v4",
        "      - ?\n          uses\n        : actions/checkout@v4",
        '      - "u\\x73es": actions/checkout@v4',
        f"      - name: a\r        uses: actions/checkout@{SHA}",
    ],
)
def test_uses_in_another_form_fails(tmp_path: Path, step: str) -> None:
    result = workflow(tmp_path, step)

    assert result.returncode == 1
    assert result.stdout.startswith(".github/workflows/ci.yml:4: ")


@pytest.mark.parametrize(
    "step",
    [
        """      - {name: "a\n    # b", uses: actions/checkout@v4}""",
        """      - {name: "a\n    b # c", uses: actions/checkout@v4}""",
        "      - {name: 'a\\n    # b', uses: actions/checkout@v4}",
        '''      - name: "a\n    b"''',
        '''      - name: !!str &n "a\n    b"''',
        "      - {name: a, ?\n          uses\n        : actions/checkout@v4}",
        "      - with: [a,\n          b]",
    ],
)
def test_string_or_collection_left_open_fails(tmp_path: Path, step: str) -> None:
    result = workflow(tmp_path, step)

    assert result.returncode == 1
    assert result.stdout.startswith(".github/workflows/ci.yml:4: ")


@pytest.mark.parametrize(
    "step",
    [
        """      - run: |\n          echo\n        name: "a""",
        """      - run: |\n        name: "a""",
        """      - name: a |\n          b\n      - name: "a""",
        """      - |\n       x\n      - name: "a""",
    ],
)
def test_open_string_after_a_block_scalar_fails(tmp_path: Path, step: str) -> None:
    result = workflow(tmp_path, step)

    assert result.returncode == 1
    assert "left open" in result.stdout


@pytest.mark.parametrize("separator", ["\x85", "\u2028", "\u2029"])
def test_other_line_break_fails(tmp_path: Path, separator: str) -> None:
    result = workflow(tmp_path, f"      # a{separator}      - uses: a/b@v1")

    assert result.returncode == 1
    assert result.stdout.startswith(".github/workflows/ci.yml:4: ")


@pytest.mark.parametrize(
    "step",
    [
        # "a:" then a quote is one plain scalar, so the string opens after it.
        """      - {with: {ref: a:"b, path: "# }}\n          # "}, uses: a/b@v4}""",
        """      - {with: {ref: a:'b, path: '# }}\n          # '}, uses: a/b@v4}""",
        """      - {name: x, :"y\n    # ", uses: a/b@v4}""",
        # An anchor or a tag that a flow collection or a quote ends early.
        """      - n: &a{?"\n          # ", uses: a/b@v4}""",
        """      - n: &a["\n          # "]""",
        """      - n: !t{"\n          # ": 1}""",
        # "?" before a quote is a key indicator to some readers.
        """      - {?"}\n          # ": 1, uses: a/b@v4}""",
    ],
)
def test_form_that_readers_disagree_about_fails(tmp_path: Path, step: str) -> None:
    result = workflow(tmp_path, step)

    assert result.returncode == 1
    assert result.stdout.startswith(".github/workflows/ci.yml:4: ")


@pytest.mark.parametrize(
    "step",
    [
        """      - with: {"a":"b", c: [d]}""",
        "      - with: {url: http://example.com:80/x, n: a:b}",
        "      - with: &with-1.x {a: !!str b}",
    ],
)
def test_readable_flow_and_anchor_forms_pass(tmp_path: Path, step: str) -> None:
    result = workflow(tmp_path, step)

    assert (result.returncode, result.stdout, result.stderr) == (0, "", "")


@pytest.mark.parametrize(
    "step",
    [
        "      - *u : actions/checkout@v4",
        "      - name: &u.x uses\n        *u.x : actions/checkout@v4",
        "      - with: [*u.x : actions/checkout@v4]",
    ],
)
def test_alias_as_a_key_fails(tmp_path: Path, step: str) -> None:
    result = workflow(tmp_path, step)

    assert result.returncode == 1
    assert "ci.yml:" in result.stdout


def test_byte_order_mark_does_not_hide_the_first_line(tmp_path: Path) -> None:
    write(tmp_path, "flows/a.yml", '\ufeff{name: "a\n# ", uses: a/b@v1}\n')

    result = run(tmp_path, "flows")

    assert result.returncode == 1
    assert result.stdout.startswith("flows/a.yml:1: ")


@pytest.mark.parametrize(
    "step",
    [
        f"      - uses: a/b@{SHA}\n          and-more",
        f"      - uses: a/b@{SHA}\n\n          and-more",
        f"      - uses: a/b\n          @{SHA}",
        f"      - uses: a/b@v4\n          @{SHA}",
        f"      - uses: a/b@{SHA}\n          # note\n      - uses: a/b@v4",
        f"      - uses:\n          a/b@{SHA}",
        f"      - uses: >-\n          a/b@{SHA}",
        f'      - uses: "a/b@{SHA}\n          "',
    ],
)
def test_value_not_on_its_own_line_alone_fails(tmp_path: Path, step: str) -> None:
    result = workflow(tmp_path, step)

    assert result.returncode == 1
    assert result.stdout.startswith(".github/workflows/ci.yml:")


def test_bare_value_continued_on_the_next_line_names_the_uses_line(
    tmp_path: Path,
) -> None:
    result = workflow(tmp_path, f"      - uses: a/b@{SHA}\n          and-more")

    assert result.stdout.startswith(".github/workflows/ci.yml:4: cannot read this uses")


@pytest.mark.parametrize(
    "text",
    [
        HEADER + "      - run: echo statuses: write\n",
        HEADER + "      - run: a\n     bad: indent\n",
        HEADER + "\t- run: a tab\n",
        HEADER + "      - run: *nothing\n",
        HEADER + "      - run: &a x\n      - run: *a\n",
        "a: \x00\n",
        "",
        "# only a comment\n",
        "just a string\n",
        "a: 1\n---\nb: 2\n",
        "? [uses]\n: a/b@v1\n",
        "!!binary dXNlcw==: a/b@v1\n",
        "- uses: {a: b}\n",
        "[" * 5000,
    ],
)
def test_unparseable_or_unexpected_yaml_fails(tmp_path: Path, text: str) -> None:
    write(tmp_path, "flows/a.yml", text)

    result = run(tmp_path, "flows")

    assert result.returncode == 1
    assert result.stdout.startswith("flows/a.yml:")


def test_file_that_is_not_utf8_fails(tmp_path: Path) -> None:
    (tmp_path / "flows").mkdir()
    (tmp_path / "flows" / "a.yml").write_bytes("- uses: a/b@v1\n".encode("utf-16"))

    result = run(tmp_path, "flows")

    assert result.returncode == 1
    assert result.stdout.startswith("flows/a.yml:1: ")


def test_every_failure_is_reported_in_yaml_files_too(tmp_path: Path) -> None:
    write(tmp_path, "flows/a.yml", "- uses: a/b@v1\n- uses: a/b@v2\n")
    write(tmp_path, "flows/b.yaml", "- uses: a/b@v3")

    result = run(tmp_path, "flows")

    assert result.returncode == 1
    where = [line.split(": ")[0] for line in result.stdout.splitlines()]
    assert where == ["flows/a.yml:1", "flows/a.yml:2", "flows/b.yaml:1"]


@pytest.mark.parametrize("name", ["action.yml", "action.yaml"])
def test_local_action_using_a_tagged_one_fails(tmp_path: Path, name: str) -> None:
    write(tmp_path, f".github/actions/outer/{name}", "- uses: ./inner\n")
    write(tmp_path, "inner/action.yml", "- uses: a/b@v1\n- uses: ./inner\n")

    result = workflow(tmp_path, "      - uses: ./.github/actions/outer")

    assert result.returncode == 1
    assert result.stdout.splitlines() == [
        "./inner/action.yml:1: not pinned to a commit SHA: a/b@v1"
    ]


def test_local_workflow_is_followed(tmp_path: Path) -> None:
    write(tmp_path, "shared/build.yml", "- uses: a/b@v1\n")

    result = workflow(tmp_path, "      - uses: ./shared/build.yml")

    assert result.returncode == 1
    assert result.stdout.startswith("./shared/build.yml:1: ")


def test_missing_local_action_fails(tmp_path: Path) -> None:
    result = workflow(tmp_path, "      - uses: ./.github/actions/gone")

    assert result.returncode == 1
    assert result.stdout.startswith(".github/workflows/ci.yml:4: ")


@pytest.mark.parametrize("make", [True, False])
def test_directory_without_workflows_fails(tmp_path: Path, make: bool) -> None:
    if make:
        (tmp_path / ".github" / "workflows").mkdir(parents=True)

    result = run(tmp_path)

    assert result.returncode == 1
    assert "no workflow files" in result.stderr


def test_repository_workflows_are_pinned() -> None:
    result = run(SCRIPT.parents[1])

    assert (result.returncode, result.stdout, result.stderr) == (0, "", "")
