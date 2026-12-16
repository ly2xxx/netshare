"""Dear Letter piece 2: "No theme" is first on the Occasion step and starts selected."""
import sys
from pathlib import Path

from streamlit.testing.v1 import AppTest

from greeting_formats import encode_greeting_to_url
from utils.demo_data import get_seasonal_demo

sys.path.insert(0, str(Path(__file__).parent))
from test_guided_greeting import _open_greeting  # noqa: E402

THEME_ORDER = [
    "guided_theme_general", "guided_theme_snowflake", "guided_theme_fireworks", "guided_theme_lights",
    "guided_theme_stars", "guided_theme_confetti", "guided_theme_champagne", "guided_theme_hearts",
    "guided_theme_valentine", "guided_theme_farewell", "guided_theme_burn_after_read",
]


def _button(at: AppTest, key: str):
    return next(button for button in at.button if button.key == key)


def _run_init_fields() -> AppTest:
    at = AppTest.from_string(
        "import streamlit as st\n"
        "from tabs import guided_greeting\n"
        "st.session_state['language'] = 'en'\n"
        "guided_greeting._init_fields()\n"
    ).run(timeout=20)
    assert not at.exception
    return at


def _run_theme_step(record_columns: bool = False) -> AppTest:
    at = AppTest.from_string(
        "import streamlit as st\n"
        "from tabs import guided_greeting\n"
        "st.session_state['language'] = 'en'\n"
        f"record = {record_columns!r}\n"
        "calls = []\n"
        "real_columns = st.columns\n"
        "if record:\n"
        "    def recorder(spec, *args, **kwargs):\n"
        "        calls.append(spec)\n"
        "        return real_columns(spec, *args, **kwargs)\n"
        "    st.columns = recorder\n"
        "try:\n"
        "    guided_greeting._init_fields()\n"
        "    guided_greeting._render_theme_step()\n"
        "finally:\n"
        "    st.columns = real_columns\n"
        "if record:\n"
        "    st.session_state['_column_specs'] = calls\n"
    ).run(timeout=20)
    assert not at.exception
    return at


def _say(language: str, call: str) -> str:
    at = AppTest.from_string(
        "import streamlit as st\n"
        "from i18n import get_text as _\n"
        f"st.session_state['language'] = {language!r}\n"
        f"st.write({call})\n"
    ).run(timeout=20)
    assert not at.exception
    return at.markdown[0].value


def test_fresh_guided_path_starts_with_no_theme_and_keeps_sample_fields():
    at = _run_init_fields()
    demo = get_seasonal_demo()
    assert at.session_state["guided_g_theme"] == "general"
    assert at.session_state["guided_g_from"] == demo.from_name
    assert at.session_state["guided_g_to"] == demo.to_name
    assert at.session_state["guided_g_message"] == demo.message


def test_no_theme_tile_is_first_with_labels_help_and_layout():
    at = _run_theme_step(record_columns=True)
    assert at.session_state["_column_specs"] == [5, 5, 5]
    assert [b.key for b in at.button if b.key and b.key.startswith("guided_theme_")] == THEME_ORDER
    general = _button(at, "guided_theme_general")
    assert general.proto.type == "primary"
    assert general.label == "✉️ No theme"
    assert general.help == "Send the card without a theme icon"
    assert all(_button(at, key).proto.type == "secondary" for key in THEME_ORDER[1:])


def test_choosing_snowflake_then_no_theme_resets_primary():
    at = _run_theme_step()
    at = _button(at, "guided_theme_snowflake").click().run(timeout=20)
    assert at.session_state["guided_g_theme"] == "snowflake"
    assert _button(at, "guided_theme_snowflake").proto.type == "primary"
    assert _button(at, "guided_theme_general").proto.type == "secondary"
    at = _button(at, "guided_theme_general").click().run(timeout=20)
    assert at.session_state["guided_g_theme"] == "general"
    assert _button(at, "guided_theme_general").proto.type == "primary"
    assert _button(at, "guided_theme_snowflake").proto.type == "secondary"


def test_send_step_with_general_shows_stamp_and_url():
    at = _open_greeting()
    at.session_state["guided_g_from"] = "Linda"
    at.session_state["guided_g_to"] = "Andreas"
    at.session_state["guided_g_message"] = "Happy new year"
    at.session_state["guided_g_background"] = ""
    at.session_state["guided_step"] = 3
    at.run(timeout=30)
    assert not at.exception
    assert at.session_state["guided_g_theme"] == "general"
    stamp = next(m.value for m in at.markdown if 'class="qg-stamp"' in m.value)
    assert "✉️" in stamp
    assert any("th=general" in c.value for c in at.code)
    url = encode_greeting_to_url({"from": "A", "to": "B", "message": "Hello", "theme": "general"})
    assert "th=general" in url


def test_no_theme_translations_in_english_and_chinese():
    assert _say("en", '_("guided.theme.none")') == "✉️ No theme"
    assert _say("en", '_("guided.theme.none_help")') == "Send the card without a theme icon"
    assert _say("zh", '_("guided.theme.none")') == "✉️ 无主题"
    assert _say("zh", '_("guided.theme.none_help")') == "不带主题图标发送贺卡"
