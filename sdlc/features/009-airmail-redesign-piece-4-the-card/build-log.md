# Build log: 009-airmail-redesign-piece-4-the-card

## Phase 1: Recipient Stationery Card

Status: passed. Files changed: `streamlit/tabs/view_page.py`, `streamlit/config.py`, `streamlit/translations.json`, `streamlit/tests/test_view_page_card.py` (new).

The greeting branch of `view_page.render()` now shows one `card_html` card, built from the values as decoded from the link (`card_html` escapes them, once), with the theme emoji. Below it is a tertiary "Write your own card" button (`view_write_own_card`) that clears the query and reruns. The twelve `get_greeting_html_style_N` functions, `get_random_greeting_style`, `import random`, the inline `<style>` block with its literal colours, the separate "— From" line, the divider and the old create prompt are gone. `render_funnel_view` is unchanged. `.qg-card` in `CSS_STYLES` is now `max-width: 36rem` with `margin-left/right: auto`.

Commands:
- `sdlc_stage.py verify ... --phase 1`: **PASSED** (exit 0). Whole suite (`python -m pytest -q`): 145 passed.

Deviations:
- A greeting link's parameters are `f`, `t`, `m` and `th` (`decode_greeting_from_url`), not `from`/`to`/`message`/`theme`, so the tests use those.
- `components` has no `THEME_ICONS`. The view uses `config.THEME_ICONS`, as before, with "✉️" when the theme has no icon (`general` maps to `None`), as the guided preview does. The test checks a snowflake card, and that a general card has "✉️" and no "None".
- The click test also checks that the button is tertiary, and that `m` is cleared as well as `f`.

## Phase 2: Stationery Letter CSS

Status: passed. Files changed: `streamlit/config.py`, `streamlit/qr/display.py`, `streamlit/tests/test_letter_stationery_style.py` (new).

`.letter-container` in `CSS_STYLES` is now paper with an airmail-stripe edge (`border-image: repeating-linear-gradient(...)` over postbox, paper and airmail), 36rem wide and centred, in Atkinson Hyperlegible Next, with the names (`.letter-to`, `.letter-from`) in Bricolage Grotesque. A `.letter-container.with-background` rule (dark background colour, paper text) is new here. The background path's inline `<style>` (inside `components.html`'s frame) gets the same look in literal palette colours. It adds six `@font-face` rules that load the bundled fonts from `app/static/fonts/...`, and `.with-background` gets `background-color: rgba(0, 0, 0, 0.65)`. The `::before` overlay and the white text with shadows are kept. The markup and the `components.html(...)` call are unchanged.

Commands:
- `sdlc_stage.py verify ... --phase 2`: **PASSED** (exit 0); Verify block: 6 passed. Whole suite: 148 passed.

Deviations:
- The plan's test expects "Dear B," in the no-background letter, but the same plan says to keep the markup, which reads "To: B" / "From: A". The test checks the `letter-container` markup holds the names and message and carries no inline style.
- The plan names `.letter-container .greeting-from`, a class the letter doesn't use. The names' font goes on the letter's own `.letter-to` and `.letter-from` instead. The heading font is therefore checked on that rule, not inside the `.letter-container` block.
- `CSS_STYLES` had no `.letter-container.with-background` rule to keep (the overlay lived only in the frame's inline style), so one was added. The no-background path never uses that class.
- `.with-background` sets `background-color` rather than the `background` shorthand. The shorthand would reset the `background-image` that carries an image background.
- `border-radius` is dropped from the letter, because browsers ignore it with `border-image`.

## Phase 3: Scan Tab Title

Status: passed. Files changed: `streamlit/tabs/scan_tab.py`, `streamlit/tests/test_scan_tab_title.py` (new).

`scan_tab.render()` opens with `st.title(_("scan_tab.header"))` instead of the `main-header` markdown block. The rest of the tab, including the `display_greeting_letter(greeting)` result, now stationery after phase 2, is unchanged.

Commands:
- `sdlc_stage.py verify ... --phase 3`: **PASSED** (exit 0); Verify block: 3 passed. Whole suite: 151 passed.

Deviations: the AppTest uses a 30-second timeout instead of 5, like the other AppTests, so a slow CI runner doesn't fail it.
