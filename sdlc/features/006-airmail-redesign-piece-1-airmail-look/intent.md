<!-- sdlc stage=intent model=deepseek-v4.1-flash:cloud from=idea,docs/airmail-redesign.md#rules-for-every-piece,docs/airmail-redesign.md#facts-the-plan-must-not-guess,docs/airmail-redesign.md#piece-1@24916f6 -->
# Intent: Airmail Look and Working Tab Links

**Owner:** @ly2xxx · **Status:** proposed (approving the review gate approves it)

## Problem
The Streamlit greeting app does not yet use the approved airmail stationery visual system, so its screens look inconsistent with the redesign reference. Tab links such as `?tab=scan` no longer open their tab under Streamlit 1.68, so users following shared or bookmarked links land on the wrong screen. This costs visual coherence and makes tab navigation unreliable.

## Outcome
The Streamlit app presents the approved airmail look using only the palette, bundled fonts, and CSS/theme rules from the redesign design. Tab links reliably open visible tabs, skip hidden tabs, remember the active tab, and preserve the existing tab, widget, and guided-session keys. The tab-selection rules live in `streamlit/utils/navigation.py`, and the app runs on Streamlit 1.68 or newer with static font serving enabled.

## Done when
- The Streamlit app uses the approved airmail look: the eight palette colours, bundled Bricolage Grotesque and Atkinson Hyperlegible Next fonts from `streamlit/static/fonts/`, the airmail stripe/card/stamp/postmark CSS rules, a visible focus outline, and reduced-motion handling, with no new inline colour values.
- The Streamlit theme config has static serving enabled, uses the postbox primary colour and the other approved theme settings, and every font URL points to a bundled file under `streamlit/static/`.
- Tab links work: `?tab=scan` and other visible tab links open their tab according to the approved priority (`_tab`, then `tab`, then remembered, then `demo`), legacy integer indexes are supported, and hidden tabs are skipped.
- The sidebar no longer shows Quick Tips or the Marketing Funnel checkbox; the funnel tab always shows, while language, title, tagline, support, and the Batch checkbox remain.
- The app runs with `streamlit>=1.68`, `app.py` has no `data-baseweb` tab script, and existing tab, guided-session, widget, and button keys keep their names.
- The existing tests still pass.

## Not in scope
The Marketing Funnel tab's own form, the funnel recipient view (`render_funnel_view`), the Batch, Examples, and About tabs, NetShare (`netshare/`), QR encoding (`greeting_formats.py`), the animated QR, and other airmail redesign pieces beyond this shared look and tab-link repair.

## Open questions
None.

## Design
Written from these approved sections, which the spec and plan stages read word for word:
- `docs/airmail-redesign.md#rules-for-every-piece`
- `docs/airmail-redesign.md#facts-the-plan-must-not-guess`
- `docs/airmail-redesign.md#piece-1`

