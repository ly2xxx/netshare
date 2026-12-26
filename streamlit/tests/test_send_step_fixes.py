"""Send step: result first, no stray markup in the letter, links that fit a QR code."""
import hashlib
from urllib.parse import parse_qs, urlparse

import pytest
from streamlit.testing.v1 import AppTest

from greeting_formats import decode_greeting_from_url, encode_greeting_to_url, get_greeting_stats
from qr.generator import fits_in_qr

ZH_50 = ("老同学聚餐通知：时间定在十二月十七日周四晚上六点，地点是长宁来福士东区六层屹荣府家宴，"
         "地铁二三四号线中山公园站直达。大家毕业")[:50]


def _long_text(length: int) -> str:
    """Text that compresses badly, so its link outgrows a QR code."""
    words = " ".join(hashlib.md5(str(i).encode()).hexdigest() for i in range(length // 32 + 1))
    return words[:length]


def _query(url: str) -> dict:
    return parse_qs(urlparse(url).query)


def _link(message: str) -> str:
    return encode_greeting_to_url({"from": "A", "to": "B", "message": message, "theme": "general"})


def _guided_app(step: int, message: str, background: str = "") -> AppTest:
    def app():
        from tabs import demo_tab
        demo_tab.render()

    at = AppTest.from_function(app, default_timeout=30)
    at.session_state["guided_path"] = "greeting"
    at.session_state["guided_step"] = step
    at.session_state["guided_g_from"] = "Li"
    at.session_state["guided_g_to"] = "Friend"
    at.session_state["guided_g_message"] = message
    at.session_state["guided_g_background"] = background
    return at.run()


def _letter(to: str, sender: str, theme: str, message: str = "Hello") -> str:
    def app(to, sender, theme, message):
        from qr.display import display_greeting_letter
        display_greeting_letter({"to": to, "from": sender, "message": message, "theme": theme})

    at = AppTest.from_function(app, args=(to, sender, theme, message), default_timeout=30).run()
    assert not at.exception
    return next(m.value for m in at.markdown if "letter-container" in m.value)


# --- the plain letter -------------------------------------------------------

@pytest.mark.parametrize("theme", ["general", "snowflake"])
@pytest.mark.parametrize("sender", ["Li", ""])
@pytest.mark.parametrize("to", ["Friend", ""])
def test_plain_letter_has_nothing_markdown_can_read_as_code(to, sender, theme):
    # Markdown ends an HTML block at a blank line and shows an indented line after it as code
    lines = _letter(to, sender, theme).strip("\n").split("\n")
    assert all(line.strip() for line in lines)
    assert not any(line.startswith("    ") for line in lines)
    assert lines[-1] == "</div>"


def test_plain_letter_keeps_paragraphs_and_indents_out_of_markdown():
    letter = _letter("Friend", "Li", "general", "One\n\n    Two")
    assert "One&#10;&#10;    Two" in letter
    assert all(line.strip() for line in letter.split("\n"))


# --- links ------------------------------------------------------------------

def test_short_chinese_message_is_compressed_when_that_is_shorter():
    url = _link(ZH_50)
    assert "mc" in _query(url) and "m" not in _query(url)
    assert len(url) < 350
    assert decode_greeting_from_url(_query(url))["message"] == ZH_50


def test_short_english_message_stays_plain():
    assert _query(_link("Happy new year!"))["m"] == ["Happy new year!"]


def test_old_plain_link_with_chinese_still_opens():
    from urllib.parse import quote
    query = _query(f"https://example.com/?tab=view&f=A&t=B&th=general&m={quote(ZH_50, safe='')}")
    assert decode_greeting_from_url(query)["message"] == ZH_50


# --- length -----------------------------------------------------------------

def test_fits_in_qr_matches_the_largest_code():
    assert fits_in_qr("a" * 1273)
    assert not fits_in_qr("a" * 1274)
    assert get_greeting_stats("a" * 1273)["fits_in_qr"]
    assert not get_greeting_stats("a" * 1274)["fits_in_qr"]


def test_words_step_stops_a_message_that_does_not_fit():
    at = _guided_app(2, _long_text(2400))
    assert not at.exception
    assert any("too long" in w.value for w in at.warning)
    assert at.button(key="guided_next_btn").disabled


def test_words_step_lets_a_normal_message_through():
    at = _guided_app(2, "Hello there")
    assert not any("too long" in w.value for w in at.warning)
    assert not at.button(key="guided_next_btn").disabled


def test_send_step_explains_a_message_that_does_not_fit():
    at = _guided_app(3, _long_text(2400))
    assert not at.exception
    assert any("too long" in w.value for w in at.warning)
    assert not at.get("download_button")
    assert at.button(key="guided_back_btn")


# --- order ------------------------------------------------------------------

@pytest.mark.parametrize("background", ["", "seeberger.jpg"])
def test_send_step_shows_download_before_the_settings(background):
    at = _guided_app(3, "Hello there", background)
    assert not at.exception
    order = [getattr(e, "key", None) for e in at.main]
    assert order.index("guided_download_btn") < order.index("guided_g_text_size_input")
    settings = at.expander[0]
    assert settings.label == "Adjust the letter"
    assert not settings.proto.expanded
    inside = [getattr(e, "key", None) for e in settings]
    for key in ("guided_g_all_sides_input", "guided_g_text_size_input",
                "guided_g_text_font_input", "guided_g_text_emphasis_input"):
        assert key in inside
