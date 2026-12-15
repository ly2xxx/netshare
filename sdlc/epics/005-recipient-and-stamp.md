# Recipient Card and Stamp: status

Design: [`docs/recipient-and-stamp.md`](../../docs/recipient-and-stamp.md) · Base branch: `main` · State: complete

| Piece | Feature | Issue | Pull request | Status |
| :-- | :-- | :-- | :-- | :-- |
| 1: The recipient sees the background | `011-recipient-card-piece-1-recipient-sees` | #84 | #86 | merged |
| 2: Download the stamp | `012-recipient-card-piece-2-download-the` | #88, #90 (re-plan) | #94 | merged |

Status is one of: `planned`, `building` (the run has started), `in review` (the
pipeline's pull request is open), `merged`.

Merging: the user asked Claude to merge every pull request (the design included)
once its checks are green, because they are away.

## Next

Nothing: both pieces are merged. On main after #94, the suite passes (188 tests).
- Closing checks in the app (Streamlit 1.68.0, Playwright):
  - On a Pixel 7, a link with `bg=seeberger.jpg` shows the letter with its background on the recipient page.
  - Examples → Christmas → "Download stamp" saves `example-christmas-stamp.png`. Uploading that file in Scan QR Code shows the letter with its background.

## Deviations and follow-ups

- Piece 1: no deviations.
  - Review concerns (advisory): a test checks the button's English label, and the `"B"` check in the srcdoc can pass by chance.
  - Follow-up: the letter frame is a fixed 600px, so a short letter leaves a gap above "Write your own card" on a phone.
- Piece 2: re-planned (#90) after the design gave the stamp's exact geometry (#89). The first plan's layout left the postmark far from the stamp. #82 was opened by mistake with no changes and is marked as such.
  - Deviations:
    - The label falls back to replacement characters when only Pillow's bitmap font is left and the name is outside Latin-1.
    - AppTest can't read a download button's `file_name` or `mime`, so the tests check the logged file name instead.
    - The translations are read with `read_text`.
  - Review concerns (advisory):
    - The spec says `3u` for the perforation band; the design and the code use `2u`.
    - Only `ValueError` is caught around `stamp_png`.
    - A very long name is not truncated on the stamp.
    - The single-pixel postmark test is weak; the pixel comparison of the code is the real guarantee.
- Not checked here:
  - The Send step's stamp button in a browser (it is covered by AppTest).
  - Chinese names on a host without a CJK font.
