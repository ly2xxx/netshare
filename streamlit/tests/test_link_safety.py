"""Values from greeting and funnel links are escaped before they reach HTML."""
import re

import pytest
from streamlit.testing.v1 import AppTest

from utils.safe_html import escape_text, safe_link


def test_escape_text_none_and_empty():
    assert escape_text(None) == ""
    assert escape_text("") == ""


def test_escape_text_escapes_tags_and_quotes():
    assert escape_text("<b>") == "&lt;b&gt;"
    assert escape_text('He said "hi" & \'bye\'') == 'He said &quot;hi&quot; &amp; &#x27;bye&#x27;'


def test_escape_text_quote_false_leaves_quotes():
    assert escape_text("'&<>", quote=False) == "'&amp;&lt;&gt;"


@pytest.mark.parametrize("url", [None, "", "javascript:alert(1)", "JAVASCRIPT:alert(1)", "data:text/html,<b>"])
def test_safe_link_rejects_unsafe_and_empty(url):
    assert safe_link(url) == "#"


def test_safe_link_allows_http_and_escapes_ampersand():
    assert safe_link("Https://ok.example/?a=1&b=2") == "Https://ok.example/?a=1&amp;b=2"


def _greeting_view_app():
    from tabs import view_page
    view_page.render()


def _funnel_app():
    from tabs import view_page
    view_page.render()


def _run(app, **params):
    at = AppTest.from_function(app)
    for key, value in params.items():
        at.query_params[key] = value
    at.run(timeout=30)
    assert not at.exception
    return at


def _srcdoc(at):
    return at.get("iframe")[0].proto.srcdoc


def test_greeting_view_escapes_message_and_from():
    at = _run(_greeting_view_app, m="<i>X</i>", f="<b>Y</b>")
    text = " ".join(m.value for m in at.markdown)
    assert "&lt;i&gt;X" in text
    assert "&lt;b&gt;Y" in text
    assert "<i>X</i>" not in text
    assert "<b>Y</b>" not in text


def test_funnel_escapes_text_and_unsafe_cta():
    at = _run(_funnel_app, t="funnel", fh="<b>Hi</b>", m="- <img src=x onerror=1>", fu="javascript:alert(1)")
    srcdoc = _srcdoc(at)
    assert "&lt;b&gt;Hi" in srcdoc
    assert "<img src=x" not in srcdoc
    assert "javascript:" not in srcdoc
    assert 'href="#"' in srcdoc


def test_funnel_accepts_safe_http_cta():
    at = _run(_funnel_app, t="funnel", fu="https://shop.example")
    assert 'href="https://shop.example"' in _srcdoc(at)


def test_funnel_escapes_all_text_fields_and_lines():
    at = _run(
        _funnel_app,
        t="funnel",
        fc="<b>C</b>",
        fp="<i>P</i>",
        fg="<u>G</u>",
        f="<em>F</em>",
        m="\u2713 <script>a</script>\n\u2022 <b>b</b>\n- <i>c</i>",
    )
    srcdoc = _srcdoc(at)
    for escaped in ("&lt;b&gt;C", "&lt;i&gt;P", "&lt;u&gt;G", "&lt;em&gt;F", "&lt;script&gt;a", "&lt;b&gt;b", "&lt;i&gt;c"):
        assert escaped in srcdoc
    for raw in ("<b>C", "<i>P", "<u>G", "<em>F", "<script>a", "<b>b", "<i>c"):
        assert raw not in srcdoc


def test_funnel_escapes_direct_video_url():
    # The plan's https://video.example/a?x=1&y=2 isn't a video URL to
    # convert_to_embed_url (no video extension), so no <source> would be rendered;
    # this URL takes the same direct-video path (see build-log.md).
    at = _run(_funnel_app, t="funnel", bg="https://video.example/a.mp4?x=1&y=2")
    srcdoc = _srcdoc(at)
    assert "https://video.example/a.mp4?x=1&amp;y=2" in srcdoc
    assert "https://video.example/a.mp4?x=1&y=2" not in srcdoc


