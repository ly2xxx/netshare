"""Message Position piece 1: where a background letter's message sits."""
import re
from pathlib import Path

from streamlit.testing.v1 import AppTest

from qr.display import _image_size, letter_position

STREAMLIT_DIR = Path(__file__).resolve().parents[1]


def test_image_size_returns_none_for_unreadable_path():
    assert _image_size(str(STREAMLIT_DIR / "gif" / "definitely-missing.jpg")) is None


def test_image_size_reads_seeberger_dimensions():
    assert _image_size(str(STREAMLIT_DIR / "gif" / "seeberger.jpg")) == (1752, 2336)


def test_letter_position_defaults_to_top_center():
    assert letter_position({}) == (0, "center")
    assert letter_position({"text_y": None, "text_align": None}) == (0, "center")


def test_letter_position_clamps_and_rejects_non_integers():
    assert letter_position({"text_y": 150}) == (100, "center")
    assert letter_position({"text_y": -5}) == (0, "center")
    assert letter_position({"text_y": "x"}) == (0, "center")
    assert letter_position({"text_y": 40.5}) == (0, "center")


def test_letter_position_accepts_valid_alignment():
    for align in ("left", "center", "right"):
        assert letter_position({"text_align": align}) == (0, align)
    for bad in ("justify", "x", None):
        assert letter_position({"text_align": bad}) == (0, "center")


BG = {"message": "Hello", "from": "A", "to": "B", "theme": "general", "background": "seeberger.jpg"}
TOP = '<div class="letter-space" style="flex-grow: 0"></div>'
BOTTOM = '<div class="letter-space" style="flex-grow: 100"></div>'


def _script(greeting):
    return (
        "from qr.display import display_greeting_letter\n"
        f"display_greeting_letter({greeting!r})\n"
    )


def _run_app(greeting):
    return AppTest.from_string(_script(greeting)).run()


def _render_html(greeting):
    at = _run_app(greeting)
    assert not at.exception
    iframes = at.get("iframe")
    assert iframes
    return iframes[0].proto.srcdoc


def _container_style(srcdoc):
    match = re.search(r'<div class="letter-container with-background" style="([^"]*)"', srcdoc)
    assert match
    return match.group(1)


def test_background_letter_uses_local_image_aspect_ratio():
    srcdoc = _render_html(BG)
    assert "aspect-ratio: 1752 / 2336" in srcdoc
    assert "max-width: calc(560px * 1752 / 2336)" in srcdoc
    assert "margin: 20px auto 0" in _container_style(srcdoc)


def test_video_background_has_no_aspect_ratio():
    srcdoc = _render_html({**BG, "background": "https://example.com/clip.mp4"})
    assert "aspect-ratio" not in srcdoc
    assert "display: flex; flex-direction: column" in _container_style(srcdoc)


def test_background_letter_default_layout_and_message():
    srcdoc = _render_html(BG)
    body = '<div class="letter-body" style="text-align: center">Hello</div>'
    assert srcdoc.index(TOP) < srcdoc.index(body) < srcdoc.index(BOTTOM)
    assert re.search(r"\.letter-header\s*\{\s*margin-bottom:\s*12px;", srcdoc)


def test_background_letter_stored_position_and_alignment():
    srcdoc = _render_html({**BG, "text_y": 40, "text_align": "right"})
    first = '<div class="letter-space" style="flex-grow: 40"></div>'
    second = '<div class="letter-space" style="flex-grow: 60"></div>'
    body = '<div class="letter-body" style="text-align: right">Hello</div>'
    assert srcdoc.index(first) < srcdoc.index(body) < srcdoc.index(second)


def test_background_letter_alignment_values():
    for align in ("left", "center", "right"):
        srcdoc = _render_html({**BG, "text_align": align})
        assert f'<div class="letter-body" style="text-align: {align}">' in srcdoc


def test_background_letter_empty_message_has_no_blank_line():
    srcdoc = _render_html({**BG, "message": ""})
    assert '<div class="letter-body" style="text-align: center"></div>' in srcdoc
    assert '<div class="letter-body" style="text-align: center">\n' not in srcdoc


def test_background_letter_css_layering_and_footer():
    srcdoc = _render_html(BG)
    assert re.search(r"\.letter-body\s*\{[^}]*margin-bottom:\s*0;[^}]*z-index:\s*2;", srcdoc)
    assert re.search(r"\.letter-watermark\s*\{[^}]*z-index:\s*1;", srcdoc)
    assert re.search(r"\.letter-footer\s*\{[^}]*bottom:\s*auto;[^}]*left:\s*auto;[^}]*margin-top:\s*12px;", srcdoc)
    assert srcdoc.index(BOTTOM) > srcdoc.index('<div class="letter-body"')
    assert srcdoc.index(BOTTOM) < srcdoc.index('<div class="letter-footer"')


def test_background_letter_narrow_media_query():
    srcdoc = _render_html(BG)
    assert "@media (max-width: 420px)" in srcdoc
    assert re.search(r"\.letter-container\s*\{\s*padding:\s*1\.25rem;", srcdoc)
    assert re.search(r"\.letter-body\s*\{\s*font-size:\s*1\.05em;\s*line-height:\s*1\.45;", srcdoc)


def test_no_background_letter_has_no_position_markup():
    at = _run_app({"message": "Hello", "from": "A", "to": "B", "theme": "general"})
    assert not at.exception
    assert len(at.get("iframe")) == 0
    markup = "".join(m.value for m in at.markdown)
    assert "letter-space" not in markup and "aspect-ratio" not in markup
