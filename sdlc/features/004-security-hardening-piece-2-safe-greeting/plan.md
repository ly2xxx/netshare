<!-- sdlc stage=plan model=deepseek-v4.1-flash:cloud from=intent.md,spec.md,docs/security-hardening.md#rules-for-every-piece,docs/security-hardening.md#facts-the-plan-must-not-guess,docs/security-hardening.md#done,docs/security-hardening.md#piece-2@3452979 -->
## Approach
Add a tiny `streamlit/utils/safe_html.py` helper, then apply `escape_text`/`safe_link` at the two Streamlit rendering boundaries that ingest link/QR data (`view_page.py` and `qr/display.py`), restrict local greeting-letter backgrounds to `get_all_available_backgrounds()[0]`, and prove everything with AppTest/unit tests in the new `streamlit/tests/test_link_safety.py`.

## Coverage
| Done when (intent.md) | Spec behaviours | Phase |
| :-- | :-- | :-- |
| `streamlit/utils/safe_html.py` provides `escape_text` and `safe_link`; tests cover `<b>`, quotes, `None`, `javascript:alert(1)`, `JAVASCRIPT:`, `data:`, and `Https://ok.example/?a=1&b=2`. | 1–6 | 1 |
| Greeting view: with `m=<i>X</i>` and `f=<b>Y</b>`, rendered markdown contains `&lt;i&gt;X` and `&lt;b&gt;Y` and neither raw tag. | 7 | 2 |
| Funnel view: with `t=funnel`, `fh=<b>Hi</b>`, `m=- <img src=x onerror=1>`, and `fu=javascript:alert(1)`, the iframe srcdoc contains `&lt;b&gt;Hi`, no `<img src=x`, no `javascript:`, and `href="#"`; with `fu=https://shop.example` it contains `href="https://shop.example"`. | 8–11 | 2 |
| Greeting letter: `background` `"../app.py"` renders no iframe and no exception; `"Christmas-Animation1.gif"` renders one iframe; message `"<script>x</script> https://a.example"` shows `&lt;script&gt;` and still links `https://a.example`. | 12–16 | 3 |
| New Streamlit tests live in `streamlit/tests/test_link_safety.py`, use AppTest style, avoid network and real system or home paths, and run from the repository root with `python -m pytest -q`. | 17; Interfaces | 1–3 |
| The existing tests still pass. | 17 | 1–3 (final full suite) |

## Phase 1: Shared HTML safety helper
<!-- phase: 1 -->
<!-- targets: streamlit/utils/safe_html.py, streamlit/tests/test_link_safety.py -->
<!-- frozen: streamlit/tests/test_baseline.py, streamlit/tests/test_funnel_tab.py, streamlit/tests/test_guided_funnel.py, streamlit/tests/test_guided_greeting.py, streamlit/tests/test_wizard.py, tests/test_netshare_security.py, pytest.ini -->

**Goal:** `escape_text` and `safe_link` exist with the specified return values, and unit tests prove the required cases.

**Changes:**
- `streamlit/utils/safe_html.py`: create the module with no `streamlit` import. Add:
  - `import html`
  - `from utils.wizard import is_http_url`
  - `def escape_text(value, quote=True) -> str:` returning `""` when `value is None`, otherwise `html.escape(str(value), quote=quote)`.
  - `def safe_link(url) -> str:` returning `"#"` when `url` is falsy; set `text = str(url).strip()`; return `"#"` when `not is_http_url(text)`; otherwise return `html.escape(text, quote=True)`.
- `streamlit/tests/test_link_safety.py`: create the test file with `from utils.safe_html import escape_text, safe_link` and the unit tests listed below. Do not add AppTest imports yet; later phases extend this file.

**Definition of done:**
- [ ] `streamlit/tests/test_link_safety.py`, test `test_escape_text_none_and_empty`: `assert escape_text(None) == ""` and `assert escape_text("") == ""`.
- [ ] `streamlit/tests/test_link_safety.py`, test `test_escape_text_escapes_tags_and_quotes`: `assert escape_text("<b>") == "&lt;b&gt;"` and `assert escape_text('He said "hi" & \'bye\'') == 'He said &quot;hi&quot; &amp; &#x27;bye&#x27;'`.
- [ ] `streamlit/tests/test_link_safety.py`, test `test_escape_text_quote_false_leaves_quotes`: `assert escape_text("'&<>", quote=False) == "'&amp;&lt;&gt;"`.
- [ ] `streamlit/tests/test_link_safety.py`, test `test_safe_link_rejects_unsafe_and_empty`, parametrized over `[None, "", "javascript:alert(1)", "JAVASCRIPT:alert(1)", "data:text/html,<b>"]`: each call returns `"#"`.
- [ ] `streamlit/tests/test_link_safety.py`, test `test_safe_link_allows_http_and_escapes_ampersand`: `assert safe_link("Https://ok.example/?a=1&b=2") == "Https://ok.example/?a=1&amp;b=2"`.
- [ ] `python -m pytest streamlit/tests/test_link_safety.py -v` exits 0 and collects the new tests.

