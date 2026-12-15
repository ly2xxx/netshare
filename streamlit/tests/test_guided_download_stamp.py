"""Send: a stamp download under the QR download, only for a readable code."""
import json
from pathlib import Path

from streamlit.testing.v1 import AppTest

import tabs.guided_greeting as guided_greeting
from tabs.components import build_greeting_qr


def _guided_stamp_script(png: bytes, to_name: str, date_text: str) -> None:
    import streamlit as st
    from tabs.guided_greeting import _render_stamp_download

    st.download_button("Download QR code", data=png, file_name="qr-greeting.png",
                       mime="image/png", key="guided_download_btn", type="primary")
    _render_stamp_download(png, to_name, date_text)


def _real_png():
    _url, png, _stats = build_greeting_qr(
        from_name="Mia", to_name="Noah", message="Hello from the test", theme="general",
        background="", visible_message="", all_sides=False,
    )
    return png


def _run(png):
    at = AppTest.from_function(
        _guided_stamp_script, kwargs={"png": png, "to_name": "Noah", "date_text": "2026-12-15"}
    )
    at.run(timeout=10)
    assert not at.exception
    return at


def test_guided_stamp_download_renders_and_logs(monkeypatch):
    logged = []
    monkeypatch.setattr(guided_greeting, "log_download", logged.append)
    at = _run(_real_png())
    assert len(at.download_button) == 2
    assert at.download_button[0].key == "guided_download_btn"
    stamp_button = at.download_button[1]
    assert stamp_button.key == "guided_download_stamp_btn"
    assert stamp_button.proto.label == "Download stamp"
    assert stamp_button.proto.type == "secondary"
    # AppTest's download proto has no file name or mime: the logged name stands in
    stamp_button.click().run(timeout=10)
    assert not at.exception
    assert logged == ["qr-greeting-stamp.png"]


def test_guided_stamp_download_omitted_for_invalid_png(monkeypatch):
    logged = []
    monkeypatch.setattr(guided_greeting, "log_download", logged.append)
    at = _run(b"PNG")
    assert len(at.download_button) == 1
    assert at.download_button[0].key == "guided_download_btn"
    assert logged == []


def _lookup(table, key):
    if key in table:
        return table[key]
    node = table
    for part in key.split("."):
        node = node[part]
    return node


def test_download_stamp_translation_keys():
    path = Path(__file__).resolve().parents[1] / "translations.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    for key in ("guided.flow.download_stamp", "examples_tab.download_stamp"):
        assert _lookup(data["en"], key) == "Download stamp"
        assert _lookup(data["zh"], key) == "下载邮票"
