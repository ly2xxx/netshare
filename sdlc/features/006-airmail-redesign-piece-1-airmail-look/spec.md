<!-- sdlc stage=spec model=deepseek-v4.1-flash:cloud from=intent.md,docs/airmail-redesign.md#rules-for-every-piece,docs/airmail-redesign.md#facts-the-plan-must-not-guess,docs/airmail-redesign.md#piece-1@33940b2 -->
## Summary
The Streamlit greeting app adopts the approved airmail stationery visual system using only `config.PALETTE`, bundled fonts, and the approved CSS/theme rules. It also repairs tab links for Streamlit 1.68 by moving tab-selection rules into a pure navigation helper and wiring the app’s tabs to that helper, while preserving existing guided-session, widget, and button keys.

## Behaviour
1. Given `config.PALETTE` is inspected, when read, then it contains the eight approved entries `envelope`, `paper`, `ink`, `postbox`, `airmail`, `pine`, `rule`, and `muted` with values `#F6F7F9`, `#FFFFFF`, `#1D2B4F`, `#C7303C`, `#2F5DA8`, `#2C6A55`, `#D3D9E3`, and `#5D6A88`.
2. Given `config.CSS_STYLES` is inspected, when read, then it defines `:root` variables from `PALETTE`, the `qg-steps`, `qg-card`, `qg-stamp`, and `qg-postmark` rules, and `.main-header` uses the ink background with no gradient.
3. Given `config.CSS_STYLES` is inspected, when read, then it contains a visible `:focus-visible` outline, the `prefers-reduced-motion: reduce` rule, and the `max-width: 640px` stepper rule.
4. Given the Streamlit screens are inspected, when they apply the airmail look, then they use the `qg-` classes/`CSS_STYLES` and add no new inline colour values.
5. Given `streamlit/static/fonts/` is listed, when checked, then the six approved WOFF2 files and `OFL.txt` are present.
6. Given `streamlit/.streamlit/config.toml` is parsed with `tomllib`, when `[server]` is read, then `enableStaticServing = true` and existing `[server]` settings (`headless`, `port`, `enableCORS`, `enableXsrfProtection`) are unchanged.
7. Given `streamlit/.streamlit/config.toml` is parsed with `tomllib`, when `[theme]` is read, then `primaryColor == PALETTE["postbox"]`, `backgroundColor == PALETTE["envelope"]`, `secondaryBackgroundColor == "#E9EDF3"`, `textColor == PALETTE["ink"]`, `linkColor == PALETTE["airmail"]`, `borderColor == PALETTE["rule"]`, and `baseRadius`/`buttonRadius` are `"0.4rem"`.
8. Given `streamlit/.streamlit/config.toml` is parsed with `tomllib`, when every `[[theme.fontFaces]]` is checked, then its `url` is a bundled relative path resolving under `streamlit/static/`, not an external URL, and one entry exists per approved font file.
9. Given `config.PAGE_CONFIG` is read, when title and icon are checked, then the title is `"QR Greeting"` and the icon is `"✉️"`.
10. Given `visible_tabs(False)`, when called, then it returns `["demo", "create", "scan", "examples", "funnel", "about"]`; given `visible_tabs(True)`, when called, then it returns `ALL_TABS` including `"batch"`.
11. Given `initial_tab` receives a visible `_tab` value and a different visible `tab` value, when called, then it returns `_tab`.
12. Given no visible `_tab` and a visible `tab`, when `initial_tab` is called, then it returns `tab`.
13. Given no visible `_tab` or `tab` and a visible `remembered`, when `initial_tab` is called, then it returns `remembered`.
14. Given no visible `_tab`, `tab`, or `remembered`, when `initial_tab` is called, then it returns `"demo"`.
15. Given `_tab` or `tab` contains an unknown key, an out-of-range legacy integer index, or a key hidden from `visible`, when `initial_tab` is called, then that value is skipped and the next priority is used.
16. Given `_tab` or `tab` contains a legacy integer index, when `initial_tab` is called, then the index resolves to `ALL_TABS[index]` only if that tab is in `visible`; otherwise it is skipped.
17. Given the app runs with query parameter `tab=scan` and Batch unchecked, when tabs initialize, then `initial_tab` returns `scan` and `st.tabs` uses the corresponding label as `default`.
18. Given a user changes the active tab, when `_remember_tab` runs, then `st.session_state.main_tab_key` is the active tab key and `st.query_params["tab"]` is set to that key.
19. Given the sidebar renders, when inspected, then Quick Tips and the Marketing Funnel checkbox are absent; language, title, tagline, support, and the Batch checkbox remain; and `funnel` is present in `visible_tabs(False)`.
20. Given the Batch checkbox state changes, when tabs are built, then `batch` is included only when Batch is checked and is skipped as a hidden tab otherwise.
21. Given `app.py` is read, when tab wiring is checked, then it contains no `data-baseweb` tab script and no obsolete `components.html` tab call.
22. Given guided greeting and funnel screens render, when widget and button keys are inspected, then existing keys `"demo"`, `guided_*`, `guided_next_btn`, `guided_back_btn`, `guided_start_over_btn`, `guided_choose_funnel_btn`, `guided_theme_<theme>`, `guided_g_background_select`, and `guided_g_*_input` are unchanged.
23. Given `streamlit/requirements.txt` is read, when the Streamlit requirement is checked, then it is `streamlit>=1.68`.
24. Given the repository root, when `python -m pytest -q` runs, then all existing tests pass.

