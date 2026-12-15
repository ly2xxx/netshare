# Build log: 004-security-hardening-piece-2-safe-greeting

## Phase 1: Shared HTML safety helper

Status: done. Files changed: `streamlit/utils/safe_html.py`, `streamlit/tests/test_link_safety.py`.

New `utils.safe_html` (no streamlit import): `escape_text(value, quote=True)` returns "" for None, else `html.escape(str(value), quote=quote)`, and `safe_link(url)` returns the escaped, stripped URL for http(s) URLs (via `utils.wizard.is_http_url`), else "#". The five unit tests in the Definition of done cover them.

Commands and results:
- `python3 ../.github/actions/sdlc-stage/sdlc_stage.py verify --test-command 'python -m pytest -q' --feature 004-security-hardening-piece-2-safe-greeting --phase 1`: exit 0, Result PASSED; Verify `python -m pytest streamlit/tests/test_link_safety.py -v`: 9 passed.

Deviations: none.

## Phase 2: Escape greeting and funnel rendering

Status: done. Files changed: `streamlit/tabs/view_page.py`, `streamlit/tests/test_link_safety.py`.

`render()` escapes the greeting's message and From name once, before the random style and the From line. `render_funnel_view()` escapes the headline, CTA text, promo code, urgency, brand and each offer and benefit line, takes the CTA `href` from `safe_link`, and escapes the direct-video `src`. The five AppTest tests in the Definition of done were added.

Commands and results:
- `python3 ../.github/actions/sdlc-stage/sdlc_stage.py verify --test-command 'python -m pytest -q' --feature 004-security-hardening-piece-2-safe-greeting --phase 2`: exit 0, Result PASSED; Verify `python -m pytest streamlit/tests/test_link_safety.py -v`: 14 passed.
- The same tests against `main`'s `view_page.py`: 4 failed (greeting escaping, funnel text and CTA, all funnel fields, direct-video URL), 10 passed. The tests catch the bug.

Deviations:
- `test_funnel_escapes_direct_video_url` uses `bg=https://video.example/a.mp4?x=1&y=2`, not the plan's `https://video.example/a?x=1&y=2`. `utils.video_utils.convert_to_embed_url` returns None for the plan's URL (it has no video extension), so no `<source>` is rendered and the assertion could never pass. The `.mp4` URL takes the direct-video path the behaviour (spec 11) is about.
- The headline and CTA text keep their existing defaults ("Special Offer", "Learn More") inside `escape_text(...)`; the plan's `params.get("fh", "")` would have blanked them for links without those fields.
- The AppTest callables import `tabs.view_page` inside the function body (as `test_guided_greeting.py` does). AppTest runs only the function's own source, so a module-level import is not visible to it.
