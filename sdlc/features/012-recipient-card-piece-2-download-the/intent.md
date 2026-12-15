<!-- sdlc stage=intent model=deepseek-v4.1-flash:cloud from=idea,docs/recipient-and-stamp.md#rules-for-every-piece,docs/recipient-and-stamp.md#facts-the-plan-must-not-guess,docs/recipient-and-stamp.md#done,docs/recipient-and-stamp.md#piece-2@52ebc67 -->
# Intent: Download the Stamp

**Owner:** @ly2xxx · **Status:** proposed (approving the review gate approves it)

## Problem
Senders can already download the raw QR code, but they cannot download the finished stamp image that presents the greeting in the approved airmail form. This leaves the Send step and each open example without a matching download for the stamp the sender sees, and it makes the sender do extra work to keep or pass on a scannable version. The cost is an incomplete download path at the point where the greeting is ready to share.

## Outcome
A sender can download a PNG of the greeting stamp from the Send step and from each open example, and that PNG still scans as the original greeting. The stamp follows the approved airmail stationery and stamp layout, with the same “For <to>” label and non-overlapping postmark, without scaling the QR’s native pixels. The reusable stamp-image generation lives in `streamlit/utils/stamp_image.py` as `stamp_png(qr_png, to_name, date_text) -> bytes`; an unreadable QR image raises `ValueError` and the download is omitted.

## Done when
- `stamp_png` returns a PNG stamp larger than the source QR for real `build_greeting_qr` output, including plain and densest all-sides images; the stamp decodes as Scan does and `parse_greeting` returns the same from, to and theme.
- The stamp uses only `config.PALETTE` and the approved stamp layout: an opaque envelope background, perforated paper stamp, rule border, “For <to>” label, and an ink postmark that does not cover QR modules; the QR keeps its native pixel size and the top-left pixel is `PALETTE["envelope"]`.
- `stamp_png(b"PNG", ...)` raises `ValueError`, and the Send step shows the secondary `guided_download_stamp_btn` under the QR download only when generation succeeds; clicking it logs `qr-greeting-stamp.png`.
- Each open example shows the secondary `examples_download_stamp_{key}` after its QR download only when generation succeeds; clicking it logs `example-{key}-stamp.png`.
- The new translation keys `guided.flow.download_stamp` and `examples_tab.download_stamp` exist in `en` (“Download stamp”) and `zh` (“下载邮票”).
- The existing tests still pass.

## Not in scope
- The Marketing Funnel’s flow and its view (`render_funnel_view`).
- Batch.
- `greeting_formats.py` and `qr/generator.py`.
- New background files.
- Changes to the on-screen stamp’s design or any new visual direction; the downloadable PNG copies the approved stamp layout.

## Open questions
None.

## Design
Written from these approved sections, which the spec and plan stages read word for word:
- `docs/recipient-and-stamp.md#rules-for-every-piece`
- `docs/recipient-and-stamp.md#facts-the-plan-must-not-guess`
- `docs/recipient-and-stamp.md#done`
- `docs/recipient-and-stamp.md#piece-2`