**Verify:**
```bash
python -m pytest streamlit/tests/test_link_safety.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Phase 2: Escape greeting and funnel rendering
<!-- phase: 2 -->
<!-- targets: streamlit/tabs/view_page.py, streamlit/tests/test_link_safety.py -->
<!-- frozen: streamlit/utils/safe_html.py, streamlit/tests/test_baseline.py, streamlit/tests/test_funnel_tab.py, streamlit/tests/test_guided_funnel.py, streamlit/tests/test_guided_greeting.py, streamlit/tests/test_wizard.py, tests/test_netshare_security.py, pytest.ini -->

**Goal:** Greeting markdown and funnel iframe srcdoc render link-supplied `<...>` values as text, and unsafe funnel CTA URLs become `href="#"`.

**Changes:**
- `streamlit/tabs/view_page.py`: import `from utils.safe_html import escape_text, safe_link`.
- `streamlit/tabs/view_page.py`, `render() -> None`: after the greeting is decoded and before `get_random_greeting_style(...)` and `_("view_page.from", name=from_name)`, reassign exactly once:
  - `message = escape_text(greeting.get("message", ""))`
  - `from_name = escape_text(greeting.get("from", ""))`
  Do not escape these again later.
- `streamlit/tabs/view_page.py`, `render_funnel_view(params: dict) -> None`: escape the link-supplied text fields after reading them from `params` and before building HTML:
  - `headline = escape_text(params.get("fh", ""))`
  - `cta_text = escape_text(params.get("fc", ""))`
  - `promo_code = escape_text(params.get("fp", ""))`
  - `urgency = escape_text(params.get("fg", ""))`
  - `brand_name = escape_text(params.get("f", ""))`
- `streamlit/tabs/view_page.py`, `render_funnel_view(params: dict) -> None`: keep the existing benefit-line predicate (`✓`, `•`, `-`), but wrap each selected offer line and each selected benefit line in `escape_text(...)` immediately before its existing `<br>` join. Do not escape the prefixes or change which lines are classified as benefits.
- `streamlit/tabs/view_page.py`, `render_funnel_view(params: dict) -> None`: set `cta_url = safe_link(params.get("fu", ""))` and use that value in the existing `href="{cta_url}"` attribute. Do not pass `cta_url` through `escape_text` again.
- `streamlit/tabs/view_page.py`, `render_funnel_view(params: dict) -> None`: after the existing direct-video `embed_url` is computed from `bg`, use `escape_text(embed_url)` wherever `embed_url` is inserted into the direct-video `src` attribute. Leave all other markup unchanged.
- `streamlit/tests/test_link_safety.py`: add `from streamlit.testing.v1 import AppTest` and `from tabs import view_page`; define module-level AppTest callables and the tests listed below.

**Definition of done:**
- [ ] `streamlit/tests/test_link_safety.py`, define `def _greeting_view_app(): view_page.render()`. Test `test_greeting_view_escapes_message_and_from`: create `AppTest.from_function(_greeting_view_app)`, set `at.query_params["m"] = "<i>X</i>"` and `at.query_params["f"] = "<b>Y</b>"`, call `at.run(timeout=30)`, set `text = " ".join(m.value for m in at.markdown)`, then assert `"&lt;i&gt;X" in text`, `"&lt;b&gt;Y" in text`, `"<i>X</i>" not in text`, and `"<b>Y</b>" not in text`.
- [ ] `streamlit/tests/test_link_safety.py`, define `def _funnel_app(): view_page.render()`. Test `test_funnel_escapes_text_and_unsafe_cta`: create `AppTest.from_function(_funnel_app)`, set `at.query_params["t"] = "funnel"`, `at.query_params["fh"] = "<b>Hi</b>"`, `at.query_params["m"] = "- <img src=x onerror=1>"`, `at.query_params["fu"] = "javascript:alert(1)"`, call `at.run(timeout=30)`, set `srcdoc = at.get("iframe")[0].proto.srcdoc`, then assert `"&lt;b&gt;Hi" in srcdoc`, `"<img src=x" not in srcdoc`, `"javascript:" not in srcdoc`, and `'href="#"' in srcdoc`.
- [ ] `streamlit/tests/test_link_safety.py`, test `test_funnel_accepts_safe_http_cta`: same `_funnel_app`, set `at.query_params["t"] = "funnel"` and `at.query_params["fu"] = "https://shop.example"`, run `at.run(timeout=30)`, assert `'href="https://shop.example"' in at.get("iframe")[0].proto.srcdoc`.
- [ ] `streamlit/tests/test_link_safety.py`, test `test_funnel_escapes_all_text_fields_and_lines`: same `_funnel_app`, set `t=funnel`, `fc="<b>C</b>"`, `fp="<i>P</i>"`, `fg="<u>G</u>"`, `f="<em>F</em>"`, `m="✓ <script>a</script>\n• <b>b</b>\n- <i>c</i>"`; run `at.run(timeout=30)`; assert the srcdoc contains `&lt;b&gt;C`, `&lt;i&gt;P`, `&lt;u&gt;G`, `&lt;em&gt;F`, `&lt;script&gt;a`, `&lt;b&gt;b`, `&lt;i&gt;c`; assert it does not contain `<b>C`, `<i>P`, `<u>G`, `<em>F`, `<script>a`, `<b>b`, or `<i>c`.
- [ ] `streamlit/tests/test_link_safety.py`, test `test_funnel_escapes_direct_video_url`: same `_funnel_app`, set `t=funnel` and `bg="https://video.example/a?x=1&y=2"`; run `at.run(timeout=30)`; assert the srcdoc contains `https://video.example/a?x=1&amp;y=2` and does not contain the raw `https://video.example/a?x=1&y=2`.
- [ ] `python -m pytest streamlit/tests/test_link_safety.py -v` exits 0 and collects the Phase 1 and Phase 2 tests.

