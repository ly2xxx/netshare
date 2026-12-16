# Dear Letter and No Theme: status

Design: [`docs/dear-and-no-theme.md`](../../docs/dear-and-no-theme.md) · Base branch: `main` · State: in progress

| Piece | Feature | Issue | Pull request | Status |
| :-- | :-- | :-- | :-- | :-- |
| 1: Dear and sign-off | `015-dear-letter-piece-1-dear-and` | #110 | #113 | merged |
| 2: No theme | | | | planned |

Status is one of: `planned`, `building` (the run has started), `in review` (the
pipeline's pull request is open), `merged`.

## Next

Start piece 2 (design #109 and piece 1 #113 are merged; Claude merges when green).

## Deviations and follow-ups

- Piece 1: the plan's order checks used the `❄️` character, but the theme
  icon is a PNG `<img class="letter-watermark">`; the tests check against
  that class. Review: meets the spec, no concerns.
