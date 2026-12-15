<!-- sdlc stage=intent model=deepseek-v4.1-flash:cloud from=idea,docs/airmail-redesign.md#rules-for-every-piece,docs/airmail-redesign.md#facts-the-plan-must-not-guess,docs/airmail-redesign.md#done,docs/airmail-redesign.md#piece-2@6b61134 -->
# Intent: Airmail card-writing flow in four named steps

**Owner:** @ly2xxx · **Status:** proposed (approving the review gate approves it)

## Problem
People opening the first tab want to make and send a QR greeting card. Today they first meet a path chooser and a progress/caption-style demo, so starting a card takes more decisions than it should, and the card being written is not shown beside the form. That makes the first experience slower and less polished than the approved airmail direction, and it hides the finished QR stamp until after a separate generate action.

## Outcome
The first tab in `streamlit/tabs/demo_tab.py` opens directly into a four-step card-writing flow—Occasion, Look, Words, Send—instead of a chooser, with the card preview beside the form and the finished QR presented as a perforated stamp at Send. A tertiary marketing-funnel entry point remains available, and returning to the greeting path is still possible. New stationery HTML helpers live in `streamlit/utils/stationery.py`, and greeting QR construction is shared by the greeting and funnel result flows. The flow follows the approved airmail styling, translated copy, and stable existing keys.

## Done when
- The first tab label is "✉️ Write a card" in `en` and "✉️ 写贺卡" in `zh`; with no `guided_path` the first tab starts the greeting path itself with no chooser, the tertiary `guided_choose_funnel_btn` starts the funnel path, and `guided_choose_greeting_btn` returns from that path. The stepper replaces `st.progress` and the "Step n of 4" caption, with Back on the left, a primary "Next: <step>" on the right, and Start over as a tertiary button below.
- Occasion shows theme tiles with emoji plus translated name, five per row, and the selected tile is primary. Look shows the background selectbox and its preview with the card preview beside them. Words shows the form on the left, the `card_html` preview on the right, and the counter "{count} of 300 characters. Shorter messages make a code that is easier to scan."
- Send generates on arrival without `guided_generate_btn` and shows `stamp_html`, a primary `guided_download_btn` that calls `log_download`, the link in `st.code`, the tip "Test it with your phone camera before you send it", the donation link, and `display_greeting_letter` beside it.
- `streamlit/utils/stationery.py` provides pure, Streamlit-free `stepper_html`, `card_html`, and `stamp_html` that escape every value with `utils.safe_html.escape_text`; `components.build_greeting_qr` is moved out of `render_qr_generation_flow`, which then calls it. Airmail rules hold: only `config.PALETTE` colours with no new inline colour values, `qg-` CSS only in `config.CSS_STYLES`, bundled fonts, the card stripe, the perforated stamp with a postmark that never covers QR modules, no gradients/glow/hover animations outside the stamp, the stepper below 640px showing only the current step's name, reduced-motion support, and all new copy in `en`/`zh` read through `get_text as _` with existing keys preserved, plain sentence-case labels, and no "→" in new labels.
- From piece 1's review, `_remember_tab` also deletes a stale `_tab` query parameter, and `test_screens_add_no_new_inline_colour_values` compares against a fixed allow-list in the test instead of `git show` of a tag. Tests include `test_stationery.py` for structure, escaping, and step classes, plus updated guided greeting and funnel tests for auto-start, the stepper, the unquoted preview, and the auto-generated Send step; pure helpers are unit-tested, screens use `AppTest`, tests never run `app.py`, and use no network or written files.
- The existing tests still pass.

## Not in scope
- The Marketing Funnel tab's own form and the funnel recipient view (`render_funnel_view`).
- Batch, Examples, About, and NetShare (`netshare/`).
- QR encoding (`greeting_formats.py`) and the animated QR.

## Open questions
None.

## Design
Written from these approved sections, which the spec and plan stages read word for word:
- `docs/airmail-redesign.md#rules-for-every-piece`
- `docs/airmail-redesign.md#facts-the-plan-must-not-guess`
- `docs/airmail-redesign.md#done`
- `docs/airmail-redesign.md#piece-2`

