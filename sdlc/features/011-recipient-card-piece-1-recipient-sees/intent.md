<!-- sdlc stage=intent model=deepseek-v4.1-flash:cloud from=idea,docs/recipient-and-stamp.md#rules-for-every-piece,docs/recipient-and-stamp.md#facts-the-plan-must-not-guess,docs/recipient-and-stamp.md#piece-1@e9a3055 -->
# Intent: Recipient sees the greeting background

**Owner:** @ly2xxx · **Status:** proposed (approving the review gate approves it)

## Problem
A recipient who opens a greeting card made with a background currently sees only the plain airmail card, so the sender's chosen background disappears at the moment the card is opened. This makes the received card differ from what Send and Scan show, and weakens the sense that the shared link carries the chosen greeting.

## Outcome
A recipient opening a greeting link with a background sees the greeting letter with that background, matching what Send and Scan show. Links without a background still show the existing airmail card. The "Write your own card" action remains available in both cases. This most likely belongs in `streamlit/tabs/view_page.py`.

## Done when
- A greeting link with `f=A&t=B&m=Hello&th=snowflake&bg=Christmas-Animation1.gif` shows one background frame whose content includes `with-background`, `B` and `Hello`, shows no `qg-card`, and still shows the `view_write_own_card` button.
- The same link without `bg` still shows one `qg-card` and no background frame.
- A message containing HTML, such as `m=<i>X</i>`, with a background is shown as escaped text in the background view, with no raw HTML.
- A background that is not a known background or web link, such as `bg=../../etc/passwd`, draws no background and raises no exception.
- `tests/test_view_page_card.py` continues to pass unchanged.
- The existing tests still pass.

## Not in scope
Changes to the stamp, Send or Examples download steps, the Marketing Funnel recipient view, Batch, `greeting_formats.py`, `qr/generator.py`, new background files, or any new visual direction.

## Open questions
None.

## Design
Written from these approved sections, which the spec and plan stages read word for word:
- `docs/recipient-and-stamp.md#rules-for-every-piece`
- `docs/recipient-and-stamp.md#facts-the-plan-must-not-guess`
- `docs/recipient-and-stamp.md#piece-1`

