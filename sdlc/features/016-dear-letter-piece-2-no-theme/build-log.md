# Build log: 016-dear-letter-piece-2-no-theme

## Phase 1: No theme default and Occasion tile

- Files changed: `streamlit/tabs/guided_greeting.py` (`guided_g_theme` defaults to `general`; Occasion step draws `general` first with its own label and help), `streamlit/translations.json` (`guided.theme.none`, `guided.theme.none_help` in en/zh), `streamlit/tests/test_guided_greeting.py` (theme tile test rewritten as `test_theme_buttons_start_with_no_theme_selected`; `test_no_theme_translations_in_english_and_chinese` added).
- Verify: `python -m pytest streamlit/tests/test_guided_greeting.py -v`: 35 passed; whole suite 228 passed. Phase check: exit 0. Phase PR #116 merged.
- Deviations:
  - The plan wrote the other tiles' help as `theme=_(_theme_name_key(theme))` while saying "keep the existing label/help exactly as today". Today's code passes `theme=theme.replace("_", " ").title()`, and `test_theme_help_uses_translated_theme_text` pins it ("Fireworks"), so that form is kept.
  - The plan's test reads `.type` on buttons; AppTest exposes it as `.proto.type`, as the existing tests use. The ten other labels are checked against `translations.json` (the existing test had no literals).

## Phase 2: No theme regression tests

- Files changed: `streamlit/tests/test_no_theme.py` (new, 5 tests).
- Verify: `python -m pytest streamlit/tests/test_no_theme.py -v`: 5 passed; whole suite 233 passed. Phase check: exit 0.
- Deviations:
  - The plan's Send-step test uses `_open_generate_step()` from `test_guided_greeting.py` and then expects theme `general`, but that helper sets `guided_g_theme = "fireworks"`. The test opens the greeting with `_open_greeting()` (which now defaults to `general`), fills the fields and goes to Send itself; it asserts the stamp shows ✉️ and the shown URL has `th=general`.
- Checked by hand: the real app in Chromium: the Occasion step shows "✉️ No theme" first and selected; a card with `seeberger.jpg` and no theme sent as `th=general`, and on a Pixel 7 the letter showed "Dear Mike," … "Sarah" with no theme icon.
