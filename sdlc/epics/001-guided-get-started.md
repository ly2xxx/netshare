# Guided Get Started: status

Design: [`docs/guided-get-started.md`](../../docs/guided-get-started.md) · Base branch: `main` · State: complete

| Piece | Feature | Issue | Pull request | Status |
| :-- | :-- | :-- | :-- | :-- |
| 1: Get Started tab with the guided greeting | `001-guided-get-started-piece-1-get` | #14 | #19 | merged |
| 2: Guided marketing funnel | `002-guided-get-started-piece-2-guided` | #21 | #25 | merged |

Status is one of: `planned`, `building` (the run has started), `in review` (the
pipeline's pull request is open), `merged`.

## Next

Nothing: the epic is complete. Later epics (Airmail redesign, Security hardening)
changed parts of what it built; see the design document's Done section.

## Deviations and follow-ups

- Setup (design pull request #13): the callers install `streamlit/requirements.txt`
  (`install-command`), and `pytest.ini` limits pytest to `streamlit/tests`, because the
  top-level script files `test_funnel_view.py` and `streamlit/test_fb_url.py` fail
  collection once Streamlit is installed. Three baseline tests keep the suite non-empty.
- Piece 1: AppTest finds images as `at.get("image")`; the Start over test checks the stored
  `guided_*` keys by name (AppTest session state can't be iterated); phase 3's Verify
  `-k "message"` skips `test_missing_fields_warn_and_disable_next`, which passes in the full
  suite; the old demo helper functions stay in `demo_tab.py`, unused.
- Piece 1 review (Ollama, advisory): From/To not escaped in the guided preview, the message
  box kept stripped tags, the theme tooltip wasn't translated. All three fixed in piece 2.
- Piece 2: `theme_options` moved, unchanged, to module level in `funnel_tab.py` (the plan
  imported it, but it was local to `render()`); `demo_tab` passes `missing_funnel_fields` the
  stored `guided_f_*` values (the plan passed `st.session_state`, which would have kept Next
  disabled); AppTest reports selectbox options as labels, so the theme test compares labels.
- Piece 2 review (Ollama, advisory): no end-to-end test of Back/Next clearing a generated QR
  (`test_wizard.py` covers the helpers); the invalid-video warning has no test; the offer step
  doesn't re-check the landing URL (unreachable by normal clicks).
- Piece 2 bug, fixed directly in #26: a phone-capitalised `Https://` landing URL kept Next
  disabled; `is_http_url` now ignores letter case.
- Follow-up still open: `funnel_tab.render_funnel_result` puts headline, offer text, CTA,
  promo code, urgency and brand into its `unsafe_allow_html` preview unescaped. Only the
  person creating the funnel sees it (Security hardening escaped the recipient's view, and
  the Create Greeting tab no longer exists), so it is low risk; `utils.safe_html.escape_text`
  would fix it.
- Closing: on `main` at `a72d4e5`, `python -m pytest -q`: 169 passed (this epic's tests and
  the later epics').

## Closing checklist

- [ ] On the live app, open the first tab ("✉️ Write a card" since the Airmail redesign) and
      walk the marketing funnel path on a phone: type a capitalised `Https://` landing URL,
      confirm Next enables, fill the offer, pick a theme, generate, and download the QR.
- [ ] Scan that funnel QR and check the video, offer and button open correctly.
- [ ] Decide on the open follow-up above (escape the funnel tab's own preview).
