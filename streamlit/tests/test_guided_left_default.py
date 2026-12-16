"""Text Size and Style piece 1: the Send step starts lined up on the left."""
from types import SimpleNamespace

from tabs import guided_greeting


def test_init_fields_text_align_defaults_left(monkeypatch):
    monkeypatch.setattr(guided_greeting, "get_seasonal_demo",
                        lambda: SimpleNamespace(from_name="A", to_name="B", message="hi"))
    monkeypatch.setattr(guided_greeting.st, "session_state", {})
    guided_greeting._init_fields()
    assert guided_greeting.st.session_state["guided_g_text_align"] == "left"
