"""Text Size and Style piece 2: the letter draws its words at a size and in a style."""
import tomllib
from pathlib import Path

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


STREAMLIT_DIR = Path(__file__).resolve().parents[1]
EXPECTED_FONT_FILES = [
    "lora-latin-400-normal.woff2", "lora-latin-400-italic.woff2",
    "lora-latin-700-normal.woff2", "lora-latin-700-italic.woff2",
    "caveat-latin-400-normal.woff2", "caveat-latin-700-normal.woff2",
    "LICENSE-lora.txt", "LICENSE-caveat.txt",
]
EXPECTED_FONT_FACES = [
    ("app/static/fonts/lora-latin-400-normal.woff2", "Lora", 400, "normal"),
    ("app/static/fonts/lora-latin-400-italic.woff2", "Lora", 400, "italic"),
    ("app/static/fonts/lora-latin-700-normal.woff2", "Lora", 700, "normal"),
    ("app/static/fonts/lora-latin-700-italic.woff2", "Lora", 700, "italic"),
    ("app/static/fonts/caveat-latin-400-normal.woff2", "Caveat", 400, "normal"),
    ("app/static/fonts/caveat-latin-700-normal.woff2", "Caveat", 700, "normal"),
]


@pytest.mark.parametrize("filename", EXPECTED_FONT_FILES)
def test_fonts_exist(filename):
    path = STREAMLIT_DIR / "static" / "fonts" / filename
    assert path.is_file()
    assert path.stat().st_size > 0


def test_config_toml_names_each_font_file():
    path = STREAMLIT_DIR / ".streamlit" / "config.toml"
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    declared = {(face["url"], face["family"], face["weight"], face["style"])
                for face in data["theme"]["fontFaces"]}
    for face in EXPECTED_FONT_FACES:
        assert face in declared, face
