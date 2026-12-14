"""AppTest coverage for the Get Started tab's guided greeting path."""
import json
import os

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
    at = _run()
    at.button(key="guided_choose_greeting_btn").click().run(timeout=30)
    return at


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
    assert translations["en"]["app.tabs.demo"] == "🚀 Get Started"
    assert translations["zh"]["app.tabs.demo"] == "🚀 开始使用"
    with open(os.path.join(APP_DIR, "app.py"), encoding="utf-8") as f:
        assert 'tab_keys = ["demo", "create", "scan", "examples"]' in f.read()


def test_chooser_shows_guided_greeting_and_disabled_funnel():
    at = _run()
    assert not at.exception
    assert at.title[0].value == "🚀 Get Started"
    assert at.button(key="guided_choose_greeting_btn").disabled is False
    assert at.button(key="guided_choose_funnel_btn").disabled is True
    assert any("Coming soon" in c.value for c in at.caption)


def test_choosing_greeting_opens_theme_step_with_progress():
    at = _open_greeting()
    assert not at.exception
    assert at.session_state["guided_path"] == "greeting"
    assert at.session_state["guided_step"] == 0
    assert at.session_state["guided_generated"] is False
    assert at.get("progress")[0].proto.value == 25
    assert any("Step 1 of 4" in c.value for c in at.caption)
    assert "guided_back_btn" not in _keys(at)
    assert at.button(key="guided_next_btn").disabled is False
    assert "guided_start_over_btn" in _keys(at)


def test_theme_buttons_exclude_general_and_selected_is_primary():
    at = _open_greeting()
    theme_keys = {k for k in _keys(at) if k and k.startswith("guided_theme_")}
    expected = {f"guided_theme_{t}" for t in THEME_ICONS if t != "general"}
    assert theme_keys == expected

    selected = get_seasonal_demo().theme
    assert at.button(key=f"guided_theme_{selected}").proto.type == "primary"
    other = next(k for k in expected if k != f"guided_theme_{selected}")
    assert at.button(key=other).proto.type == "secondary"

    at.button(key=other).click().run(timeout=30)
    assert at.session_state["guided_g_theme"] == other[len("guided_theme_"):]
    assert at.button(key=other).proto.type == "primary"


def test_background_options_and_preview():
    at = _open_greeting()
    at.button(key="guided_next_btn").click().run(timeout=30)
    assert at.session_state["guided_step"] == 1
    gifs = get_available_gifs()
    box = at.selectbox(key="guided_g_background_select")
    assert box.options == ["No background"] + gifs

    box.select("No background").run(timeout=30)
    assert at.session_state["guided_g_background"] == ""
    assert len(at.get("image")) == 0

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
