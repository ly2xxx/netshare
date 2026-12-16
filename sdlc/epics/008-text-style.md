# Text Size and Style: status

Design: [`docs/text-style.md`](../../docs/text-style.md) · Base branch: `main` · State: complete

| Piece | Feature | Issue | Pull request | Status |
| :-- | :-- | :-- | :-- | :-- |
| 1: Left by default | `017-text-style-piece-1-left-by` | #121 | #124 | merged |
| 2: Size and style on the letter | `018-text-style-piece-2-size-and` | #126 | #131 | merged |
| 3: Size and style controls | `019-text-style-piece-3-size-and` | #133 | #138 | merged |

Status is one of: `planned`, `building` (the run has started), `in review` (the
pipeline's pull request is open), `merged`.

## Next

None: the epic is complete. Main passes 306 tests.

## Deviations and follow-ups

- Piece 1: built as planned. Review concern (advisory): the Send step's
  `None` fallback to left has no test (the control is `required=True`, so it
  is likely unreachable).
- Piece 2: `test_theme_config.py` (an earlier epic's test, frozen here) pinned
  six font faces; fixed on main in #129 to match the registered faces to the
  bundled files. The plan's fixture patched only `st.markdown`; background
  letters use `components.html`, so it patches both. Review concerns
  (advisory): the font-face and config tests check presence, not that there
  are no extra entries (the theme config test now covers the config side).
- Piece 3: `test_guided_message_position.py` (frozen) found the position
  controls by index; fixed on main in #134 to find them by key. The default
  markup checks look at the letter's opening tag, since the background
  stylesheet always names the variables. Review concerns (advisory):
  `encode_greeting_to_url` raises `TypeError` for an unhashable `text_font`
  (every caller passes a string); `create_holiday_greeting` stores size and
  font without validating them (the encoder and the letter both validate).
- Checked in a browser: plain card at 120%, Handwritten, Bold draws Caveat
  700; a background card at 140%, Classic, Italic opened from its link on a
  Pixel 7 draws Lora italic; defaults compute as before.
