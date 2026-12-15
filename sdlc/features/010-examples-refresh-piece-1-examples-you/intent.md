<!-- sdlc stage=intent model=deepseek-v4.1-flash:cloud from=idea,docs/examples-refresh.md#rules-for-every-piece,docs/examples-refresh.md#facts-the-plan-must-not-guess,docs/examples-refresh.md#piece-1@fcb1e89 -->
# Intent: Examples Refresh Piece 1: See and Scan

**Owner:** @ly2xxx · **Status:** proposed (approving the review gate approves it)

## Problem
People exploring the Examples tab cannot see the greeting card their QR code opens; they only see details and a QR preview. That makes examples harder to judge and less likely to be downloaded and tried through Scan QR Code.

## Outcome
The Examples tab becomes a scannable gallery: each example opens to its finished letter with its background, beside its QR stamp, a download, and a short tip for trying it through Scan QR Code. Examples stay light by building only while their expander is open, and all new copy is available in English and Chinese. The work belongs in `streamlit/tabs/examples_tab.py`.

## Done when
- The Examples tab shows `examples_tab.header` as a title and the new intro copy, followed by the seven examples in the approved order: christmas, newyear, wedding, farewell, valentine, marketing, mission.
- Each example is an expander; while open, the letter with its background is on the left and its stamp, `Download QR code` button, and one-line Scan QR Code tip are on the right.
- Closed examples build no QR code or letter and show no download button; opening `examples_open_christmas` shows exactly one secondary download button (`examples_download_christmas`) and a `qg-stamp`.
- Each example's downloaded PNG decodes through the Scan QR Code path to that example's from, to, message, theme, and background, and clicking the Christmas download logs `example-christmas.png`.
- New and changed strings exist in both `en` and `zh`, and the Examples tab adds no colour literal or inline style; the page has no `main-header`.
- The existing tests still pass.

## Not in scope
- Other tabs, `greeting_formats.py`, `qr/generator.py`, `qr/display.py`, and `utils/stationery.py`.
- New QR, stamp, or letter code, or changes to the shared functions that provide them.
- The background files themselves, including adding, renaming, or resizing them.
- The examples' existing names and messages.
- Any new visual direction beyond the existing airmail stationery.

## Open questions
None.

## Design
Written from these approved sections, which the spec and plan stages read word for word:
- `docs/examples-refresh.md#rules-for-every-piece`
- `docs/examples-refresh.md#facts-the-plan-must-not-guess`
- `docs/examples-refresh.md#piece-1`

