# Build log: 008-airmail-redesign-piece-3-one-way

## Phase 1: Retire Create Tab and Keep Legacy Links Working

Status: passed. Files changed: `streamlit/utils/navigation.py`, `streamlit/app.py`, `streamlit/tabs/create_tab.py` (deleted), `streamlit/tabs/guided_greeting.py`, `streamlit/tests/test_navigation.py`, `streamlit/tests/test_create_tab_retirement.py` (new).

`ALL_TABS` loses `"create"`. Numeric `_tab`/`tab` values index the new `LEGACY_TAB_ORDER`, the old list, so `?_tab=2` still opens Scan. `"create"`, by name or as index 1, maps to `"demo"`. `initial_tab` opens `"demo"` for a link carrying `from` or `message` before it falls back to the remembered tab. A remembered value now goes through the same resolver as `_tab` and `tab`; before, it was resolved the same way inline. `app.py` no longer imports or renders `create_tab`, and `tabs/create_tab.py` is deleted.

Commands:
- `sdlc_stage.py verify ... --phase 1`: **PASSED** (exit 0); Verify block: 9 passed.
- Whole suite: 122 passed, 1 failed. The failure is `test_guided_greeting.py::test_get_started_labels_and_tab_key`, which still expects `"create"` in `visible_tabs(False)`. That file is frozen in this phase, so phase 2 (which targets it) updates the assertion.

Deviations:
- The plan describes `_render_theme_step(emoji: str)`, but the function took no arguments. The unused `emoji` was the loop variable unpacked from `THEME_ICONS.items()`. The loop now iterates over theme keys only, and a comment no longer says "emoji", so the test can also check the source.
- `test_legacy_integer_indexes` also checks `{"_tab": "1"}` → `"demo"`, and `test_from_or_message_opens_demo_before_remembered` checks a list value and a blank `from`.

## Phase 2: Prefill Write a Card from Link Parameters

Status: passed. Files changed: `streamlit/utils/wizard.py`, `streamlit/tabs/demo_tab.py`, `streamlit/translations.json`, `streamlit/tests/test_wizard.py`, `streamlit/tests/test_guided_greeting.py`.

`wizard.prefill_from_params(state, params, gifs, kept)` reads `from`, `to`, `theme` and `message` (with `url` on a new line) into their `guided_g_` fields. It keeps a `background` that is a gif, a private (`kept`) name or an http(s) URL, and otherwise returns the translated warning "That background link was not used: …". It then sets `guided_prefilled` and opens Words (step 2). It does nothing once `guided_prefilled` is set, or when no card parameter has text. `demo_tab.render()` calls it on the greeting path, after the auto-start and before the stepper, and shows each warning.

Commands:
- `sdlc_stage.py verify ... --phase 2`: **PASSED** (exit 0); Verify block: 43 passed. Whole suite: 130 passed. That includes phase 1's leftover failure, fixed here.

Deviations:
- `i18n.get_text` imports streamlit, so `prefill_from_params` imports it inside the function, only when it has a warning to word. `utils/wizard.py` itself stays free of streamlit, as its docstring promises.
- `test_get_started_labels_and_tab_key` now expects `visible_tabs(False)` without `"create"`. That file was frozen in phase 1 (see there).
- Extra checks: no card parameters leaves the state alone (`test_prefill_without_card_params_does_nothing`); a list value uses its first item; an http(s) background is kept; going Back after a prefill is not undone by the link on the next run.
- A link's http(s) background is stored as given. Phase 3's Look step decides whether a video link is valid.

## Phase 3: Look Video Links and Send All-sides Choice

Status: passed. Files changed: `streamlit/tabs/components.py`, `streamlit/tabs/guided_greeting.py`, `streamlit/translations.json`, `streamlit/tests/test_greeting_qr_builder.py`, `streamlit/tests/test_guided_greeting.py`, `streamlit/tests/test_background_url.py` (new).

