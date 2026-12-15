# Build log: 013-message-position-piece-1-words-clear

## Phase 1: Helper functions for image size and letter position

- Files changed: `streamlit/qr/display.py` (added `_image_size`, `letter_position`; `Optional`, `Tuple` imports), `streamlit/tests/test_letter_position.py` (new, 5 tests).
- Verify: `python -m pytest streamlit/tests/test_letter_position.py -v`: 5 passed. Phase check (`sdlc_stage.py verify --phase 1`): exit 0. Phase PR #99 merged.
- Deviations: none.

## Phase 2: Background letter flex layout, compact message, and CSS

- Files changed: `streamlit/qr/display.py` (background branch only: picture aspect ratio for local images, flex column, spacers, compact body, CSS), `streamlit/tests/test_letter_position.py` (9 render tests).
- Verify: `python -m pytest streamlit/tests -v`: 202 passed. Phase check (`sdlc_stage.py verify --phase 2`): exit 0. Phase PR #100 merged.
- Deviations:
  - The plan's CSS `.letter-body { margin-bottom: 0; z-index: 2; }` would lose to the existing, more specific `.letter-container.with-background .letter-body { z-index: 1 }`, leaving the theme icon over the message. Written as `.letter-container.with-background .letter-body { ... }` so it takes effect; the test's regex matches either form.
  - The plan's `test_background_letter_css_layering_and_footer` asked for the bottom spacer to come before the message, which contradicts its own layout (top spacer, message, bottom spacer, footer). The test asserts message < bottom spacer < footer.
  - The theme icon's markup now follows the footer instead of preceding it (the plan's order); both are positioned, so nothing moves on screen.
- Checked by hand: Chromium render of the built HTML with `seeberger.jpg`. At 340px wide the box is 340×453 and the message spans 107–180px at position 0 and 327–400px at 100; in a 600px frame the box is 420×560 and the message spans 119–215px. The logo is clear in all.
