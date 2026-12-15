# Build log: 006-airmail-redesign-piece-1-airmail-look

## Phase 1: Pure Tab Navigation Helper

Status: passed. Files changed: `streamlit/utils/navigation.py` (new), `streamlit/tests/test_navigation.py` (new).

Added `ALL_TABS`, `visible_tabs(show_batch)` and `initial_tab(params, visible, remembered=None)`, with no streamlit import. A private resolver takes the first item of a list value, treats a digits-only value as a legacy index into `ALL_TABS`, and returns a key only when it is visible.

Commands:
- `sdlc_stage.py verify --test-command 'python -m pytest -q' --feature 006-airmail-redesign-piece-1-airmail-look --phase 1`: **PASSED** (exit 0); `python -m pytest streamlit/tests/test_navigation.py -v`: 5 passed.

Deviations: none.

## Phase 2: Wire App Tabs and Sidebar

Status: passed. Files changed: `streamlit/app.py`, `streamlit/requirements.txt`, `streamlit/tests/test_app_navigation.py` (new), `streamlit/tests/test_guided_greeting.py` (`test_get_started_labels_and_tab_key` only).

`app.py` drops the `data-baseweb` tab script and its `components.html` call, builds `st.tabs(..., default=<label of initial_tab>, key="main_tabs", on_change=_remember_tab)` over `visible_tabs(show_batch)`, and renders each tab through a key-to-renderer map. The sidebar loses Quick Tips and the Marketing Funnel checkbox (the funnel tab always shows); `requirements.txt` asks for `streamlit>=1.68`.

Commands:
- `sdlc_stage.py verify ... --phase 2`: **PASSED** (exit 0); Verify block: 33 passed.
- Manual run of the app (Streamlit 1.68.0, Playwright): `?tab=scan` → Scan QR Code, `?tab=examples` → Examples, `?_tab=2` → Scan QR Code, `?tab=batch` → Batch, no parameter → Get Started; clicking Examples set the URL to `?tab=examples` and a reload kept Examples; Quick Tips absent.

Deviations: none.
