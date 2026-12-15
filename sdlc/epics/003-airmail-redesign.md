# Airmail Redesign: status

Design: [`docs/airmail-redesign.md`](../../docs/airmail-redesign.md) · Base branch: `main` · State: in progress

Visual reference: [`docs/airmail-redesign/`](../../docs/airmail-redesign/) (prototype and screenshots).

| Piece | Feature | Issue | Pull request | Status |
| :-- | :-- | :-- | :-- | :-- |
| 1: Airmail look and working tab links | `006-airmail-redesign-piece-1-airmail-look` | #46 | #50 | merged |
| 2: Write a card in four named steps | | | | planned |
| 3: One way to write a card | | | | planned |
| 4: The card your recipient opens | | | | planned |

Status is one of: `planned`, `building` (the run has started), `in review` (the
pipeline's pull request is open), `merged`.

Merging: the user asked Claude to merge each pull request once its checks are green.

## Next

Start piece 2.

## Deviations and follow-ups

- Piece 1: besides palette substitution, the existing `.main-header`,
  `.greeting-box`, `.stats-box` and `.letter-container` got smaller radii, a
  border or the stationery shadow (flagged by the review as outside the plan;
  kept, it matches the design's look).
- Piece 1 review, moved into piece 2: a stale legacy `_tab` parameter outranks
  the new `tab` after switching tabs; the colour test needs the approved tag
  (fails in a clone without tags).
- Piece 1: tab switching, deep links and font loading were checked by hand in
  the running app (Playwright); the tests only read `app.py`'s source. A person
  should still look at the new look on a phone.
