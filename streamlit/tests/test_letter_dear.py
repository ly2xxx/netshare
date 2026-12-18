"""Dear Letter piece 1: the letter opens "Dear <to>," and ends with the sender's name."""
import re

from streamlit.testing.v1 import AppTest

import config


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


BG = {"to": "Andreas", "from": "Linda", "message": "Hello", "theme": "snowflake",
      "background": "seeberger.jpg", "created": "2026-12-15"}
DEAR = '<div class="letter-to" style="text-align: left">Dear Andreas,</div>'
SIGN = '<div class="letter-from" style="text-align: right">Linda</div>'
LAYER = ".letter-container.with-background .letter-to, .letter-container.with-background .letter-from { z-index: 2; }"


def _run_display(greeting: dict) -> AppTest:
    script = f"from qr.display import display_greeting_letter\ndisplay_greeting_letter({greeting!r})\n"
    at = AppTest.from_string(script).run(timeout=20)
    assert not at.exception
    return at


def _background_srcdoc(greeting: dict) -> str:
    return _run_display(greeting).get("iframe")[0].proto.srcdoc


def _plain_markup(greeting: dict) -> str:
    return "\n".join(m.value for m in _run_display(greeting).markdown)


def _in_order(text: str, *parts: str) -> None:
    positions = [text.index(part) for part in parts]
    assert positions == sorted(positions), parts


def test_background_letter_has_dear_signoff_and_no_header():
    srcdoc = _background_srcdoc(BG)
    assert DEAR in srcdoc and SIGN in srcdoc
    assert "To:" not in srcdoc and "From:" not in srcdoc
    assert 'class="letter-header"' not in srcdoc
    assert LAYER in srcdoc
    _in_order(srcdoc, '<div class="letter-space" style="flex-grow: 0"></div>', DEAR,
              '<div class="letter-body" style="text-align: left">Hello</div>', SIGN,
              '<div class="letter-space" style="flex-grow: 100"></div>', 'class="letter-watermark"')
    assert '<div class="letter-footer"' not in srcdoc


def test_background_letter_right_aligns_greeting():
    srcdoc = _background_srcdoc({**BG, "text_align": "right"})
    assert '<div class="letter-to" style="text-align: right">Dear Andreas,</div>' in srcdoc


def test_background_letter_omits_empty_to_or_from():
    srcdoc = _background_srcdoc({**BG, "to": ""})
    assert 'class="letter-to"' not in srcdoc and SIGN in srcdoc
    srcdoc = _background_srcdoc({**BG, "from": ""})
    assert DEAR in srcdoc and 'class="letter-from"' not in srcdoc


def test_background_letter_missing_names_default_to_friend_and_me():
    greeting = {k: v for k, v in BG.items() if k not in ("to", "from")}
    srcdoc = _background_srcdoc(greeting)
    assert '<div class="letter-to" style="text-align: left">Dear Friend,</div>' in srcdoc
    assert '<div class="letter-from" style="text-align: right">Me</div>' in srcdoc


def test_background_letter_escapes_names():
    srcdoc = _background_srcdoc({**BG, "to": "<b>A</b>", "from": "<b>A</b>"})
    assert '<div class="letter-to" style="text-align: left">Dear &lt;b&gt;A&lt;/b&gt;,</div>' in srcdoc
    assert '<div class="letter-from" style="text-align: right">&lt;b&gt;A&lt;/b&gt;</div>' in srcdoc
    assert "<b>A</b>" not in srcdoc


def test_plain_letter_has_dear_and_signoff_without_header():
    markup = _plain_markup({"to": "Andreas", "from": "Linda", "message": "Hello",
                            "theme": "snowflake", "created": "2026-12-15"})
    plain_dear = '<div class="letter-to" style="text-align: left">Dear Andreas,</div>'
    assert plain_dear in markup and SIGN in markup
    assert "To:" not in markup and "From:" not in markup
    assert 'class="letter-header"' not in markup
    _in_order(markup, plain_dear, "letter-body", SIGN, "letter-watermark")
    assert '<div class="letter-footer"' not in markup


def test_config_css_has_letter_name_layering_and_keeps_header_rules():
    assert LAYER in config.CSS_STYLES
    header = re.search(r"\.letter-header\s*\{([^}]*)\}", config.CSS_STYLES)
    assert header
    for rule in ("margin-bottom: 30px;", "border-bottom: 2px solid var(--rule);", "padding-bottom: 10px;"):
        assert rule in header.group(1)
