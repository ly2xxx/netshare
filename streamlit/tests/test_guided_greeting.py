"""AppTest coverage for the Get Started tab's guided greeting path."""
import json
import os
import re

from streamlit.testing.v1 import AppTest

from conftest import APP_DIR
from config import THEME_ICONS
from utils.demo_data import get_seasonal_demo
from utils.file_utils import get_available_gifs


def _app():
    from tabs import demo_tab
    demo_tab.render()


def _run():
    return AppTest.from_function(_app).run(timeout=30)


def _open_greeting():
    """The first tab starts the greeting path by itself: no chooser to click."""
    return _run()


def _keys(at):
    return [b.key for b in at.button]


def _load_translations():
    with open(os.path.join(APP_DIR, "translations.json"), encoding="utf-8") as f:
        return json.load(f)


PHASE2_KEYS = [
    "guided.header", "guided.subtitle", "guided.choose.title", "guided.choose.greeting",
    "guided.choose.funnel", "guided.choose.funnel_soon", "guided.buttons.back",
    "guided.buttons.next", "guided.buttons.start_over", "guided.progress",
    "guided.missing_fields", "guided.greeting.no_background", "guided.greeting.background_label",
    "guided.steps.theme.title", "guided.steps.background.title",
    "guided.steps.message.title", "guided.steps.generate.title",
]


def test_get_started_labels_and_tab_key():
    translations = _load_translations()
    assert translations["en"]["app.tabs.demo"] == "✉️ Write a card"
    assert translations["zh"]["app.tabs.demo"] == "✉️ 写贺卡"
    from utils.navigation import visible_tabs
    assert visible_tabs(False) == ["demo", "scan", "examples", "funnel", "about"]


def test_first_tab_auto_starts_greeting_without_chooser():
    at = _run()
    assert not at.exception
    assert at.title[0].value == "✉️ Write a card"
    assert at.session_state["guided_path"] == "greeting"
    assert at.session_state["guided_step"] == 0
    assert at.session_state["guided_generated"] is False
    assert "guided_choose_greeting_btn" not in _keys(at)
    assert "guided_choose_funnel_btn" in _keys(at)
    assert at.button(key="guided_choose_funnel_btn").proto.type == "tertiary"


def test_stepper_replaces_progress_and_step_caption():
    at = _open_greeting()
    assert len(at.get("progress")) == 0
    assert not any(re.search(r"Step \d of 4", c.value) for c in at.caption)
    page = "\n".join(m.value for m in at.markdown)
    assert '<ol class="qg-steps">' in page
    assert '<li class="now"><span class="n">1</span>Occasion</li>' in page


def test_navigation_back_next_start_over_and_next_label():
    at = _open_greeting()
    assert "guided_back_btn" not in _keys(at)
    next_btn = at.button(key="guided_next_btn")
    assert next_btn.label == "Next: Look"
    assert next_btn.proto.type == "primary"
    assert next_btn.disabled is False
    assert at.button(key="guided_start_over_btn").proto.type == "tertiary"
    keys = _keys(at)
    assert keys.index("guided_start_over_btn") > keys.index("guided_next_btn")

    next_btn.click().run(timeout=30)
    assert at.session_state["guided_step"] == 1
    assert "guided_back_btn" in _keys(at)
    assert at.button(key="guided_next_btn").label == "Next: Words"


def test_funnel_entry_and_return_preserve_guided_keys():
    at = _open_greeting()
    at.session_state["unrelated_key"] = "keep"
    at.button(key="guided_choose_funnel_btn").click().run(timeout=30)
    assert not at.exception
    assert at.session_state["guided_path"] == "funnel"
    assert at.session_state["guided_step"] == 0
    assert at.session_state["guided_generated"] is False
    assert "guided_choose_greeting_btn" in _keys(at)
    assert at.button(key="guided_choose_greeting_btn").proto.type == "tertiary"

    at.button(key="guided_choose_greeting_btn").click().run(timeout=30)
    assert not at.exception
    assert at.session_state["guided_path"] == "greeting"
    assert at.session_state["guided_step"] == 0
    assert at.session_state["unrelated_key"] == "keep"
    assert "guided_g_theme" in at.session_state