## Interfaces
### `streamlit/utils/navigation.py` (new)
- `ALL_TABS = ["demo", "create", "scan", "examples", "funnel", "batch", "about"]`
- `def visible_tabs(show_batch: bool) -> list[str]`
- `def initial_tab(params, visible, remembered=None) -> str`

### `streamlit/config.py`
- `PALETTE`: mapping containing exactly `envelope`, `paper`, `ink`, `postbox`, `airmail`, `pine`, `rule`, and `muted` with the approved hex values.
- `PAGE_CONFIG`: existing page config constant updated so `page_title` is `"QR Greeting"` and `page_icon` is `"✉️"`.
- `CSS_STYLES`: existing CSS constant updated to use `PALETTE`, include `:root` variables, the approved `qg-steps`, `qg-card`, `qg-stamp`, `qg-postmark` rules, `:focus-visible`, reduced-motion, and the mobile stepper rule; existing classes remain and use the palette.

### `streamlit/app.py`
- Remove the obsolete tab JavaScript and its `components.html` call.
- Use `st.tabs(labels, default=<label from initial_tab>, key="main_tabs", on_change=_remember_tab)`.
- `_remember_tab`: Streamlit `on_change` callback that stores the active tab key in `st.session_state.main_tab_key` and sets `st.query_params["tab"]`.

### `streamlit/.streamlit/config.toml`
- `[server]`: add `enableStaticServing = true`; keep the existing `[server]` settings.
- `[theme]`: set `primaryColor = "#C7303C"`, `backgroundColor = "#F6F7F9"`, `secondaryBackgroundColor = "#E9EDF3"`, `textColor = "#1D2B4F"`, `linkColor = "#2F5DA8"`, `borderColor = "#D3D9E3"`, `baseRadius = "0.4rem"`, `buttonRadius = "0.4rem"`, `font` selecting Atkinson Hyperlegible Next, and `headingFont` selecting Bricolage Grotesque.
- `[[theme.fontFaces]]`: one entry per bundled file under `streamlit/static/fonts/`: `bricolage-grotesque-latin-600-normal.woff2`, `bricolage-grotesque-latin-700-normal.woff2`, `atkinson-hyperlegible-next-latin-400-normal.woff2`, `atkinson-hyperlegible-next-latin-400-italic.woff2`, `atkinson-hyperlegible-next-latin-700-normal.woff2`, and `atkinson-hyperlegible-next-latin-700-italic.woff2`.

### `streamlit/requirements.txt`
- Change the Streamlit requirement to `streamlit>=1.68`.

### Tests
- Add `streamlit/tests/test_navigation.py` covering each `initial_tab` priority rule, legacy integer indexes, hidden tabs, and unknown values.
- Add `streamlit/tests/test_theme_config.py` covering `tomllib` parsing, bundled font URLs under `streamlit/static/`, `primaryColor == PALETTE["postbox"]`, and absence of `data-baseweb` in `app.py`.
- Update `streamlit/tests/test_guided_greeting.py::test_get_started_labels_and_tab_key` to assert `visible_tabs(False)` instead of the literal `tab_keys` line.

## Out of scope
- The Marketing Funnel tab’s own form.
- The funnel recipient view (`render_funnel_view`).
- The Batch, Examples, and About tabs’ own content.
- NetShare (`netshare/`).
- QR encoding (`greeting_formats.py`).
- The animated QR.
- Other airmail redesign pieces beyond this shared look and tab-link repair.

## Open questions
None.
