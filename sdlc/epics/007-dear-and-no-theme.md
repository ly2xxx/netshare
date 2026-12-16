# Dear Letter and No Theme: status

Design: [`docs/dear-and-no-theme.md`](../../docs/dear-and-no-theme.md) · Base branch: `main` · State: complete

| Piece | Feature | Issue | Pull request | Status |
| :-- | :-- | :-- | :-- | :-- |
| 1: Dear and sign-off | `015-dear-letter-piece-1-dear-and` | #110 | #113 | merged |
| 2: No theme | `016-dear-letter-piece-2-no-theme` | #115 | #118 | merged |

Status is one of: `planned`, `building` (the run has started), `in review` (the
pipeline's pull request is open), `merged`.

## Next

None: the epic is complete. Main passes 233 tests.

## Deviations and follow-ups

- Piece 1: the plan's order checks used the `❄️` character, but the theme
  icon is a PNG `<img class="letter-watermark">`; the tests check against
  that class. Review: meets the spec, no concerns.
- Piece 2: the plan's help for the other tiles used the translated name, but
  today's code (pinned by `test_theme_help_uses_translated_theme_text`) uses
  the title-cased theme name, which is kept. Its Send-step test reused a helper
  that sets `fireworks`, so the test goes to Send itself. Review concerns
  (advisory): `test_no_theme.py` imports a helper from `test_guided_greeting.py`
  and patches `st.columns` inside its script; `_say` is duplicated.
- Checked in a browser: "✉️ No theme" first and selected on the Occasion step;
  a no-theme card with `seeberger.jpg` opened on a Pixel 7 shows "Dear Mike," …
  "Sarah" with no theme icon.
