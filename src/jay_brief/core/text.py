"""Text normalization shared by every check.

Rendered HTML and authored briefs disagree on things that carry no real
meaning: zero-width characters copy-pasted from a word processor, doubled
whitespace, and whether a trademark symbol has a space before it. Every
check normalizes through here before comparing text, so a diff only ever
reports a difference a human would actually notice.

Every non-ASCII character this module cares about is built from its code
point with `chr()` rather than typed literally, so the source file itself
stays plain ASCII and never carries an invisible character a reader (or an
editor, or a diff) can't see.
"""
from __future__ import annotations

import re

# Zero-width and byte-order-mark characters that carry no visible meaning.
ZERO_WIDTH_CODEPOINTS = (
    0x200B,  # zero width space
    0x200C,  # zero width non-joiner
    0x200D,  # zero width joiner
    0xFEFF,  # zero width no-break space / byte order mark
    0xFFFC,  # object replacement character
)
ZERO_WIDTH_CHARS = tuple(chr(cp) for cp in ZERO_WIDTH_CODEPOINTS)

# Registered trademark, trademark, and service mark symbols.
TRADEMARK_CODEPOINTS = (0x00AE, 0x2122, 0x2120)
TRADEMARK_MARKS = tuple(chr(cp) for cp in TRADEMARK_CODEPOINTS)
_TRADEMARK_CLASS = "".join(TRADEMARK_MARKS)

# Unicode superscript digits, as used for footnote/disclaimer markers.
_SUPERSCRIPT_CODEPOINTS = {
    0x2070: "0",
    0x00B9: "1",
    0x00B2: "2",
    0x00B3: "3",
    0x2074: "4",
    0x2075: "5",
    0x2076: "6",
    0x2077: "7",
    0x2078: "8",
    0x2079: "9",
}
SUPERSCRIPT_DIGITS = str.maketrans(
    {chr(codepoint): digit for codepoint, digit in _SUPERSCRIPT_CODEPOINTS.items()}
)


def strip_invisible_chars(value: str | None) -> str | None:
    """Remove zero-width and byte-order-mark characters."""
    if value is None:
        return None
    for ch in ZERO_WIDTH_CHARS:
        value = value.replace(ch, "")
    return value


def normalize_whitespace(value: str | None) -> str | None:
    """Strip edges and collapse internal whitespace to single spaces."""
    if value is None:
        return None
    return re.sub(r"\s+", " ", value.strip())


def normalize_trademark_spacing(value: str | None) -> str | None:
    """Remove the space authors sometimes leave before a trademark symbol."""
    if value is None:
        return None
    return re.sub(rf"\s+([{_TRADEMARK_CLASS}])", r"\1", value)


def strip_superscript_digits(value: str | None) -> str | None:
    """Fold Unicode superscript digits (footnote markers) to plain digits."""
    if value is None:
        return None
    return value.translate(SUPERSCRIPT_DIGITS)


def normalize_text(value: str | None) -> str | None:
    """The default normalization pipeline: invisible chars, trademark
    spacing, then whitespace collapse. Individual checks can compose the
    primitives above instead when they need a different order or subset.
    """
    if value is None:
        return None
    value = strip_invisible_chars(value)
    value = normalize_trademark_spacing(value)
    return normalize_whitespace(value)
