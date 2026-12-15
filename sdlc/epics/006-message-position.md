# Message Position: status

Design: [`docs/message-position.md`](../../docs/message-position.md) · Base branch: `main` · State: in progress

| Piece | Feature | Issue | Pull request | Status |
| :-- | :-- | :-- | :-- | :-- |
| 1: Words clear of the picture | | | | planned |
| 2: Move the message | | | | planned |

Status is one of: `planned`, `building` (the run has started), `in review` (the
pipeline's pull request is open), `merged`.

## Next

Start piece 1 once the design pull request is merged (the user asked Claude to
merge when green).

## Deviations and follow-ups

- Known before building: the letter frame stays 600px tall (`components.html`
  can't size itself to its content), so a phone still shows space under a
  portrait letter.
