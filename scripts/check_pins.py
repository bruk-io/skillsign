"""Find uses entries that are not pinned. Run it through scripts/check-pins.

The YAML is read by a parser, which decides what is a uses key. Each one must
also be written as "uses: value" on one line, and the value on that line must be
the value the parser read. Anything this cannot read is a failure.
"""

import os
import re
import sys

from ruamel.yaml import YAML
from ruamel.yaml.error import MarkedYAMLError, YAMLError
from ruamel.yaml.events import AliasEvent
from ruamel.yaml.nodes import MappingNode, Node, ScalarNode, SequenceNode

# A line that holds "uses: value", bare or quoted, then at most a comment.
USES_LINE = re.compile(
    r"[ \t]*(?:-[ \t]+)?uses:[ \t]+"
    r"""(?:"([^"]*)"|'([^']*)'|([^ \t"'#]+))"""
    r"(?:[ \t]+#.*)?[ \t]*"
)
COMMIT = re.compile(r"\S+@[0-9a-fA-F]{40}")
IMAGE = re.compile(r"docker://\S+@sha256:[0-9a-fA-F]{64}")
# The tags a plain or quoted key can have. Another one, such as !!binary, could
# make the key spell something other than its text.
KEY_TAGS = {
    f"tag:yaml.org,2002:{name}"
    for name in ("str", "int", "float", "bool", "null", "merge", "timestamp")
}
# Some YAML readers end a line at these and others do not.
OTHER_BREAKS = ("\r", "\x85", "\u2028", "\u2029")
LEFT_OPEN = (
    "cannot read a quoted string or flow collection left open at the end of the line"
)

# A line number, counted from 1, and what is wrong there.
Failure = tuple[int, str]
# A line number and the value of the uses entry on it.
Reference = tuple[int, str]


def split_lines(text: str) -> tuple[list[str], list[Failure]]:
    """Split text at LF or CRLF, and report what no two readers agree about."""
    lines = [line.removesuffix("\r") for line in text.split("\n")]
    failures: list[Failure] = []
    for number, line in enumerate(lines, start=1):
        if any(mark in line for mark in OTHER_BREAKS):
            failures.append((number, "cannot read a line break other than LF or CRLF"))
        if "\ufeff" in line:
            failures.append(
                (number, "cannot read a byte order mark past the start of the file")
            )
    return lines, failures


def yaml_failure(error: YAMLError) -> Failure:
    """Say where and why the parser gave up."""
    if not isinstance(error, MarkedYAMLError):
        return 1, f"cannot read this YAML: {' '.join(str(error).split())}"
    context = error.context or ""
    left_open = "quoted" in context or "flow" in context
    mark = error.context_mark if left_open else error.problem_mark
    mark = mark or error.problem_mark or error.context_mark
    what = LEFT_OPEN if left_open else "cannot read this YAML"
    return (mark.line + 1 if mark else 1), f"{what}: {error.problem or context}"


def load(text: str) -> tuple[list[Node], list[Failure]]:
    """Parse text into its documents, refusing aliases."""
    try:
        failures = [
            (event.start_mark.line + 1, "cannot read an alias; write the value out")
            for event in YAML(typ="safe", pure=True).parse(text)
            if isinstance(event, AliasEvent)
        ]
        if failures:
            return [], failures
        documents = list(YAML(typ="safe", pure=True).compose_all(text))
    except YAMLError as error:
        return [], [yaml_failure(error)]
    if len(documents) != 1 or not isinstance(documents[0], MappingNode | SequenceNode):
        return [], [(1, "expected one YAML document holding a mapping or a list")]
    return documents, []


