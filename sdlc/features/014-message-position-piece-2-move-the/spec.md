<!-- sdlc stage=spec model=deepseek-v4.1-flash:cloud from=intent.md,docs/message-position.md#rules-for-every-piece,docs/message-position.md#facts-the-plan-must-not-guess,docs/message-position.md#done,docs/message-position.md#piece-2@2f61b2a -->
## Summary
Piece 2 adds Send-step controls for a background letter so the sender can move the message from 0 to 100 and align it left, centre or right, with the letter preview and generated URL updating. Non-default `text_y` and `text_align` values travel as `wy` and `wa` in greeting links, while defaults and old links keep today’s output. The QR builder passes these values through, and English and Chinese labels are added.

## Behaviour
1. Given an `AppTest` of the Send step with a non-empty background, when it runs, then the `guided_g_text_y_input` slider and the `guided_g_text_align_input` segmented control are present.
2. Given an `AppTest` of the Send step with a non-empty background, when the slider is set to 60 and the segmented control to `right`, then the shown URL contains `wy=60` and `wa=r`.
3. Given an `AppTest` of the Send step with a non-empty background, when the slider is set to 60 and the segmented control to `right`, then the background letter’s `srcdoc` contains `flex-grow: 60` and `text-align: right`.
4. Given an `AppTest` of the Send step with a non-empty background and default `guided_g_text_y=0` and `guided_g_text_align="center"`, when it generates, then the shown URL contains neither `wy` nor `wa`.
5. Given an `AppTest` of the Send step with a non-empty background and default `guided_g_text_y=0` and `guided_g_text_align="center"`, when it generates, then the background letter’s `srcdoc` has the default top space `flex-grow: 0`, bottom space `flex-grow: 100`, and `text-align: center`.
6. Given an `AppTest` of the Send step with no background, when it runs, then neither the `guided_g_text_y_input` slider nor the `guided_g_text_align_input` segmented control is present.
7. Given an `AppTest` of the Send step with no background, when it generates, then the shown URL contains neither `wy` nor `wa`.
8. Given a greeting with `text_y=35` and `text_align="left"`, when it is encoded and then decoded, then the decoded dict has `text_y=35` and `text_align="left"`.
9. Given a greeting with default `text_y=0` and `text_align="center"`, when it is encoded, then the URL contains neither `wy` nor `wa`.
10. Given a greeting with `text_y=0` and `text_align="left"`, when it is encoded, then the URL contains `wa=l` and does not contain `wy`.
11. Given a greeting with `text_y=35` and `text_align="center"`, when it is encoded, then the URL contains `wy=35` and does not contain `wa`.
12. Given a link with `wy=500`, when it is decoded, then the decoded dict has `text_y=100`.
13. Given a link with `wy=abc`, when it is decoded, then the decoded dict has no `text_y` key.
14. Given a link with `wa=z`, when it is decoded, then the decoded dict has no `text_align` key.
15. Given a link without `wy` and `wa`, when it is decoded, then the decoded dict has no `text_y` and no `text_align` keys.
16. Given an old-style link carrying `f`, `t`, `m` or `mc`, `th`, and `bg`, when it is decoded, then the existing fields decode as today and no `text_y` or `text_align` keys are added.
17. Given `build_greeting_qr(..., text_y=35, text_align="right")`, when it is called, then the returned URL contains `wy=35` and `wa=r`.
18. Given `build_greeting_qr` is called with default `text_y=0` and `text_align="center"`, when it is called, then the returned URL contains neither `wy` nor `wa`.
19. Given `streamlit/translations.json`, when loaded, then the `en` object contains `guided.flow.position.label` = `"Move the message up or down"`, `guided.flow.position.help` = `"0 sits under To and From. 100 sits just above the date."`, `guided.flow.position.align` = `"Line up the message"`, `guided.flow.position.align_left` = `"Left"`, `guided.flow.position.align_center` = `"Centre"`, and `guided.flow.position.align_right` = `"Right"`.
20. Given `streamlit/translations.json`, when loaded, then the `zh` object contains `guided.flow.position.label` = `"上下移动祝福语"`, `guided.flow.position.help` = `"0 在收件人和寄件人下方，100 在日期上方。"`, `guided.flow.position.align` = `"祝福语对齐"`, `guided.flow.position.align_left` = `"左"`, `guided.flow.position.align_center` = `"居中"`, and `guided.flow.position.align_right` = `"右"`.
21. Given the changed screen files `streamlit/app.py` and `streamlit/tabs/*.py`, when `streamlit/tests/test_theme_config.py` runs, then it passes with no colour literal added.
22. Given the full `streamlit/tests/` suite, when it runs offline, then all pre-existing tests pass.

