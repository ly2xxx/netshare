<!-- sdlc stage=intent model=deepseek-v4.1-flash:cloud from=idea,docs/dear-and-no-theme.md#rules-for-every-piece,docs/dear-and-no-theme.md#facts-the-plan-must-not-guess,docs/dear-and-no-theme.md#piece-1@ab381a9 -->
# Intent: Dear Letter Piece 1: Dear and Sign-off

**Owner:** @ly2xxx · **Status:** proposed (approving the review gate approves it)

## Problem
Recipients currently see a formal To/From header instead of the opening and closing of a personal letter, so the greeting feels more like a form than correspondence. The message-position help also references To and From, which this change removes. Senders get a less personal card, and recipients get less clear, less letter-like presentation.

## Outcome
Greeting letters open with a localized “Dear {recipient},” line when a recipient name is present and close with the sender’s name right-aligned when present. The greeting and sign-off move with the message, so the letter reads as one coherent note and the position control matches what people see. The old To/From header is removed from both background and plain letters, while the existing stationery, colours, fonts and safety behavior remain. This most likely belongs in `streamlit/qr/display.py`, through the shared `display_greeting_letter` path.

## Done when
- A background letter with recipient “Andreas” and sender “Linda” shows “Dear Andreas,” above the message and “Linda” right-aligned below it, with no To, From or header block, and the order is top spacer, greeting, body, sign-off, bottom spacer.
- Right alignment applies to the greeting line, and a name such as `<b>A</b>` appears escaped.
- An empty recipient or sender omits that greeting or sign-off line.
- A plain letter shows “Dear Andreas,” before the body and “Linda” after it, with no “To:” line.
- In Chinese, `display.dear` with the name “李” gives `亲爱的李：`, and the position help reads “0 puts the letter at the top. 100 puts it just above the date.” / “0 在最上方，100 在日期上方。”
- The existing tests still pass.

## Not in scope
Theme and “no theme” behavior from piece 2; `card_html`; `stamp_html`; the stamp image; the Marketing Funnel; Batch; `qr/generator.py`; `greeting_formats.py`; Examples’ list of themes; removing the now-unused `.letter-header` CSS rules; new colours or fonts.

## Open questions
None.

## Design
Written from these approved sections, which the spec and plan stages read word for word:
- `docs/dear-and-no-theme.md#rules-for-every-piece`
- `docs/dear-and-no-theme.md#facts-the-plan-must-not-guess`
- `docs/dear-and-no-theme.md#piece-1`

