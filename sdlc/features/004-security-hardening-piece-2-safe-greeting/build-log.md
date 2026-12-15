# Build log: 004-security-hardening-piece-2-safe-greeting

## Phase 1: Shared HTML safety helper

Status: done. Files changed: `streamlit/utils/safe_html.py`, `streamlit/tests/test_link_safety.py`.

New `utils.safe_html` (no streamlit import): `escape_text(value, quote=True)` returns "" for None, else `html.escape(str(value), quote=quote)`, and `safe_link(url)` returns the escaped, stripped URL for http(s) URLs (via `utils.wizard.is_http_url`), else "#". The five unit tests in the Definition of done cover them.

Commands and results:
- `python3 ../.github/actions/sdlc-stage/sdlc_stage.py verify --test-command 'python -m pytest -q' --feature 004-security-hardening-piece-2-safe-greeting --phase 1`: exit 0, Result PASSED; Verify `python -m pytest streamlit/tests/test_link_safety.py -v`: 9 passed.

Deviations: none.
