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

## Phase 3: Occasion Tiles, Look Preview, Words Form and Counter

Status: passed. Files changed: `streamlit/tabs/guided_greeting.py`, `streamlit/tests/test_guided_greeting.py`.

Occasion shows one tile per theme (not "general"), five to a row in `st.columns(5)`. The tiles use the translated theme name, and the chosen tile is primary. Look puts the background selectbox and its preview in the left column and the card (`card_html`) in the right. Words puts From, To, the message with the counter "{count} of 300 characters. ...", and the QR label on the left, with the card on the right. `_render_greeting_card_preview` is now `card_html`, so the inline gradient style, the inline colours and the quotes around the message are gone. Stored keys, `_init_fields`, `_set_theme`, `_strip_message_html` and `_mark_generated` are unchanged.

Commands:
- `sdlc_stage.py verify ... --phase 3`: **PASSED** (exit 0); Verify block: 22 passed. Whole suite: 117 passed.

Deviations:
- The tile label is `_("components.themes.<t>")` alone, not `f"{emoji} {name}"`, because the translated names already start with the emoji ("❄️ Snowflake"), and the plan's label would have shown it twice. The test checks that the label contains both the emoji and the translated name.
- The tiles keep their existing `help` text (`guided.greeting.theme_help`), which `test_theme_help_uses_translated_theme_text` checks.
- Words no longer shows its own "Please fill in" warning, because phase 2's `demo_tab.render()` already shows it above the navigation, and keeping both showed it twice. `missing_greeting_fields` is no longer imported here.
- Phase 2 added the `guided.flow.counter` translation (see there).

## Phase 4: Send Step Auto-generates the Stamp and Download

Status: passed. Files changed: `streamlit/tabs/guided_greeting.py`, `streamlit/tests/test_guided_greeting.py`.

`_render_generate_step` reads the stored fields and calls `components.build_greeting_qr(...)` once per render, then `_mark_generated()`. It shows `stamp_html` (today's date) with a primary `guided_download_btn` below it (`on_click=log_download, args=(filename,)`, the same shape as `render_qr_generation_flow`), and `display_greeting_letter` beside them. Under those come the link in `st.code`, the phone-camera tip and the donation link. `guided_generate_btn`, the summary line and the `render_qr_generation_flow` import are gone.

Commands:
- `sdlc_stage.py verify ... --phase 4 --full`: **PASSED** (exit 0); the whole suite and every phase's Verify block passed.
- Manual run of the app (Streamlit 1.68.0, Playwright, 1280×900 and 390×844):
  - The first tab opens on "✉️ Write a card" with the stepper at Occasion, and Next reads "Next: Look".
  - Words shows the form beside the airmail card and the counter "100 of 300 characters. ...".
  - Send shows the stamp with "For Mike", the postmark on the stamp's corner and clear of the code, one "Download QR code" button, the letter, the link, the tip and the donation link.
  - The stepper shows three steps done and Send current.
  - On the phone the stepper shows only the current step's label, and the tiles stack one per row.

Deviations:
- The download's file name is the plan's `qr-greeting.png`. The Create tab still uses `greeting_<to>_<time>.png`.
- The plan's three named tests are joined by `test_send_with_real_builder_shows_a_png_stamp`, which runs the real builder and checks that the stamp holds a PNG data URL.
- Phase 2 added the `guided.flow.download` and `guided.flow.phone_tip` translations (see there).
