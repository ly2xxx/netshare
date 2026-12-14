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
