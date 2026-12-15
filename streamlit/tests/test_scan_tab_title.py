"""The Scan tab's title is a plain st.title, like the other tabs."""
from pathlib import Path

from streamlit.testing.v1 import AppTest

SOURCE = Path(__file__).resolve().parents[1] / "tabs" / "scan_tab.py"


def test_scan_tab_uses_st_title_not_main_header():
    source = SOURCE.read_text(encoding="utf-8")
    assert "st.title(" in source
    assert "main-header" not in source


def test_scan_render_emits_title_and_no_main_header_markdown():
    at = AppTest.from_string("from tabs import scan_tab\nscan_tab.render()\n", default_timeout=30)
    at.run()
    assert not at.exception
    assert len(at.title) == 1
    assert at.title[0].value
    assert not any("main-header" in m.value for m in at.markdown)


def test_scan_result_calls_stationery_letter():
    assert "display_greeting_letter(greeting)" in SOURCE.read_text(encoding="utf-8")
