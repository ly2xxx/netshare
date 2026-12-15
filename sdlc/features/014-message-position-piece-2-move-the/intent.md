<!-- sdlc stage=intent model=deepseek-v4.1-flash:cloud from=idea,docs/message-position.md#rules-for-every-piece,docs/message-position.md#facts-the-plan-must-not-guess,docs/message-position.md#done,docs/message-position.md#piece-2@7d2bc96 -->
# Intent: Message Position Piece 2 — Move the message

**Owner:** @ly2xxx · **Status:** proposed (approving the review gate approves it)

## Problem
Senders who choose a background letter cannot control where its message sits, so the words can cover the picture’s subject or be hard to read. They have no way to correct that before sharing, and the recipient sees the same fixed placement. The cost is a less personal, less legible card even when the sender has chosen a good background.

## Outcome
On the Send step, a sender with a background can move the message from just under To and From down to just above the date, and line it up left, centre or right; the letter updates as they do. The position and alignment travel in the greeting link only when they differ from today’s default, so the recipient sees the same placement while default and old links keep today’s look. The QR builder carries those values into the link, and the new controls and labels are translated in English and Chinese.

## Done when
- On the Send step with a background, a sender can set the message position from 0 to 100 and align it left, centre or right; the letter preview and the generated URL reflect both choices, and with no background neither control is drawn and the defaults are used.
- A link keeps non-default `text_y` and `text_align` through encode and decode; default values add neither `wy` nor `wa`; `wy=500` decodes to 100; `wy=abc`, `wa=z`, and a link without them leave position and alignment unset; old links decode as today.
- `build_greeting_qr(..., text_y=35, text_align="right")` returns a URL containing `wy=35` and `wa=r`.
- An `AppTest` of the Send step with a background finds the slider and segmented control; setting 60 and right gives `wy=60` and `wa=r` in the shown URL and `flex-grow: 60` and `text-align: right` in the letter’s `srcdoc`; with no background neither control is present.
- The new `guided.flow.position.*` strings exist in `streamlit/translations.json` in `en` and `zh`, and no screen adds a colour literal.
- The existing tests still pass.

## Not in scope
- Changing a letter with no background, the plain recipient `card_html`, or the airmail look: same border, overlay, text, shadow, fonts, colours and background files.
- Moving To and From, the date footer or the theme icon; dragging the message with a pointer.
- New background images, the stamp image, the Marketing Funnel, Batch, or `qr/generator.py`.

## Open questions
None.

## Design
Written from these approved sections, which the spec and plan stages read word for word:
- `docs/message-position.md#rules-for-every-piece`
- `docs/message-position.md#facts-the-plan-must-not-guess`
- `docs/message-position.md#done`
- `docs/message-position.md#piece-2`

