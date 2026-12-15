"""The Examples tab: seven examples with backgrounds that play back through Scan."""
import io
import json
from pathlib import Path

import zxingcpp
from PIL import Image

from greeting_formats import parse_greeting
from i18n import get_text
from tabs.components import build_greeting_qr
from tabs.examples_tab import EXAMPLES
from utils.file_utils import get_all_available_backgrounds

APP_ROOT = Path(__file__).parents[1]

ORDER = ["christmas", "newyear", "wedding", "farewell", "valentine", "marketing", "mission"]
APPROVED = {
    "christmas": ("snowflake", "Christmas-Animation1.gif", False),
    "newyear": ("fireworks", "NewYear-Animation2.gif", False),
    "wedding": ("champagne", "letter-background-design-01.jpg", False),
    "farewell": ("farewell", "Valentine-Animation2.jpg", False),
    "valentine": ("valentine", "Valentine-Animation1.jpg", False),
    "marketing": ("lights", "https://youtu.be/dQw4w9WgXcQ", False),
    "mission": ("burn_after_read", "", True),
}
WITH_VISIBLE_MESSAGE = {"farewell", "valentine", "marketing", "mission"}


def _translations():
    return json.loads((APP_ROOT / "translations.json").read_text(encoding="utf-8"))


def test_examples_data_new_copy_values():
    t = _translations()
    assert t["en"]["examples_tab.intro"] == (
        "Open an example to see the card its QR code opens. "
        "Download the code, then upload it in Scan QR Code to try it."
    )
    assert t["zh"]["examples_tab.intro"] == "打开一个示例，查看其二维码打开的卡片。下载二维码，然后在“扫描二维码”中上传试试。"
    assert t["en"]["examples_tab.download"] == "Download QR code"
    assert t["zh"]["examples_tab.download"] == "下载二维码"
    assert t["en"]["examples_tab.scan_tip"] == "To try it, upload this file in Scan QR Code."
    assert t["zh"]["examples_tab.scan_tip"] == "要试一试，请在“扫描二维码”中上传此文件。"


def test_examples_data_translation_keys_exist_in_en_and_zh():
    t = _translations()
    for lang in ("en", "zh"):
        assert "examples_tab.header" in t[lang]
        for example in EXAMPLES:
            for field in ("title", "from", "to", "message", "visible_message"):
                if field in example:
                    assert example[field] in t[lang], (lang, example[field])


def test_examples_data_tuple_matches_approved_order_and_schema():
    assert isinstance(EXAMPLES, tuple)
    assert [e["key"] for e in EXAMPLES] == ORDER
    for example in EXAMPLES:
        key = example["key"]
        theme, background, all_sides = APPROVED[key]
        assert example["theme"] == theme
        assert example["background"] == background
        assert example["all_sides"] is all_sides
        for field in ("title", "from", "to", "message"):
            assert example[field] == f"examples_tab.{key}.{field}"
        if key in WITH_VISIBLE_MESSAGE:
            assert example["visible_message"] == f"examples_tab.{key}.visible_message"
        else:
            assert "visible_message" not in example


def test_examples_data_backgrounds_are_available():
    available = get_all_available_backgrounds()[0]
    for example in EXAMPLES:
        background = example["background"]
        if background and not background.startswith(("http://", "https://")):
            assert background in available, background


def test_examples_data_qr_decodes_back_to_greeting():
    """The download-and-Scan check: each example's PNG reads back as Scan reads it."""
    for example in EXAMPLES:
        from_name = get_text(example["from"])
        to_name = get_text(example["to"])
        message = get_text(example["message"])
        visible = get_text(example["visible_message"]) if "visible_message" in example else ""
        _url, png, _stats = build_greeting_qr(
            from_name=from_name,
            to_name=to_name,
            message=message,
            theme=example["theme"],
            background=example["background"],
            visible_message=visible,
            all_sides=example["all_sides"],
        )
        results = zxingcpp.read_barcodes(Image.open(io.BytesIO(png)).convert("L"))
        assert results, example["key"]
        parsed = parse_greeting(results[0].text)
        assert parsed["from"] == from_name
        assert parsed["to"] == to_name
        assert parsed["message"] == message
        assert parsed["theme"] == example["theme"]
        assert parsed.get("background", "") == example["background"]


