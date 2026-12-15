"""Values from greeting and funnel links are escaped before they reach HTML."""
import pytest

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