def _app_letter_unsafe_background():
    from qr.display import display_greeting_letter
    display_greeting_letter({"to": "To", "from": "From", "message": "Hello", "theme": "general",
                             "background": "../app.py", "created": "2026-01-01"})


def _app_letter_valid_background():
    from qr.display import display_greeting_letter
    display_greeting_letter({"to": "To", "from": "From", "message": "Hello", "theme": "general",
                             "background": "Christmas-Animation1.gif", "created": "2026-01-01"})


def _app_letter_message():
    from qr.display import display_greeting_letter
    display_greeting_letter({"to": "To", "from": "From", "message": "<script>x</script> https://a.example",
                             "theme": "general", "background": "", "created": "2026-01-01"})


def _app_letter_names():
    from qr.display import display_greeting_letter
    display_greeting_letter({"to": "<b>To</b>", "from": "<i>From</i>", "message": "Hello", "theme": "general",
                             "background": "", "created": "2026-01-01"})


def _app_letter_web_background():
    from qr.display import display_greeting_letter
    display_greeting_letter({"to": "To", "from": "From", "message": "Hello", "theme": "general",
                             "background": "https://www.instagram.com/reel/ABC123/?x=1&y=2",
                             "created": "2026-01-01"})


def test_letter_rejects_unknown_local_background():
    at = _run(_app_letter_unsafe_background)
    assert at.get("iframe") == []


def test_letter_accepts_known_local_background():
    at = _run(_app_letter_valid_background)
    assert len(at.get("iframe")) == 1


def test_letter_escapes_message_and_keeps_https_link():
    at = _run(_app_letter_message)
    text = " ".join(m.value for m in at.markdown)
    assert "&lt;script&gt;" in text
    assert 'href="https://a.example"' in text
    assert "<script>x</script>" not in text


def test_letter_escapes_to_and_from():
    at = _run(_app_letter_names)
    text = " ".join(m.value for m in at.markdown)
    assert "&lt;b&gt;To" in text
    assert "&lt;i&gt;From" in text
    assert "<b>To</b>" not in text
    assert "<i>From</i>" not in text


def test_letter_escapes_web_background_url_in_iframe():
    # The plan's https://cdn.example/bg.jpg?x=1&y=2 classifies as 'other_url', which
    # renders no background and no iframe; an Instagram link puts the URL into the
    # button's href, the attribute this behaviour is about (see build-log.md).
    at = _run(_app_letter_web_background)
    assert len(at.get("iframe")) == 1
    srcdoc = _srcdoc(at)
    assert "https://www.instagram.com/reel/ABC123/?x=1&amp;y=2" in srcdoc
    assert "https://www.instagram.com/reel/ABC123/?x=1&y=2" not in srcdoc


def _app_letter_traversal_to_image():
    from qr.display import display_greeting_letter
    display_greeting_letter({"to": "To", "from": "From", "message": "Hello", "theme": "general",
                             "background": "../greeting.png", "created": "2026-01-01"})


def test_letter_rejects_traversal_to_a_real_image():
    # streamlit/greeting.png exists, so before the fix keep/../greeting.png was read
    # and embedded as the letter's background.
    at = _run(_app_letter_traversal_to_image)
    assert at.get("iframe") == []


def _app_animated_qr():
    from qr.display import display_animated_qr
    display_animated_qr("https://example.com")


def test_animated_qr_pins_script_with_integrity_and_crossorigin():
    at = _run(_app_animated_qr)
    srcdoc = _srcdoc(at)
    script_tags = re.findall(r"<script\b[^>]*>", srcdoc)
    tag = next(tag for tag in script_tags if "qr-code.js" in tag)
    assert 'src="https://unpkg.com/@bitjson/qr-code@1.0.2/dist/qr-code.js"' in tag
    assert 'type="module"' in tag
    assert 'integrity="sha384-6tFGWieLoO/I0wZXrK9oVlzTYKsiMA4skHQ/G5qKQIPquxlRT8PHvBJrgUaF9PDO"' in tag
    assert 'crossorigin="anonymous"' in tag
    assert "onerror=" in tag