THEME_ORDER = [
    "guided_theme_general", "guided_theme_snowflake", "guided_theme_fireworks", "guided_theme_lights",
    "guided_theme_stars", "guided_theme_confetti", "guided_theme_champagne", "guided_theme_hearts",
    "guided_theme_valentine", "guided_theme_farewell", "guided_theme_burn_after_read",
]


def _theme_buttons(at):
    return {b.key: b for b in at.button if b.key and b.key.startswith("guided_theme_")}


def test_theme_buttons_start_with_no_theme_selected():
    at = _open_greeting()
    translations = _load_translations()["en"]
    assert at.session_state["guided_g_theme"] == "general"
    theme_keys = [key for key in _keys(at) if key and key.startswith("guided_theme_")]
    assert theme_keys == THEME_ORDER
    by_key = _theme_buttons(at)
    assert by_key["guided_theme_general"].proto.type == "primary"
    assert by_key["guided_theme_general"].label == "✉️ No theme"
    assert by_key["guided_theme_general"].help == "Send the card without a theme icon"
    assert all(by_key[key].proto.type == "secondary" for key in theme_keys[1:])
    for key in theme_keys[1:]:
        theme = key[len("guided_theme_"):]
        name_key = "components.themes.burn" if theme == "burn_after_read" else f"components.themes.{theme}"
        assert by_key[key].label == translations[name_key], theme
        assert THEME_ICONS[theme] in by_key[key].label, theme

    at = by_key["guided_theme_snowflake"].click().run(timeout=30)
    by_key = _theme_buttons(at)
    assert at.session_state["guided_g_theme"] == "snowflake"
    assert by_key["guided_theme_snowflake"].proto.type == "primary"
    assert by_key["guided_theme_general"].proto.type == "secondary"

    at = by_key["guided_theme_general"].click().run(timeout=30)
    by_key = _theme_buttons(at)
    assert at.session_state["guided_g_theme"] == "general"
    assert by_key["guided_theme_general"].proto.type == "primary"
    assert by_key["guided_theme_snowflake"].proto.type == "secondary"


def _say(language: str, call: str) -> str:
    at = AppTest.from_string(
        "import streamlit as st\n"
        "from i18n import get_text as _\n"
        f"st.session_state['language'] = {language!r}\n"
        f"st.write({call})\n"
    ).run(timeout=20)
    assert not at.exception
    return at.markdown[0].value


def test_no_theme_translations_in_english_and_chinese():
    assert _say("en", '_("guided.theme.none")') == "✉️ No theme"
    assert _say("en", '_("guided.theme.none_help")') == "Send the card without a theme icon"
    assert _say("zh", '_("guided.theme.none")') == "✉️ 无主题"
    assert _say("zh", '_("guided.theme.none_help")') == "不带主题图标发送贺卡"


def test_background_options_and_preview():
    at = _open_greeting()
    at.button(key="guided_next_btn").click().run(timeout=30)
    assert at.session_state["guided_step"] == 1
    gifs = get_available_gifs()
    box = at.selectbox(key="guided_g_background_select")
    assert box.options == ["No background"] + gifs + ["Use a video link"]

    box.select("No background").run(timeout=30)
    assert at.session_state["guided_g_background"] == ""
    assert len(at.get("image")) == 0

    preview = _preview_text(at)
    assert 'class="qg-card"' in preview
    demo = get_seasonal_demo()
    assert demo.from_name in preview and demo.to_name in preview and demo.message in preview

    if gifs:
        at.selectbox(key="guided_g_background_select").select(gifs[0]).run(timeout=30)
        assert not at.exception
        assert at.session_state["guided_g_background"] == gifs[0]
        assert len(at.get("image")) == 1


def test_navigation_back_and_next_clamp():
    at = _open_greeting()
    at.button(key="guided_next_btn").click().run(timeout=30)
    assert at.session_state["guided_step"] == 1
    at.button(key="guided_back_btn").click().run(timeout=30)
    assert at.session_state["guided_step"] == 0
    assert "guided_back_btn" not in _keys(at)

    for _ in range(3):
        at.button(key="guided_next_btn").click().run(timeout=30)
    assert not at.exception
    assert at.session_state["guided_step"] == 3
    assert "guided_next_btn" not in _keys(at)
    assert "guided_back_btn" in _keys(at)


