<!-- sdlc stage=spec model=deepseek-v4.1-flash:cloud from=intent.md,docs/guided-get-started.md#rules-for-every-piece,docs/guided-get-started.md#facts-the-plan-must-not-guess,docs/guided-get-started.md#piece-1@4787c7f -->
## Summary
The first tab becomes “🚀 Get Started” and offers a guided greeting path through theme, background, message, and generate steps, ending in a downloadable QR and greeting letter preview. The change adds pure wizard helpers and a new guided greeting renderer, while Create and Funnel keep their existing look and behaviour.

## Behaviour
1. Given translations are loaded, when `app.tabs.demo` is read in `en`, then it equals `"🚀 Get Started"`.
2. Given translations are loaded, when `app.tabs.demo` is read in `zh`, then it equals `"🚀 开始使用"`.
3. Given the app’s tab key list is inspected, when the first tab is checked, then its key remains `"demo"`.
4. Given a fresh session with no `guided_path`, when `demo_tab.render()` runs, then `guided.header` and `guided.subtitle` are shown.
5. Given a fresh session with no `guided_path`, when `demo_tab.render()` runs, then an enabled `guided_choose_greeting_btn` is shown, a disabled `guided_choose_funnel_btn` is shown, and the caption `guided.choose.funnel_soon` is shown.
6. Given no `guided_path`, when `guided_choose_greeting_btn` is activated, then `guided_path` is `"greeting"`, `guided_step` is `0`, `guided_generated` is `False`, and the theme step is shown.
7. Given the greeting path is open, when a step is rendered, then exactly one step from `GREETING_STEPS` is shown, with the `guided.progress` text and an `st.progress` value of `progress_fraction(step, 4)` above it.
8. Given step `0` is rendered, then the Back button is absent, the Next button is present, and Start over is present.
9. Given step `3` is rendered, then the Next button is absent, the Back button is present, and Start over is present.
10. Given the theme step is rendered, when its buttons are enumerated, then there is one `guided_theme_<theme>` button for each `THEME_ICONS` key except `general`.
11. Given the theme step is rendered with a selected theme, when the theme buttons are inspected, then the selected theme’s `guided_theme_<theme>` button has `type="primary"`.
12. Given the background step is rendered, when the selectbox is inspected, then its options are `guided.greeting.no_background` followed by `get_available_gifs()`.
13. Given the background step is rendered and `guided.greeting.no_background` is chosen, then `guided_g_background` is `""`.
14. Given the background step is rendered and a GIF filename is chosen, then `guided_g_background` is that filename.
15. Given a GIF filename is chosen on the background step, when the step renders, then an `st.image` preview of `os.path.join(<streamlit dir>, "gif", filename)` is shown.
16. Given a fresh greeting path, when guided greeting fields are initialized, then `guided_g_theme`, `guided_g_from`, `guided_g_to`, and `guided_g_message` equal the corresponding values from `get_seasonal_demo()`.
17. Given a fresh greeting path, when guided greeting fields are initialized, then `guided_g_background` is `""` and `guided_g_visible` is `""`.
18. Given the message step is rendered, then From, To, Message, and optional QR label widgets use keys `guided_g_from_input`, `guided_g_to_input`, `guided_g_message_input`, and `guided_g_visible_input`, created with `value=` the corresponding stored `guided_g_*` value.
19. Given a widget value is changed on the message step and the script reruns, then the returned value is written back to the corresponding stored `guided_g_*` key.
20. Given the message step is rendered, then a live greeting card preview built from the current From, To, Message, and theme is shown.
21. Given the Message input contains `<...>` tags, when the message step processes it, then `guided_g_message` and the preview contain the text with the tags removed.
22. Given `strip_html` removes tags from the Message input, then an `st.warning` is shown.
23. Given the message step is rendered and `missing_greeting_fields` returns a non-empty list, then the Next button is disabled.
24. Given the message step is rendered and required fields are missing, then an `st.warning` using `guided.missing_fields` names the missing fields in the order `from`, `to`, `message`.
25. Given From, To, and Message are all non-empty and non-whitespace, when the message step renders, then the Next button is enabled.
26. Given a stored field was edited, when the user navigates away and back to its step, then the widget shows the stored `guided_g_*` value.
27. Given the generate step is rendered before generation, then a summary of the stored fields and a `guided_generate_btn` button are shown.
28. Given the generate step is rendered, when `guided_generate_btn` is activated, then `guided_generated` is `True`.
29. Given `guided_generated` is `True` and the generate step renders, then exactly one download button from `render_qr_generation_flow(...)` is shown.
30. Given `guided_generated` is `True` and the generate step renders, then a greeting letter preview from `display_greeting_letter(...)` is shown.
31. Given the generate step calls `render_qr_generation_flow(...)`, then it passes the stored From, To, Message, theme, background, and visible message values.
32. Given the generate step calls `display_greeting_letter(...)`, then the dict uses keys `to`, `from`, `message`, `theme`, `background`, and `created`, with `created` formatted `%Y-%m-%d`.
33. Given the flow is on any step, when Start over is activated, then every key starting `guided_` is deleted and the chooser is shown.
34. Given Start over is activated, then no key outside the `guided_` prefix is deleted.
35. Given `start_path(state, "greeting")` is called, then it sets `guided_path` to `"greeting"`, `guided_step` to `0`, and `guided_generated` to `False`.
36. Given `get_step(state)` is called with no `guided_step`, then it returns `0`.
37. Given `get_step(state)` is called with `guided_step` set, then it returns the stored value.
38. Given `go_back(state)` is called when `guided_step` is at or below `0`, then `guided_step` remains `0` and `guided_generated` becomes `False`.
39. Given `go_back(state)` is called when `guided_step` is above `0`, then `guided_step` decreases by `1` and `guided_generated` becomes `False`.
40. Given `go_next(state, total)` is called when `guided_step` is at or above `total - 1`, then `guided_step` remains `total - 1` and `guided_generated` becomes `False`.
41. Given `go_next(state, total)` is called when `guided_step` is below `total - 1`, then `guided_step` increases by `1` and `guided_generated` becomes `False`.
42. Given `progress_fraction(0, 4)` is called, then it returns `0.25`.
43. Given `progress_fraction(3, 4)` is called, then it returns `1.0`.
44. Given `strip_html` receives text with no `<...>` tags, then it returns the original text and `False`.
45. Given `strip_html` receives text with `<...>` tags, then it returns the text with the tags removed and `True`.
46. Given `missing_greeting_fields` receives fields with missing, empty, or whitespace values, then it returns those of `"from"`, `"to"`, and `"message"` in that order.
47. Given translations are loaded, when `en` and `zh` are compared, then they have identical key sets and every `guided.*` key used by the new flow exists in both languages.
48. Given the full suite is run from the repository root with `python -m pytest -q`, then the existing baseline tests and the new tests pass without network access, secrets, or manual steps.

