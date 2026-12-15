# Examples Refresh: status

Design: [`docs/examples-refresh.md`](../../docs/examples-refresh.md) · Base branch: `main` · State: complete

| Piece | Feature | Issue | Pull request | Status |
| :-- | :-- | :-- | :-- | :-- |
| 1: Examples you can see and scan | `010-examples-refresh-piece-1-examples-you` | #76 | #79 | merged |

Status is one of: `planned`, `building` (the run has started), `in review` (the
pipeline's pull request is open), `merged`.

## Next

Nothing: the only piece is merged.
- Merging: the user had Claude merge the pull requests once their checks were green.
- On main after #79, the suite passes (169 tests).
- Closing check in the app (Streamlit 1.68.0, Playwright):
  - The Christmas example opens to its letter on `Christmas-Animation1.gif`, beside the stamp.
  - The download saves as `example-christmas.png`.
  - Uploading that file in Scan QR Code shows the same letter with its background.

## Deviations and follow-ups

- Piece 1, deviations from the plan:
  - Test: the plan's `json.loads(..., encoding=...)` raises a TypeError on Python 3.13, so the file is read with `Path.read_text(encoding="utf-8")`.
  - Code: the plan's `_, png = build_greeting_qr(...)[:2]` would have rebound `_` (`get_text`), so the code uses `_url, png, _stats`.
- Piece 1, review concerns (advisory, not acted on):
  - The render tests open only Christmas, so the `visible_message` branch is covered by the round-trip data test, not through `render()`.
  - The banned-token test is a plain substring scan of the source.
- Not checked here:
  - The marketing example's YouTube background, because YouTube is blocked in this sandbox.
  - A phone-width look at the Examples tab.
