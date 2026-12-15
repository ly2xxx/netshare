# Message Position: status

Design: [`docs/message-position.md`](../../docs/message-position.md) · Base branch: `main` · State: complete

| Piece | Feature | Issue | Pull request | Status |
| :-- | :-- | :-- | :-- | :-- |
| 1: Words clear of the picture | `013-message-position-piece-1-words-clear` | #98 | #101 | merged |
| 2: Move the message | `014-message-position-piece-2-move-the` | #103 | #107 | merged |

Status is one of: `planned`, `building` (the run has started), `in review` (the
pipeline's pull request is open), `merged`.

## Next

None: the epic is complete. Main passes 218 tests.

## Deviations and follow-ups

- Known before building: the letter frame stays 600px tall (`components.html`
  can't size itself to its content), so a phone still shows space under a
  portrait letter.
- Piece 1: the plan's `.letter-body { z-index: 2 }` would lose to the existing
  more specific rule, so it is written as `.letter-container.with-background
  .letter-body`. The plan's footer-order test contradicted its layout; the test
  checks message, bottom spacer, footer. Review concerns (advisory): the
  no-background test doesn't assert markdown is non-empty; the aspect-ratio
  test searches the whole `srcdoc`; no test pins `min-height: 400px` or the
  600px frame.
- Piece 2: the plan passed `text_y`/`text_align` on every Send; frozen
  `test_guided_greeting.py` pins the exact arguments for a card without a
  background, so they are passed only with a background. Review concerns
  (advisory): the controls read their start value from `guided_g_text_*`,
  so a reset elsewhere wouldn't show (as for the other Send fields); `wa=c`
  has no test.
- Checked in a browser: Send step slider and alignment move the letter; the
  link (`wy=100&wa=l`) opened on a Pixel 7 shows the message in the same place.