## Interfaces

### `streamlit/greeting_formats.py`
```python
def create_holiday_greeting(
    from_name: str,
    to_name: str,
    message: str,
    theme: str = "general",
    background: str = "",
    text_y: int = 0,
    text_align: str = "center",
) -> Dict
```
Adds `"text_y"` and `"text_align"` to the returned dict only when each value differs from its default.

```python
def encode_greeting_to_url(greeting: Dict, base_url: str = GREETING_APP_URL) -> str
```
Signature unchanged. Adds `wy=<int>` for a non-default `text_y`, and `wa=l` or `wa=r` for `text_align` of `left` or `right`; writes neither for `0` / `center`.

```python
def decode_greeting_from_url(query_params: Dict) -> Optional[Dict]
```
Signature unchanged. Reads `wy` as all digits, then clamps to 0–100; reads `wa` as `l`, `c`, or `r`; sets `text_y` and `text_align` only when non-default. Invalid or missing values leave those keys absent. This module must not import `qr.display`.

### `streamlit/tabs/components.py`
```python
def build_greeting_qr(
    from_name: str,
    to_name: str,
    message: str,
    theme: str,
    background: str = "",
    visible_message: str = "",
    all_sides: bool = False,
    text_y: int = 0,
    text_align: str = "center",
) -> Tuple[str, bytes, dict]
```
Passes `text_y` and `text_align` into `create_holiday_greeting`.

### `streamlit/tabs/guided_greeting.py`
```python
def _init_fields() -> None
```
Sets `guided_g_text_y` to `0` and `guided_g_text_align` to `"center"` with `setdefault`.

```python
def _render_generate_step() -> None
```
When `background` is non-empty, after the `guided_g_all_sides_input` checkbox and before `build_greeting_qr`, draws:
- `st.slider` with label `_("guided.flow.position.label")`, min `0`, max `100`, `value=guided_g_text_y`, `step=5`, `key="guided_g_text_y_input"`, `help=_("guided.flow.position.help")`.
- `st.segmented_control` with label `_("guided.flow.position.align")`, options `["left", "center", "right"]`, `default=guided_g_text_align`, `required=True`, `key="guided_g_text_align_input"`, and a `format_func` mapping those values to `guided.flow.position.align_left`, `guided.flow.position.align_center`, and `guided.flow.position.align_right`.

Writes the control values back to `guided_g_text_y` and `guided_g_text_align`, passes them to `build_greeting_qr`, and includes `"text_y"` and `"text_align"` in the dict passed to `display_greeting_letter`. With no background, draws neither control.

### `streamlit/translations.json`
Add these keys in both `en` and `zh`:
- `guided.flow.position.label`: `"Move the message up or down"` / `"上下移动祝福语"`
- `guided.flow.position.help`: `"0 sits under To and From. 100 sits just above the date."` / `"0 在收件人和寄件人下方，100 在日期上方。"`
- `guided.flow.position.align`: `"Line up the message"` / `"祝福语对齐"`
- `guided.flow.position.align_left`: `"Left"` / `"左"`
- `guided.flow.position.align_center`: `"Centre"` / `"居中"`
- `guided.flow.position.align_right`: `"Right"` / `"右"`

## Out of scope
- Changing a letter with no background, the plain recipient `card_html`, or the airmail look: same border, overlay, text, shadow, fonts, colours, and background files.
- Moving To and From, the date footer, or the theme icon.
- Dragging the message with a pointer.
- New background images, the stamp image, the Marketing Funnel in `streamlit/tabs/funnel_tab.py`, Batch, or `qr/generator.py`.

## Open questions
None.
