# Airmail Redesign: status

Design: [`docs/airmail-redesign.md`](../../docs/airmail-redesign.md) · Base branch: `main` · State: complete

Visual reference: [`docs/airmail-redesign/`](../../docs/airmail-redesign/) (prototype and screenshots).

| Piece | Feature | Issue | Pull request | Status |
| :-- | :-- | :-- | :-- | :-- |
| 1: Airmail look and working tab links | `006-airmail-redesign-piece-1-airmail-look` | #46 | #50 | merged |
| 2: Write a card in four named steps | `007-airmail-redesign-piece-2-write-a` | #52, #54 (re-plan) | #59 | merged |
| 3: One way to write a card | `008-airmail-redesign-piece-3-one-way` | #61 | #66 | merged |
| 4: The card your recipient opens | `009-airmail-redesign-piece-4-the-card` | #68 | #73 | merged |

Status is one of: `planned`, `building` (the run has started), `in review` (the
pipeline's pull request is open), `merged`.

Merging: the user asked Claude to merge each pull request once its checks are green.

## Next

Nothing: all four pieces are merged. On main after #73 the suite passes (156
tests), and the closing checks were run in the app (Streamlit 1.68.0,
Playwright, phone width 390 px):
- Tab links: no parameter, `?tab=create`, `?from=Ann&message=Hi` → Write a
  card; `?tab=scan`, `?_tab=2` → Scan; `?tab=examples` → Examples.
- Fonts: both bundled faces load (`document.fonts.check`).
- The four steps reach Send with the stamp and download; the recipient view
  (`?tab=view&...`) shows one airmail card.
- Screenshots: `docs/airmail-redesign/final-send-phone.png`,
  `final-recipient-phone.png`.

Still for a person: look at it on a real phone, and judge the long stack of
theme tiles on narrow screens.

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
- Piece 2: the first plan built the steps in `demo_tab.py`'s dead code with the
  wrong session keys; the design's facts were clarified (#53) and the feature
  re-planned (#54) before any build.
- Piece 2 build: the three `guided.flow` keys used by phases 3 and 4 were added
  in phase 2 (the only phase with `translations.json`); `guided.header` also
  became "✉️ Write a card"; tile labels are the translated names alone (they
  already start with the emoji); the Words step's duplicate warning went.
- Piece 2 review (advisory, "meets with concerns"):
  `render_qr_generation_flow` still builds the QR a second time for its own
  display (it goes with the Create tab in piece 3); an unused `emoji` in
  `_render_theme_step` and a weak Start over assertion (both moved into piece
  3); the review saw a truncated diff.
- Piece 2: the four steps were checked by hand at 1280 and 390 px wide
  (Playwright). On a phone the ten theme tiles stack one per row, which is
  long; a person should judge it.
- Piece 3 build: Start over keeps `guided_prefilled` (otherwise a shared link
  re-applies and jumps back to Words) and, on the funnel, stays on the funnel;
  the URL check keeps the per-site messages instead of two generic ones; Look
  pre-selects the video option for any http(s) value.
- Piece 3 review (advisory, "meets with concerns"): an invalid link-supplied
  video URL still reaches Send, and a private background shows as "No
  background" on Look (both moved into piece 4); the funnel Start over test now
  checks reset-to-defaults; the review saw a truncated diff.
- Piece 3: links (`?tab=create`, `?_tab=1`, `?_tab=2`, `?from=`), the video
  option and the funnel stepper were checked by hand (Playwright). Seen, not
  changed: the funnel warning names raw field keys ("landing_url"), and the
  page title reads "Write a card" on the funnel path.
- Piece 4 build: greeting links use `f`/`t`/`m`/`th` (the plan guessed
  `from`/...); the letter keeps its "To:/From:" markup; `.with-background` sets
  `background-color` (the shorthand would drop the image); private means "in
  `keep/` and not a public gif" (the folders share files); the Look option order
  stays as piece 3 built it.
- Piece 4 review (advisory, "meets with concerns"): the rejected-link test
  mocks `check_background_url` (its real "invalid" status is covered by
  `test_background_url.py`); shared gif names get no private caption (they show
  in the selectbox); the Scan letter check is a source check.
- Follow-ups outside this epic: the Examples and Marketing Funnel tabs still use
  the `main-header` block; the funnel warning shows raw field keys; the page
  title reads "Write a card" on the funnel path; a pre-existing script in
  `i18n` (`detected_locale`) logs a browser error when it tries to set the
  page URL from inside its frame.
