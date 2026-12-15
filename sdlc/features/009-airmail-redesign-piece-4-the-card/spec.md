<!-- sdlc stage=spec model=deepseek-v4.1-flash:cloud from=intent.md,docs/airmail-redesign.md#rules-for-every-piece,docs/airmail-redesign.md#facts-the-plan-must-not-guess,docs/airmail-redesign.md#done,docs/airmail-redesign.md#piece-4@14a217e -->
## Summary
Replace the recipient view’s random greeting styles with the single stationery card used elsewhere, make the letter and Scan result use the same airmail stationery, and close the piece-3 background gaps so Send never builds with a rejected http(s) background and Look names a private linked background. Existing escaping, keys and tests remain in force.

## Behaviour
1. Given a shared greeting URL decodes a greeting with `from`, `to`, `message` and `theme`, when `view_page.render()` runs on the greeting branch, then exactly one element with class `qg-card` is rendered.
2. Given that greeting card is rendered, when its markup is inspected, then it is the output of `utils.stationery.card_html` called with the raw decoded `from`, `to`, `message` and the theme’s emoji, not a `get_greeting_html_style_*` style.
3. Given `.qg-card` is rendered, when `config.CSS_STYLES` applies, then `.qg-card` has `max-width: 36rem` and is horizontally centred.
4. Given decoded `to` is non-empty, when the greeting card renders, then it contains `Dear ` followed by the escaped `to` value and a comma.
5. Given decoded `to`, `from` or `message` is missing or empty, when the greeting view renders, then it still renders exactly one `qg-card`, emits no `None` text, and keeps `card_html`’s existing empty-value output.
6. Given decoded `message` is `<i>X</i>` and decoded `from` is `<b>Y</b>`, when `view_page.render()` renders, then the output contains `&lt;i&gt;X` once and `&lt;b&gt;Y` once, and does not contain `&amp;lt;`.
7. Given the `streamlit/tabs/view_page.py` source, when searched for `get_random_greeting_style` or any name matching `get_greeting_html_style_*`, then no match remains.
8. Given the greeting card is rendered, when the view is inspected, then a tertiary `st.button` with the translated label “Write your own card” is emitted after the card.
9. Given the “Write your own card” button is clicked, when the app reruns, then the greeting query parameters are cleared and the view is left.
10. Given `config.CSS_STYLES`, when `.letter-container` and `.letter-container.with-background` are inspected, then they use `--paper`, an airmail-stripe edge from `--postbox`/`--airmail`, the app fonts (`Bricolage Grotesque` and `Atkinson Hyperlegible Next`), and the existing dark contrast overlay for backgrounds.
11. Given `qr.display.display_greeting_letter(greeting)` is called with no background, when it renders `.letter-container` through `st.markdown`, then the letter uses the same stationery paper, airmail-stripe edge and app fonts.
12. Given `qr.display.display_greeting_letter(greeting)` is called with a background, when it renders inline HTML through `components.html`, then its inline `<style>` includes bundled `app/static/fonts/...` font faces, the stationery paper/airmail edge, and keeps `.with-background` dark overlay and white text.
13. Given the Scan tab renders, when `scan_tab.render()` runs, then the title is emitted with `st.title(...)` and no `main-header` markdown block is emitted.
14. Given the Scan tab decodes a greeting, when it shows the result, then it calls `qr.display.display_greeting_letter(greeting)`.
15. Given `guided_g_background` is an http(s) value and `components.check_background_url` rejects it, when `_render_generate_step()` builds the QR, then `components.build_greeting_qr` receives `background=""`.
16. Given that rejected http(s) background, when Send renders, then the translated no-background-used message is shown.
17. Given `guided_g_background` is an http(s) value and `components.check_background_url` accepts it, when `_render_generate_step()` builds the QR, then `components.build_greeting_qr` receives that http(s) value unchanged.
18. Given `guided_g_background` is a private name returned by `utils.file_utils.get_available_backgrounds()`, when `_render_background_step()` runs, then `guided_g_background` remains that private name.
19. Given that private background name, when `_render_background_step()` renders, then a caption containing the private name is shown instead of only the “No background” selectbox label.
20. Given `guided_g_background` is empty, when `_render_background_step()` runs, then no private-background caption is shown.
21. Given the repository root, when `python -m pytest -q` runs, then all existing tests pass without network access, secrets or manual steps.

