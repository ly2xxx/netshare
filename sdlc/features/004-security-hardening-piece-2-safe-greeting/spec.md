<!-- sdlc stage=spec model=deepseek-v4.1-flash:cloud from=intent.md,docs/security-hardening.md#rules-for-every-piece,docs/security-hardening.md#facts-the-plan-must-not-guess,docs/security-hardening.md#done,docs/security-hardening.md#piece-2@866b199 -->
## Summary
Adds a shared HTML-safety helper under `streamlit/utils` and applies it to Streamlit greeting rendering, funnel rendering, and greeting-letter display so link/QR-supplied text is escaped and CTA links are limited to http(s) URLs. Greeting-letter backgrounds are restricted to the app’s bundled background list, with AppTest coverage in `streamlit/tests/test_link_safety.py`.

## Behaviour
1. Given `escape_text` receives `None` or `""`, when called, then it returns `""`.
2. Given `escape_text` receives `<b>`, when called, then it returns `&lt;b&gt;`.
3. Given `escape_text` receives `He said "hi" & 'bye'` with default `quote=True`, when called, then it returns `He said &quot;hi&quot; &amp; &#x27;bye&#x27;`.
4. Given `escape_text` receives `"'&<>` with `quote=False`, when called, then it returns `"'&amp;&lt;&gt;`.
5. Given `safe_link` receives `None`, `""`, `javascript:alert(1)`, `JAVASCRIPT:alert(1)`, or `data:text/html,<b>`, when called, then it returns `#`.
6. Given `safe_link` receives `Https://ok.example/?a=1&b=2`, when called, then it returns `Https://ok.example/?a=1&amp;b=2`.
7. Given the greeting view is rendered with query params `m=<i>X</i>` and `f=<b>Y</b>`, when `view_page.render()` runs, then the rendered markdown contains `&lt;i&gt;X` and `&lt;b&gt;Y` and does not contain raw `<i>X</i>` or `<b>Y</b>`.
8. Given the funnel view is rendered with query params `t=funnel`, `fh=<b>Hi</b>`, `m=- <img src=x onerror=1>`, and `fu=javascript:alert(1)`, when rendered, then the iframe `srcdoc` contains `&lt;b&gt;Hi`, does not contain `<img src=x`, does not contain `javascript:`, and contains `href="#"`.
9. Given the funnel view is rendered with query params `t=funnel` and `fu=https://shop.example`, when rendered, then the iframe `srcdoc` contains `href="https://shop.example"`.
10. Given the funnel view is rendered with query params including `fc=<b>C</b>`, `fp=<i>P</i>`, `fg=<u>G</u>`, `f=<em>F</em>`, and `m=✓ <script>a</script>` plus lines `• <b>b</b>` and `- <i>c</i>`, when rendered, then the `srcdoc` contains `&lt;b&gt;C`, `&lt;i&gt;P`, `&lt;u&gt;G`, `&lt;em&gt;F`, `&lt;script&gt;a`, `&lt;b&gt;b`, `&lt;i&gt;c` and does not contain raw `<b>C`, `<i>P`, `<u>G`, `<em>F`, `<script>a`, `<b>b`, or `<i>c`.
11. Given the funnel view is rendered with `bg=https://video.example/a?x=1&y=2` used as the direct-video URL, when rendered, then the iframe `srcdoc`’s direct-video `src` contains `https://video.example/a?x=1&amp;y=2` and not the raw `https://video.example/a?x=1&y=2`.
12. Given `display_greeting_letter` is called with `background="../app.py"`, when rendered through AppTest, then no exception occurs and no iframe is rendered.
13. Given `display_greeting_letter` is called with `background="Christmas-Animation1.gif"`, when rendered through AppTest, then exactly one iframe is rendered and no exception occurs.
14. Given `display_greeting_letter` is called with message `<script>x</script> https://a.example`, when rendered, then the output contains `&lt;script&gt;` and an `href="https://a.example"` link.
15. Given `display_greeting_letter` is called with `to="<b>To</b>"` and `from="<i>From</i>"`, when rendered, then the output contains `&lt;b&gt;To` and `&lt;i&gt;From` and does not contain raw `<b>To</b>` or `<i>From</i>`.
16. Given `display_greeting_letter` is called with a web background URL containing `&`, when rendered, then any `href` or `src` attribute using that URL contains the HTML-escaped URL (`&` as `&amp;`) and no raw unescaped URL.
17. Given the repository root, when `python -m pytest -q` is run, then all existing tests and the new `streamlit/tests/test_link_safety.py` tests pass without network access, secrets, manual steps, real home/system paths, or writes outside pytest `tmp_path`.

## Interfaces
- New file `streamlit/utils/safe_html.py`:
  - `def escape_text(value, quote=True) -> str`
  - `def safe_link(url) -> str`
  - `escape_text` returns `""` for `None`, else `html.escape(str(value), quote=quote)`.
  - `safe_link` returns the HTML-escaped, stripped URL when `utils.wizard.is_http_url(url)` is true, otherwise `"#"`.
  - The module must not import `streamlit`.
- `streamlit/tabs/view_page.py`:
  - `def render() -> None` — unchanged signature; escape `message` and `from_name` once before `get_random_greeting_style(...)` and `_("view_page.from", name=from_name)`.
  - `def render_funnel_view(params: dict) -> None` — unchanged signature; escape `headline`, `cta_text`, `promo_code`, `urgency`, `brand_name`, and every offer and benefit line before the `<br>` join; set `href` to `safe_link(cta_url)`; escape the direct-video `embed_url` in `src`.
- `streamlit/qr/display.py`:
  - `def display_greeting_letter(greeting: Dict) -> None` — unchanged signature; escape `to` and `from`; body is `linkify_urls(escape_text(message, quote=False))`; use a local `background` only when it is in `get_all_available_backgrounds()[0]`, otherwise no local background; escape web background URLs placed in `href`/`src` for the Instagram button and direct video.
- New tests file `streamlit/tests/test_link_safety.py`:
  - Uses AppTest style from `streamlit/tests/test_guided_greeting.py`.
  - Uses no network, no real home/system paths, and no writes outside pytest `tmp_path`.

## Out of scope
- Login or accounts, HTTPS, or rate-limiter changes.
- The `GET /api/folders` listing.
- The Create and Funnel tabs’ own previews.
- Other QA findings: breadcrumbs, template escaping in `browse.html`/`index.html` JavaScript, fallback config, and linkify punctuation.
- Adding a linter.
- NetShare folder-management and path behavior beyond its existing tests; this change is about Streamlit greeting and funnel link safety.
- New routes, URL parameter names, function signature changes, or changes to greeting encoding/decoding.

## Open questions
None.