def read_uses(
    key: ScalarNode, value: Node, lines: list[str]
) -> tuple[Reference | None, Failure | None]:
    """Read one uses entry, if it is written the one way this accepts."""
    index = key.start_mark.line
    number = index + 1
    match = USES_LINE.fullmatch(lines[index])
    if match and isinstance(value, ScalarNode) and value.start_mark.line == index:
        written = next(group for group in match.groups() if group is not None)
        if key.value == "uses" and written == value.value and "\\" not in written:
            return (number, written), None
    # An explicit key starts at its "?", which may be on the line above.
    if index and lines[index - 1].strip(" \t-") == "?":
        number = index
    return None, (
        number,
        'cannot read this uses entry; write it as "uses: value" on one line',
    )


def scan(text: str) -> tuple[list[Reference], list[Failure]]:
    """Find every uses entry in one file, and every part that cannot be read."""
    lines, failures = split_lines(text)
    if failures:
        return [], failures
    documents, failures = load(text)
    references: list[Reference] = []
    nodes: list[Node] = list(documents)
    while nodes:
        node = nodes.pop()
        number = node.start_mark.line + 1
        quoted = isinstance(node, ScalarNode) and node.style in ('"', "'")
        flow = isinstance(node, MappingNode | SequenceNode) and node.flow_style
        if (quoted or flow) and node.end_mark.line != node.start_mark.line:
            failures.append((number, LEFT_OPEN))
        if isinstance(node, SequenceNode):
            nodes.extend(node.value)
        elif isinstance(node, MappingNode):
            for key, value in node.value:
                nodes.extend((key, value))
                if not isinstance(key, ScalarNode) or key.tag not in KEY_TAGS:
                    failures.append(
                        (key.start_mark.line + 1, "cannot read this mapping key")
                    )
                elif key.value.lower() == "uses":
                    reference, failure = read_uses(key, value, lines)
                    if reference:
                        references.append(reference)
                    if failure:
                        failures.append(failure)
    return sorted(references), failures


def local_files(value: str) -> list[str]:
    """Name the files that a local ./ reference stands for."""
    path = value.rstrip("/")
    if path.endswith((".yml", ".yaml")) and os.path.isfile(path):
        return [path]
    actions = (f"{path}/action.yml", f"{path}/action.yaml")
    return [action for action in actions if os.path.isfile(action)]


def judge(value: str) -> str | None:
    """Say what is wrong with a reference that is not local, if anything."""
    if value.startswith("docker://"):
        if IMAGE.fullmatch(value):
            return None
        return f"image not pinned to a digest: {value}"
    if COMMIT.fullmatch(value):
        return None
    return f"not pinned to a commit SHA: {value}"


def check_file(path: str, seen: set[str], verbose: bool) -> bool:
    """Check one file and the local ones it uses, once each. Say if all passed."""
    if path in seen:
        return True
    seen.add(path)
    if verbose:
        print(f"Checking {path}", file=sys.stderr)
    try:
        with open(path, "rb") as file:
            text = file.read().decode("utf-8-sig")
        references, failures = scan(text)
    except (OSError, UnicodeDecodeError, RecursionError) as error:
        references, failures = [], [(1, f"cannot read this file: {error}")]

    follow: list[str] = []
    for number, value in references:
        if value.startswith("./"):
            files = local_files(value)
            follow.extend(files)
            if not files:
                failures.append((number, f"no local action or workflow at {value}"))
        elif problem := judge(value):
            failures.append((number, problem))

    for number, problem in sorted(failures):
        print(f"{path}:{number}: {problem}")
    passed = [check_file(name, seen, verbose) for name in follow]
    return not failures and all(passed)


def main(directory: str, verbose: bool) -> int:
    """Check every workflow file in the directory."""
    try:
        names = sorted(os.listdir(directory))
    except OSError:
        names = []
    workflows = [
        f"{directory}/{name}"
        for suffix in (".yml", ".yaml")
        for name in names
        if name.endswith(suffix)
    ]
    if not workflows:
        print(f"no workflow files in {directory}", file=sys.stderr)
        return 1
    seen: set[str] = set()
    passed = [check_file(path, seen, verbose) for path in workflows]
    return 0 if all(passed) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2:] == ["--verbose"]))
