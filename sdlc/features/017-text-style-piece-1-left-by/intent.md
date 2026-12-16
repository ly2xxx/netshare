<!-- sdlc stage=intent model=deepseek-v4.1-flash:cloud from=idea,docs/text-style.md#rules-for-every-piece,docs/text-style.md#facts-the-plan-must-not-guess,docs/text-style.md#piece-1@2bef59d -->
# Intent: Left-align new greeting letters by default

**Owner:** @ly2xxx · **Status:** proposed (approving the review gate approves it)

## Problem
People making a new greeting currently get the letter’s words centered unless they deliberately choose another alignment, so the default does not match the intended left-aligned stationery and costs an extra choice to correct. Recipients of new or old links that carry no alignment value see centered words, making the default inconsistent. This piece makes left the default while preserving explicit center and right choices.

## Outcome
New greeting letters start with their words aligned on the left by default. That default is consistent in letter display, greeting creation, QR building, link encoding/decoding, and the guided Send step. Explicit center and right choices still round-trip through links, while left is the unmarked default.

## Done when
- A background letter with a missing or unknown alignment is left aligned: `letter_position({})` returns `(0, "left")`, and the default letter body has `text-align: left`.
- `create_holiday_greeting` and `build_greeting_qr` default `text_align` to `"left"`, and `create_holiday_greeting` adds `text_align` only when it is not `"left"`.
- A greeting URL encodes center as `wa=c` and right as `wa=r`, and writes no `wa` for left; decoding sets `text_align` only for `wa=c` (`center`) or `wa=r` (`right`), while `wa=l`, a missing `wa`, and other values leave it out.
- The Send step’s alignment control starts on `left`, its local default is `left`, and its default URL has no `wa`.
- The existing letter, dear-letter, message-position-link, and guided-message-position tests are updated for left defaults—including `letter_position({}) == (0, "left")`, `text-align: left`, and the link case `(35, "left", "wy=35", "wa=")`—and new tests cover `wa=c` decoding to `center`, `text_align="center"` encoding `wa=c`, and the Send step’s left default.
- The existing tests still pass.

## Not in scope
- `card_html`, `stamp_html`, the stamp image, the Marketing Funnel, Batch, `qr/generator.py`, and the position slider’s behaviour.
- Other text-style pieces and style controls, including font, colour, weight, and emphasis changes.

## Open questions
None.

## Design
Written from these approved sections, which the spec and plan stages read word for word:
- `docs/text-style.md#rules-for-every-piece`
- `docs/text-style.md#facts-the-plan-must-not-guess`
- `docs/text-style.md#piece-1`

