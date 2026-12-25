"""What a hand-edited input file may not hold, so it reads as it is parsed."""

import unicodedata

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
