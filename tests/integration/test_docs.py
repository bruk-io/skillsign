"""Check the published pages against the command line they describe.

Nothing here signs or reaches the network: each command is only parsed, and the
sample output is compared with what the command prints for the test trust root.
The links of the built pages are checked only when SKILLSIGN_DOCS_BUILT=1 says
that _build/ was just built, as ./entrypoint check does after ``make build``. A
_build/ left from an earlier build says nothing about the tree as it is now.
"""

import html
import importlib
import json
import os
import re
import shlex
import tomllib
from collections.abc import Iterator
from html.parser import HTMLParser
from itertools import pairwise
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from urllib.parse import unquote, urlsplit

import click
import pytest
from click.testing import CliRunner

from skillsign.app import cli
from tests.integration.conftest import setup_files
from tests.integration.fake_edges import SIGNER_URL, fake_edges

pytestmark = pytest.mark.integration

ROOT = Path(__file__).resolve().parents[2]
# docs/cycles/ holds dated records, which keep the commands of their time
PAGES = [
    ROOT / "README.md",
    *sorted((ROOT / "site").glob("*.html")),
    *sorted((ROOT / "docs").glob("*.md")),
]
MODELS = sorted((ROOT / "architecture").rglob("*.likec4"))
BUILD = ROOT / "_build"
# Links that name a path of the tree, or of the deployed build
TREE_LINKS = (
    "https://github.com/bruk-io/skillsign/blob/main/",
    "https://github.com/bruk-io/skillsign/tree/main/",
)
BUILD_LINK = "https://skillsign.ai/latest/"
PROJECT: dict[str, Any] = tomllib.loads((ROOT / "pyproject.toml").read_text())[
    "project"
]
VERSION: str = PROJECT["version"]
PYTHON = PROJECT["requires-python"].removeprefix(">=")

_FENCE = re.compile(r"^([ \t]*)```[^\n]*\n(.*?)^\1```", re.MULTILINE | re.DOTALL)
_HTML_BLOCK = re.compile(r"<(bh-code-block|pre)\b[^>]*>(.*?)</\1>", re.DOTALL)
# A command block and, after it, the block that shows what the command prints
_CODE_BLOCK = re.compile(r"<bh-code-block\b([^>]*)>(.*?)</bh-code-block>", re.DOTALL)
_TAG = re.compile(r"</?[a-z][a-z0-9-]*(?:\s[^<>]*)?/?>")
_COMMAND = re.compile(r"(?:uv run )?(?:\S*/)?skillsign(?:\s|$)")
# A hook registration, with "skillsign" as its command or as the script it runs
_HOOK_ARGS = re.compile(r'"args":\s*(\[[^\]]*"hook"[^\]]*\])')
_RUNS = re.compile(r"Runs:\s*(skillsign [^'\n]*)")
# What --version prints, at the start of a line of a sample
_SHOWN_VERSION = re.compile(r"^skillsign(?:, version)? (\d+\.\d+\.\d+)", re.MULTILINE)


def code_blocks(page: Path) -> list[str]:
    """Return the text of each code block of a Markdown or HTML page."""
    text = page.read_text()
    if page.suffix == ".md":
        return [match[2] for match in _FENCE.finditer(text)]
    return [
        html.unescape(_TAG.sub("", match[2])) for match in _HTML_BLOCK.finditer(text)
    ]


def commands_in(block: str) -> Iterator[list[str]]:
    """Yield the arguments of each skillsign command not marked as planned."""
    comment = ""
    for line in block.replace("\\\n", " ").splitlines():
        line = line.strip().removeprefix("$ ")
        if line.startswith("#"):
            comment = line
            continue
        planned = "planned" in f"{comment} {line}".lower()
        comment = ""
        if planned:
            continue
        for part in line.split(" && "):
            # "skillsign, version 1.2.3" is what --version prints, not a command
            if not _COMMAND.match(part):
                continue
            words = shlex.split(part, comments=True)
            start = 3 if words[:2] == ["uv", "run"] else 1
            args = words[start:]
            yield args


def hook_commands_in(block: str) -> Iterator[list[str]]:
    """Yield the arguments of each hook registration in a block of settings."""
    for match in _HOOK_ARGS.finditer(block):
        args = json.loads(match[1])
        yield args[args.index("hook") :]


def published_commands() -> list[tuple[str, list[str]]]:
    """Return every command of the pages and diagrams, each with where it is."""
    found = [
        (str(page.relative_to(ROOT)), args)
        for page in PAGES
        for block in code_blocks(page)
        for args in [*commands_in(block), *hook_commands_in(block)]
    ]
    found += [
        (str(model.relative_to(ROOT)), shlex.split(match[1])[1:])
        for model in MODELS
        for match in _RUNS.finditer(model.read_text())
    ]
    return found


