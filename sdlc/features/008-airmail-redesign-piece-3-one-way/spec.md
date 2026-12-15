<!-- sdlc stage=spec model=deepseek-v4.1-flash:cloud from=intent.md,docs/airmail-redesign.md#rules-for-every-piece,docs/airmail-redesign.md#facts-the-plan-must-not-guess,docs/airmail-redesign.md#done,docs/airmail-redesign.md#piece-3@1f2950a -->
## Summary
The Create Greeting tab and its module are retired, leaving the four-step Write a card flow as the single card-writing path while `?tab=create` and legacy numeric links still resolve to Write a card or Scan. Look gains video-link handling that preserves linked video/private backgrounds, Send passes the four-side label choice to QR generation, and the funnel path adopts the same stepper/navigation row without the old progress UI.

## Behaviour
1. Given `utils.navigation.ALL_TABS`, when read, then it equals `["demo", "scan", "examples", "funnel", "batch", "about"]`.
2. Given a URL with `?tab=create`, when `initial_tab` resolves it, then it returns `"demo"`.
3. Given a URL with `?_tab=1`, when `initial_tab` resolves it, then it returns `"demo"`.
4. Given a URL with `?_tab=2`, when `initial_tab` resolves it, then it returns `"scan"`.
5. Given URL params containing a non-empty `from` or `message` and no explicit `_tab`/`tab` value that resolves elsewhere, when `initial_tab` is called, then it returns `"demo"`.
6. Given URL params containing `from`, `to`, `message`, `theme`, and an accepted `background`, when `prefill_from_params` is called for the first time, then `guided_g_from`, `guided_g_to`, `guided_g_message`, `guided_g_theme`, and `guided_g_background` match those params and `guided_prefilled` is true.
7. Given URL params contain both `message` and `url`, when `prefill_from_params` runs, then `guided_g_message` equals the `message` value followed by `"\n"` and the `url` value.
8. Given URL params omit a guided field, when `prefill_from_params` runs, then that field’s prior `guided_g_*` value is unchanged.
9. Given `guided_prefilled` is already true, when `prefill_from_params` is called again, then the guided fields and `guided_step` are unchanged.
10. Given accepted prefill data, when `prefill_from_params` completes, then `guided_step` equals `2` (Words).
11. Given `prefill_from_params` returns one or more warnings, when the Write a card tab renders, then a warning is displayed.
12. Given a `background` param that is not a web URL, not a name in `gifs`, and not a private name in `kept`, when `prefill_from_params` runs, then `guided_g_background` is not set to it and the returned list is non-empty.
13. Given a `background` param that is a private `keep/` name in `kept`, when `prefill_from_params` runs, then `guided_g_background` is set to that name and no warning for it is returned.
14. Given an AppTest URL with `?from=A&to=B&message=Hi`, when the app opens, then the Write a card Words step displays `A`, `B`, and `Hi`.
15. Given the Look step, when rendered, then the background selectbox contains the option for “Use a video link” and the `guided_g_video_url_input` input can be shown.
16. Given a valid video URL, when checked by `check_background_url`, then the status is `"valid"` and `guided_g_background` can be set to that URL.
17. Given an invalid video URL, when checked by `check_background_url`, then the status is `"invalid"` and `guided_g_background` is not set to that URL.
18. Given an empty video URL input, when checked by `check_background_url`, then the status is `None` and `guided_g_background` is not set from that empty video input.
19. Given `guided_g_background` holds a valid video URL, when the Look step renders without a selectbox change, then `guided_g_background` still equals that URL.
20. Given `guided_g_background` holds a private `keep/` name, when the Look step renders without a selectbox change, then `guided_g_background` still equals that private name.
21. Given the background selectbox is changed to a gif name or the translated no-background option, when the Look step renders, then `guided_g_background` equals the selected option.
22. Given the Send step, when rendered, then the checkbox `guided_g_all_sides_input` labelled “Print the label on all four sides” is present.
23. Given `guided_g_all_sides_input` is checked, when the Send step builds the QR, then `components.build_greeting_qr` is called with `all_sides=True`.
24. Given `guided_g_all_sides_input` is missing or unchecked, when the Send step builds the QR, then `components.build_greeting_qr` is called with `all_sides=False`.
25. Given `guided_path` is `"funnel"`, when the funnel path renders, then the stepper shows the translated labels “Content”, “Offer”, “Branding”, “Get QR” with the current step matching `guided_step`.
26. Given `guided_path` is `"funnel"`, when the funnel path renders, then no progress bar and no “Step n of 4” caption are shown.
27. Given a funnel step’s required fields are missing, when the funnel navigation row renders, then `guided_next_btn` is disabled.
28. Given a funnel step’s required fields are filled, when the funnel navigation row renders, then `guided_next_btn` is enabled.
29. Given `guided_path` is `"funnel"`, when the navigation row renders, then the Back, Next, and Start over buttons use `guided_back_btn`, `guided_next_btn`, and `guided_start_over_btn`.
30. Given the repository, when inspected, then `streamlit/tabs/create_tab.py` is absent.
31. Given `streamlit/tabs/components.py`, when inspected, then `render_qr_generation_flow`, `render_theme_selector`, and `validate_custom_url_callback` are absent.
32. Given `guided_greeting._render_theme_step`, when its signature is inspected, then it has no `emoji` parameter.
33. Given `guided_g_from` has been changed, when the Start over control is used, then `guided_g_from` equals the seasonal sample `from` value from `get_seasonal_demo()`.
34. Given the repository test suite, when `python -m pytest -q` is run from the repository root, then all tests pass.

