# Message Position: status

Design: [`docs/message-position.md`](../../docs/message-position.md) · Base branch: `main` · State: in progress

| Piece | Feature | Issue | Pull request | Status |
| :-- | :-- | :-- | :-- | :-- |
| 1: Words clear of the picture | `013-message-position-piece-1-words-clear` | #98 | #101 | merged |
| 2: Move the message | | | | planned |

Status is one of: `planned`, `building` (the run has started), `in review` (the
pipeline's pull request is open), `merged`.

## Next

Start piece 2 (design #97 and piece 1 #101 are merged; Claude merges when green).

## Deviations and follow-ups

- Known before building: the letter frame stays 600px tall (`components.html`
  can't size itself to its content), so a phone still shows space under a
  portrait letter.
- Piece 1: the plan's `.letter-body { z-index: 2 }` would lose to the existing
  more specific rule, so it is written as `.letter-container.with-background
  .letter-body`. The plan's footer-order test contradicted its layout; the test
  checks message, bottom spacer, footer. Review concerns (advisory): the
  no-background test doesn't assert markdown is non-empty; the aspect-ratio
  test searches the whole `srcdoc`; no test pins `min-height: 400px` or the
  600px frame.
