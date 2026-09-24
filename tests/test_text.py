from jay_brief.core.text import (
    normalize_text,
    normalize_trademark_spacing,
    normalize_whitespace,
    strip_invisible_chars,
    strip_superscript_digits,
)

ZERO_WIDTH_SPACE = chr(0x200B)
BYTE_ORDER_MARK = chr(0xFEFF)
REGISTERED_SIGN = chr(0x00AE)
SUPERSCRIPT_ONE = chr(0x00B9)
SUPERSCRIPT_TWO = chr(0x00B2)


def test_strip_invisible_chars_removes_zero_width_and_bom():
    value = f"Card{ZERO_WIDTH_SPACE} Name{BYTE_ORDER_MARK}"
    assert strip_invisible_chars(value) == "Card Name"


def test_normalize_whitespace_collapses_and_trims():
    assert normalize_whitespace("  too   many\n\tspaces  ") == "too many spaces"


def test_normalize_trademark_spacing_removes_space_before_mark():
    value = f"Rewards Card {REGISTERED_SIGN}"
    assert normalize_trademark_spacing(value) == f"Rewards Card{REGISTERED_SIGN}"


def test_strip_superscript_digits_folds_to_plain_digits():
    value = f"terms apply{SUPERSCRIPT_ONE}{SUPERSCRIPT_TWO}"
    assert strip_superscript_digits(value) == "terms apply12"


def test_normalize_text_pipeline():
    value = f"  Gold{ZERO_WIDTH_SPACE} Card  {REGISTERED_SIGN}  is  great  "
    assert normalize_text(value) == f"Gold Card{REGISTERED_SIGN} is great"
