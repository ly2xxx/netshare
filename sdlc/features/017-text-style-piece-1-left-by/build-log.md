# Build log: 017-text-style-piece-1-left-by

## Phase 1: Core left defaults, display, and links

Files changed: `streamlit/qr/display.py`, `streamlit/greeting_formats.py`,
`streamlit/tabs/components.py`, `streamlit/tests/test_letter_position.py`,
`streamlit/tests/test_letter_dear.py`, `streamlit/tests/test_message_position_link.py`,
`streamlit/tests/test_text_style_left_default.py` (new).

Verify: `python -m pytest streamlit/tests/test_letter_position.py streamlit/tests/test_letter_dear.py streamlit/tests/test_message_position_link.py streamlit/tests/test_text_style_left_default.py -v`: 42 passed. Phase check passed (PR #122).

Deviations: none. The existing link tests that used `left` as the non-default
example now use `center` (`wa=c`) and `right` (`wa=r`), as the plan's update to
that file asks.

## Phase 2: Guided Send step defaults to left

Files changed: `streamlit/tabs/guided_greeting.py`,
`streamlit/tests/test_guided_message_position.py`,
`streamlit/tests/test_guided_left_default.py` (new).

Verify: `python -m pytest streamlit/tests/test_guided_message_position.py streamlit/tests/test_guided_left_default.py -v`: passed (with `test_guided_greeting.py`, 43 passed). Phase check passed (PR #123). Full suite: 246 passed.

Deviations: none. The plan mentions a letter dict passed to
`display_greeting_letter`; the code spreads the same `position` mapping into
both `build_greeting_qr` and the letter dict, so leaving `text_align` out of
`position` for left covers both.