`components.check_background_url(url) -> (status, message)` is the old `validate_custom_url_callback` logic as a pure function. `render_qr_generation_flow`, `render_theme_selector` and `validate_custom_url_callback` are deleted, along with the imports only they used.

Look's selectbox is now "No background", the gifs, then "Use a video link". `guided_g_background` changes only through the selectbox's `on_change`, or when the link box holds a valid link, so a private background or a link from a shared URL survives a visit to Look. The video option shows `guided_g_video_url_input`, pre-filled with a stored link: a valid link is stored and confirmed with `st.success`, and an invalid one gets a warning and is not stored. Send has the `guided_g_all_sides_input` checkbox ("Print the label on all four sides"), passed to `build_greeting_qr(all_sides=...)`.

Commands:
- `sdlc_stage.py verify ... --phase 3`: **PASSED** (exit 0); Verify block: 36 passed. Whole suite: 137 passed.

Deviations:
- `check_background_url` keeps the existing per-site messages (`components.video_validation.*`, such as "✅ Valid YouTube URL" or "⚠️ Invalid Facebook URL…"). The plan's two generic messages would have said less, so `guided.flow.video_url_valid` and `guided.flow.video_url_invalid` were not added.
- Look pre-selects "Use a video link" for any stored http(s) value, not only a valid one. A bad link from a shared URL then shows its warning instead of hiding behind "No background".
- The tests also cover returning to Look (the link stays selected and filled in), choosing "No background" after a gif, and `None`/blank input to `check_background_url`.

## Phase 4: Shared Funnel Stepper and Navigation Row

Status: passed. Files changed: `streamlit/tabs/demo_tab.py`, `streamlit/translations.json`, `streamlit/tests/test_guided_funnel.py`, `streamlit/tests/test_guided_greeting.py`.

The funnel path now draws `stepper_html` with Content, Offer, Branding and Get QR (the new `guided.flow.funnel_steps.*` keys). Then come its step, its missing-fields warning (from `_missing_funnel_fields(step)`, the old per-step logic moved out), and the same `_render_navigation` row as the card. `st.progress`, the "Step n of 4" caption and the old three-column row are gone. `_can_go_next` and the Next label follow the active path. Start over calls the new `_start_over`: it clears every `guided_` key, keeps the path, returns to step 1 and, on the card, puts back the seasonal sample's sender.

Commands:
- `sdlc_stage.py verify ... --phase 4 --full`: **PASSED** (exit 0); the whole suite (141 passed) and every phase's Verify block passed.
- Manual run of the app (Streamlit 1.68.0, Playwright, 1280×900):
  - `?from=Ann&to=Ben&message=Hello%20there` opens Write a card at Words, with "Ann" in From.
  - `?tab=create` and `?_tab=1` open Write a card, `?_tab=2` opens Scan, and `?from=Z` opens Write a card.
  - The tabs are Write a card, Scan QR Code, Examples, Marketing Funnel and About.
  - "Use a video link" with a YouTube link shows "Valid YouTube URL".
  - The funnel shows the stepper (Content … Get QR), no progress bar, and a disabled "Next: Offer" until the landing URL is filled in.

Deviations:
- `get_seasonal_demo()` returns a `DemoGreeting`, so `_start_over` uses `.from_name`, not `["from"]`.
- `_start_over` also keeps `guided_prefilled` when it was set, so Start over after a shared link does not apply the link again and jump back to Words. `test_start_over_after_a_shared_link_does_not_prefill_again` covers this.
- Start over on the funnel now stays on the funnel (the plan restores the path). Before, it fell back to the card. `test_back_next_and_start_over_clear_guided_funnel_keys` now checks that the funnel fields equal a fresh funnel's defaults, instead of being absent, because the funnel re-seeds them.
- Seen, not changed: the funnel's missing-fields warning names raw field keys ("landing_url"), and the page title says "Write a card" on the funnel path too.