def parse(args: list[str]) -> tuple[click.Context, str]:
    """Parse a command line without running it.

    Returns the context of the command reached and its name, such as "verify" or
    "hook claude-code". Raises what Click raises for a line it refuses.
    """
    ctx = cli.make_context("skillsign", list(args))
    command: click.Command = cli
    names: list[str] = []
    while isinstance(command, click.Group):
        rest = [*ctx._protected_args, *ctx.args]  # noqa: SLF001
        name, found, rest = command.resolve_command(ctx, rest)
        assert name is not None and found is not None
        names.append(name)
        command = found
        ctx = command.make_context(name, rest, parent=ctx)
    return ctx, " ".join(names)


def check_command(args: list[str]) -> None:
    """Fail unless Click accepts the line and a verification names its trust."""
    try:
        ctx, name = parse(args)
    except click.exceptions.Exit as done:
        assert done.exit_code == 0
        return
    if name in ("verify", "hook claude-code"):
        given = {key for key, value in ctx.params.items() if value}
        assert (
            "policy_file" in given
            or "signer_org" in given
            or {"signer", "signer_issuer"} <= given
        ), f"no trusted signer is named: {shlex.join(args)}"


def make_files(args: list[str]) -> None:
    """Create the files that a command line names, so that Click finds them."""
    for arg in args:
        if arg.endswith("SKILL.md") and not any(c in arg for c in "*?["):
            path = Path(arg)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.touch()