## Interfaces

All names below are exact. File paths are repository-relative.

- `streamlit/utils/wizard.py` (new):
  - `GREETING_STEPS = ["theme", "background", "message", "generate"]`
  - `def start_path(state, path) -> None` — `state` is any `MutableMapping`; `path` is `"greeting"` in this piece; sets `guided_path`, `guided_step = 0`, `guided_generated = False`.
  - `def get_step(state) -> int`
  - `def go_next(state, total) -> None`
  - `def go_back(state) -> None`
  - `def reset_guided(state) -> None` — deletes every key whose name starts with `guided_`.
  - `def progress_fraction(step, total) -> float`
  - `def strip_html(text) -> (clean_text, changed)` — returns `(str, bool)`.
  - `def missing_greeting_fields(fields) -> list[str]` — checks `"from"`, `"to"`, `"message"` in that order.
  - Session-state keys owned by this flow: `guided_path`, `guided_step`, `guided_generated`, `guided_g_theme`, `guided_g_background`, `guided_g_from`, `guided_g_to`, `guided_g_message`, `guided_g_visible`.
  - Stored field widget keys use the pattern `<stored key>_input`, for example `guided_g_from_input`.

- `streamlit/tabs/guided_greeting.py` (new):
  - `def render_step(step: int) -> None`

- `streamlit/tabs/demo_tab.py` (change):
  - `def render() -> None` — existing signature; body is replaced to render the header, chooser, and guided greeting flow.
  - Named UI keys used by the flow: `guided_choose_greeting_btn`, `guided_choose_funnel_btn`, `guided_theme_<theme>`, `guided_generate_btn`, `guided_next_btn`.

- `streamlit/translations.json` (change):
  - Change `app.tabs.demo` to `en: "🚀 Get Started"` and `zh: "🚀 开始使用"`.
  - Add matching `guided.*` keys in both `en` and `zh`, including the exact named keys `guided.header`, `guided.subtitle`, `guided.progress`, `guided.missing_fields`, `guided.choose.funnel_soon`, and `guided.greeting.no_background`.

- `streamlit/app.py`:
  - No new signature. `main()` continues to call `demo_tab.render()` for tab key `"demo"`.

- `streamlit/tabs/create_tab.py` and `streamlit/tabs/funnel_tab.py`:
  - No public interface change. The only allowed internal change is moving existing code into a function that the tab then calls.

- Test files to add:
  - `streamlit/tests/test_wizard.py`
  - `streamlit/tests/test_guided_greeting.py`

## Out of scope
- Custom video URLs as greeting backgrounds.
- Animated QR codes.
- Batch mode.
- URL prefill (`?from=`, `?landing_url=`) for the guided flow.
- Removing the old `demo_tab.*` translation keys.
- Changes to `utils/demo_data.py`.
- Enabling the funnel chooser or implementing the funnel guided path; this piece only shows it disabled with its coming-soon caption.
- Changing the look or behaviour of the Create and Funnel tabs beyond moving existing code into a function they then call.

## Open questions
- The approved design names only `guided.header`, `guided.subtitle`, `guided.progress`, `guided.missing_fields`, `guided.choose.funnel_soon`, and `guided.greeting.no_background`, while requiring every new visible string to use a `guided.*` key. Assumption: all other new visible strings get additional keys under `guided.` in both `en` and `zh`; exact names for those keys are chosen during implementation.
- The approved design does not state the initial value of `guided_g_visible`. Assumption: it starts as `""`.
- The approved design does not state return values for `start_path`, `go_next`, `go_back`, and `reset_guided`. Assumption: each mutates `state` and returns `None`.
