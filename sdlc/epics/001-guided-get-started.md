# Guided Get Started: status

Design: [`docs/guided-get-started.md`](../../docs/guided-get-started.md) · Base branch: `main` · State: in progress

| Piece | Feature | Issue | Pull request | Status |
| :-- | :-- | :-- | :-- | :-- |
| 1: Get Started tab with the guided greeting | `001-guided-get-started-piece-1-get` | #14 | #19 | merged |
| 2: Guided marketing funnel | | | | planned |

Status is one of: `planned`, `building` (the run has started), `in review` (the
pipeline's pull request is open), `merged`.

## Next

Start piece 2 once this record update is on `main`.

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
  box keeps stripped tags, and the theme tooltip isn't translated. All three are fixed in
  piece 2 (design updated).
- Follow-up outside this epic: the Create Greeting tab's preview and the Marketing Funnel
  tab's result preview interpolate visitor text into `unsafe_allow_html` markdown without
  escaping, the same pattern as the piece 1 finding.
