# Text Size and Style: status

Design: [`docs/text-style.md`](../../docs/text-style.md) · Base branch: `main` · State: building

| Piece | Feature | Issue | Pull request | Status |
| :-- | :-- | :-- | :-- | :-- |
| 1: Left by default | `017-text-style-piece-1-left-by` | #121 | #124 | merged |
| 2: Size and style on the letter | | | | planned |
| 3: Size and style controls | | | | planned |

Status is one of: `planned`, `building` (the run has started), `in review` (the
pipeline's pull request is open), `merged`.

## Next

Start piece 2.

## Deviations and follow-ups

- Piece 1: built as planned. Review concern (advisory): the Send step's
  `None` fallback to left has no test (the control is `required=True`, so it
  is likely unreachable).
