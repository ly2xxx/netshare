<!-- sdlc stage=spec model=deepseek-v4.1-flash:cloud from=intent.md,docs/airmail-redesign.md#rules-for-every-piece,docs/airmail-redesign.md#facts-the-plan-must-not-guess,docs/airmail-redesign.md#done,docs/airmail-redesign.md#piece-2@a375593 -->
## Summary
The first tab becomes a four-step card-writing flow—Occasion, Look, Words, Send—with the card preview beside the form and the finished QR presented as a perforated stamp on Send. New pure stationery HTML helpers and a shared greeting QR builder support the greeting flow and the funnel result flow. The change also updates translations, styling rules, navigation cleanup, and tests while leaving out-of-scope tabs and QR encoding untouched.

## Behaviour
1. Given the active translation is `en`, when the main tabs render, then the first tab label is exactly `"✉️ Write a card"`.
2. Given the active translation is `zh`, when the main tabs render, then the first tab label is exactly `"✉️ 写贺卡"`.
3. Given no `guided_path` in session state, when `demo_tab.render()` runs, then `guided_path` becomes `"greeting"` and `guided_step` is `0`.
4. Given no `guided_path` in session state, when `demo_tab.render()` runs, then no chooser is shown, `guided_choose_greeting_btn` is absent, and `guided_choose_funnel_btn` is present.
5. Given the greeting path is active, when `guided_choose_funnel_btn` is clicked, then `guided_path` is `"funnel"`, `guided_step` is `0`, `guided_generated` is `False`, and `guided_choose_greeting_btn` is present.
6. Given the funnel path was opened from the first tab, when `guided_choose_greeting_btn` is clicked, then `guided_path` is `"greeting"` and the greeting step flow is shown.
7. Given labels and a current step, when `stepper_html(labels, current)` is called, then it returns an `<ol class="qg-steps">` where earlier steps have class `done` with ✓ and the current step has class `now`.
8. Given any greeting step, when the first tab renders, then no `progress` widget is present.
9. Given any greeting step, when the first tab renders, then no caption contains the text `"Step n of 4"`.
10. Given a greeting step greater than `0`, when navigation renders, then `guided_back_btn` is present on the left.
11. Given a non-Send greeting step, when navigation renders, then `guided_next_btn` is primary, on the right, and its label is exactly `"Next: <translated next step name>"`.
12. Given a non-Send greeting step, when `guided_next_btn` is clicked, then `guided_step` advances by one.
13. Given any greeting step, when navigation renders, then `guided_start_over_btn` is a tertiary button below the navigation row.
14. Given any greeting step, when `guided_start_over_btn` is clicked, then only `guided_*` keys are cleared and unrelated session keys remain.
15. Given the Occasion step, when rendered, then each existing non-general `THEME_ICONS` theme has a `guided_theme_<theme>` tile showing its emoji and translated `components.themes.*` name.
16. Given the Occasion step, when rendered, then theme tiles are laid out five per row.
17. Given the Occasion step and a current theme, when rendered, then the current theme tile is primary and the other theme tiles are not.
18. Given the Look step, when rendered, then `guided_g_background_select` and its preview appear with the `card_html` preview beside them.
19. Given the Words step, when rendered, then form widgets with the existing `guided_g_*_input` keys appear on the left and the `card_html` preview appears on the right.
20. Given a message of length `count`, when the Words step renders, then the counter is exactly `"{count} of 300 characters. Shorter messages make a code that is easier to scan."`, and an empty message shows `0`.
21. Given the message `"Hello world"`, when the Words preview renders, then the displayed message text is `Hello world` without surrounding quote marks.
22. Given empty `from_name`, `to_name`, or `message`, when `card_html` is called, then empty values render as empty strings and every supplied value is escaped.
23. Given navigation to the Send step, when it renders, then no `guided_generate_btn` is present, the QR is generated without a generate click, and a primary `guided_download_btn` is present.
24. Given the Send step with a generated QR, when rendered, then `stamp_html` appears with an `<img>` alt text naming the recipient, `display_greeting_letter` appears beside it, and the postmark element is outside the QR `<img>`.
25. Given the Send step with a generated QR, when `guided_download_btn` is clicked, then `log_download` is called.
26. Given the Send step with a generated QR, when rendered, then the greeting URL is in `st.code`, the tip is exactly `"Test it with your phone camera before you send it"`, and the donation link is present.
27. Given valid greeting fields, when `components.build_greeting_qr(...)` is called, then it returns the greeting URL, PNG bytes, and the stats from `get_greeting_stats`.
28. Given `components.render_qr_generation_flow(...)` runs, when it needs a greeting QR, then it calls `components.build_greeting_qr` and uses the returned URL, PNG bytes, and stats rather than constructing the QR inline.
29. Given `streamlit/utils/stationery.py`, when imported, then it imports no streamlit module.
30. Given HTML-sensitive text, when `stepper_html`, `card_html`, or `stamp_html` build output, then supplied values are escaped with `utils.safe_html.escape_text` and no raw `<script>` appears.
31. Given `card_html(from_name, to_name, message, emoji)`, when called, then the returned card contains `"Dear <to>,"`, the message, `"— <from>"`, and the emoji emblem with every value escaped.
32. Given PNG bytes, recipient name, emoji, and date text, when `stamp_html` is called, then it returns a base64 `<img>` with alt text naming the recipient and a postmark containing the escaped date text beside it.
33. Given `config.CSS_STYLES`, when inspected, then it contains the required `qg-` selectors for the stepper, card stripe, perforated stamp, and postmark and uses only colours from `config.PALETTE`.
34. Given screen files, when scanned for inline colour literals, then the only literals present are on the fixed allow-list defined in `test_screens_add_no_new_inline_colour_values`.
35. Given `config.CSS_STYLES`, when the below-640px and reduced-motion rules are inspected, then non-current step names are hidden below 640px and motion is disabled under `prefers-reduced-motion: reduce`.
36. Given `config.CSS_STYLES`, when inspected outside the stamp selectors, then no gradient, glow, or hover animation declaration is present.
37. Given the Streamlit theme config, when loaded, then it registers only the six bundled font faces from `streamlit/static/fonts/` and no CDN font URL.
38. Given new flow copy, when translations load for `en` and `zh`, then every new string has a non-empty value in both languages, is read through `get_text as _`, existing keys are unchanged, and new button labels contain no `"→"`.
39. Given query parameters contain `_tab`, when `_remember_tab` runs, then `_tab` is removed from `st.query_params`.
40. Given the full test suite, when `python -m pytest -q` runs from the repository root, then all tests pass without running `app.py`, without network access, and without writing files.

