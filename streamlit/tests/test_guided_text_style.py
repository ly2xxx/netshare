"""Text Size and Style piece 3: the Send step sets the size and style of the words."""
import inspect
import re
from urllib.parse import parse_qs, urlparse

from streamlit.testing.v1 import AppTest

from tabs import guided_greeting

STYLE_KEYS = ("guided_g_text_size_input", "guided_g_text_font_input", "guided_g_text_emphasis_input")
VARIABLES = ("--letter-scale", "--letter-font", "--letter-weight", "--letter-style")


def _script(background: str) -> str:
    return (
        "import streamlit as st\n"
        "from tabs.guided_greeting import _init_fields, _render_generate_step\n"
        "st.session_state.setdefault('guided_g_from', 'Sarah')\n"
        "st.session_state.setdefault('guided_g_to', 'Mike')\n"
        "st.session_state.setdefault('guided_g_message', 'Wishing you a magical holiday')\n"
        "st.session_state.setdefault('guided_g_theme', 'snowflake')\n"
        f"st.session_state.setdefault('guided_g_background', {background!r})\n"
        "_init_fields()\n"
        "_render_generate_step()\n"
    )


def _run(background: str = "") -> AppTest:
    at = AppTest.from_string(_script(background))
    at.run(timeout=20)
    assert not at.exception
    return at


def _widget(at: AppTest, key: str):
    for kind in ("slider", "button_group"):
        for element in at.get(kind):
            if getattr(element, "key", None) == key:
                return element
    return None


def _shown_url(at: AppTest) -> str:
    for element in at.get("code"):
        if "tab=view" in str(element.value):
            return str(element.value)
    raise AssertionError("no greeting URL shown")


def _letter_markup(at: AppTest) -> str:
    """The letter: a background one is a frame, a plain one is markdown."""
    frames = at.get("iframe")
    if frames:
        return frames[0].proto.srcdoc
    return "".join(str(element.value) for element in at.markdown if "letter-container" in str(element.value))


def _container_tag(markup: str) -> str:
    """The letter's opening tag, where the size and style variables live."""
    return re.search(r'<div class="letter-container[^>]*>', markup).group(0)


def _set_120_classic_bold(at: AppTest) -> None:
    _widget(at, "guided_g_text_size_input").set_value(120)
    at.run(timeout=20)
    _widget(at, "guided_g_text_font_input").set_value("classic")
    at.run(timeout=20)
    _widget(at, "guided_g_text_emphasis_input").set_value(["bold"])
    at.run(timeout=20)
    assert not at.exception


def test_send_step_shows_text_style_controls_with_and_without_background():
    plain = _run("")
    for key in STYLE_KEYS:
        assert _widget(plain, key) is not None, key
    assert _widget(plain, "guided_g_text_align_input") is None
    background = _run("seeberger.jpg")
    for key in STYLE_KEYS + ("guided_g_text_align_input",):
        assert _widget(background, key) is not None, key


def test_send_step_places_text_style_controls_after_all_sides_before_position():
    source = inspect.getsource(guided_greeting._render_generate_step)
    order = ["guided_g_all_sides_input"] + list(STYLE_KEYS) + ["guided_g_text_align_input"]
    positions = [source.index(name) for name in order]
    assert positions == sorted(positions)


def test_send_step_default_text_style_values():
    at = _run("")
    assert _widget(at, "guided_g_text_size_input").value == 100
    assert _widget(at, "guided_g_text_font_input").value == "clean"
    assert list(_widget(at, "guided_g_text_emphasis_input").value) == []


def test_send_step_setting_120_classic_bold_updates_session_state():
    at = _run("")
    _set_120_classic_bold(at)
    assert at.session_state["guided_g_text_size"] == 120
    assert at.session_state["guided_g_text_font"] == "classic"
    assert at.session_state["guided_g_text_bold"] is True
    assert at.session_state["guided_g_text_italic"] is False


def test_send_step_non_default_text_style_reaches_url_and_letter_markup():
    for background in ("", "seeberger.jpg"):
        at = _run(background)
        _set_120_classic_bold(at)
        params = parse_qs(urlparse(_shown_url(at)).query)
        assert (params["ws"], params["wf"], params["wb"]) == (["120"], ["c"], ["1"]), background
        assert "wi" not in params
        tag = _container_tag(_letter_markup(at))
        for part in ("--letter-scale: 1.2", "--letter-font: 'Lora', serif", "--letter-weight: 700"):
            assert part in tag, (background, part)


def test_send_step_default_text_style_leaves_url_and_markup_unchanged():
    for background in ("", "seeberger.jpg"):
        at = _run(background)
        params = parse_qs(urlparse(_shown_url(at)).query)
        assert not any(name in params for name in ("ws", "wf", "wb", "wi")), background
        tag = _container_tag(_letter_markup(at))
        assert not any(name in tag for name in VARIABLES), background
