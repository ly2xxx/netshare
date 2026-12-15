"""A background that came in a link: a rejected video link is left out at Send,
and a private background is named on Look."""
from streamlit.testing.v1 import AppTest

from tabs import components

FAKE = ("https://example.test/?d=abc", b"\x89PNG\r\n\x1a\n",
        {"char_count": 1, "byte_size": 1, "recommended_qr_version": 1, "fits_in_qr": True})
PRIVATE = "letter-background-design-02.jpg"  # only in keep/; design-01 is also a public gif


def _send_app():
    from tabs import guided_greeting
    guided_greeting._render_generate_step()


def _look_app():
    from tabs import guided_greeting
    guided_greeting._render_background_step()


def _run(app, background):
    at = AppTest.from_function(app)
    for key, value in {"guided_g_from": "A", "guided_g_to": "B", "guided_g_message": "Hi",
                       "guided_g_theme": "snowflake", "guided_g_visible": "",
                       "guided_g_background": background}.items():
        at.session_state[key] = value
    at.run(timeout=30)
    assert not at.exception
    return at


def _record_builds(monkeypatch, status):
    calls = []
    monkeypatch.setattr(components, "check_background_url", lambda url: (status, "msg"))

    def fake(*args, **kwargs):
        calls.append(kwargs)
        return FAKE

    monkeypatch.setattr(components, "build_greeting_qr", fake)
    return calls


def test_rejected_http_background_builds_with_empty_background_and_warns(monkeypatch):
    calls = _record_builds(monkeypatch, "invalid")
    at = _run(_send_app, "https://bad.example/x")
    assert calls[-1]["background"] == ""
    assert any("without a background" in w.value for w in at.warning)
    # The stored choice itself is left alone
    assert at.session_state["guided_g_background"] == "https://bad.example/x"


def test_accepted_http_background_is_passed_unchanged(monkeypatch):
    calls = _record_builds(monkeypatch, "valid")
    at = _run(_send_app, "https://ok.example/x")
    assert calls[-1]["background"] == "https://ok.example/x"
    assert not any("without a background" in w.value for w in at.warning)


def test_private_background_survives_look_and_caption_names_it():
    at = _run(_look_app, PRIVATE)
    assert at.session_state["guided_g_background"] == PRIVATE
    assert any(PRIVATE in c.value for c in at.caption)
    assert at.selectbox(key="guided_g_background_select").value == "No background"


def test_empty_background_shows_no_private_caption():
    at = _run(_look_app, "")
    assert not any(PRIVATE in c.value for c in at.caption)
    assert not any("private background" in c.value for c in at.caption)


def test_public_gif_is_not_called_private():
    # Christmas-Animation1.gif is in both gif/ and keep/
    at = _run(_look_app, "Christmas-Animation1.gif")
    assert not any("private background" in c.value for c in at.caption)
