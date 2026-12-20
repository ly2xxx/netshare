"""The recipient page shows a card's background, as Send and Scan do."""
from streamlit.testing.v1 import AppTest

from i18n import get_text as _


def _view_app():
    from tabs import view_page
    view_page.render()


def _run(**params):
    at = AppTest.from_function(_view_app)
    for key, value in params.items():
        at.query_params[key] = value
    at.run(timeout=30)
    assert not at.exception
    return at


def _cards(at):
    return [m.value for m in at.markdown if 'class="qg-card"' in m.value]


def _srcdocs(at):
    return [iframe.proto.srcdoc or "" for iframe in at.get("iframe")]


def test_background_link_renders_one_letter_iframe_without_card():
    at = _run(f="A", t="B", m="Hello", th="snowflake", bg="Christmas-Animation1.gif")
    assert len(at.get("iframe")) == 1
    srcdoc = at.get("iframe")[0].proto.srcdoc
    assert "with-background" in srcdoc
    assert "B" in srcdoc and "Hello" in srcdoc
    assert _cards(at) == []
    assert at.button(key="view_write_own_card").label == "Build your own card"
    assert len(at.button) == 1


def test_link_without_background_keeps_one_airmail_card_and_no_iframe():
    at = _run(f="A", t="B", m="Hello", th="snowflake")
    assert len(_cards(at)) == 1
    assert len(at.get("iframe")) == 0
    assert not any("with-background" in src for src in _srcdocs(at))
    assert at.button(key="view_write_own_card").label == "Build your own card"
    assert len(at.button) == 1


def test_background_view_escapes_message_html_once():
    at = _run(f="A", t="B", m="<i>X</i>", th="snowflake", bg="Christmas-Animation1.gif")
    srcdoc = _srcdocs(at)[0]
    assert "&lt;i&gt;X" in srcdoc
    assert "<i>X" not in srcdoc


def test_unknown_background_draws_no_background_and_does_not_raise():
    at = _run(f="A", t="B", m="Hello", th="snowflake", bg="../../etc/passwd")
    assert not any("with-background" in src for src in _srcdocs(at))
    assert not any("with-background" in m.value for m in at.markdown)


def test_missing_message_shows_invalid_data_error_without_background():
    at = _run(f="A", t="B", th="snowflake", bg="Christmas-Animation1.gif")
    assert len(at.error) == 1
    assert _("view_page.invalid_data") in at.error[0].value
    assert not any("with-background" in src for src in _srcdocs(at))
    assert len(at.button) == 1
    assert at.button[0].label == _("common.buttons.go_home")
