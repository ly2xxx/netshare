# Build log: 019-text-style-piece-3-size-and

Before phase 1, a bug outside the plan: `tests/test_guided_message_position.py`
(frozen in phase 3) found the Send step's position controls by index and
counted them (`len(at.slider) == 1`, `at.get("button_group")[0]`), which the
new controls on every Send step would break. Fixed on main in #134: the test
finds the controls by widget key, with the same assertions. Main was merged
into `feature/019-text-style-piece-3-size-and`.

## Phase 1: Link text-style round-trip

Files changed: `streamlit/greeting_formats.py`, `streamlit/tabs/components.py`,
`streamlit/tests/test_text_style_link.py` (new).

Verify: `python -m pytest streamlit/tests/test_text_style_link.py -v`: 14 passed. Phase check passed (PR #135).

Deviations: none. The invalid-value checks also cover `text_size=True`,
`text_font="clean"`, `ws=-120` and `wb=0`; the import check rejects any
`qr` import from `greeting_formats.py`.

## Phase 2: Translation labels

Files changed: `streamlit/translations.json`, `streamlit/tests/test_text_style_translations.py` (new).

Verify: `python -m pytest streamlit/tests/test_text_style_translations.py -v`: 1 passed. Phase check passed (PR #136).

Deviations: none. The keys are flat dotted keys, placed after
`guided.flow.position.align_right` in `en` and `zh`.

## Phase 3: Send-step text-style controls

Files changed: `streamlit/tabs/guided_greeting.py`, `streamlit/tests/test_guided_text_style.py` (new).

Verify: `python -m pytest streamlit/tests/test_guided_text_style.py -v`: 6 passed. `sdlc_stage.py verify --phase 3 --full`: PASSED, whole suite 306 passed. Phase check passed (PR #137).

Deviations:
- The letter-markup checks look at the letter's opening tag
  (`<div class="letter-container ...>`), not the whole markup: a background
  letter's stylesheet always names `var(--letter-scale, 1)` and the other
  variables, so "no `--letter-` in the markup" can't hold there.
- The non-default and default URL/markup tests run with and without a
  background (the plan names one setup).
- Checked in Chromium on the running app: a plain card at 120%, Handwritten,
  Bold draws Caveat 700 at 21.12px (Dear/sign-off) and 24px (message); a
  background card at 140%, Classic, Italic gives `ws=140&wf=c&wi=1`, and the
  link opened on a Pixel 7 draws Lora italic. Defaults compute as before
  (Bricolage 600 17.6px, Atkinson 400 20px).
