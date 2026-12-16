<!-- sdlc stage=spec model=deepseek-v4.1-flash:cloud from=intent.md,docs/text-style.md#rules-for-every-piece,docs/text-style.md#facts-the-plan-must-not-guess,docs/text-style.md#piece-1@b36b84e -->
## Summary
This change makes left the default alignment for new greeting letters in the letter display, greeting creation, QR/link encoding and decoding, and the guided Send step. Explicit center and right choices remain available and round-trip through links, while left is unmarked in greeting data and URLs. Existing default-alignment tests are updated and new tests cover center/right link behavior and the Send step default.

## Behaviour
1. Given an empty greeting dict, when `letter_position({})` is called, then it returns `(0, "left")`.
2. Given a greeting whose `text_align` is not `"left"`, `"center"`, or `"right"`, when `letter_position(greeting)` is called, then the alignment element of its return value is `"left"`.
3. Given a background greeting with no `text_align`, when `display_greeting_letter(greeting)` renders, then the background `.letter-to` and `.letter-body` styles set `text-align: left`.
4. Given a background greeting with an unknown `text_align`, when `display_greeting_letter(greeting)` renders, then the background `.letter-to` and `.letter-body` styles set `text-align: left`.
5. Given a background greeting with `text_align="center"`, when `display_greeting_letter(greeting)` renders, then the background `.letter-to` and `.letter-body` styles set `text-align: center`.
6. Given a background greeting with `text_align="right"`, when `display_greeting_letter(greeting)` renders, then the background `.letter-to` and `.letter-body` styles set `text-align: right`.
7. Given `create_holiday_greeting` is called without `text_align` or with `text_align="left"`, when it returns, then the returned greeting dict has no `text_align` key.
8. Given `create_holiday_greeting` is called with `text_align="center"`, when it returns, then the returned greeting dict has `"text_align": "center"`.
9. Given `create_holiday_greeting` is called with `text_align="right"`, when it returns, then the returned greeting dict has `"text_align": "right"`.
10. Given `build_greeting_qr` is called without `text_align`, when it returns, then the returned greeting URL has no `wa` query parameter.
11. Given `build_greeting_qr` is called with `text_align="center"`, when it returns, then the returned greeting URL has `wa=c`.
12. Given `encode_greeting_to_url` receives a greeting with `text_align="center"`, when it encodes, then the URL has `wa=c`.
13. Given `encode_greeting_to_url` receives a greeting with `text_align="right"`, when it encodes, then the URL has `wa=r`.
14. Given `encode_greeting_to_url` receives a greeting whose `text_align` is `"left"` or absent, when it encodes, then the URL has no `wa` query parameter.
15. Given query parameters with `wa=c`, when `decode_greeting_from_url` decodes them, then the returned greeting has `text_align="center"`.
16. Given query parameters with `wa=r`, when `decode_greeting_from_url` decodes them, then the returned greeting has `text_align="right"`.
17. Given query parameters with `wa=l`, no `wa`, or any other `wa` value, when `decode_greeting_from_url` decodes them, then the returned greeting has no `text_align` key.
18. Given an old greeting link with no `wa`, when decoded and displayed as a background letter, then the background `.letter-body` has `text-align: left`.
19. Given `_init_fields()` runs, when it completes, then `st.session_state["guided_g_text_align"]` is `"left"`.
20. Given the guided Send step with a background and no stored non-left alignment, when `_render_generate_step()` renders its alignment control, then the control's default selection is `"left"`.
21. Given the guided Send step with a background and the alignment control returning `None`, when `_render_generate_step()` resolves the alignment, then the local fallback is `"left"`.
22. Given the guided Send step with a background and the alignment control on `"left"`, when it generates, then the URL has no `wa` query parameter.
23. Given the guided Send step with a background and the alignment control on `"left"`, when it calls `build_greeting_qr` and `display_greeting_letter`, then it passes no `text_align` key to either.
24. Given the guided Send step with no background, when it generates, then the URL has no `wa` query parameter.
25. Given the guided Send step with a background and `text_align="center"` selected, when it generates, then the URL has `wa=c`.
26. Given the guided Send step with a background and `text_align="right"` selected, when it generates, then the URL has `wa=r`.
27. Given the repository test suite, when it is run without network access, secrets, or manual steps, then the existing letter, dear-letter, message-position-link, and guided-message-position tests pass with left defaults, including `letter_position({}) == (0, "left")`, `text-align: left`, and the link case `(35, "left", "wy=35", "wa=")`, the new tests for `wa=c` decoding to `center`, `text_align="center"` encoding `wa=c`, and the Send step's left default pass, and all other existing tests still pass.

## Interfaces
No new public functions or fields are added. Existing signatures and behaviour:

**`streamlit/qr/display.py`**
```python
def letter_position(greeting: Dict) -> tuple[int, str]
def display_greeting_letter(greeting: Dict) -> None
```
`letter_position` returns `"left"` for a missing or unknown `text_align`; `display_greeting_letter` uses that value for the background `.letter-to` and `.letter-body` `text-align` style.

**`streamlit/greeting_formats.py`**
```python
def create_holiday_greeting(
    from_name: str,
    to_name: str,
    message: str,
    theme: str = "general",
    background: str = "",
    text_y: int = 0,
    text_align: str = "left",
) -> Dict

def encode_greeting_to_url(greeting: Dict, base_url: str = GREETING_APP_URL) -> str

def decode_greeting_from_url(query_params: Dict) -> Optional[Dict]
```
`create_holiday_greeting` adds `text_align` only when it is not `"left"`. `encode_greeting_to_url` writes `wa=c` for `"center"`, `wa=r` for `"right"`, and no `wa` for `"left"` or absent. `decode_greeting_from_url` writes `text_align` only for `wa=c` (`"center"`) or `wa=r` (`"right"`); `_ALIGN_PARAMS` remains `{"l": "left", "c": "center", "r": "right"}`.

**`streamlit/tabs/components.py`**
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
    text_align: str = "left",
) -> Tuple[str, bytes, dict]
```

**`streamlit/tabs/guided_greeting.py`**
```python
def _init_fields() -> None
def _render_generate_step() -> None
```
`_init_fields` sets `guided_g_text_align` to `"left"`. `_render_generate_step` uses `"left"` as the local default, uses `st.session_state.get("guided_g_text_align", "left")` as the segmented control default with `"left"` as the `None` fallback, and omits `text_align` from the `position` mapping passed to `build_greeting_qr` and the letter dict when it is `"left"`.

## Out of scope
- `card_html`, `stamp_html`, the stamp image, the Marketing Funnel, Batch, `qr/generator.py`, and the position slider's behaviour.
- Other text-style pieces and style controls, including font, colour, weight, emphasis, new fonts, and new colours.
- New alignment options or new translation strings.
- Changes to plain recipient card markup or the plain letter `.letter-to` left rule.

## Open questions
None.