## Interfaces

**`streamlit/utils/stationery.py` (new)**
- `def stepper_html(labels, current) -> str`
- `def card_html(from_name, to_name, message, emoji) -> str`
- `def stamp_html(png_bytes, to_name, emoji, date_text) -> str`

All three are pure functions that return strings, escape every supplied value with `utils.safe_html.escape_text`, and never import streamlit.

**`streamlit/tabs/components.py`**
- Add or move `def build_greeting_qr(from_name, to_name, message, theme, background="", visible_message="", all_sides=False) -> (url, png_bytes, stats)`.
- Keep the existing `render_qr_generation_flow` signature and make it call `build_greeting_qr` for greeting QR construction.

**`streamlit/tabs/demo_tab.py`**
- Change `def render() -> None` to drive the four-step greeting flow and the funnel entry/return behavior.
- Keep the existing `_render_funnel_path() -> None` for the funnel path.

**`streamlit/app.py`**
- Keep the existing `_remember_tab` callback signature; it must also delete `st.query_params["_tab"]`.

**`streamlit/translations.json`**
- Update `app.tabs.demo` to `"✉️ Write a card"` for `en` and `"✉️ 写贺卡"` for `zh`.
- Add `en` and `zh` entries for every new flow string; preserve existing translation keys.

**Preserved keys**
- Keep the existing tab key `"demo"` and existing `guided_*` session keys.
- Keep widget and button keys used by the flow, including `guided_next_btn`, `guided_back_btn`, `guided_start_over_btn`, `guided_choose_funnel_btn`, `guided_choose_greeting_btn`, `guided_theme_<theme>`, `guided_g_background_select`, `guided_g_*_input`, and `guided_download_btn`.

**Tests**
- Add `streamlit/tests/test_stationery.py` for `stepper_html`, `card_html`, and `stamp_html` structure, escaping, and step classes.
- Update `streamlit/tests/test_guided_greeting.py` for auto-start, the stepper, the unquoted preview, and the auto-generated Send step.
- Update `streamlit/tests/test_guided_funnel.py` for auto-start, the stepper presentation, and the preserved funnel path.
- Update `streamlit/tests/test_theme_config.py::test_screens_add_no_new_inline_colour_values` to compare against a fixed allow-list defined in the test instead of `git show` of a tag.

## Out of scope
- The Marketing Funnel tab’s own form and the funnel recipient view `render_funnel_view`.
- Batch, Examples, About, and NetShare (`netshare/`).
- QR encoding in `greeting_formats.py` and the animated QR.
- Enforcing a 300-character hard limit; the counter is display-only.
- New external dependencies, network access, CDN-loaded fonts, or writing files during tests.

## Open questions
None.
