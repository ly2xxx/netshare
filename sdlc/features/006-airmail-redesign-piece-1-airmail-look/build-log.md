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

## Phase 3: Airmail Theme, CSS, and Fonts

Status: passed. Files changed: `streamlit/config.py`, `streamlit/.streamlit/config.toml`, `streamlit/static/fonts/` (six `.woff2` files and `OFL.txt`, new), `streamlit/tests/test_theme_config.py` (new).

`config.py` gains `PALETTE` and the new `PAGE_CONFIG` title and icon, and `CSS_STYLES` is now `% PALETTE`: `:root` variables, the existing classes on palette variables (`.main-header` flat ink, no gradient), the `qg-` stepper, card, stamp and postmark rules from the prototype, a `:focus-visible` outline, the mobile stepper rule and the reduced-motion rule. `config.toml` is the plan's theme with six `[[theme.fontFaces]]` and `enableStaticServing = true`. The font files are copied verbatim from `npm pack @fontsource/bricolage-grotesque@5.3.2` and `@fontsource/atkinson-hyperlegible-next@5.3.1`, and `OFL.txt` holds both packages' `LICENSE` texts.

Commands:
- `sdlc_stage.py verify ... --phase 3 --full`: **PASSED** (exit 0); whole suite 108 passed; phase 1: 5, phase 2: 33, phase 3: 7 passed.
- Manual run of the app (Streamlit 1.68.0, Playwright): `document.fonts.check` true for Bricolage Grotesque 700 and Atkinson Hyperlegible Next 400 (the plan's integer weights are accepted); headings compute to Bricolage Grotesque, text to Atkinson Hyperlegible Next; primary buttons and the active tab are postbox red; the Scan tab's header is flat ink.

Deviations: none.
