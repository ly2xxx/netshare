"""Baseline checks that hold before any guided-flow work."""
import json
import os
from urllib.parse import parse_qs, urlparse

from conftest import APP_DIR


def test_translations_have_same_keys_in_every_language():
    with open(os.path.join(APP_DIR, "translations.json"), encoding="utf-8") as f:
        translations = json.load(f)
    assert set(translations["en"]) == set(translations["zh"])


def test_seasonal_demo_has_names_message_and_known_theme():
    from config import THEME_ICONS
    from utils.demo_data import get_seasonal_demo

    demo = get_seasonal_demo()
    assert demo.from_name and demo.to_name and demo.message
    assert demo.theme in THEME_ICONS


def test_funnel_url_keeps_only_filled_fields():
    from tabs.funnel_tab import encode_funnel_to_url

    url = encode_funnel_to_url({"landing_url": "https://example.com", "headline": "Hi"})
    params = parse_qs(urlparse(url).query)
    assert params["tab"] == ["view"] and params["t"] == ["funnel"]
    assert params["fu"] == ["https://example.com"] and params["fh"] == ["Hi"]
    assert "fp" not in params
