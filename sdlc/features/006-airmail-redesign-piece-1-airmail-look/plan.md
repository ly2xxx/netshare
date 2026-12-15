<!-- sdlc stage=plan model=deepseek-v4.1-flash:cloud from=intent.md,spec.md,docs/airmail-redesign.md#rules-for-every-piece,docs/airmail-redesign.md#facts-the-plan-must-not-guess,docs/airmail-redesign.md#piece-1@8030d02 -->
## Approach
Add a pure tab-selection helper first, then rewire `app.py` to use Streamlit 1.68 tabs and remove the obsolete script/sidebar controls, then apply the approved palette, CSS, theme settings, and bundled fonts. Each phase is independently testable, and the final suite proves guided/widget/button keys and existing behaviour still pass.

## Coverage

| Done when (intent.md) | Spec behaviours | Phase |
| :-- | :-- | :-- |
| The Streamlit app uses the approved airmail look: the eight palette colours, bundled Bricolage Grotesque and Atkinson Hyperlegible Next fonts from `streamlit/static/fonts/`, the airmail stripe/card/stamp/postmark CSS rules, a visible focus outline, and reduced-motion handling, with no new inline colour values. | 1, 2, 3, 4, 5, 8, 9 | 3 |
| The Streamlit theme config has static serving enabled, uses the postbox primary colour and the other approved theme settings, and every font URL points to a bundled file under `streamlit/static/`. | 6, 7, 8 | 3 |
| Tab links work: `?tab=scan` and other visible tab links open their tab according to the approved priority (`_tab`, then `tab`, then remembered, then `demo`), legacy integer indexes are supported, and hidden tabs are skipped. | 10, 11, 12, 13, 14, 15, 16, 17, 18 | 1, 2 |
| The sidebar no longer shows Quick Tips or the Marketing Funnel checkbox; the funnel tab always shows, while language, title, tagline, support, and the Batch checkbox remain. | 19, 20 | 2 |
| The app runs with `streamlit>=1.68`, `app.py` has no `data-baseweb` tab script, and existing tab, guided-session, widget, and button keys keep their names. | 21, 22, 23 | 2 |
| The existing tests still pass. | 24 | 1, 2, 3 |

## Phase 1: Pure Tab Navigation Helper
<!-- phase: 1 -->
<!-- targets: streamlit/utils/navigation.py, streamlit/tests/test_navigation.py -->
<!-- frozen: streamlit/app.py, streamlit/config.py, streamlit/.streamlit/config.toml, streamlit/requirements.txt, streamlit/tests/test_guided_greeting.py, streamlit/tests/test_guided_funnel.py, streamlit/tests/test_baseline.py, streamlit/tests/test_funnel_tab.py, streamlit/tests/test_link_safety.py, streamlit/tests/test_wizard.py, streamlit/tests/conftest.py -->

**Goal:** A pure navigation module resolves visible tab keys by the approved priority, including hidden tabs and legacy integer indexes.

**Changes:**
- `streamlit/utils/navigation.py`: create the module with no Streamlit imports.
  - `ALL_TABS = ["demo", "create", "scan", "examples", "funnel", "batch", "about"]`
  - `def visible_tabs(show_batch: bool) -> list[str]:` returns `list(ALL_TABS)` when `show_batch` is true, otherwise returns every `ALL_TABS` entry except `"batch"`.
  - `def initial_tab(params, visible, remembered=None) -> str:` with `params` as a mapping-like object with `.get(key)`, `visible` as a sequence of tab-key strings, and `remembered` as `str | None`.
  - Implement a private resolver: if a value is a list or tuple, use its first item; convert non-empty values to `str().strip()`; a value made only of digits is a legacy index into `ALL_TABS` and is invalid if `< 0` or `>= len(ALL_TABS)`; any resolved key is returned only if it is in `visible`; otherwise return `None`.
  - `initial_tab` checks `params.get("_tab")`, then `params.get("tab")`, then `remembered`, then returns `"demo"`. Hidden, unknown, empty, and out-of-range values are skipped.
