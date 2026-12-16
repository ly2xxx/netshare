"""Dear Letter piece 1: the letter opens "Dear <to>," and ends with the sender's name."""
from streamlit.testing.v1 import AppTest


def _run_i18n(script: str) -> str:
    at = AppTest.from_string(script).run(timeout=20)
    assert not at.exception
    return at.markdown[0].value


def _say(language: str, call: str) -> str:
    return _run_i18n(
        "import streamlit as st\n"
        "from i18n import get_text as _\n"
        f"st.session_state['language'] = {language!r}\n"
        f"st.write({call})\n"
    )


def test_display_dear_translations():
    assert _say("en", '_("display.dear", name="Andreas")') == "Dear Andreas,"
    assert _say("zh", '_("display.dear", name="李")') == "亲爱的李："


def test_position_help_translations():
    assert _say("en", '_("guided.flow.position.help")') == "0 puts the letter at the top. 100 puts it just above the date."
    assert _say("zh", '_("guided.flow.position.help")') == "0 在最上方，100 在日期上方。"
