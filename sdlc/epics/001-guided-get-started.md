# Guided Get Started: status

Design: [`docs/guided-get-started.md`](../../docs/guided-get-started.md) · Base branch: `main` · State: in progress

| Piece | Feature | Issue | Pull request | Status |
| :-- | :-- | :-- | :-- | :-- |
| 1: Get Started tab with the guided greeting | | | | planned |
| 2: Guided marketing funnel | | | | planned |

Status is one of: `planned`, `building` (the run has started), `in review` (the
pipeline's pull request is open), `merged`.

## Next

Waiting for the user to review and merge the design pull request; then start piece 1.

## Deviations and follow-ups

- Setup (design pull request): the callers now install `streamlit/requirements.txt`
  (`install-command`), and `pytest.ini` limits pytest to `streamlit/tests`, because the
  top-level script files `test_funnel_view.py` and `streamlit/test_fb_url.py` fail
  collection once Streamlit is installed. Three baseline tests keep the suite non-empty.