- `streamlit/tests/test_navigation.py`: add pure pytest tests.
  - `test_all_tabs_and_visible_tabs`: assert exact `ALL_TABS`; `visible_tabs(False) == ["demo", "create", "scan", "examples", "funnel", "about"]`; `visible_tabs(True) == ALL_TABS`.
  - `test_priority_tab_wins_then_tab_then_remembered_then_demo`: assert `_tab` beats `tab`, `tab` beats remembered, remembered is used when both params are absent or invalid, and fallback is `"demo"`.
  - `test_hidden_and_unknown_values_are_skipped`: with Batch unchecked, `_tab="batch"` and `_tab="unknown"` are skipped; with Batch checked, `_tab="batch"` returns `"batch"`; hidden remembered falls back to `"demo"`.
  - `test_legacy_integer_indexes`: `{"_tab": "2"}` resolves to `"scan"`, `{"tab": 1}` resolves to `"create"`, `{"_tab": "99", "tab": "scan"}` resolves to `"scan"`, and `{"_tab": "5", "tab": "scan"}` with Batch unchecked resolves to `"scan"` while with Batch checked it resolves to `"batch"`.
  - `test_query_param_list_uses_first_value`: `{"_tab": ["scan", "create"]}` resolves to `"scan"`.
  - No background threads, servers, files, monkeypatches, or teardown fixtures are needed.

**Definition of done:**
- [ ] `streamlit/tests/test_navigation.py`, `test_all_tabs_and_visible_tabs`: proves behaviours 10 and the hidden-tab base ordering with exact list equality.
- [ ] `streamlit/tests/test_navigation.py`, `test_priority_tab_wins_then_tab_then_remembered_then_demo`: proves behaviours 11, 12, 13, 14 with exact return-value assertions.
- [ ] `streamlit/tests/test_navigation.py`, `test_hidden_and_unknown_values_are_skipped` and `test_legacy_integer_indexes`: prove behaviours 15 and 16, including hidden Batch and out-of-range integer handling.
- [ ] `streamlit/tests/test_navigation.py`, `test_query_param_list_uses_first_value`: proves the helper tolerates Streamlit-style list query values without importing Streamlit.

