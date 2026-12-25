"""Which files of a directory ``verify`` checks."""

from collections.abc import Sequence


def select_skill_files(names: Sequence[str], named_directory: bool) -> list[str]:
    """Return the names in one directory that ``verify`` checks.

    Every ``SKILL.md`` counts. The other ``*.md`` files count only directly in
    the directory that was named, and only when it holds no ``SKILL.md``: with
    one, it is a skill, and its signature covers them. A loose file cannot be
    signed, so it is reported.
    """
    # casefold, as lower() keeps U+017F, which macOS reads as an "s"
    folded = [name.casefold() for name in names]
    loose = named_directory and "skill.md" not in folded
    return [
        name
        for name, lowered in zip(names, folded, strict=True)
        if lowered == "skill.md" or (loose and lowered.endswith(".md"))
    ]