def test_translations_cover_guided_keys():
    translations = _load_translations()
    assert set(translations["en"]) == set(translations["zh"])
    for key in PHASE2_KEYS:
        assert key in translations["en"] and key in translations["zh"], key


# ---------------------------------------------------------------------------
# Phase 3: message step
# ---------------------------------------------------------------------------

def _open_message_step():
    at = _open_greeting()
    at.button(key="guided_next_btn").click().run(timeout=30)
    at.button(key="guided_next_btn").click().run(timeout=30)
    assert at.session_state["guided_step"] == 2
    return at


def _preview_text(at):
    return "\n".join(m.value for m in at.markdown)


COUNTER = "{count} of 300 characters. Shorter messages make a code that is easier to scan."


def test_message_step_widgets_and_live_preview():
    at = _open_message_step()
    assert not at.exception
    demo = get_seasonal_demo()
    assert at.text_input(key="guided_g_from_input").value == demo.from_name
    assert at.text_input(key="guided_g_to_input").value == demo.to_name
    assert at.text_area(key="guided_g_message_input").value == demo.message
    assert at.text_input(key="guided_g_visible_input").value == ""
    assert 'class="qg-card"' in _preview_text(at)

    at.text_area(key="guided_g_message_input").input("Hello world").run(timeout=30)
    assert not at.exception
    preview = _preview_text(at)
    assert '<div class="msg">Hello world</div>' in preview
    assert '"Hello world"' not in preview
    assert COUNTER.format(count=11) in [c.value for c in at.caption]

    at.text_area(key="guided_g_message_input").input("").run(timeout=30)
    assert COUNTER.format(count=0) in [c.value for c in at.caption]


def test_message_widget_values_write_back():
    at = _open_message_step()
    at.text_input(key="guided_g_from_input").input("Alice")
    at.text_input(key="guided_g_to_input").input("Bob")
    at.text_area(key="guided_g_message_input").input("Hello")
    at.text_input(key="guided_g_visible_input").input("Scan me")
    at.run(timeout=30)
    assert not at.exception
    assert at.session_state["guided_g_from"] == "Alice"
    assert at.session_state["guided_g_to"] == "Bob"
    assert at.session_state["guided_g_message"] == "Hello"
    assert at.session_state["guided_g_visible"] == "Scan me"
    preview = _preview_text(at)
    assert "Alice" in preview and "Bob" in preview and "Hello" in preview


def test_message_html_is_stripped_with_warning():
    at = _open_message_step()
    at.text_area(key="guided_g_message_input").input("<b>Hello</b> world").run(timeout=30)
    assert not at.exception
    assert at.session_state["guided_g_message"] == "Hello world"
    assert any("HTML tags" in w.value for w in at.warning)
    preview = _preview_text(at)
    assert '<div class="msg">Hello world</div>' in preview
    assert "<b>Hello</b>" not in preview


def test_missing_fields_warn_and_disable_next():
    at = _open_message_step()
    at.text_input(key="guided_g_from_input").input(" ")
    at.text_input(key="guided_g_to_input").input("")
    at.text_area(key="guided_g_message_input").input("")
    at.run(timeout=30)
    assert not at.exception
    assert at.button(key="guided_next_btn").disabled is True
    assert any("from, to, message" in w.value for w in at.warning)

    at.text_input(key="guided_g_from_input").input("A")
    at.text_input(key="guided_g_to_input").input("B")
    at.text_area(key="guided_g_message_input").input("Hi")
    at.run(timeout=30)
    assert at.button(key="guided_next_btn").disabled is False
    assert not any("Please fill in" in w.value for w in at.warning)


def test_message_stored_value_survives_navigation():
    at = _open_message_step()
    at.text_input(key="guided_g_from_input").input("Stored").run(timeout=30)
    at.button(key="guided_back_btn").click().run(timeout=30)
    assert at.session_state["guided_step"] == 1
    at.button(key="guided_next_btn").click().run(timeout=30)
    assert at.session_state["guided_step"] == 2
    assert at.text_input(key="guided_g_from_input").value == "Stored"


# ---------------------------------------------------------------------------
# Phase 4: generate step and Start over
# ---------------------------------------------------------------------------