@pytest.fixture
def workdir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Work in a directory with room beside it, as a clone has."""
    path = tmp_path / "skillsign"
    path.mkdir()
    monkeypatch.chdir(path)
    return path


def test_commands_are_found_in_every_kind_of_page() -> None:
    sources = {source for source, _ in published_commands()}

    assert {
        "README.md",
        "site/getting-started.html",
        "docs/index.md",
        "docs/spec.md",
    } <= sources
    assert any(source.startswith("architecture/") for source in sources)


@pytest.mark.parametrize(
    ("source", "args"),
    published_commands(),
    ids=[f"{source}: {shlex.join(args)}" for source, args in published_commands()],
)
def test_published_command_parses(source: str, args: list[str], workdir: Path) -> None:
    make_files(args)

    check_command(args)


@pytest.mark.parametrize(
    "line",
    [
        "verify ./SKILL.md",
        "verify --signer you@example.com ./SKILL.md",
        "verify --signer-issuer https://github.com/login/oauth ./SKILL.md",
        "hook claude-code",
    ],
)
def test_a_command_that_names_no_trust_fails(line: str, workdir: Path) -> None:
    args = shlex.split(line)
    make_files(args)

    with pytest.raises(AssertionError, match="no trusted signer"):
        check_command(args)


@pytest.mark.parametrize(
    "line",
    [
        "verify --no-such-option --signer-org my-org ./SKILL.md",
        "verify --signer-org my-org --quiet ./SKILL.md",
        "frobnicate",
    ],
)
def test_a_command_that_click_refuses_fails(line: str, workdir: Path) -> None:
    args = shlex.split(line)
    make_files(args)

    with pytest.raises(click.UsageError):
        check_command(args)


def test_a_command_marked_planned_is_skipped() -> None:
    block = "# Planned\nskillsign verify --emit-canonical x\n$ skillsign auth status\n"

    assert list(commands_in(block)) == [["auth", "status"]]


def copyable_blocks(page: Path) -> list[str]:
    """Return the text of each block of a page that has a copy button.

    Every fenced block of a Markdown page has one, on GitHub and in the docs.
    """
    if page.suffix == ".md":
        return code_blocks(page)
    return [
        html.unescape(_TAG.sub("", text))
        for attrs, text in _CODE_BLOCK.findall(page.read_text())
        if "copy-button" in attrs
    ]


def test_no_copyable_block_holds_a_prompt() -> None:
    site = [page for page in PAGES if page.suffix == ".html"]
    prompted = {
        str(page.relative_to(ROOT)): block
        for page in PAGES
        for block in copyable_blocks(page)
        if re.search(r"^\s*\$ ", block, re.MULTILINE)
    }

    assert any(copyable_blocks(page) for page in site)
    assert prompted == {}


@pytest.mark.parametrize("page", PAGES, ids=lambda page: str(page.relative_to(ROOT)))
def test_no_page_states_another_python_version(page: Path) -> None:
    stated = re.findall(r"(?:Python|--python)\s+(\d+\.\d+)", page.read_text())

    assert set(stated) <= {PYTHON}


def test_every_version_shown_is_the_package_version() -> None:
    samples = [
        version
        for page in PAGES
        for block in code_blocks(page)
        for version in _SHOWN_VERSION.findall(block)
    ]
    badges = [
        version
        for page in PAGES
        for version in re.findall(r"<bh-badge[^>]*>v([\d.]+)", page.read_text())
    ]

    assert samples and badges
    assert set(samples + badges) == {VERSION}


def test_the_ci_example_on_the_site_is_the_one_in_the_repository() -> None:
    page = ROOT / "site" / "getting-started.html"
    workflow = (ROOT / "example" / "ci" / "verify-skills.yml").read_text()

    (shown,) = [b for b in code_blocks(page) if b.startswith("# Verify every")]

    assert shown.rstrip() == workflow.rstrip()


def test_the_specification_shows_the_command_of_the_ci_example() -> None:
    workflow = (ROOT / "example" / "ci" / "verify-skills.yml").read_text()

    def verifications(text: str) -> list[list[str]]:
        return [args for args in commands_in(text) if args[:1] == ["verify"]]

    (expected,) = verifications(workflow.split("run: |")[-1])
    shown = [
        args
        for block in code_blocks(ROOT / "docs" / "spec.md")
        for args in verifications(block)
    ]

    assert expected in shown


def samples_of(command: str) -> list[tuple[list[str], str]]:
    """Return each command of the site that is shown with its output.

    The output is in the block after the command's, which is named "output".
    """
    found = []
    for page in PAGES:
        blocks = _CODE_BLOCK.findall(page.read_text())
        for (_, shown), (attrs, output) in pairwise(blocks):
            if 'filename="output"' not in attrs:
                continue
            joined = html.unescape(shown).strip().replace("\\\n", " ")
            line = joined.splitlines()[-1]
            if line.startswith(f"uv run skillsign {command}"):
                found.append((shlex.split(line)[3:], html.unescape(output).strip()))
    return found


def run(args: list[str], **edges: Any) -> str:
    """Return what a command prints, with edges that reach nothing."""
    result = CliRunner().invoke(cli, args, obj={"edges": fake_edges(**edges)})
    assert result.exit_code == 0, result.output
    return result.output.strip()


def test_the_version_samples_are_what_the_command_prints() -> None:
    samples = samples_of("--version")

    assert samples
    for args, output in samples:
        assert run(args) == output


def test_the_verify_samples_are_what_the_command_prints(workdir: Path) -> None:
    samples = [s for s in samples_of("verify") if ": VERIFIED" in s[1]]
    skill = workdir.parent / "my-skill"
    skill.mkdir()
    setup_files(
        skill,
        signer="you@example.com",
        issuer="https://github.com/login/oauth",
        skill_id="github.com/your-name/my-skill",
        skill_version="1.0.0",
    )

    assert samples
    for args, output in samples:
        assert run(args) == output


def test_the_sign_samples_are_what_the_command_prints(workdir: Path) -> None:
    samples = samples_of("sign")
    skill = workdir.parent / "my-skill"
    skill.mkdir()
    (skill / "SKILL.md").write_text("# My skill\n")
    (skill / "skillsign.yaml").write_text(
        "skill_id: github.com/your-name/my-skill\nskill_version: 1.0.0\n"
    )

    assert samples
    for args, output in samples:
        # The test signer is a workflow, where the page shows a person
        assert run(args) == output.replace("you@example.com", SIGNER_URL)


def test_the_auth_login_samples_are_what_the_command_prints() -> None:
    samples = samples_of("auth login")
    token = SimpleNamespace(
        identity="you@example.com",
        federated_issuer="https://github.com/login/oauth",
    )

    assert samples
    for args, output in samples:
        assert run(args, identity_token=lambda: token) == output


class _Links(HTMLParser):
    """Collect what the tags of a page link to."""

    def __init__(self) -> None:
        super().__init__()
        self.found: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        for name, value in attrs:
            if name in ("href", "src") and value:
                self.found.append(value)


def html_links(text: str) -> list[str]:
    """Return the targets of a page's tags and of its scripted redirects."""
    parser = _Links()
    parser.feed(text)
    return parser.found + re.findall(r"window\.location\.href\s*=\s*'([^']*)'", text)


def markdown_links(text: str) -> list[str]:
    """Return the targets of the links of a Markdown page."""
    return re.findall(r"\]\(([^)\s]+)\)", text)


