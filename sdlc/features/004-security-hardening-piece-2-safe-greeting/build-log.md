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

## Phase 3: Safe greeting letter rendering

Status: done. Files changed: `streamlit/qr/display.py`, `streamlit/tests/test_link_safety.py`.

`display_greeting_letter` escapes the To and From names once, escapes the message with `quote=False` before `linkify_urls`, and puts the escaped web background URL into the Instagram button's `href` and the direct video's `src`. A local background is looked up in keep/ and gif/ only when its name is in `get_all_available_backgrounds()[0]`; any other name means no background. The five AppTest tests in the Definition of done were added, plus one more (below).

Commands and results:
- `python3 ../.github/actions/sdlc-stage/sdlc_stage.py verify --test-command 'python -m pytest -q' --feature 004-security-hardening-piece-2-safe-greeting --phase 3 --full`: exit 0, Result PASSED. Whole suite: 87 passed, 2 warnings (both the existing `datetime.utcnow` deprecation in `streamlit/greeting_formats.py`, now reached by a second test). The Verify blocks of phases 1-3: 20 passed each.
- The new letter tests against `main`'s `display.py`: 4 failed (message, names, web-background href, traversal to a real image), 16 passed. The tests catch the bugs.

Deviations:
- `test_letter_escapes_web_background_url_in_iframe` uses `https://www.instagram.com/reel/ABC123/?x=1&y=2`, not the plan's `https://cdn.example/bg.jpg?x=1&y=2`. `classify_background` returns `other_url` for the plan's URL, which renders no background and no iframe, so `len(iframe) == 1` could never pass. The Instagram link puts the URL into the button's `href`, which is what spec behaviour 16 covers.
- Web backgrounds keep the existing `is_web_url` classification, so scheme-less `youtu.be/...` links still work; the plan's `startswith(("http://", "https://"))` would have dropped them. Only the values put into `href`/`src` changed.
- Added `test_letter_rejects_traversal_to_a_real_image` (`background="../greeting.png"`). The planned `../app.py` case also passes on the old code, because a `.py` file was never rendered; `streamlit/greeting.png` is a real image the old code read and embedded.
- The AppTest callables import `qr.display` inside the function body, as in phase 2.
