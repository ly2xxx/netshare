"""Text Size and Style piece 3: the words' size and style travel in the link."""
import ast
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from greeting_formats import create_holiday_greeting, decode_greeting_from_url, encode_greeting_to_url
from tabs.components import build_greeting_qr

KEYS = ("text_size", "text_font", "text_bold", "text_italic")
PARAMS = ("ws", "wf", "wb", "wi")
BASE = {"message": "Hi", "from": "A", "to": "B", "theme": "general"}


def _query(url):
    return parse_qs(urlparse(url).query)


def test_create_holiday_greeting_defaults_omit_text_style_keys():
    greeting = create_holiday_greeting("A", "B", "Hi", text_size=100, text_font="clean",
                                       text_bold=False, text_italic=False)
    assert not any(key in greeting for key in KEYS)


def test_create_holiday_greeting_stores_non_default_text_style():
    greeting = create_holiday_greeting("A", "B", "Hi", text_size=120, text_font="handwritten",
                                       text_bold=True, text_italic=True)
    assert [greeting[key] for key in KEYS] == [120, "handwritten", True, True]


def test_encode_default_text_style_has_no_short_params():
    query = _query(encode_greeting_to_url(create_holiday_greeting("A", "B", "Hi")))
    assert not any(param in query for param in PARAMS)


def test_encode_non_default_text_style_writes_short_params():
    query = _query(encode_greeting_to_url({**BASE, "text_size": 120, "text_font": "handwritten",
                                           "text_bold": True, "text_italic": True}))
    assert (query["ws"], query["wf"], query["wb"], query["wi"]) == (["120"], ["h"], ["1"], ["1"])


def test_encode_classic_font_writes_wf_c():
    assert _query(encode_greeting_to_url({**BASE, "text_font": "classic"}))["wf"] == ["c"]


def test_encode_clamps_text_size():
    assert _query(encode_greeting_to_url({**BASE, "text_size": 500}))["ws"] == ["160"]
    assert _query(encode_greeting_to_url({**BASE, "text_size": 79}))["ws"] == ["80"]
    assert "ws" not in _query(encode_greeting_to_url({**BASE, "text_size": 100}))


def test_encode_invalid_text_style_leaves_params_absent():
    for bad in ({"text_size": "120"}, {"text_size": True}, {"text_font": "z"}, {"text_font": "clean"},
                {"text_bold": 1}, {"text_italic": "1"}):
        query = _query(encode_greeting_to_url({**BASE, **bad}))
        assert not any(param in query for param in PARAMS), bad


def test_decode_non_default_text_style():
    greeting = decode_greeting_from_url({"m": ["Hi"], "ws": ["120"], "wf": ["h"], "wb": ["1"], "wi": ["1"]})
    assert [greeting[key] for key in KEYS] == [120, "handwritten", True, True]


def test_decode_classic_font():
    assert decode_greeting_from_url({"m": ["Hi"], "wf": ["c"]})["text_font"] == "classic"


def test_decode_text_style_rules():
    assert decode_greeting_from_url({"m": ["Hi"], "ws": ["500"]})["text_size"] == 160
    assert decode_greeting_from_url({"m": ["Hi"], "ws": ["79"]})["text_size"] == 80
    for query in ({"ws": ["100"]}, {"ws": ["abc"]}, {"ws": ["-120"]}, {"wf": ["z"]},
                  {"wb": ["yes"]}, {"wi": ["yes"]}, {"wb": ["0"]}, {}):
        greeting = decode_greeting_from_url({"m": ["Hi"], **query})
        assert not any(key in greeting for key in KEYS), query


def test_text_style_round_trip():
    styled = {**BASE, "text_size": 120, "text_font": "classic", "text_bold": True, "text_italic": True}
    decoded = decode_greeting_from_url(_query(encode_greeting_to_url(styled)))
    assert [decoded[key] for key in KEYS] == [120, "classic", True, True]
    decoded = decode_greeting_from_url(_query(encode_greeting_to_url(BASE)))
    assert not any(key in decoded for key in KEYS)


def test_build_greeting_qr_passes_text_style():
    url, png_bytes, _stats = build_greeting_qr("A", "B", "Hi", "general", text_size=120,
                                               text_font="classic", text_bold=True, text_italic=True)
    query = _query(url)
    assert (query["ws"], query["wf"], query["wb"], query["wi"]) == (["120"], ["c"], ["1"], ["1"])
    assert png_bytes


def test_build_greeting_qr_defaults_omit_text_style():
    url, _png, _stats = build_greeting_qr("A", "B", "Hi", "general")
    assert not any(param in _query(url) for param in PARAMS)


def test_greeting_formats_does_not_import_qr_display():
    source = (Path(__file__).resolve().parents[2] / "streamlit" / "greeting_formats.py").read_text(encoding="utf-8")
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            assert not any(alias.name.startswith("qr") for alias in node.names)
        if isinstance(node, ast.ImportFrom):
            assert not (node.module or "").startswith("qr")