## Interfaces
### `streamlit/utils/navigation.py`
```python
ALL_TABS = ["demo", "scan", "examples", "funnel", "batch", "about"]
LEGACY_TAB_ORDER = ["demo", "create", "scan", "examples", "funnel", "batch", "about"]

def visible_tabs(show_batch: bool) -> list[str]: ...
def _resolve(value: Any, visible: Sequence[str]) -> Optional[str]: ...
def initial_tab(params: Mapping, visible: Sequence[str], remembered: Optional[str] = None) -> str: ...
```
`_resolve` uses `LEGACY_TAB_ORDER` for digit values and maps `"create"` to `"demo"`. `initial_tab` returns `"demo"` for non-empty `from` or `message` when no explicit `_tab`/`tab` value resolves.

### `streamlit/utils/wizard.py`
```python
def prefill_from_params(state, params, gifs, kept) -> list[str]: ...
```
Sets `guided_g_from`, `guided_g_to`, `guided_g_message`, `guided_g_theme`, and `guided_g_background` from `from`, `to`, `message` plus `url`, `theme`, and `background` once (`guided_prefilled`), sets `guided_step` to Words (`2`), and returns background rejection warnings.

### `streamlit/tabs/components.py`
```python
def check_background_url(url) -> tuple[str | None, str]: ...
```
Returns status `"valid"`, `"invalid"`, or `None`, with a message string. Remove `render_qr_generation_flow`, `render_theme_selector`, and `validate_custom_url_callback`.

### `streamlit/tabs/demo_tab.py`
```python
def render() -> None: ...
def _can_go_next() -> bool: ...
def _render_navigation(step: int) -> None: ...
def _render_funnel_path() -> None: ...
```
`render()` calls `prefill_from_params` and shows returned warnings. `_can_go_next()` accounts for the active path’s required fields. `_render_navigation(step)` renders the same navigation row for greeting and funnel paths. `_render_funnel_path()` no longer calls `st.progress` or renders the `guided.progress` caption.

### `streamlit/tabs/guided_greeting.py`
```python
def _render_theme_step() -> None: ...
def _render_background_step() -> None: ...
def _render_generate_step() -> None: ...
```
`_render_theme_step` has no `emoji` parameter. `_render_background_step` renders `guided_g_background_select` with the “Use a video link” option and `guided_g_video_url_input`, using `components.check_background_url`. `_render_generate_step` passes `all_sides=bool(st.session_state.get("guided_g_all_sides_input", False))` to `components.build_greeting_qr`.

### `streamlit/translations.json`
```text
guided.flow.funnel_steps.content = "Content" / "内容"
guided.flow.funnel_steps.offer = "Offer" / "优惠"
guided.flow.funnel_steps.branding = "Branding" / "品牌"
guided.flow.funnel_steps.generate = "Get QR" / "生成二维码"
```

### `streamlit/tabs/create_tab.py`
Delete the file.

### `streamlit/tests/test_greeting_qr_builder.py`
Delete `test_render_qr_generation_flow_calls_build_greeting_qr`.

## Out of scope
- The Marketing Funnel tab’s own form.
- The funnel recipient view (`render_funnel_view`).
- Batch, Examples, About, and NetShare (`netshare/`).
- QR encoding (`greeting_formats.py`) and the animated QR.
- New visual-system, palette, font, or CSS work beyond reusing the existing airmail stepper and navigation row.

## Open questions
- The approved design gives the visible strings “Use a video link” and “Print the label on all four sides” but not the exact `translations.json` key names for those labels or for the background/video warning messages. Assumption: add new keys in both `en` and `zh` following the existing `guided.*` naming pattern.
- The design says `initial_tab` opens `"demo"` when `from` or `message` is present but does not state precedence against explicit `_tab`/`tab` values. Assumption: a valid explicit `_tab`/`tab` still wins; non-empty `from` or `message` selects `"demo"` when no explicit tab resolves, ahead of a remembered tab.
- The message type returned by `check_background_url` is not stated. Assumption: the message is a `str` and may be empty when the status is `None`.