**Verify:**
```bash
python -m pytest streamlit/tests/test_link_safety.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Phase 3: Safe greeting letter rendering
<!-- phase: 3 -->
<!-- targets: streamlit/qr/display.py, streamlit/tests/test_link_safety.py -->
<!-- frozen: streamlit/utils/safe_html.py, streamlit/tabs/view_page.py, streamlit/tests/test_baseline.py, streamlit/tests/test_funnel_tab.py, streamlit/tests/test_guided_funnel.py, streamlit/tests/test_guided_greeting.py, streamlit/tests/test_wizard.py, tests/test_netshare_security.py, pytest.ini -->

**Goal:** `display_greeting_letter` escapes names and message text, allows only known local backgrounds, and escapes web background URLs placed in `href`/`src`.

**Changes:**
- `streamlit/qr/display.py`: add missing imports `from utils.safe_html import escape_text`, `from utils.url_utils import linkify_urls`, and `from utils.file_utils import get_all_available_backgrounds`.
- `streamlit/qr/display.py`, `display_greeting_letter(greeting: Dict) -> None`: compute escaped display values exactly once:
  - `to_name = escape_text(greeting.get("to", ""))`
  - `from_name = escape_text(greeting.get("from", ""))`
  - `message = linkify_urls(escape_text(greeting.get("message", ""), quote=False))`
  Use these values in the existing HTML instead of the raw `to`, `from`, and `message` values. Do not wrap the resulting linkified message in `escape_text` again.
- `streamlit/qr/display.py`, `display_greeting_letter(greeting: Dict) -> None`: replace the raw background handling with:
  - `raw_background = str(greeting.get("background", "") or "")`
  - `available_backgrounds, _ = get_all_available_backgrounds()`
  - `local_background = raw_background if raw_background in available_backgrounds else ""`
  - `is_web_background = raw_background.strip().lower().startswith(("http://", "https://"))`
  - `web_background = escape_text(raw_background.strip(), quote=True) if is_web_background else ""`
- `streamlit/qr/display.py`: use `local_background` for the existing `keep/<name>` then `gif/<name>` local lookup. If `local_background` is empty, do not attempt a local file lookup. If neither `local_background` nor `web_background` is set, render the existing no-background `st.markdown` path.
- `streamlit/qr/display.py`: where the existing function interpolates the web background URL into an `href` or `src` attribute for the Instagram button and direct video, use `web_background` instead of the raw background value. Keep the existing `components.html` versus `st.markdown` branch behavior.
- `streamlit/tests/test_link_safety.py`: add `from qr.display import display_greeting_letter`; define module-level AppTest callables for each greeting-letter case and add the tests listed below.

**Definition of done:**
- [ ] `streamlit/tests/test_link_safety.py`, define `def _app_letter_unsafe_background(): display_greeting_letter({...})` with `to="To"`, `from="From"`, `message="Hello"`, `theme="general"`, `background="../app.py"`, `created="2026-01-01"`. Test `test_letter_rejects_unknown_local_background`: run `AppTest.from_function(_app_letter_unsafe_background).run(timeout=30)`, assert `not at.exception`, and assert `at.get("iframe") == []`.
- [ ] `streamlit/tests/test_link_safety.py`, define `def _app_letter_valid_background(): display_greeting_letter({...})` with the same values but `background="Christmas-Animation1.gif"`. Test `test_letter_accepts_known_local_background`: run the AppTest, assert `not at.exception`, and assert `len(at.get("iframe")) == 1`.
- [ ] `streamlit/tests/test_link_safety.py`, define `def _app_letter_message(): display_greeting_letter({...})` with `message="<script>x</script> https://a.example"` and `background=""`. Test `test_letter_escapes_message_and_keeps_https_link`: run the AppTest, set `text = " ".join(m.value for m in at.markdown)`, assert `"&lt;script&gt;" in text`, assert `'href="https://a.example"' in text`, and assert `"<script>x</script>" not in text`.
- [ ] `streamlit/tests/test_link_safety.py`, define `def _app_letter_names(): display_greeting_letter({...})` with `to="<b>To</b>"`, `from="<i>From</i>"`, `message="Hello"`, and `background=""`. Test `test_letter_escapes_to_and_from`: run the AppTest, set `text = " ".join(m.value for m in at.markdown)`, assert `"&lt;b&gt;To" in text`, `"&lt;i&gt;From" in text`, and assert `"<b>To</b>" not in text` and `"<i>From</i>" not in text`.
- [ ] `streamlit/tests/test_link_safety.py`, define `def _app_letter_web_background(): display_greeting_letter({...})` with `background="https://cdn.example/bg.jpg?x=1&y=2"`. Test `test_letter_escapes_web_background_url_in_iframe`: run the AppTest, assert `not at.exception`, assert `len(at.get("iframe")) == 1`, set `srcdoc = at.get("iframe")[0].proto.srcdoc`, assert `"https://cdn.example/bg.jpg?x=1&amp;y=2" in srcdoc`, and assert the raw `"https://cdn.example/bg.jpg?x=1&y=2" not in srcdoc`.
- [ ] `python -m pytest streamlit/tests/test_link_safety.py -v` exits 0 and collects all new tests from Phases 1–3.

**Verify:**
```bash
python -m pytest streamlit/tests/test_link_safety.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Risks
- Double-escaping can turn `&amp;` into `&amp;amp;`; Phase 1 unit tests and Phase 2 safe CTA/direct-video tests catch it.
- Escaping after linkification can break `href="https://a.example"`; Phase 3 message test catches it by requiring both `&lt;script&gt;` and the live link.
- AppTest query parameters containing newlines may not exercise benefit-line parsing if assigned incorrectly; Phase 2 all-text-fields test catches it by asserting escaped offer and benefit lines.
- The local background allowlist can accidentally reject `Christmas-Animation1.gif`; Phase 3 known-local-background test catches it by requiring exactly one iframe.
- Web background URLs may be inserted through an attribute other than `href`/`src`; Phase 3 web-background test catches unescaped `&` in the rendered iframe srcdoc.
- Existing tests may assert old raw markdown; the final full-suite verification catches any regression because existing tests are frozen in all phases.

## Open questions
None.

## Hand back
When every phase is built and its Verify block passes:
1. Create `sdlc/features/004-security-hardening-piece-2-safe-greeting/build-log.md` with one section per phase, in order. Head each
   one `## Phase <n>: <title>`, then list the files changed, the Verify command
   you ran and its result, and any deviation from this plan (or "none").
2. Commit it and push it to `feature/004-security-hardening-piece-2-safe-greeting`.

Commit only this plan's targets and `build-log.md`. Leave every other file alone,
including other features' documents under `sdlc/features/`, even for formatting;
verification fails on any file outside the targets.

The pipeline waits for this file. Once it has a section for every phase, it
verifies the whole branch and opens the pull request.

