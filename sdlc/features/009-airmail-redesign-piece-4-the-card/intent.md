<!-- sdlc stage=intent model=deepseek-v4.1-flash:cloud from=idea,docs/airmail-redesign.md#rules-for-every-piece,docs/airmail-redesign.md#facts-the-plan-must-not-guess,docs/airmail-redesign.md#done,docs/airmail-redesign.md#piece-4@5f8bab8 -->
# Intent: Airmail piece 4: the recipient card

**Owner:** @ly2xxx · **Status:** proposed (approving the review gate approves it)

## Problem
People who scan a shared greeting expect to see the card they were promised in the airmail look. Today the recipient view picks one of twelve random styles, and the letter and Scan result can look unlike the stationery. A sender can also send a card whose background was rejected or private and see only “No background”, so neither side can tell what was actually sent.

## Outcome
A scanned greeting opens as one centered stationery card with its theme emoji and a quiet “Write your own card” button below it. The letter and Scan result use the same stationery paper, airmail-stripe edge and app fonts, while backgrounds keep the dark contrast overlay. Senders no longer send a rejected http(s) background without saying so, and Look names a private linked background instead of only showing “No background”.

## Done when
- A greeting view from a shared link shows exactly one centered `qg-card` (max width 36rem) with the theme emoji and a quiet “Write your own card” button below it; no `get_greeting_html_style` functions remain.
- The card shows “Dear” when `to` is present, and `m="<i>X</i>"` shows `&lt;i&gt;X` once, not `&amp;lt;`; the existing escaping tests still pass.
- `.letter-container`, in both `config.CSS_STYLES` and the inline CSS of `display_greeting_letter`, is stationery (paper, airmail-stripe edge, app fonts) and keeps the dark contrast overlay for backgrounds.
- The Scan tab uses `st.title` instead of the `main-header` block, and a decoded greeting is shown with the stationery letter.
- When `guided_g_background` is an http(s) value that `check_background_url` rejects, Send builds with `background=""` and says no background was used; Send with an invalid link background passes `background=""`; Look shows a caption naming a private linked background instead of only “No background”.
- The existing tests still pass.

## Not in scope
- The Marketing Funnel tab’s own form, the funnel recipient view (`render_funnel_view`), Batch, Examples, About, NetShare (`netshare/`), QR encoding (`greeting_formats.py`), and the animated QR.
- Redesigning the guided card-building steps, other tabs, or QR generation beyond the invalid-background fallback and private-background caption described here.

## Open questions
None.

## Design
Written from these approved sections, which the spec and plan stages read word for word:
- `docs/airmail-redesign.md#rules-for-every-piece`
- `docs/airmail-redesign.md#facts-the-plan-must-not-guess`
- `docs/airmail-redesign.md#done`
- `docs/airmail-redesign.md#piece-4`

