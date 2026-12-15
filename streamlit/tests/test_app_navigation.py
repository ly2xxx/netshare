"""Source-contract tests for app.py's tab wiring.

app.py starts the keepalive daemon on import, so these read its source rather
than running it; the tab choice itself is covered by test_navigation.py.
"""
from pathlib import Path

from utils.navigation import initial_tab, visible_tabs

ROOT = Path(__file__).resolve().parents[2]
APP = ROOT / "streamlit" / "app.py"
REQUIREMENTS = ROOT / "streamlit" / "requirements.txt"


def _source():
    return APP.read_text(encoding="utf-8")


def test_app_source_has_no_obsolete_tab_javascript():
    source = _source()
    assert "data-baseweb" not in source
    assert "components.html" not in source


def test_app_source_uses_navigation_tabs_contract():
    source = _source()
    for needle in (
        "from utils.navigation import initial_tab, visible_tabs",
        "st.tabs(",
        "default=",
        'key="main_tabs"',
        "on_change=_remember_tab",
        "st.session_state.main_tab_key",
        'st.query_params["tab"]',
    ):
        assert needle in source, needle


def test_app_source_sidebar_removes_quick_tips_and_funnel_checkbox():
    source = _source()
    assert "quick_tips" not in source.lower()
    assert "show_funnel" not in source
    assert "marketing_funnel" not in source.lower()
    assert "show_batch" in source


def test_streamlit_requirement_allows_1_68():
    lines = [line.strip() for line in REQUIREMENTS.read_text(encoding="utf-8").splitlines()]
    assert "streamlit>=1.68" in lines
    assert "streamlit>=1.28.0" not in lines


def test_scan_query_resolves_when_batch_unchecked():
    assert initial_tab({"tab": "scan"}, visible_tabs(False), remembered="demo") == "scan"


def test_remember_tab_deletes_stale_tracked_tab():
    source = _source()
    body = source[source.index("def _remember_tab"):source.index("\ndef ", source.index("def _remember_tab") + 1)]
    assert 'del st.query_params["_tab"]' in body
