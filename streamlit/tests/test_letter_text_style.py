"""Text Size and Style piece 2: the letter draws its words at a size and in a style."""
import pytest

from qr.display import letter_text_style


@pytest.mark.parametrize("greeting", [
    {},
    {"text_size": "x"},
    {"text_size": 1.5},
    {"text_size": True},
    {"text_font": "bogus", "text_bold": 1, "text_italic": "yes"},
])
def test_helper_defaults_and_invalids(greeting):
    before = dict(greeting)
    assert letter_text_style(greeting) == (100, "clean", False, False)
    assert greeting == before


@pytest.mark.parametrize("size, expected", [(200, 160), (50, 80), (120, 120), (80, 80), (160, 160)])
def test_helper_clamps_sizes(size, expected):
    assert letter_text_style({"text_size": size})[0] == expected


@pytest.mark.parametrize("font", ["clean", "classic", "handwritten"])
def test_helper_fonts(font):
    assert letter_text_style({"text_font": font})[1] == font


@pytest.mark.parametrize("greeting", [{}, {"text_font": "other"}])
def test_helper_fonts_fall_back_to_clean(greeting):
    assert letter_text_style(greeting)[1] == "clean"


_MISSING = object()


@pytest.mark.parametrize("value, expected", [(True, True), (False, False), (1, False), ("true", False), (_MISSING, False)])
def test_helper_booleans(value, expected):
    for key, index in (("text_bold", 2), ("text_italic", 3)):
        greeting = {} if value is _MISSING else {key: value}
        assert letter_text_style(greeting)[index] is expected
