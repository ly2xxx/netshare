"""The recipient's view of a shared greeting: one airmail card, then a quiet button."""
import json
import re
from pathlib import Path

from streamlit.testing.v1 import AppTest

import config

VIEW_SOURCE = Path(__file__).resolve().parents[1] / "tabs" / "view_page.py"
TRANSLATIONS = Path(__file__).resolve().parents[1] / "translations.json"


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


def test_greeting_view_renders_one_centered_stationery_card():
    # Greeting links carry f (from), t (to), m (message) and th (theme)
    at = _run(f="A", t="B", m="Hello", th="snowflake")
    cards = _cards(at)
    assert len(cards) == 1
    card = cards[0]
    assert "Dear B," in card and "Hello" in card and "— A" in card
    assert config.THEME_ICONS["snowflake"] in card

    rule = re.search(r"\.qg-card\s*\{([^}]*)\}", config.CSS_STYLES).group(1)
    assert re.search(r"max-width:\s*36rem", rule)
    assert re.search(r"margin-left:\s*auto", rule) and re.search(r"margin-right:\s*auto", rule)


def test_greeting_view_escapes_once_and_handles_missing_values():
    at = _run(m="<i>X</i>", f="<b>Y</b>")
    card = _cards(at)[0]
    assert card.count("&lt;i&gt;X") == 1
    assert card.count("&lt;b&gt;Y") == 1
    assert "&amp;lt;" not in card
    assert "<i>" not in card and "<b>" not in card

    at = _run(f="A", m="Hi")
    cards = _cards(at)
    assert len(cards) == 1
    assert "None" not in cards[0]
    # A general (no-icon) theme still gets an emblem
    assert "✉️" in cards[0]


def test_write_your_own_button_is_tertiary_and_clears_query():
    source = VIEW_SOURCE.read_text(encoding="utf-8")
    assert 'type="tertiary"' in source
    assert 'key="view_write_own_card"' in source
    assert "st.query_params.clear()" in source
    # Centred: the button fills the middle of three equal columns
    assert re.search(r"st\.columns\(\[1,\s*1,\s*1\]\)", source)
    assert re.search(r"with\s+center:\s*\n\s*if\s+st\.button\(", source)
    assert "use_container_width=True" in source

    at = _run(f="A", t="B", m="Hello")
    assert len(at.button) == 1
    button = at.button(key="view_write_own_card")
    assert button.label == "Build your own card"
    assert button.proto.type == "tertiary"
    button.click().run(timeout=30)
    assert at.query_params.get("f") in (None, [])
    assert at.query_params.get("m") in (None, [])


def test_view_write_own_card_label_is_in_supported_translations():
    translations = json.loads(TRANSLATIONS.read_text(encoding="utf-8"))
    languages = [key for key, value in translations.items() if isinstance(value, dict) and not key.startswith("_")]
    assert languages
    for language in languages:
        strings = translations[language]
        assert "view.write_your_own_card" in strings
        assert strings["view.write_your_own_card"].strip()
    assert translations["en"]["view.write_your_own_card"] == "Build your own card"


def test_no_random_greeting_style_functions_remain():
    source = VIEW_SOURCE.read_text(encoding="utf-8")
    assert "get_random_greeting_style" not in source
    assert re.search(r"get_greeting_html_style_\d+", source) is None
    assert "import random" not in source
