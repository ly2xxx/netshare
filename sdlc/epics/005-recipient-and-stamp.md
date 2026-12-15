# Recipient Card and Stamp: status

Design: [`docs/recipient-and-stamp.md`](../../docs/recipient-and-stamp.md) · Base branch: `main` · State: in progress

| Piece | Feature | Issue | Pull request | Status |
| :-- | :-- | :-- | :-- | :-- |
| 1: The recipient sees the background | `011-recipient-card-piece-1-recipient-sees` | #84 | #86 | merged |
| 2: Download the stamp | | | | planned |

Status is one of: `planned`, `building` (the run has started), `in review` (the
pipeline's pull request is open), `merged`.

Merging: the user asked Claude to merge every pull request (the design included)
once its checks are green, because they are away.

## Next

Start piece 2.

## Deviations and follow-ups

- Piece 1: no deviations.
  - Review concerns (advisory): a test checks the button's English label, and the `"B"` check in the srcdoc can pass by chance.
  - Follow-up: the letter frame is a fixed 600px, so a short letter leaves a gap above "Write your own card" on a phone.
