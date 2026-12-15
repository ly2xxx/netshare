"""The Create Greeting tab is folded into Write a card: nothing may still use it."""
import inspect
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_create_tab_file_is_absent():
    path = ROOT / "streamlit" / "tabs" / "create_tab.py"
    assert not path.exists()


def test_app_source_has_no_create_tab_reference():
    source = (ROOT / "streamlit" / "app.py").read_text(encoding="utf-8")
    assert "create_tab" not in source
    assert '"create":' not in source


def test_theme_step_has_no_emoji_parameter():
    from tabs import guided_greeting

    assert "emoji" not in inspect.signature(guided_greeting._render_theme_step).parameters
    assert "emoji" not in inspect.getsource(guided_greeting._render_theme_step)
