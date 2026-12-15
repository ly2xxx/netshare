# Build log: 011-recipient-card-piece-1-recipient-sees

## Phase 1: Recipient background view

- Files changed:
  - `streamlit/tabs/view_page.py`: imports `display_greeting_letter`. The greeting branch now draws the letter when the link has a background, and the card otherwise. The write-your-own button is unchanged.
  - `streamlit/tests/test_view_page_background.py`: new, with 5 tests.
- Verify: `python -m pytest streamlit/tests/test_view_page_background.py streamlit/tests/test_view_page_card.py -v`. Result: 9 passed. The full suite: 174 passed. `test_view_page_card.py` is unchanged.
- Phase PR: #85. Phase check passed.
- Deviation: none.
- Manual check (Streamlit 1.68.0, Playwright, Pixel 7): a link with `bg=seeberger.jpg` shows the letter with its background, and "Write your own card" below it.
  - The letter's frame is a fixed 600px (`display_greeting_letter`), so a short letter leaves a gap above the button. This is left as it is: the frame belongs to `qr/display.py`.