# --- The screen -------------------------------------------------------------

from datetime import date

from streamlit.testing.v1 import AppTest

import tabs.examples_tab as examples_tab
from config import THEME_ICONS


def _render_examples():
    from tabs import examples_tab
    examples_tab.render()


def _render_with_expander_spy():
    import streamlit as st
    from tabs import examples_tab

    calls = []
    real = st.expander

    def spy(label, *args, **kwargs):
        calls.append((label, kwargs.get("key"), kwargs.get("on_change")))
        return real(label, *args, **kwargs)

    st.expander = spy
    try:
        examples_tab.render()
    finally:
        st.expander = real
    st.session_state["_expander_calls"] = calls


def _render_with_layout_spy():
    import streamlit as st
    from tabs import examples_tab

    events, where = [], []
    real_columns, real_download, real_caption = st.columns, st.download_button, st.caption
    real_letter, real_stamp = examples_tab.display_greeting_letter, examples_tab.stamp_html

    class _Column:
        def __init__(self, column, name):
            self.column, self.name = column, name

        def __enter__(self):
            where.append(self.name)
            return self.column.__enter__()

        def __exit__(self, *exc):
            where.pop()
            return self.column.__exit__(*exc)

    def columns(*args, **kwargs):
        cols = real_columns(*args, **kwargs)
        return [_Column(c, name) for c, name in zip(cols, ("left", "right"))]

    def record(name, real):
        def spy(*args, **kwargs):
            events.append((name, where[-1] if where else None))
            return real(*args, **kwargs)
        return spy

    st.columns = columns
    st.download_button = record("download_button", real_download)
    st.caption = record("caption", real_caption)
    examples_tab.display_greeting_letter = record("display_greeting_letter", real_letter)
    examples_tab.stamp_html = record("stamp_html", real_stamp)
    try:
        examples_tab.render()
    finally:
        st.columns, st.download_button, st.caption = real_columns, real_download, real_caption
        examples_tab.display_greeting_letter, examples_tab.stamp_html = real_letter, real_stamp
    st.session_state["_layout_events"] = events


def _render_with_download_spy():
    import streamlit as st
    from tabs import examples_tab

    calls = []
    real = st.download_button

    def spy(label, **kwargs):
        calls.append((label, kwargs))
        return real(label, **kwargs)

    st.download_button = spy
    try:
        examples_tab.render()
    finally:
        st.download_button = real
    st.session_state["_download_calls"] = calls


def _fake_build(monkeypatch, calls=None):
    def build(**kwargs):
        if calls is not None:
            calls.append(kwargs)
        return "url", b"PNG", {}
    monkeypatch.setattr(examples_tab, "build_greeting_qr", build)


def _open_christmas(app=_render_examples):
    at = AppTest.from_function(app)
    at.session_state["examples_open_christmas"] = True
    return at.run(timeout=30)


def test_examples_render_shows_title_intro_and_no_main_header():
    at = AppTest.from_function(_render_examples).run(timeout=30)
    assert not at.exception
    assert at.title[0].value == get_text("examples_tab.header")
    assert get_text("examples_tab.intro") in [m.value for m in at.markdown]
    assert all("main-header" not in m.value for m in at.markdown)


def test_examples_render_expanders_are_keyed_in_order():
    at = AppTest.from_function(_render_with_expander_spy).run(timeout=30)
    assert not at.exception
    calls = at.session_state["_expander_calls"]
    assert [c[1] for c in calls] == [f"examples_open_{e['key']}" for e in EXAMPLES]
    assert [c[0] for c in calls] == [get_text(e["title"]) for e in EXAMPLES]
    assert all(c[2] == "rerun" for c in calls)