def target_of(link: str, page: Path, *, build: Path) -> Path | None:
    """Return the file a link needs, or None for a link that is not checked.

    A directory stands for its index.html.
    """
    for prefix in TREE_LINKS:
        if link.startswith(prefix):
            return ROOT / unquote(urlsplit(link.removeprefix(prefix)).path)
    if link.startswith(BUILD_LINK):
        path = build / unquote(urlsplit(link.removeprefix(BUILD_LINK)).path)
    else:
        parts = urlsplit(link)
        if parts.scheme or parts.netloc or not parts.path:
            return None
        relative = unquote(parts.path)
        if relative.startswith("/latest/"):
            path = build / relative.removeprefix("/latest/")
        elif relative.startswith("/"):
            # Served under a version's directory, so it leads nowhere
            return build / "no such page" / relative.lstrip("/")
        else:
            path = page.parent / relative
    return path / "index.html" if path.is_dir() else path


def broken_links(page: Path, links: list[str], *, build: Path) -> list[str]:
    """Return the links of a page that lead to nothing."""
    return [
        link
        for link in links
        if (target := target_of(link, page, build=build)) is not None
        and not target.exists()
    ]


def require_build() -> None:
    """Skip unless a build was just made, and fail if it is not there."""
    if os.environ.get("SKILLSIGN_DOCS_BUILT") != "1":
        pytest.skip("SKILLSIGN_DOCS_BUILT=1 is not set: nothing says _build/ is new")
    if not BUILD.is_dir():
        pytest.fail(f"{BUILD} does not exist: run make build")


def test_every_link_in_the_built_pages_leads_somewhere() -> None:
    require_build()
    # The LikeC4 app's own files are not ours to check
    pages = [
        page
        for page in BUILD.rglob("*.html")
        if page.relative_to(BUILD).parts[0] != "architecture"
    ]
    broken = {
        str(page.relative_to(BUILD)): found
        for page in pages
        if (found := broken_links(page, html_links(page.read_text()), build=BUILD))
    }

    assert pages
    assert (BUILD / "architecture" / "index.html").is_file()
    assert broken == {}


def test_every_link_in_the_readme_leads_somewhere() -> None:
    readme = ROOT / "README.md"
    links = markdown_links(readme.read_text())
    deployed = [link for link in links if link.startswith(BUILD_LINK)]
    others = [link for link in links if link not in deployed]

    assert deployed
    assert broken_links(readme, others, build=BUILD) == []


def test_every_link_in_the_readme_to_the_site_is_in_the_build() -> None:
    require_build()
    readme = ROOT / "README.md"

    assert broken_links(readme, markdown_links(readme.read_text()), build=BUILD) == []


@pytest.mark.parametrize(
    "link",
    [
        "missing.html",
        "docs/",
        "/getting-started.html",
        "/latest/missing/",
        "https://skillsign.ai/latest/missing/",
        "https://github.com/bruk-io/skillsign/blob/main/missing.md",
    ],
)
def test_a_link_that_leads_nowhere_is_found(link: str, tmp_path: Path) -> None:
    page = tmp_path / "index.html"
    page.write_text(f'<a href="{link}">x</a>')
    (tmp_path / "docs").mkdir()

    assert broken_links(page, html_links(page.read_text()), build=tmp_path) == [link]


def test_the_links_that_lead_somewhere_pass(tmp_path: Path) -> None:
    page = tmp_path / "index.html"
    page.write_text(
        '<a href="#top">x</a><a href="https://example.com/x">x</a>'
        '<a href="docs/">x</a><a href="/latest/docs/#a">x</a>'
        "<button onclick=\"window.location.href='docs/index.html'\">x</button>"
    )
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "index.html").touch()

    assert broken_links(page, html_links(page.read_text()), build=tmp_path) == []


def test_the_draft_advisory_is_not_part_of_the_built_site() -> None:
    advisory = ROOT / "docs" / "advisory-v0.2.0.md"
    excluded = (ROOT / "mkdocs.yml").read_text().partition("exclude_docs: |")[2]

    assert "not been published as a GitHub security advisory" in advisory.read_text()
    assert f"  {advisory.name}\n" in excluded.partition("\n\n")[0] + "\n"


def test_the_changelog_names_library_parts_that_exist() -> None:
    changelog = (ROOT / "CHANGELOG.md").read_text()
    rows = [line for line in changelog.splitlines() if line.startswith("| `")]
    now = " ".join(row.split("|")[2] for row in rows)
    names = re.findall(r"`(skillsign\.[a-z_.]+)\.([A-Za-z_]+)", now)

    assert f"## {VERSION} " in changelog
    assert names
    for module, name in names:
        assert hasattr(importlib.import_module(module), name), f"{module}.{name}"
    assert (
        broken_links(ROOT / "CHANGELOG.md", markdown_links(changelog), build=BUILD)
        == []
    )
