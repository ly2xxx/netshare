<!-- sdlc stage=intent model=deepseek-v4.1-flash:cloud from=idea,docs/security-hardening.md#rules-for-every-piece,docs/security-hardening.md#facts-the-plan-must-not-guess,docs/security-hardening.md#done,docs/security-hardening.md#piece-2@24e11a0 -->
# Intent: Safe greeting and funnel links

**Owner:** @ly2xxx · **Status:** proposed (approving the review gate approves it)

## Problem
People who open a greeting or funnel link are exposed to values supplied by that link or QR code. Today those values can be written into HTML and link targets as raw content, so a malicious or careless greeting can inject active markup or send recipients to a non-web URL. The app owner also cannot rely on local background names being limited to the app's own bundled backgrounds. This costs trust in shared greeting and funnel links and leaves recipients open to unsafe content.

## Outcome
Greeting and funnel links are safe to open: link- and QR-supplied text is rendered as text, funnel call-to-action links point only to http(s) URLs, and greeting backgrounds come only from the app's known background list. The change belongs in Streamlit's greeting and funnel rendering, with a small shared HTML-safety helper under `streamlit/utils`.

## Done when
- `streamlit/utils/safe_html.py` provides `escape_text` and `safe_link`; tests cover `<b>`, quotes, `None`, `javascript:alert(1)`, `JAVASCRIPT:`, `data:`, and `Https://ok.example/?a=1&b=2`.
- Greeting view: with `m=<i>X</i>` and `f=<b>Y</b>`, rendered markdown contains `&lt;i&gt;X` and `&lt;b&gt;Y` and neither raw tag.
- Funnel view: with `t=funnel`, `fh=<b>Hi</b>`, `m=- <img src=x onerror=1>`, and `fu=javascript:alert(1)`, the iframe srcdoc contains `&lt;b&gt;Hi`, no `<img src=x`, no `javascript:`, and `href="#"`; with `fu=https://shop.example` it contains `href="https://shop.example"`.
- Greeting letter: `background` `"../app.py"` renders no iframe and no exception; `"Christmas-Animation1.gif"` renders one iframe; message `"<script>x</script> https://a.example"` shows `&lt;script&gt;` and still links `https://a.example`.
- New Streamlit tests live in `streamlit/tests/test_link_safety.py`, use AppTest style, avoid network and real system or home paths, and run from the repository root with `python -m pytest -q`.
- The existing tests still pass.

## Not in scope
- Login or accounts, HTTPS, or rate-limiter changes.
- The `GET /api/folders` listing.
- The Create and Funnel tabs' own previews.
- The other QA findings: breadcrumbs, template escaping in `browse.html`/`index.html` JavaScript, fallback config, and linkify punctuation.
- Adding a linter.
- NetShare folder-management and path behavior beyond its existing tests; this piece is about Streamlit greeting and funnel link safety.

## Open questions
None.

## Design
Written from these approved sections, which the spec and plan stages read word for word:
- `docs/security-hardening.md#rules-for-every-piece`
- `docs/security-hardening.md#facts-the-plan-must-not-guess`
- `docs/security-hardening.md#done`
- `docs/security-hardening.md#piece-2`

