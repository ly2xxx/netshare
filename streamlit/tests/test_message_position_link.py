"""Message Position piece 2: the message's position travels in the link."""
from urllib.parse import parse_qs, urlparse

import pytest

from greeting_formats import create_holiday_greeting, decode_greeting_from_url, encode_greeting_to_url


def _query(url):
    return parse_qs(urlparse(url).query, keep_blank_values=True)


def test_create_holiday_greeting_adds_position_only_when_non_default():
    plain = create_holiday_greeting("A", "B", "Hello")
    assert "text_y" not in plain and "text_align" not in plain
    moved = create_holiday_greeting("A", "B", "Hello", text_y=35, text_align="left")
    assert moved["text_y"] == 35 and moved["text_align"] == "left"


def test_encode_decode_round_trips_non_default_position():
    url = encode_greeting_to_url({"message": "Hello", "from": "A", "to": "B", "theme": "general",
                                  "text_y": 35, "text_align": "left"})
    query = _query(url)
    assert query["wy"] == ["35"] and query["wa"] == ["l"]
    decoded = decode_greeting_from_url(parse_qs(urlparse(url).query))
    assert decoded["text_y"] == 35 and decoded["text_align"] == "left"


def test_default_position_writes_neither_wy_nor_wa():
    url = encode_greeting_to_url(create_holiday_greeting("A", "B", "Hello"))
    assert "wy=" not in url and "wa=" not in url


@pytest.mark.parametrize("text_y, text_align, present, absent", [
    (0, "left", "wa=l", "wy="),
    (35, "center", "wy=35", "wa="),
])
def test_encode_writes_only_non_default_position_keys(text_y, text_align, present, absent):
    url = encode_greeting_to_url(create_holiday_greeting("A", "B", "Hello", text_y=text_y, text_align=text_align))
    assert present in url and absent not in url


def test_decode_clamps_wy_to_100():
    assert decode_greeting_from_url({"m": ["Hello"], "wy": ["500"]})["text_y"] == 100


def test_decode_rejects_non_digit_wy():
    assert "text_y" not in decode_greeting_from_url({"m": ["Hello"], "wy": ["abc"]})


def test_decode_rejects_unknown_alignment():
    assert "text_align" not in decode_greeting_from_url({"m": ["Hello"], "wa": ["z"]})


def test_decode_missing_position_params_leaves_keys_absent():
    decoded = decode_greeting_from_url({"m": ["Hello"]})
    assert "text_y" not in decoded and "text_align" not in decoded


def test_decode_old_style_link_has_no_position_keys():
    decoded = decode_greeting_from_url({"f": ["A"], "t": ["B"], "th": ["general"], "bg": ["seeberger.jpg"], "m": ["Hello"]})
    assert (decoded["from"], decoded["to"], decoded["theme"], decoded["background"], decoded["message"]) == \
        ("A", "B", "general", "seeberger.jpg", "Hello")
    assert "text_y" not in decoded and "text_align" not in decoded