FAKE_URL = "https://example.test/g"
FAKE_PNG = b"\x89PNG\r\n\x1a\n"
FAKE_STATS = {"byte_size": 1, "recommended_qr_version": 1, "fits_in_qr": True}
PHONE_TIP = "Test it with your phone camera before you send it"
DONATION_URL = "https://www.paypal.com/ncp/payment/NUQG396UTFRMG"


def _fake_builder(monkeypatch):
    """Replace the QR builder with one that records its calls."""
    from tabs import components

    calls = []

    def fake(*args, **kwargs):
        calls.append((args, kwargs))
        return FAKE_URL, FAKE_PNG, dict(FAKE_STATS)

    monkeypatch.setattr(components, "build_greeting_qr", fake)
    return calls


def _open_generate_step():
    """Fill the stored fields, then open Send."""
    at = _open_greeting()
    at.session_state["guided_g_theme"] = "fireworks"
    at.session_state["guided_g_from"] = "Alice"
    at.session_state["guided_g_to"] = "Bob"
    at.session_state["guided_g_message"] = "Happy new year"
    at.session_state["guided_g_background"] = ""
    at.session_state["guided_g_visible"] = "Scan me"
    at.session_state["guided_step"] = 3
    at.run(timeout=30)
    assert not at.exception
    return at


ALL_GUIDED_KEYS = PHASE2_KEYS + [
    "guided.greeting.from", "guided.greeting.to", "guided.greeting.message",
    "guided.greeting.visible_label", "guided.greeting.html_removed",
    "guided.generate.summary", "guided.generate.not_generated", "guided.generate.button",
]


def test_send_step_auto_generates_without_generate_button_and_shows_stamp(monkeypatch):
    _fake_builder(monkeypatch)
    at = _open_generate_step()
    assert "guided_generate_btn" not in _keys(at)
    assert at.session_state["guided_generated"] is True
    page = _preview_text(at)
    assert 'class="qg-stamp"' in page
    assert 'alt="QR code for Bob"' in page
    assert at.download_button(key="guided_download_btn").proto.type == "primary"
    assert [c.value for c in at.code] == [FAKE_URL]
    assert PHONE_TIP in [c.value for c in at.caption]
    assert DONATION_URL in [b.proto.url for b in at.link_button]


def test_send_download_calls_log_download(monkeypatch):
    import tabs.guided_greeting as guided_greeting

    _fake_builder(monkeypatch)
    logged = []
    monkeypatch.setattr(guided_greeting, "log_download", lambda filename: logged.append(filename))
    at = _open_generate_step()
    assert logged == []
    at.download_button(key="guided_download_btn").click().run(timeout=30)
    assert not at.exception
    assert logged == ["qr-greeting.png"]


def test_send_uses_stored_fields_and_builds_once(monkeypatch):
    at = _open_greeting()
    calls = _fake_builder(monkeypatch)
    at.session_state["guided_g_theme"] = "fireworks"
    at.session_state["guided_g_from"] = "Alice"
    at.session_state["guided_g_to"] = "Bob"
    at.session_state["guided_g_message"] = "Happy new year"
    at.session_state["guided_g_background"] = ""
    at.session_state["guided_g_visible"] = "Scan me"
    at.session_state["guided_step"] = 3
    at.run(timeout=30)
    assert not at.exception
    assert len(calls) == 1
    args, kwargs = calls[0]
    assert args == ("Alice", "Bob", "Happy new year", "fireworks")
    assert kwargs == {"background": "", "visible_message": "Scan me", "all_sides": False}


def test_send_shows_letter_link_tip_and_donation(monkeypatch):
    from datetime import datetime
    from unittest.mock import patch

    _fake_builder(monkeypatch)
    with patch("tabs.guided_greeting.display_greeting_letter") as letter:
        at = _open_generate_step()
    assert not at.exception
    greeting = letter.call_args.args[0]
    assert set(greeting) == {"to", "from", "message", "theme", "background", "created"}
    assert (greeting["to"], greeting["from"], greeting["message"]) == ("Bob", "Alice", "Happy new year")
    assert greeting["created"] == datetime.now().strftime("%Y-%m-%d")
    assert [c.value for c in at.code] == [FAKE_URL]
    assert [c.value for c in at.caption].count(PHONE_TIP) == 1
    assert DONATION_URL in [b.proto.url for b in at.link_button]


