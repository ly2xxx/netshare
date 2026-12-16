"""Message Position piece 2: the Send step moves and lines up the message."""
import json
from pathlib import Path

from streamlit.testing.v1 import AppTest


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


def _run(background: str) -> AppTest:
    at = AppTest.from_string(_script(background))
    at.run(timeout=20)
    assert not at.exception
    return at


def _shown_url(at: AppTest) -> str:
    for kind in ("text_input", "code", "markdown", "caption"):
        for element in at.get(kind):
            text = getattr(element, "value", None) or getattr(element, "body", "") or ""
            if "tab=view" in str(text):
                return str(text)
    raise AssertionError("no greeting URL shown")


def _widget(at: AppTest, kind: str, key: str):
    """The widget with this key, or None (found by key, so other controls on the step don't matter)."""
    for element in at.get(kind):
        if getattr(element, "key", None) == key:
            return element
    return None


def _position_slider(at: AppTest):
    return _widget(at, "slider", "guided_g_text_y_input")


def _align_control(at: AppTest):
    return _widget(at, "button_group", "guided_g_text_align_input")


def _letter_srcdoc(at: AppTest) -> str:
    return at.get("iframe")[0].proto.srcdoc


def test_send_background_shows_position_controls_and_updates_url_and_letter():
    at = _run("seeberger.jpg")
    assert _position_slider(at) is not None
    assert _align_control(at) is not None
    _position_slider(at).set_value(60)
    _align_control(at).set_value("right")
    at.run(timeout=20)
    assert not at.exception
    url = _shown_url(at)
    assert "wy=60" in url and "wa=r" in url
    srcdoc = _letter_srcdoc(at)
    assert 'style="flex-grow: 60"' in srcdoc
    assert "text-align: right" in srcdoc


def test_send_background_defaults_omit_url_params_and_use_default_layout():
    at = _run("seeberger.jpg")
    url = _shown_url(at)
    assert "wy=" not in url and "wa=" not in url
    srcdoc = _letter_srcdoc(at)
    assert 'style="flex-grow: 0"' in srcdoc
    assert 'style="flex-grow: 100"' in srcdoc
    assert "text-align: left" in srcdoc
    assert "text-align: center" not in srcdoc


def test_send_without_background_hides_controls_and_omits_url_params():
    at = _run("")
    assert _position_slider(at) is None
    assert _align_control(at) is None
    url = _shown_url(at)
    assert "wy=" not in url and "wa=" not in url


def test_send_step_left_default_has_no_wa():
    at = _run("seeberger.jpg")
    assert _align_control(at).value == "left"
    assert "wa=" not in _shown_url(at)
    assert '<div class="letter-body" style="text-align: left">' in _letter_srcdoc(at)


def test_send_step_center_right_still_encode():
    at = _run("seeberger.jpg")
    for value, param in (("center", "wa=c"), ("right", "wa=r")):
        _align_control(at).set_value(value)
        at.run(timeout=20)
        assert not at.exception
        assert param in _shown_url(at)
        assert f'<div class="letter-body" style="text-align: {value}">' in _letter_srcdoc(at)


def test_send_step_no_background_default_has_no_wa():
    at = _run("")
    assert "wa=" not in _shown_url(at)


def test_position_translations_exist_in_english_and_chinese():
    translations = json.loads((Path(__file__).resolve().parents[1] / "translations.json").read_text(encoding="utf-8"))
    expected = {
        "guided.flow.position.label": ("Move the message up or down", "上下移动祝福语"),
        "guided.flow.position.help": ("0 puts the letter at the top. 100 puts it just above the date.",
                                      "0 在最上方，100 在日期上方。"),
        "guided.flow.position.align": ("Line up the message", "祝福语对齐"),
        "guided.flow.position.align_left": ("Left", "左"),
        "guided.flow.position.align_center": ("Centre", "居中"),
        "guided.flow.position.align_right": ("Right", "右"),
    }
    for key, (en, zh) in expected.items():
        assert translations["en"][key] == en, key
        assert translations["zh"][key] == zh, key
