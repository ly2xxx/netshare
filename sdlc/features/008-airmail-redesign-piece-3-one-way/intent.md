<!-- sdlc stage=intent model=deepseek-v4.1-flash:cloud from=idea,docs/airmail-redesign.md#rules-for-every-piece,docs/airmail-redesign.md#facts-the-plan-must-not-guess,docs/airmail-redesign.md#done,docs/airmail-redesign.md#piece-3@2058d0c -->
# Intent: One way to write a card

**Owner:** @ly2xxx · **Status:** proposed (approving the review gate approves it)

## Problem
Visitors can currently write a card through two paths, the Create Greeting tab and the guided Write a card flow, so the experience is split and the redesign still depends on the older path. Old links may point at the retiring tab, and features that only lived there—video-link or private backgrounds and printing the label on all four sides—need to remain reachable. Maintaining both paths costs clarity and test effort.

## Outcome
The Create Greeting tab is retired; the four-step Write a card flow becomes the one way to write a card, while `?tab=create` and legacy numeric links still land in the right place (`?_tab=1` on Write a card, `?_tab=2` on Scan). Look supports video links and preserves linked video or private backgrounds; Send supports printing the label on all four sides. Links can prefill the flow once and open Words, with rejected backgrounds warned about. The guided funnel uses the same stepper and navigation row as the greeting flow, without the old progress bar or “Step n of 4” caption. The old Create tab module and its unreferenced helpers are removed, the theme step’s unused emoji parameter is dropped, and Start over restores the seasonal sample in the from field.

## Done when
- The Create Greeting tab and its now-unused helpers are gone; `?tab=create` and `?_tab=1` open Write a card, and `?_tab=2` still opens Scan.
- A link carrying `from`, `to`, `message`, `theme`, or `background` prefills the Write a card fields once and opens Words; an unknown background produces a warning, a private `keep/` background is kept, and `url` is appended to the message.
- Look offers “Use a video link”; only a valid URL is used, a valid URL survives a visit to Look, and linked video/private backgrounds are not overwritten by the background selectbox unless the person changes it.
- Send offers “Print the label on all four sides” and the choice reaches QR generation.
- The guided funnel uses the same stepper and navigation row, shows no progress bar or “Step n of 4” caption, and keeps Next disabled while the funnel step’s required fields are missing.
- The existing tests still pass.

## Not in scope
The Marketing Funnel tab’s own form, the funnel recipient view (`render_funnel_view`), Batch, Examples, About, NetShare (`netshare/`), QR encoding (`greeting_formats.py`), and the animated QR.

## Open questions
None.

## Design
Written from these approved sections, which the spec and plan stages read word for word:
- `docs/airmail-redesign.md#rules-for-every-piece`
- `docs/airmail-redesign.md#facts-the-plan-must-not-guess`
- `docs/airmail-redesign.md#done`
- `docs/airmail-redesign.md#piece-3`

