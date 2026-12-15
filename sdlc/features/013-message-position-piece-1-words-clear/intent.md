<!-- sdlc stage=intent model=deepseek-v4.1-flash:cloud from=idea,docs/message-position.md#rules-for-every-piece,docs/message-position.md#facts-the-plan-must-not-guess,docs/message-position.md#piece-1@6c6e297 -->
# Intent: Message position, piece 1: words clear of the picture

**Owner:** @ly2xxx · **Status:** proposed (approving the review gate approves it)

## Problem
Recipients of greeting cards with a picture background see the message laid across the middle of the picture. On cards with a logo or a face this hides the thing the picture is about and makes the words harder to read. Senders cannot present a clean, picture-first card without giving up the background entirely.

## Outcome
Recipients of background-letter cards see the whole picture, with the message placed clear of it: immediately under To and From and centred by default, moved between top and bottom and aligned left, center or right when stored position values say so. Local image backgrounds keep their own shape and are centred; video and web backgrounds keep the current frame. Letters without a background, the plain recipient card and the existing airmail look stay as they are. This belongs in `streamlit/qr/display.py`, in `display_greeting_letter`'s background branch.

## Done when
- A local picture background such as `seeberger.jpg` keeps its 1752:2336 shape in a centred card; a video or web background has no forced aspect ratio.
- With no stored position, the message sits directly below To and From and is centred; a stored position from 0 to 100 moves it proportionally from top to bottom, and left/center/right aligns it; missing, invalid or out-of-range values fall back safely to top/centre and 0–100.
- A background letter’s message starts with the message itself, with no leading blank line, is drawn above the theme icon, and the date footer follows after the message instead of overlapping it.
- A letter without a background has exactly today’s appearance and behaviour, with no position space or aspect-ratio effects.
- At narrow widths the card keeps readable padding and message sizing, with the existing airmail colours, overlay, shadow and fonts, and no screen adds a colour literal.
- The existing tests still pass.

## Not in scope
- Sender-facing controls for choosing message position or alignment, and pointer dragging; this piece only renders stored or default values.
- Changing the plain `st.markdown` letter branch or the `card_html` recipient card; only background letters change.
- The Marketing Funnel (`render_funnel_view`, `funnel_tab.py`), Batch, `qr/generator.py`, the stamp image, new background files, or a new visual direction.
- Content-aware placement, face detection or logo detection; the approved measured reference and default placement are the target.

## Open questions
- Where do `text_y` and `text_align` come from in this piece? Assumption: there is no new sender control or URL/schema change here; `display_greeting_letter` honours those keys when a caller supplies them and otherwise uses top/centre.
- Do video and web backgrounds get the new layout even though they have no file to measure? Assumption: yes, all background letters get the layout; only local image files get an aspect ratio.
- What counts as “clear of the picture” for an arbitrary photo? Assumption: the approved `seeberger.jpg` reference and default top-centre placement define acceptance; no automatic subject detection is expected.

## Design
Written from these approved sections, which the spec and plan stages read word for word:
- `docs/message-position.md#rules-for-every-piece`
- `docs/message-position.md#facts-the-plan-must-not-guess`
- `docs/message-position.md#piece-1`

