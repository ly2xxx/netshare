"""The letter (display_greeting_letter) is airmail stationery in both of its paths."""
import re

import config
from qr import display

FONT_FILES = [
    "bricolage-grotesque-latin-600-normal.woff2",
    "bricolage-grotesque-latin-700-normal.woff2",
    "atkinson-hyperlegible-next-latin-400-normal.woff2",
    "atkinson-hyperlegible-next-latin-400-italic.woff2",
    "atkinson-hyperlegible-next-latin-700-normal.woff2",
    "atkinson-hyperlegible-next-latin-700-italic.woff2",
]


def _rule(css, selector):
    return re.search(re.escape(selector) + r"\s*\{([^}]*)\}", css).group(1)


def test_css_letter_container_is_stationery():
    css = config.CSS_STYLES
    letter = _rule(css, ".letter-container")
    for needle in ("var(--paper)", "var(--ink)", "var(--postbox)", "var(--airmail)",
                   "repeating-linear-gradient", "Atkinson Hyperlegible Next", "max-width: 36rem"):
        assert needle in letter, needle
    assert "Georgia" not in letter
    # Names are set in the heading font
    assert "Bricolage Grotesque" in _rule(css, ".letter-from, .letter-to")
    # The dark overlay for letters over a background stays
    overlay = _rule(css, ".letter-container.with-background")
    assert "background" in overlay and "color" in overlay


def test_inline_letter_style_has_fonts_and_stationery(monkeypatch):
    captured = []
    monkeypatch.setattr(display.components, "html", lambda html, **kwargs: captured.append(html))
    display.display_greeting_letter({"to": "B", "from": "A", "message": "Hello", "theme": "general",
                                     "background": "letter-background-design-01.jpg",
                                     "created": "2026-12-15"})
    assert len(captured) == 1
    html = captured[0]
    for name in FONT_FILES:
        assert f"url('app/static/fonts/{name}')" in html, name
    for needle in (".letter-container", "#C7303C", "#2F5DA8", "#1D2B4F", "repeating-linear-gradient",
                   ".letter-container.with-background", "rgba(0, 0, 0, 0.65)",
                   "'Atkinson Hyperlegible Next'", "'Bricolage Grotesque'",
                   'class="letter-container with-background"'):
        assert needle in html, needle
    assert "Georgia" not in html
    # The overlay that keeps text readable over a background is still there
    assert ".letter-container.with-background::before" in html


def test_no_background_letter_uses_css_styles_markup(monkeypatch):
    shown, framed = [], []
    monkeypatch.setattr(display.st, "markdown", lambda body, **kwargs: shown.append(body))
    monkeypatch.setattr(display.components, "html", lambda html, **kwargs: framed.append(html))
    display.display_greeting_letter({"to": "B", "from": "A", "message": "Hello", "theme": "general",
                                     "created": "2026-12-15"})
    assert framed == []
    assert len(shown) == 1
    markup = shown[0]
    assert '<div class="letter-container">' in markup
    assert "B" in markup and "A" in markup and "Hello" in markup
    # Styled by CSS_STYLES alone: no inline style block or colours here
    assert "<style>" not in markup and "#" not in markup.split("letter-body")[0]