## Interfaces

### `streamlit/tabs/view_page.py`
- `def render() -> None` — unchanged signature.
- Remove `get_random_greeting_style` and every `get_greeting_html_style_*` function; no such names remain.
- Render the card with `utils.stationery.card_html(from_name: str, to_name: str, message: str, emoji: str) -> str`, passing raw decoded strings.
- Add a tertiary `st.button` labelled with the new translated string “Write your own card” below the card. The button key is not supplied in the approved facts; see Open questions.

### `streamlit/config.py`
- `CSS_STYLES: str` — existing constant, updated.
- `.qg-card` rule: `max-width: 36rem` and horizontal centring.
- `.letter-container` and `.letter-container.with-background` rules: paper, airmail-stripe edge from `PALETTE`, app fonts, and the existing dark contrast overlay.

### `streamlit/qr/display.py`
- `def display_greeting_letter(greeting) -> None` — unchanged signature.
- Inline `<style>` for `.letter-container` and `.letter-container.with-background` must match the stationery rules and use bundled `app/static/fonts/...` `@font-face` URLs.

### `streamlit/tabs/scan_tab.py`
- `def render() -> None` — unchanged signature.
- Replace the `main-header` markdown block with `st.title(...)` using the existing Scan title text/key.
- Call `qr.display.display_greeting_letter(greeting)` for decoded greetings as today.

### `streamlit/tabs/guided_greeting.py`
- `def _render_generate_step() -> None` — unchanged signature. Use `components.check_background_url(url) -> (status, message)` to decide whether an http(s) `guided_g_background` is rejected; when rejected, call `components.build_greeting_qr(..., background="", ...)` and show the no-background-used message.
- `def _render_background_step() -> None` — unchanged signature. Preserve a private `guided_g_background` value returned by `utils.file_utils.get_available_backgrounds()` and render a caption naming it.
- Existing external signatures used unchanged:
  - `components.check_background_url(url) -> (status, message)`
  - `components.build_greeting_qr(from_name, to_name, message, theme, background="", visible_message="", all_sides=False) -> (url, png_bytes, stats)`

### `streamlit/translations.json`
- Add `en` and `zh` entries, read with `get_text as _`, for the “Write your own card” button, the no-background-used message, and the private-background caption. Exact key names are open below.

## Out of scope
- The Marketing Funnel tab’s own form and the funnel recipient view (`render_funnel_view`).
- Batch, Examples, About, NetShare (`netshare/`), QR encoding (`greeting_formats.py`) and the animated QR.
- Redesigning guided card-building steps, other tabs, or QR generation beyond the invalid-background fallback and private-background caption.
- Changing existing tab keys, `guided_*` session keys, widget keys or button keys.
- Changing `utils.stationery.card_html`’s signature, escaping, or empty-value output.
- New theme emoji mappings or new airmail components beyond the card and letter rules specified here.

## Open questions
- The exact translation key names/values and the view button key for “Write your own card”, the no-background-used message, and the private-background caption are not in the approved facts. Assumption: add new `en`/`zh` entries read with `get_text as _`; tests locate the button by its translated label and assert messages by the chosen keys/text.
- The exact existing theme-emoji lookup for `view_page` is not shown. Assumption: use the existing `THEME_ICONS` metadata already used by guided theme tiles; do not add a new mapping.
- The exact status token returned by `components.check_background_url` for rejection is not shown. Assumption: use the same rejection predicate that Look already uses for its invalid-link warning; tests monkeypatch `components.check_background_url`.
- The exact Scan title text/key is not shown. Assumption: preserve the current translated Scan title and change only the widget used to emit it.
