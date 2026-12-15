# Build log: 009-airmail-redesign-piece-4-the-card

## Phase 1: Recipient Stationery Card

Status: passed. Files changed: `streamlit/tabs/view_page.py`, `streamlit/config.py`, `streamlit/translations.json`, `streamlit/tests/test_view_page_card.py` (new).

The greeting branch of `view_page.render()` now shows one `card_html` card, built from the values as decoded from the link (`card_html` escapes them, once), with the theme emoji. Below it is a tertiary "Write your own card" button (`view_write_own_card`) that clears the query and reruns. The twelve `get_greeting_html_style_N` functions, `get_random_greeting_style`, `import random`, the inline `<style>` block with its literal colours, the separate "— From" line, the divider and the old create prompt are gone. `render_funnel_view` is unchanged. `.qg-card` in `CSS_STYLES` is now `max-width: 36rem` with `margin-left/right: auto`.

Commands:
- `sdlc_stage.py verify ... --phase 1`: **PASSED** (exit 0). Whole suite: passed (see the line below the Verify block in the PR).

Deviations:
- A greeting link's parameters are `f`, `t`, `m` and `th` (`decode_greeting_from_url`), not `from`/`to`/`message`/`theme`, so the tests use those.
- `components` has no `THEME_ICONS`. The view uses `config.THEME_ICONS`, as before, with "✉️" when the theme has no icon (`general` maps to `None`), as the guided preview does. The test checks a snowflake card, and that a general card has "✉️" and no "None".
- The click test also checks that the button is tertiary, and that `m` is cleared as well as `f`.