def test_examples_render_closed_builds_nothing_and_has_no_downloads(monkeypatch):
    built, letters = [], []
    _fake_build(monkeypatch, built)
    monkeypatch.setattr(examples_tab, "display_greeting_letter", letters.append)
    at = AppTest.from_function(_render_examples).run(timeout=30)
    assert not at.exception
    assert built == [] and letters == []
    assert len(at.download_button) == 0


def test_examples_render_open_christmas_builds_once_with_expected_fields(monkeypatch):
    built, letters, stamps = [], [], []
    _fake_build(monkeypatch, built)
    monkeypatch.setattr(examples_tab, "display_greeting_letter", letters.append)
    real_stamp = examples_tab.stamp_html

    def stamp(*args):
        stamps.append(args)
        return real_stamp(*args)

    monkeypatch.setattr(examples_tab, "stamp_html", stamp)
    at = _open_christmas()
    assert not at.exception
    today = date.today().isoformat()
    from_name = get_text("examples_tab.christmas.from")
    to_name = get_text("examples_tab.christmas.to")
    message = get_text("examples_tab.christmas.message")
    assert built == [dict(
        from_name=from_name, to_name=to_name, message=message, theme="snowflake",
        background="Christmas-Animation1.gif", visible_message="", all_sides=False,
    )]
    assert letters == [{
        "to": to_name, "from": from_name, "message": message, "theme": "snowflake",
        "background": "Christmas-Animation1.gif", "created": today,
    }]
    assert stamps == [(b"PNG", to_name, THEME_ICONS.get("snowflake") or "✉️", today)]
    assert len(at.download_button) == 1
    button = at.download_button[0]
    assert button.key == "examples_download_christmas"
    assert button.proto.label == get_text("examples_tab.download")
    assert button.proto.type == "secondary"
    assert at.caption[0].value == get_text("examples_tab.scan_tip")
    assert any("qg-stamp" in m.value for m in at.markdown)


def test_examples_render_christmas_download_click_logs_file_name(monkeypatch):
    _fake_build(monkeypatch)
    logged = []
    monkeypatch.setattr(examples_tab, "log_download", logged.append)
    at = _open_christmas()
    assert not at.exception
    at.download_button[0].click().run(timeout=30)
    assert not at.exception
    assert logged == ["example-christmas.png"]


def test_examples_render_download_button_kwargs_are_exact(monkeypatch):
    _fake_build(monkeypatch)
    at = _open_christmas(_render_with_download_spy)
    assert not at.exception
    label, kwargs = at.session_state["_download_calls"][0]
    assert label == get_text("examples_tab.download")
    assert kwargs["data"] == b"PNG"
    assert kwargs["file_name"] == "example-christmas.png"
    assert kwargs["mime"] == "image/png"
    assert kwargs["key"] == "examples_download_christmas"
    assert kwargs["type"] == "secondary"
    assert kwargs["on_click"] is examples_tab.log_download
    assert kwargs["args"] == ("example-christmas.png",)


def test_examples_render_places_letter_left_and_stamp_download_tip_right(monkeypatch):
    _fake_build(monkeypatch)
    at = _open_christmas(_render_with_layout_spy)
    assert not at.exception
    events = at.session_state["_layout_events"]
    for event in [("display_greeting_letter", "left"), ("stamp_html", "right"),
                  ("download_button", "right"), ("caption", "right")]:
        assert event in events, events
    first_right = min(i for i, e in enumerate(events) if e[1] == "right")
    assert events.index(("display_greeting_letter", "left")) < first_right


def test_examples_render_source_has_no_banned_calls_keys_or_inline_style():
    source = (APP_ROOT / "tabs" / "examples_tab.py").read_text(encoding="utf-8")
    for banned in ["generate_qr_code(", "create_holiday_greeting(", "encode_greeting_to_url(",
                   "display_qr_with_protection(", "common.labels.from", "common.labels.to",
                   "create_tab.step1.title", "main-header", "style="]:
        assert banned not in source, banned
