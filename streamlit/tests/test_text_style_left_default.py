"""Text Size and Style piece 1: new cards line up their words on the left."""
from urllib.parse import parse_qs, urlparse

from greeting_formats import create_holiday_greeting, decode_greeting_from_url, encode_greeting_to_url
from tabs.components import build_greeting_qr


def _query(url):
    return parse_qs(urlparse(url).query, keep_blank_values=True)


def test_create_holiday_greeting_left_default_omits_key():
    assert "text_align" not in create_holiday_greeting("A", "B", "hi")
    assert "text_align" not in create_holiday_greeting("A", "B", "hi", text_align="left")
    assert create_holiday_greeting("A", "B", "hi", text_align="center")["text_align"] == "center"
    assert create_holiday_greeting("A", "B", "hi", text_align="right")["text_align"] == "right"


def test_build_greeting_qr_left_default_has_no_wa():
    url, png_bytes, _stats = build_greeting_qr("A", "B", "hi", "general")
    assert "wa" not in _query(url)
    assert png_bytes
    url, _png, _stats = build_greeting_qr("A", "B", "hi", "general", text_align="center")
    assert _query(url)["wa"] == ["c"]


def test_encode_decode_center_right_and_left_default():
    base = {"message": "hi", "from": "A", "to": "B", "theme": "general"}
    assert _query(encode_greeting_to_url({**base, "text_align": "center"}))["wa"] == ["c"]
    assert _query(encode_greeting_to_url({**base, "text_align": "right"}))["wa"] == ["r"]
    assert "wa" not in _query(encode_greeting_to_url({**base, "text_align": "left"}))
    assert "wa" not in _query(encode_greeting_to_url(base))
    assert decode_greeting_from_url({"m": ["hi"], "wa": ["c"]})["text_align"] == "center"
    assert decode_greeting_from_url({"m": ["hi"], "wa": ["r"]})["text_align"] == "right"
    for query in ({"m": ["hi"], "wa": ["l"]}, {"m": ["hi"]}, {"m": ["hi"], "wa": ["x"]}):
        assert "text_align" not in decode_greeting_from_url(query)
