"""Text Size and Style piece 2: the letter draws its words at a size and in a style."""
import re
import tomllib
from pathlib import Path

import pytest

import qr.display as display
from config import CSS_STYLES
from greeting_formats import encode_greeting_to_url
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

TO_FROM_RULE = (".letter-to, .letter-from { font-family: var(--letter-font, 'Bricolage Grotesque', sans-serif); "
                "font-size: calc(1.1em * var(--letter-scale, 1)); font-weight: var(--letter-weight, 600); "
                "font-style: var(--letter-style, normal); }")
BODY_RULE = (".letter-body { font-family: var(--letter-font, 'Atkinson Hyperlegible Next', sans-serif); "
             "font-size: calc(1.25em * var(--letter-scale, 1)); font-weight: var(--letter-weight, 400); "
             "font-style: var(--letter-style, normal); }")
NARROW_RULE = "@media (max-width: 420px) { .letter-body { font-size: calc(1.05em * var(--letter-scale, 1)); } }"
BG = {"from": "A", "to": "B", "message": "Hi", "background": "seeberger.jpg"}


@pytest.fixture
def captured_markup(monkeypatch):
    calls = []
    monkeypatch.setattr(display.st, "markdown", lambda html, **kwargs: calls.append(html))
    monkeypatch.setattr(display.components, "html", lambda html, **kwargs: calls.append(html))
    return calls


def _render(calls, greeting):
    calls.clear()
    display.display_greeting_letter(greeting)
    return "".join(calls)


def _container_style(markup):
    return re.search(r'<div class="letter-container with-background"[^>]*style="([^"]*)"', markup).group(1)


def test_render_background_all_variables(captured_markup):
    markup = _render(captured_markup, {**BG, "text_size": 120, "text_font": "classic",
                                       "text_bold": True, "text_italic": True})
    style = _container_style(markup)
    parts = ["--letter-scale: 1.2;", "--letter-font: 'Lora', serif;", "--letter-weight: 700;", "--letter-style: italic;"]
    positions = [style.index(part) for part in parts]
    assert positions == sorted(positions)


def test_render_handwritten_font(captured_markup):
    style = _container_style(_render(captured_markup, {**BG, "text_font": "handwritten"}))
    assert "--letter-font: 'Caveat', cursive;" in style


def test_render_classic_only(captured_markup):
    style = _container_style(_render(captured_markup, {**BG, "text_font": "classic"}))
    assert "--letter-font: 'Lora', serif;" in style
    for name in ("--letter-scale", "--letter-weight", "--letter-style"):
        assert name not in style


def test_render_default_plain_markup(captured_markup):
    markup = _render(captured_markup, {"from": "A", "to": "B", "message": "Hi", "theme": "general"})
    assert "--letter-" not in markup
    assert '<div class="letter-container">' in markup
    assert '<div class="letter-container" style=' not in markup


def test_render_plain_letter_carries_style(captured_markup):
    markup = _render(captured_markup, {"from": "A", "to": "B", "message": "Hi", "theme": "general",
                                       "text_size": 140, "text_bold": True})
    assert '<div class="letter-container" style="--letter-scale: 1.4; --letter-weight: 700;">' in markup


def test_render_default_background_no_vars(captured_markup):
    assert "--letter-" not in _container_style(_render(captured_markup, BG))


def test_render_alignment_unchanged(captured_markup):
    for align in ("left", "center", "right"):
        markup = _render(captured_markup, {**BG, "text_align": align})
        assert markup.count(f'style="text-align: {align}"') >= 2
    markup = _render(captured_markup, {"from": "A", "to": "B", "message": "Hi", "text_align": "right"})
    assert 'style="text-align: left"' in markup


def test_background_stylesheet_has_font_faces_and_letter_rules(captured_markup):
    markup = _render(captured_markup, BG)
    for rule in (TO_FROM_RULE, BODY_RULE, NARROW_RULE):
        assert rule in markup
    assert markup.index(TO_FROM_RULE) > markup.index(".letter-from, .letter-to {")
    assert markup.index(BODY_RULE) > markup.index(".letter-body {")
    for url, family, weight, style in EXPECTED_FONT_FACES:
        filename = url.rsplit("/", 1)[1]
        block = re.search(r"@font-face \{[^}]*" + re.escape(filename) + r"[^}]*\}", markup).group(0)
        assert f"font-family: '{family}';" in block
        assert f"font-weight: {weight};" in block and f"font-style: {style};" in block


def test_config_css_has_letter_rules_without_narrow_media():
    assert TO_FROM_RULE in CSS_STYLES and BODY_RULE in CSS_STYLES
    assert CSS_STYLES.index(TO_FROM_RULE) > CSS_STYLES.index(".letter-from, .letter-to {")
    assert CSS_STYLES.index(BODY_RULE) > CSS_STYLES.index(".letter-body {")
    assert "@media (max-width: 420px)" not in CSS_STYLES


def test_default_url_has_no_style_params():
    url = encode_greeting_to_url({"from": "A", "to": "B", "message": "Hi", "theme": "general"},
                                 base_url="https://example.com/")
    assert url == "https://example.com/?tab=view&f=A&t=B&th=general&m=Hi"
