<!-- sdlc stage=intent model=deepseek-v4.1-flash:cloud from=idea,docs/dear-and-no-theme.md#rules-for-every-piece,docs/dear-and-no-theme.md#facts-the-plan-must-not-guess,docs/dear-and-no-theme.md#done,docs/dear-and-no-theme.md#piece-2@7ead33e -->
# Intent: Dear Letter Piece 2 — No Theme

**Owner:** @ly2xxx · **Status:** proposed (approving the review gate approves it)

## Problem
People sending a guided greeting cannot choose to send the plain letter: the Occasion step starts them on a seasonal theme and offers no “No theme” option. Senders who want a neutral card must pick a theme they do not mean, and recipients can see an unwanted theme icon or colour. This makes the guided flow feel incomplete for everyday, non-occasion greetings.

## Outcome
The Occasion step offers “No theme” as the first choice and starts with it selected. “No theme” is the existing `general` theme — no icon in the QR code or on the letter, ✉️ on the stamp, the existing `THEME_COLORS["general"]`, and links still write `th=general`. The other themes keep their current labels, help, order and selection behaviour, and the new labels are translated in English and Chinese.

## Done when
- A fresh guided greeting path starts with `guided_g_theme == "general"`, while from, to and message still come from the seasonal sample.
- The Occasion step lists No theme first, then the other `THEME_ICONS` themes in order, five per row; No theme uses “✉️ No theme” and “Send the card without a theme icon”, and every other tile keeps its existing label and help.
- The guided theme test is renamed to `test_theme_buttons_start_with_no_theme_selected` and asserts that `guided_theme_general` is the first theme button and primary at first, the ten others are secondary with their existing labels, clicking another makes it primary and sets `guided_g_theme`, and choosing Snowflake then No theme sets it back to `general`.
- On the Send step with theme `general`, the stamp shows ✉️ and the generated URL contains `th=general`.
- `guided.theme.none` and `guided.theme.none_help` exist in `en` and `zh` with “✉️ No theme” / “✉️ 无主题” and “Send the card without a theme icon” / “不带主题图标发送贺卡”.
- The existing tests still pass.

## Not in scope
New theme names or new icon/colour definitions; changes to `THEME_ICONS`, `THEME_COLORS`, `qr/generator.py`, `greeting_formats.py`, `card_html`, `stamp_html`, the stamp image, the Marketing Funnel, Batch, or Examples’ list of themes. No change to the seasonal sample’s from/to/message values, the other themes’ labels/help/behaviour, or the letter/recipient layout.

## Open questions
None; the approved design fixes the default, ordering, labels, help text and tests.

## Design
Written from these approved sections, which the spec and plan stages read word for word:
- `docs/dear-and-no-theme.md#rules-for-every-piece`
- `docs/dear-and-no-theme.md#facts-the-plan-must-not-guess`
- `docs/dear-and-no-theme.md#done`
- `docs/dear-and-no-theme.md#piece-2`