def test_send_with_real_builder_shows_a_png_stamp():
    at = _open_generate_step()
    page = _preview_text(at)
    assert 'src="data:image/png;base64,iVBORw0KGgo' in page
    assert at.code[0].value.startswith("http")


def test_start_over_clears_only_guided_keys():
    at = _open_greeting()
    at.button(key="guided_next_btn").click().run(timeout=30)
    at.session_state["unrelated_key"] = "keep"
    at.session_state["guided_g_from"] = "Custom sender"
    at.button(key="guided_start_over_btn").click().run(timeout=30)
    assert not at.exception
    assert at.session_state["unrelated_key"] == "keep"
    # Every guided_ key was cleared; the tab then reopens the card at its first step
    assert at.session_state["guided_path"] == "greeting"
    assert at.session_state["guided_step"] == 0
    assert at.session_state["guided_generated"] is False
    assert at.session_state["guided_g_from"] == get_seasonal_demo().from_name
    assert "guided_choose_funnel_btn" in _keys(at)


def test_translations_cover_all_guided_keys():
    translations = _load_translations()
    assert set(translations["en"]) == set(translations["zh"])
    named = ["guided.header", "guided.subtitle", "guided.progress", "guided.missing_fields",
             "guided.choose.funnel_soon", "guided.greeting.no_background"]
    for key in ALL_GUIDED_KEYS + named:
        assert key in translations["en"] and key in translations["zh"], key


# ---------------------------------------------------------------------------
# Piece 2, phase 3: greeting review fixes
# ---------------------------------------------------------------------------

def _html_removed_text():
    return _load_translations()["en"]["guided.greeting.html_removed"]


def test_preview_escapes_from_and_to_names():
    at = _open_message_step()
    at.text_input(key="guided_g_from_input").input("<i>X</i>")
    at.text_input(key="guided_g_to_input").input("<b>Y</b>")
    at.run(timeout=30)
    assert not at.exception
    preview = _preview_text(at)
    assert "&lt;i&gt;X&lt;/i&gt;" in preview and "&lt;b&gt;Y&lt;/b&gt;" in preview
    assert "<i>X</i>" not in preview and "<b>Y</b>" not in preview


def test_message_html_is_stripped_once_in_widget_and_warning():
    at = _open_message_step()
    at.text_area(key="guided_g_message_input").input("<b>Hello</b> world").run(timeout=30)
    assert not at.exception
    assert at.text_area(key="guided_g_message_input").value == "Hello world"
    assert at.session_state["guided_g_message"] == "Hello world"
    assert [w.value for w in at.warning].count(_html_removed_text()) == 1

    at.run(timeout=30)
    assert not at.exception
    assert _html_removed_text() not in [w.value for w in at.warning]
    assert at.text_area(key="guided_g_message_input").value == "Hello world"


def test_message_without_html_does_not_warn():
    at = _open_message_step()
    at.text_area(key="guided_g_message_input").input("plain text").run(timeout=30)
    assert not at.exception
    assert at.session_state["guided_g_message"] == "plain text"
    assert _html_removed_text() not in [w.value for w in at.warning]


def test_theme_help_uses_translated_theme_text(monkeypatch):
    import tabs.guided_greeting as guided_greeting

    real = guided_greeting._
    seen = []

    def recording(key, **kwargs):
        if key == "guided.greeting.theme_help":
            seen.append(kwargs.get("theme"))
        return real(key, **kwargs)

    monkeypatch.setattr(guided_greeting, "_", recording)
    at = _open_greeting()
    assert not at.exception
    assert "Fireworks" in seen and "Lights" in seen
    help_text = _load_translations()["en"]["guided.greeting.theme_help"].format(theme="Fireworks")
    assert at.button(key="guided_theme_fireworks").help == help_text


# ---------------------------------------------------------------------------
# Piece 3: a shared link fills the card
# ---------------------------------------------------------------------------

