"""Examples: a stamp download after each open example's QR download."""
from streamlit.testing.v1 import AppTest

import tabs.examples_tab as examples_tab
from tabs.components import build_greeting_qr


def _example_stamp_script(png: bytes, key: str, to_name: str, date_text: str) -> None:
    import streamlit as st
    from tabs.examples_tab import _render_example_stamp_download

    st.download_button("Download QR code", data=png, file_name=f"example-{key}.png",
                       mime="image/png", key=f"examples_download_{key}", type="secondary")
    _render_example_stamp_download(key, png, to_name, date_text)


def _real_png():
    _url, png, _stats = build_greeting_qr(
        from_name="Tom", to_name="Mia", message="Hello from the test", theme="snowflake",
        background="", visible_message="", all_sides=False,
    )
    return png


def _run(png):
    at = AppTest.from_function(
        _example_stamp_script,
        kwargs={"png": png, "key": "christmas", "to_name": "Mia", "date_text": "2026-12-15"},
    )
    at.run(timeout=10)
    assert not at.exception
    return at


def test_example_stamp_download_renders_and_logs(monkeypatch):
    logged = []
    monkeypatch.setattr(examples_tab, "log_download", logged.append)
    at = _run(_real_png())
    assert len(at.download_button) == 2
    assert at.download_button[0].key == "examples_download_christmas"
    stamp_button = at.download_button[1]
    assert stamp_button.key == "examples_download_stamp_christmas"
    assert stamp_button.proto.label == "Download stamp"
    assert stamp_button.proto.type == "secondary"
    # AppTest's download proto has no file name or mime: the logged name stands in
    stamp_button.click().run(timeout=10)
    assert not at.exception
    assert logged == ["example-christmas-stamp.png"]


def test_example_stamp_download_omitted_for_invalid_png(monkeypatch):
    logged = []
    monkeypatch.setattr(examples_tab, "log_download", logged.append)
    at = _run(b"PNG")
    assert len(at.download_button) == 1
    assert at.download_button[0].key == "examples_download_christmas"
    assert logged == []


def _render_examples():
    from tabs import examples_tab
    examples_tab.render()


def test_existing_fake_png_screens_still_pass(monkeypatch):
    """An open example built from a fake PNG keeps its single QR download."""
    monkeypatch.setattr(examples_tab, "build_greeting_qr", lambda **kwargs: ("url", b"PNG", {}))
    at = AppTest.from_function(_render_examples)
    at.session_state["examples_open_christmas"] = True
    at.run(timeout=30)
    assert not at.exception
    assert [b.key for b in at.download_button] == ["examples_download_christmas"]