**Verify:**
```bash
python -m pytest streamlit/tests/test_navigation.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Phase 2: Wire App Tabs and Sidebar
<!-- phase: 2 -->
<!-- targets: streamlit/app.py, streamlit/requirements.txt, streamlit/tests/test_app_navigation.py, streamlit/tests/test_guided_greeting.py -->
<!-- frozen: streamlit/config.py, streamlit/.streamlit/config.toml, streamlit/tests/test_navigation.py, streamlit/tests/test_guided_funnel.py, streamlit/tests/test_baseline.py, streamlit/tests/test_funnel_tab.py, streamlit/tests/test_link_safety.py, streamlit/tests/test_wizard.py, streamlit/tests/conftest.py -->

**Goal:** The app uses `initial_tab`/`visible_tabs` for Streamlit 1.68 tab wiring, removes the old tab JavaScript and funnel sidebar control, and keeps the existing Batch and guided keys.

**Changes:**
- `streamlit/app.py`:
  - Add exactly `from utils.navigation import initial_tab, visible_tabs`.
  - Remove every `data-baseweb` tab script and its `components.html(...)` call. Remove the `streamlit.components.v1` import if it becomes unused.
  - Add module-level callback:
    ```python
    def _remember_tab() -> None:
        active_label = st.session_state.get("main_tabs")
        label_to_key = st.session_state.get("main_tabs_label_to_key", {})
        active_key = label_to_key.get(active_label)
        if active_key is None:
            return
        st.session_state.main_tab_key = active_key
        st.query_params["tab"] = active_key
    ```
  - In the sidebar, remove the Quick Tips block and the Marketing Funnel checkbox. Remove any `quick_tips`, `show_funnel`, or `marketing_funnel` variables. Keep the existing language, title, tagline, support, and Batch checkbox calls; use local `show_batch` for the existing Batch checkbox value without renaming its widget key.
  - Keep the existing localized label expressions for the seven tabs. Put them in a `label_by_key` dict keyed by `"demo"`, `"create"`, `"scan"`, `"examples"`, `"funnel"`, `"batch"`, and `"about"`. Do not add new translation keys.
  - Build:
    ```python
    visible = visible_tabs(show_batch)
    labels = [label_by_key[key] for key in visible]
    remembered = st.session_state.get("main_tab_key")
    default_key = initial_tab(st.query_params, visible, remembered=remembered)
    st.session_state["main_tabs_label_to_key"] = {label_by_key[key]: key for key in visible}
    tabs = st.tabs(
        labels,
        default=label_by_key[default_key],
        key="main_tabs",
        on_change=_remember_tab,
    )
    ```
  - Render by key so hidden Batch never shifts indexes:
    ```python
    renderers = {
        "demo": demo_tab.render,
        "create": create_tab.render,
        "scan": scan_tab.render,
        "examples": examples_tab.render,
        "funnel": funnel_tab.render,
        "batch": batch_tab.render,
        "about": about_tab.render,
    }
    for tab, key in zip(tabs, visible):
        with tab:
            renderers[key]()
    ```
    Use the module imports already present in `app.py`; if a renderer module is not imported, import the existing `tabs.<name>_tab` module rather than changing renderer APIs.
- `streamlit/requirements.txt`: replace the first line `streamlit>=1.28.0` with `streamlit>=1.68`; leave every other requirement unchanged.
- `streamlit/tests/test_app_navigation.py`: add source-contract tests reading `streamlit/app.py` from `Path(__file__).resolve().parents[2]`.
  - `test_app_source_has_no_obsolete_tab_javascript`: assert `"data-baseweb" not in source` and `"components.html" not in source`.
  - `test_app_source_uses_navigation_tabs_contract`: assert the exact import `"from utils.navigation import initial_tab, visible_tabs"`, `"st.tabs("`, `"default="`, `'key="main_tabs"'`, `"on_change=_remember_tab"`, `"st.session_state.main_tab_key"`, and `'st.query_params["tab"]'` all appear in the source.
  - `test_app_source_sidebar_removes_quick_tips_and_funnel_checkbox`: assert `"quick_tips" not in source.lower()`, `"show_funnel" not in source`, `"marketing_funnel" not in source.lower()`, and `"show_batch" in source`.
  - `test_streamlit_requirement_allows_1_68`: read `streamlit/requirements.txt`, split stripped lines, assert `"streamlit>=1.68"` is present and `"streamlit>=1.28.0"` is absent.
  - `test_scan_query_resolves_when_batch_unchecked`: import `initial_tab` and `visible_tabs`; assert `initial_tab({"tab": "scan"}, visible_tabs(False), remembered="demo") == "scan"`.
- `streamlit/tests/test_guided_greeting.py`: change only `test_get_started_labels_and_tab_key`. Replace the assertion that reads the literal `tab_keys = [...]` line from `app.py` with:
  ```python
  from utils.navigation import visible_tabs
  assert visible_tabs(False) == ["demo", "create", "scan", "examples", "funnel", "about"]
  ```
  Keep the existing `app.tabs.demo` label assertion and all guided widget/button interactions unchanged.

**Definition of done:**
- [ ] `streamlit/tests/test_app_navigation.py`, `test_app_source_has_no_obsolete_tab_javascript`: proves behaviour 21’s no `data-baseweb` and no obsolete `components.html` tab call.
- [ ] `streamlit/tests/test_app_navigation.py`, `test_app_source_uses_navigation_tabs_contract`: proves the app passes `initial_tab` output into `st.tabs(default=...)` and defines the `_remember_tab` `on_change` writes for behaviours 17 and 18 at the source-contract level.
- [ ] `streamlit/tests/test_app_navigation.py`, `test_scan_query_resolves_when_batch_unchecked`: proves the `?tab=scan` + Batch unchecked resolution using real helper code.
- [ ] `streamlit/tests/test_app_navigation.py`, `test_app_source_sidebar_removes_quick_tips_and_funnel_checkbox`: proves the Quick Tips and funnel-checkbox identifiers are gone while `show_batch` remains for behaviour 19.
- [ ] `streamlit/tests/test_app_navigation.py`, `test_streamlit_requirement_allows_1_68`: proves behaviour 23.
- [ ] `streamlit/tests/test_guided_greeting.py`, `test_get_started_labels_and_tab_key`: proves the updated visible-tab key assertion and keeps the existing Get Started label check. The remaining tests in `test_guided_greeting.py` and `test_guided_funnel.py` run in Verify to prove guided/widget/button keys and funnel start behaviour.
- [ ] No test imports or runs `app.py`; static source checks are used so the keepalive daemon is never started. No teardown fixtures are needed.

**Verify:**
```bash
python -m pytest streamlit/tests/test_app_navigation.py streamlit/tests/test_guided_greeting.py streamlit/tests/test_guided_funnel.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Phase 3: Airmail Theme, CSS, and Fonts
<!-- phase: 3 -->
<!-- targets: streamlit/config.py, streamlit/.streamlit/config.toml, streamlit/static/fonts/*.woff2, streamlit/static/fonts/OFL.txt, streamlit/tests/test_theme_config.py -->
<!-- frozen: streamlit/app.py, streamlit/requirements.txt, streamlit/tests/test_navigation.py, streamlit/tests/test_app_navigation.py, streamlit/tests/test_guided_greeting.py, streamlit/tests/test_guided_funnel.py, streamlit/tests/test_baseline.py, streamlit/tests/test_funnel_tab.py, streamlit/tests/test_link_safety.py, streamlit/tests/test_wizard.py, streamlit/tests/conftest.py -->

**Goal:** The app exposes the approved palette, airmail CSS, Streamlit 1.68 theme settings, and bundled font files exactly as specified.

**Changes:**
- `streamlit/config.py`:
  - Add `PALETTE` exactly:
    ```python
    PALETTE = {
        "envelope": "#F6F7F9",
        "paper": "#FFFFFF",
        "ink": "#1D2B4F",
        "postbox": "#C7303C",
        "airmail": "#2F5DA8",
        "pine": "#2C6A55",
        "rule": "#D3D9E3",
        "muted": "#5D6A88",
    }
    ```
  - Update `PAGE_CONFIG` to keep `"layout": "wide"` and set `"page_title": "QR Greeting"` and `"page_icon": "✉️"`.
  - Replace `CSS_STYLES` with a `% PALETTE` mapping string so `:root` is generated from the palette. Keep all existing selectors, convert their colours to `var(--envelope)`, `var(--paper)`, `var(--ink)`, `var(--postbox)`, `var(--airmail)`, `var(--pine)`, `var(--rule)`, or `var(--muted)`.
    - `.main-header` must use `background: var(--ink); color: var(--paper);` and must contain no gradient.
    - Include the prototype `qg-` rules: `.qg-steps`, `.qg-steps li`, `.qg-steps li::after`, `.qg-steps .n`, `.qg-steps li.done`, `.qg-steps li.now`, `.qg-card`, `.qg-card-inner`, `.qg-card .emblem`, `.qg-card .to`, `.qg-card .msg`, `.qg-card .from`, `.qg-stampwrap`, `.qg-stamp`, `.qg-stamp-inner`, `.qg-stamp-inner img`, `.qg-stamp-inner .val`, `.qg-postmark`, and `.qg-postmark::before`.
    - `.qg-card` must use the airmail stripe: `background-image: repeating-linear-gradient(-45deg, var(--postbox) 0 12px, var(--paper) 12px 20px, var(--airmail) 20px 32px, var(--paper) 32px 40px);`.
    - `.qg-stamp` must keep the perforated look using a radial gradient with `var(--paper)`.
    - `.qg-postmark` must be the circular postmark with `border` and text colour from `var(--ink)`.
    - Include a visible focus rule: `*:focus-visible { outline: 3px solid var(--postbox); outline-offset: 2px; }`.
    - Include `@media (prefers-reduced-motion: reduce) { * { transition: none !important; animation: none !important; } }`.
    - Include the mobile stepper rule with `@media (max-width: 640px) { .qg-steps li:not(.now) { flex: 0 0 auto; font-size: 0; gap: 0; } .qg-steps li:not(.now)::after { width: 1rem; flex: 0 0 1rem; } .qg-steps li:not(.now) .n { font-size: .9rem; } }`.
- `streamlit/.streamlit/config.toml`: keep existing `[server]` values and add `enableStaticServing = true`. Replace `[theme]` with:
  ```toml
  [theme]
  primaryColor = "#C7303C"
  backgroundColor = "#F6F7F9"
  secondaryBackgroundColor = "#E9EDF3"
  textColor = "#1D2B4F"
  linkColor = "#2F5DA8"
  borderColor = "#D3D9E3"
  baseRadius = "0.4rem"
  buttonRadius = "0.4rem"
  font = "Atkinson Hyperlegible Next"
  headingFont = "Bricolage Grotesque"

  [[theme.fontFaces]]
  family = "Bricolage Grotesque"
  url = "app/static/fonts/bricolage-grotesque-latin-600-normal.woff2"
  weight = 600
  style = "normal"

  [[theme.fontFaces]]
  family = "Bricolage Grotesque"
  url = "app/static/fonts/bricolage-grotesque-latin-700-normal.woff2"
  weight = 700
  style = "normal"

  [[theme.fontFaces]]
  family = "Atkinson Hyperlegible Next"
  url = "app/static/fonts/atkinson-hyperlegible-next-latin-400-normal.woff2"
  weight = 400
  style = "normal"

  [[theme.fontFaces]]
  family = "Atkinson Hyperlegible Next"
  url = "app/static/fonts/atkinson-hyperlegible-next-latin-400-italic.woff2"
  weight = 400
  style = "italic"

  [[theme.fontFaces]]
  family = "Atkinson Hyperlegible Next"
  url = "app/static/fonts/atkinson-hyperlegible-next-latin-700-normal.woff2"
  weight = 700
  style = "normal"

  [[theme.fontFaces]]
  family = "Atkinson Hyperlegible Next"
  url = "app/static/fonts/atkinson-hyperlegible-next-latin-700-italic.woff2"
  weight = 700
  style = "italic"
  ```
  Ensure `[server]` retains `headless = true`, `port = 8501`, `enableCORS = false`, and `enableXsrfProtection = true`.
- `streamlit/static/fonts/`: add the six WOFF2 files and `OFL.txt` exactly:
  - `bricolage-grotesque-latin-600-normal.woff2`
  - `bricolage-grotesque-latin-700-normal.woff2`
  - `atkinson-hyperlegible-next-latin-400-normal.woff2`
  - `atkinson-hyperlegible-next-latin-400-italic.woff2`
  - `atkinson-hyperlegible-next-latin-700-normal.woff2`
  - `atkinson-hyperlegible-next-latin-700-italic.woff2`
  - `OFL.txt` containing the OFL-1.1 licence text from the approved font packages. Do not commit placeholder or empty font files.
- `streamlit/tests/test_theme_config.py`: add file-based pytest tests.
  - `ROOT = Path(__file__).resolve().parents[2]`, `FONT_DIR = ROOT / "streamlit/static/fonts"`, `CONFIG = ROOT / "streamlit/.streamlit/config.toml"`, `APP = ROOT / "streamlit/app.py"`.
  - `test_palette_and_page_config`: exact `PALETTE` dict equality and exact `PAGE_CONFIG["page_title"] == "QR Greeting"` / `PAGE_CONFIG["page_icon"] == "✉️"`; proves behaviours 1 and 9.
  - `test_css_styles_required_rules_and_palette`: import `config`; assert `":root"` and each `--name: value;` palette variable appears in `config.CSS_STYLES`; assert all required `qg-` selectors appear; assert `:focus-visible`, `prefers-reduced-motion: reduce`, and `max-width: 640px` appear; extract the `.main-header { ... }` block and assert it contains `background: var(--ink)` and does not contain `gradient`; proves behaviours 2 and 3.
  - `test_theme_config_static_serving_and_colours`: parse `CONFIG` with `tomllib`; assert `data["server"]["enableStaticServing"] is True`; assert existing server values are `headless is True`, `port == 8501`, `enableCORS is False`, `enableXsrfProtection is True`; assert theme values match `config.PALETTE["postbox"]`, `config.PALETTE["envelope"]`, `"#E9EDF3"`, `config.PALETTE["ink"]`, `config.PALETTE["airmail"]`, `config.PALETTE["rule"]`; assert `baseRadius == "0.4rem"`, `buttonRadius == "0.4rem"`, `font == "Atkinson Hyperlegible Next"`, `headingFont == "Bricolage Grotesque"`; proves behaviours 6 and 7.
  - `test_theme_font_faces_are_bundled`: assert `len(data["theme"]["fontFaces"]) == 6`; assert the set of `Path(face["url"]).name` values equals the six filenames; for each face assert `face["url"].startswith("app/static/fonts/")`, `(ROOT / "streamlit" / face["url"].removeprefix("app/")).is_file()`, `face["family"] in {"Bricolage Grotesque", "Atkinson Hyperlegible Next"}`, `isinstance(face["weight"], int)`, and `face["style"] in {"normal", "italic"}`; proves behaviour 8.
  - `test_font_files_exist`: for each of the six filenames assert `(FONT_DIR / name).read_bytes()[:4] == b"wOF2"`; assert `(FONT_DIR / "OFL.txt").is_file()` and `.read_text(encoding="utf-8").strip()` is non-empty; proves behaviour 5.
  - `test_app_py_has_no_data_baseweb`: read `APP`; assert `"data-baseweb" not in source` and `"components.html" not in source`; proves part of behaviour 21.
  - `test_screens_add_no_new_inline_colour_values`: use the approved tag `sdlc/006-airmail-redesign-piece-1-airmail-look/approved`. For `streamlit/app.py` and each `streamlit/tabs/*.py` file, read the old text with `subprocess.run(["git", "show", f"{tag}:{relative_path}"], cwd=ROOT, check=True, capture_output=True, text=True).stdout`; extract colour literals with `re.findall(r"#[0-9A-Fa-f]{3,8}\b|rgba?\([^)]*\)", text)`; assert the current literal set is a subset of the approved-tag literal set; proves behaviour 4 without using `HEAD`.
  - No server, thread, temporary file, monkeypatch, or teardown fixture is needed.

**Definition of done:**
- [ ] `streamlit/tests/test_theme_config.py`, `test_palette_and_page_config`: proves behaviours 1 and 9 with exact dict and page-config assertions.
- [ ] `streamlit/tests/test_theme_config.py`, `test_css_styles_required_rules_and_palette`: proves behaviours 2 and 3 with selector, palette, focus, reduced-motion, mobile-stepper, and no-`.main-header`-gradient assertions.
- [ ] `streamlit/tests/test_theme_config.py`, `test_theme_config_static_serving_and_colours`: proves behaviours 6 and 7 with `tomllib` parsing and exact server/theme values.
- [ ] `streamlit/tests/test_theme_config.py`, `test_theme_font_faces_are_bundled` and `test_font_files_exist`: prove behaviours 5 and 8 with path resolution under `streamlit/static/` and WOFF2 magic-byte checks.
- [ ] `streamlit/tests/test_theme_config.py`, `test_app_py_has_no_data_baseweb`: proves the no-obsolete-tab-script part of behaviour 21.
- [ ] `streamlit/tests/test_theme_config.py`, `test_screens_add_no_new_inline_colour_values`: proves behaviour 4 by comparing screen files to the approved tag, not `HEAD`.

**Verify:**
```bash
python -m pytest streamlit/tests/test_theme_config.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Risks
- Streamlit 1.68 `st.tabs(default=...)` requires the default value to exactly equal one of the labels; a mismatch between `visible` and `label_by_key` raises at runtime. Phase 2’s source-contract tests and the final whole-suite run catch this.
- The `_remember_tab` callback reads `st.session_state["main_tabs"]` as the active label. If Streamlit stores it differently, tab remembering breaks. Phase 2’s callback wiring checks and final app run catch it.
- Removing the funnel checkbox can leave stale `show_funnel` references. Phase 2’s sidebar source test fails if those identifiers remain.
- `CSS_STYLES` is a large `%`-formatted string; an unescaped `%` or missing palette key raises on import. Phase 3’s `test_css_styles_required_rules_and_palette` imports `config` and catches it.
- Font files may be missing, empty, or not real WOFF2. Phase 3’s `test_font_files_exist` and `test_theme_font_faces_are_bundled` fail on missing or placeholder assets.
- Changing `PAGE_CONFIG` or shared CSS could break older tests that assert the old title or colours. The final whole-suite run catches this; do not update unrelated tests unless a later approved plan says so.
- The inline-colour comparison uses the approved tag. If the tag is unavailable in a local checkout, the test fails rather than falling back to `HEAD`, preserving the approved baseline.

## Open questions
None. Assumption: the six WOFF2 files and `OFL.txt` are copied verbatim from the approved `@fontsource` packages named in the design; no placeholder font binaries are committed.

## Hand back
When every phase is built and its Verify block passes:
1. Create `sdlc/features/006-airmail-redesign-piece-1-airmail-look/build-log.md` with one section per phase, in order. Head each
   one `## Phase <n>: <title>`, then list the files changed, the Verify command
   you ran and its result, and any deviation from this plan (or "none").
2. Commit it and push it to `feature/006-airmail-redesign-piece-1-airmail-look`.

Commit only this plan's targets and `build-log.md`. Leave every other file alone,
including other features' documents under `sdlc/features/`, even for formatting;
verification fails on any file outside the targets.

The pipeline waits for this file. Once it has a section for every phase, it
verifies the whole branch and opens the pull request.

