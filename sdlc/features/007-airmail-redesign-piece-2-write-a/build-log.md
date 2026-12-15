# Build log: 007-airmail-redesign-piece-2-write-a

## Phase 1: Stationery HTML and QR Builder

Status: passed. Files changed: `streamlit/utils/stationery.py` (new), `streamlit/tests/test_stationery.py` (new), `streamlit/tabs/components.py`, `streamlit/tests/test_greeting_qr_builder.py` (new).

`utils/stationery.py` holds `stepper_html`, `card_html` and `stamp_html`, with no streamlit import. They produce the design's markup and escape every value through `utils.safe_html.escape_text`: the label sits outside `.n`, the postmark is a sibling of `.qg-stamp` inside `.qg-stampwrap`, and `.val` holds the emoji and "For <to>". `components.build_greeting_qr(...) -> (url, png_bytes, stats)` takes over the greeting, URL, stats and QR construction from `render_qr_generation_flow`, which now calls it and keeps its own display code.

Commands:
- `sdlc_stage.py verify --test-command 'python -m pytest -q' --feature 007-airmail-redesign-piece-2-write-a --phase 1`: **PASSED** (exit 0); Verify block: 6 passed.

Deviations: the plan says the stats dict has keys exactly `{"byte_size", "recommended_qr_version", "fits_in_qr"}`, but `get_greeting_stats` also returns `char_count`. The test asserts those three keys are present instead of exact equality. `get_greeting_stats` was not changed.

## Phase 2: First-tab Flow Shell, Stepper, Funnel Entry and Stale `_tab`

Status: passed. Files changed: `streamlit/app.py`, `streamlit/translations.json`, `streamlit/tabs/demo_tab.py`, `streamlit/tests/test_guided_greeting.py`, `streamlit/tests/test_guided_funnel.py`, `streamlit/tests/test_app_navigation.py`, `streamlit/tests/test_theme_config.py`.

`demo_tab.py` loses the dead demo code (about 320 lines). It keeps `_render_funnel_path` and `render()` and adds `_step_labels`, `_start_greeting`, `_start_funnel`, `_can_go_next` and `_render_navigation`. `render()` starts the greeting path when there is none, shows `stepper_html` instead of the progress bar and "Step n of 4" caption, and renders the step. Below that are Back, the primary "Next: <step>" button, Start over as a tertiary button, and the tertiary funnel entry; the funnel path gets a tertiary "Back to writing a card". `_remember_tab` deletes a stale `_tab`. The colour test compares with a fixed `ALLOWED_COLOUR_LITERALS` (the 59 literals in `app.py` and `tabs/*.py` at the approved tag) and no longer runs `git show`.

Commands:
- `sdlc_stage.py verify ... --phase 2`: **PASSED** (exit 0); Verify block: 43 passed. Whole suite (`python -m pytest -q`): 117 passed.

Deviations:
- Phases 3 and 4 use `guided.flow.counter`, `guided.flow.download` and `guided.flow.phone_tip`, but `translations.json` is a target of this phase only, so these three keys (en and zh) were added here. `guided.header` also changed to "✉️ Write a card" / "✉️ 写贺卡", so the page title matches the tab.
- `go_back`, `go_next` and `reset_guided` take the session state, so the buttons pass `args=(st.session_state,)` (and `total` for Next), as the old code did.
- `_can_go_next` uses `missing_greeting_fields`, so a field of spaces counts as blank. The Words step keeps its "Please fill in" warning, which `test_missing_fields_warn_and_disable_next` asserts.
- Start over clears every `guided_` key, and the tab then reopens the card at step 0. The Start over tests in both files now assert that instead of a chooser or an empty `guided_path`.
