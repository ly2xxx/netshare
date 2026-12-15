# Build log: 014-message-position-piece-2-move-the

## Phase 1: Link position parameters

- Files changed: `streamlit/greeting_formats.py` (`create_holiday_greeting` takes `text_y`/`text_align`; `encode_greeting_to_url` writes `wy`/`wa` only when not the default; `_message_position_param` and decoding of `wy`/`wa`), `streamlit/tests/test_message_position_link.py` (new, 10 tests).
- Verify: `python -m pytest streamlit/tests/test_message_position_link.py streamlit/tests/test_link_safety.py -v`: 31 passed. Phase check: exit 0. Phase PR #104 merged.
- Deviations: none.

## Phase 2: QR builder pass-through

- Files changed: `streamlit/tabs/components.py` (`build_greeting_qr` takes and forwards `text_y`/`text_align`), `streamlit/tests/test_message_position_builder.py` (new, 2 tests).
- Verify: `python -m pytest streamlit/tests/test_message_position_builder.py streamlit/tests/test_greeting_qr_builder.py -v`: 3 passed. Phase check: exit 0. Phase PR #105 merged.
- Deviations: none.

## Phase 3: Send-step controls and labels

- Files changed: `streamlit/tabs/guided_greeting.py` (defaults in `_init_fields`; slider and segmented control in `_render_generate_step` when there is a background), `streamlit/translations.json` (six `guided.flow.position.*` keys in `en` and `zh`), `streamlit/tests/test_guided_message_position.py` (new, 4 tests).
- Verify: the plan's Verify command: all passed; whole suite `python -m pytest -q`: 218 passed. Phase check: exit 0.
- Deviations:
  - The plan passes `text_y`/`text_align` to `build_greeting_qr` and the letter's dict every time. The frozen `test_guided_greeting.py` pins the exact keyword arguments and the exact letter keys for a card without a background, so they are passed only when there is a background (`**position`). Without a background the defaults apply exactly as the spec says, and the URL and letter are as before.
- Checked by hand: the real app in Chromium. Write a card with `seeberger.jpg`; the Send step shows the slider and Left/Centre/Right; slider at 100 and Left gave a URL with `wy=100&wa=l` and moved the message to the bottom left of the letter; that link opened on a Pixel 7 showed the message in the same place with the logo clear.
