# Build log: 001-guided-get-started-piece-1-get

## Phase 1: Pure wizard helpers
Status: passed. Files: `streamlit/utils/wizard.py` (new), `streamlit/tests/test_wizard.py` (new).

Added the streamlit-free wizard helpers (`GREETING_STEPS`, `start_path`, `get_step`, `go_next`, `go_back`, `reset_guided`, `progress_fraction`, `strip_html`, `missing_greeting_fields`). Every helper has plain-dict unit tests.

Commands: `sdlc_stage.py verify --test-command "python -m pytest -q" --feature 001-guided-get-started-piece-1-get --phase 1` → Result: PASSED, exit 0 (`test_wizard.py`: 9 passed).

Deviations: none. (One extra test, `test_greeting_steps`, pins the step list.)

## Phase 2: Get Started chooser, translations, navigation, theme and background
Status: passed. Files: `streamlit/tabs/demo_tab.py`, `streamlit/tabs/guided_greeting.py` (new), `streamlit/translations.json`, `streamlit/tests/test_guided_greeting.py` (new).

`demo_tab.render()` now shows the Get Started header, the path chooser (greeting enabled, funnel disabled with "Coming soon"), and for the greeting path a progress bar, the current step, and Back / Next / Start over driven by `on_click` callbacks. `guided_greeting.render_step` seeds the `guided_g_*` fields from the seasonal sample and renders the theme and background steps; the message and generate steps are headings until phases 3 and 4.

Commands: `sdlc_stage.py verify --test-command "python -m pytest -q" --feature 001-guided-get-started-piece-1-get --phase 2` → Result: PASSED, exit 0 (7 passed).

Deviations:
- The AppTest element type for `st.image` is `"image"` (`at.get("image")`); the plan's Open questions allow the equivalent accessor.
- The progress bar's value is read as `proto.value == 25` (AppTest exposes it as a percentage).
- `test_theme_buttons_exclude_general_and_selected_is_primary` also clicks another theme and checks it becomes primary.
- The old demo helper functions remain in `demo_tab.py` unused, as the plan says.

## Phase 3: Message step, live preview, HTML stripping and required-field validation
Status: passed. Files: `streamlit/tabs/guided_greeting.py`, `streamlit/tests/test_guided_greeting.py`.

The message step has From, To, Message and QR label widgets (`guided_g_*_input`), each started from and written back to its stored `guided_g_*` key, strips HTML from the message with a warning, warns about missing fields, and shows a live card preview. `demo_tab` disables Next from the same `missing_greeting_fields` result.

Commands: `sdlc_stage.py verify --test-command "python -m pytest -q" --feature 001-guided-get-started-piece-1-get --phase 3` → Result: PASSED, exit 0 (4 passed, 8 deselected). `python -m pytest -q streamlit/tests/test_guided_greeting.py` → 12 passed.

Deviations:
- The Verify block's `-k "message"` doesn't select `test_missing_fields_warn_and_disable_next` (its name has no "message"); it passes in the full run above and will run in the whole-suite verification.
- `test_message_widget_values_write_back` and `test_missing_fields_warn_and_disable_next` also check the preview text and that the warning goes away once fields are filled.

## Phase 4: Generate step, downloadable QR, greeting letter and final Start over checks
Status: passed. Files: `streamlit/tabs/guided_greeting.py`, `streamlit/tests/test_guided_greeting.py`.

The generate step shows a summary and a Generate button (`guided_generate_btn`, an `on_click` that sets `guided_generated`); once generated it calls `render_qr_generation_flow` with the stored fields beside `display_greeting_letter`, so the visitor gets one downloadable QR. Tests cover the single download button, the exact arguments passed to both renderers, Start over keeping unrelated keys, and every `guided.*` key in both languages.

Commands: `sdlc_stage.py verify --test-command "python -m pytest -q" --feature 001-guided-get-started-piece-1-get --phase 4 --full` → Result: PASSED, exit 0; whole suite (28 passed), and the Verify blocks of phases 1–4 all passed.

Deviations:
- `test_start_over_clears_only_guided_keys` checks each stored `guided_*` key by name: AppTest's session state can't be iterated.
