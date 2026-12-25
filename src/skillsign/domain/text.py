"""What a hand-edited input file may not hold, so it reads as it is parsed."""

import unicodedata

from strictyaml.ruamel import Loader, ScalarToken, scan

# Control, format, line and paragraph separators
_HIDDEN_CATEGORIES = frozenset({"Cc", "Cf", "Zl", "Zp"})


def find_hidden_character(text: str) -> str | None:
    """Say which character, on which line, could make text read unlike its parse.

    A YAML parser ends a line, and so a comment, at characters that git and most
    editors do not, and other invisible characters can disguise what a line says.
    Line ends of LF or CRLF, tabs and a byte order mark at the start are allowed.
    Lines are counted by LF, from 1. Return None when there is nothing to refuse.
    """
    lines = text.removeprefix("\ufeff").replace("\r\n", "\n").split("\n")
    for number, line in enumerate(lines, start=1):
        for character in line:
            if (
                character != "\t"
                and unicodedata.category(character) in _HIDDEN_CATEGORIES
            ):
                name = unicodedata.name(character, "a control character")
                if character == "\r":
                    name = "a carriage return without a line feed"
                return f"line {number} holds U+{ord(character):04X} ({name})"
    return None


def find_multiline_value(text: str) -> int | None:
    """Return the line of a YAML key or value written over several lines, or None.

    YAML joins such lines into one value, quoted or not, so a line that reads as
    an entry of its own can be part of the value above it. ``text`` must already
    have parsed. Lines are counted from 1.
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