def test_url_params_prefill_words_step():
    at = AppTest.from_function(_app)
    at.query_params["from"] = "A"
    at.query_params["to"] = "B"
    at.query_params["message"] = "Hi"
    at.run(timeout=30)
    assert not at.exception
    assert at.session_state["guided_step"] == 2
    assert at.text_input(key="guided_g_from_input").value == "A"
    assert at.text_input(key="guided_g_to_input").value == "B"
    assert at.text_area(key="guided_g_message_input").value == "Hi"

    # Moving on is not undone by the link on the next run
    at.button(key="guided_back_btn").click().run(timeout=30)
    assert at.session_state["guided_step"] == 1


def test_unknown_prefill_background_shows_warning():
    at = AppTest.from_function(_app)
    at.query_params["background"] = "missing.gif"
    at.run(timeout=30)
    assert not at.exception
    assert at.warning
    assert "not used" in at.warning[0].value


# ---------------------------------------------------------------------------
# Piece 3: video links on Look, all four sides on Send
# ---------------------------------------------------------------------------

VIDEO_URL = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"


def _open_look():
    at = _open_greeting()
    at.button(key="guided_next_btn").click().run(timeout=30)
    assert at.session_state["guided_step"] == 1
    return at


def _choose_video(at):
    at.selectbox(key="guided_g_background_select").set_value("Use a video link").run(timeout=30)
    assert not at.exception
    return at


def test_look_background_select_has_video_option_and_video_input():
    at = _open_look()
    assert "Use a video link" in at.selectbox(key="guided_g_background_select").options
    _choose_video(at)
    assert at.text_input(key="guided_g_video_url_input") is not None


def test_valid_video_url_sets_background_and_survives_look():
    at = _choose_video(_open_look())
    at.text_input(key="guided_g_video_url_input").input(VIDEO_URL).run(timeout=30)
    assert not at.exception
    assert at.session_state["guided_g_background"] == VIDEO_URL
    assert at.success

    # Words and back again: Look shows the link and keeps it
    at.button(key="guided_next_btn").click().run(timeout=30)
    at.button(key="guided_back_btn").click().run(timeout=30)
    assert at.session_state["guided_step"] == 1
    assert at.selectbox(key="guided_g_background_select").value == "Use a video link"
    assert at.text_input(key="guided_g_video_url_input").value == VIDEO_URL
    assert at.session_state["guided_g_background"] == VIDEO_URL


def test_invalid_video_url_is_not_used():
    at = _choose_video(_open_look())
    at.text_input(key="guided_g_video_url_input").input("not-a-url").run(timeout=30)
    assert not at.exception
    assert at.session_state["guided_g_background"] != "not-a-url"
    assert at.warning


def test_private_keep_background_survives_look():
    at = _open_greeting()
    at.session_state["guided_g_background"] = "keep/letter-background-design-01.jpg"
    at.button(key="guided_next_btn").click().run(timeout=30)
    assert not at.exception
    assert at.session_state["guided_step"] == 1
    at.run(timeout=30)
    assert at.session_state["guided_g_background"] == "keep/letter-background-design-01.jpg"


def test_background_select_change_sets_gif():
    gifs = get_available_gifs()
    assert "Christmas-Animation1.gif" in gifs
    at = _open_look()
    at.selectbox(key="guided_g_background_select").set_value("Christmas-Animation1.gif").run(timeout=30)
    assert not at.exception
    assert at.session_state["guided_g_background"] == "Christmas-Animation1.gif"

    at.selectbox(key="guided_g_background_select").set_value("No background").run(timeout=30)
    assert at.session_state["guided_g_background"] == ""


def test_send_all_sides_checkbox_passes_true_and_default_false(monkeypatch):
    calls = _fake_builder(monkeypatch)
    at = _open_generate_step()
    assert calls[-1][1]["all_sides"] is False
    at.checkbox(key="guided_g_all_sides_input").check().run(timeout=30)
    assert not at.exception
    assert calls[-1][1]["all_sides"] is True


def test_start_over_after_a_shared_link_does_not_prefill_again():
    at = AppTest.from_function(_app)
    at.query_params["from"] = "A"
    at.query_params["message"] = "Hi"
    at.run(timeout=30)
    assert at.session_state["guided_step"] == 2
    at.button(key="guided_start_over_btn").click().run(timeout=30)
    assert not at.exception
    assert at.session_state["guided_step"] == 0
    assert at.session_state["guided_g_from"] == get_seasonal_demo().from_name
