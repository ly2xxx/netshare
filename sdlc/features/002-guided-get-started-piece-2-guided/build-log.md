# Build log: 002-guided-get-started-piece-2-guided

## Phase 1: Funnel helpers and reusable result renderer
Status: passed. Files: `streamlit/utils/wizard.py`, `streamlit/tabs/funnel_tab.py`, `streamlit/tests/test_wizard.py`, `streamlit/tests/test_funnel_tab.py` (new).

Added `FUNNEL_STEPS`, `is_http_url` and `missing_funnel_fields` (exactly as the plan gives them). Moved the Marketing Funnel tab's result section, unchanged apart from indentation, into `render_funnel_result(funnel_data, visible_message)`, which binds its locals from `funnel_data` and is called by `render()`.

Commands: `sdlc_stage.py verify --test-command "python -m pytest -q" --feature 002-guided-get-started-piece-2-guided --phase 1` → Result: PASSED, exit 0 (16 passed).

Deviations:
- `theme_options` moved, unchanged, from a local inside `funnel_tab.render()` to module level. Phase 2 imports `theme_options` from `tabs.funnel_tab`, which the code didn't offer; `funnel_tab.py` is a target only in this phase, so the move happens here. The tab's selectbox reads the same dict.
- `test_funnel_tab.py` also has `test_funnel_tab_generate_still_renders_result` (the tab itself still generates one download button), and the sample test checks the headline appears; `test_wizard.py` checks a non-http landing URL too.

## Phase 2: Guided funnel path, steps, navigation, and download
Status: passed. Files: `streamlit/tabs/guided_funnel.py` (new), `streamlit/tabs/demo_tab.py`, `streamlit/translations.json`, `streamlit/tests/test_guided_funnel.py` (new), `streamlit/tests/test_guided_greeting.py`.

The chooser's funnel button is enabled and starts path `"funnel"`; `demo_tab` renders it through `_render_funnel_path()` with `FUNNEL_STEPS`, progress, the missing-fields warning for the current step, and the same Back / Next / Start over keys. `guided_funnel.render_step` stores the ten `guided_f_*` fields with the funnel tab's defaults and, once generated, calls `funnel_tab.render_funnel_result` with them. 19 new `guided.funnel.*` keys in English and Chinese.

Commands: `sdlc_stage.py verify --test-command "python -m pytest -q" --feature 002-guided-get-started-piece-2-guided --phase 2` → Result: PASSED, exit 0 (26 passed).

Deviations:
- `demo_tab` passes `missing_funnel_fields` a dict built from the stored `guided_f_*` keys, not `st.session_state` itself as the plan wrote: the helper reads `landing_url`, `headline`, `offer_text`, `cta_text`, which aren't session keys, so the plan's call would always report every field missing.
- The funnel path's rendering sits in a helper `_render_funnel_path()` that `render()` calls, rather than an inline `elif`; the greeting path is unchanged.
- The theme selectbox's options are the theme keys with `format_func=theme_options.get`, so the stored value is the key. AppTest reports a selectbox's options as their displayed labels, so `test_branding_theme_options_and_stores_values` compares them with `theme_options[...]` for the five themes in order, and checks `value == "fireworks"`.
- Fields share a small `_text_input` helper in `guided_funnel.py`; each still uses key `<stored key>_input`, `value=` the stored value, and writes back.
- Tests add a few checks beyond the plan: funnel defaults on first open, the landing URL surviving Back, and the summary showing the landing URL.

## Phase 3: Greeting review fixes
Status: passed. Files: `streamlit/tabs/guided_greeting.py`, `streamlit/translations.json`, `streamlit/tests/test_guided_greeting.py`.

The greeting preview escapes From and To with `html.escape`; the message box has an `on_change` callback (`_strip_message_html`) that strips HTML in the box itself and sets `guided_g_html_removed`, which the step pops to show the warning exactly once; theme button help is `_("guided.greeting.theme_help", theme=...)`. Added `guided.greeting.theme_help` in English and Chinese (`guided.greeting.html_removed` already existed).

Commands: `sdlc_stage.py verify --test-command "python -m pytest -q" --feature 002-guided-get-started-piece-2-guided --phase 3 --full` → Result: PASSED, exit 0; whole suite 43 passed, and the Verify blocks of phases 1–3 passed.

Deviations:
- `test_theme_help_uses_translated_theme_text` wraps the real `_` instead of a fake returning a fallback string, and also checks the Fireworks button's `help` equals the English `theme_help` text.
- `test_message_html_is_stripped_once_in_widget_and_warning` also checks the box still holds clean text after the second run.
