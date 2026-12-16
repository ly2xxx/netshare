<!-- sdlc stage=spec model=deepseek-v4.1-flash:cloud from=intent.md,docs/text-style.md#rules-for-every-piece,docs/text-style.md#facts-the-plan-must-not-guess,docs/text-style.md#done,docs/text-style.md#piece-3@89d1b59 -->
## Summary
Adds text size, text style, bold, and italic controls to the Send step and carries non-default values through greeting links and the letter dict so recipients see the same styling. Defaults remain absent from the greeting dict, URL, and markup, and only `.letter-to`, `.letter-body`, and `.letter-from` are affected.

## Behaviour
1. Given a call to `create_holiday_greeting` with `text_size=100`, `text_font="clean"`, `text_bold=False`, and `text_italic=False`, when the returned greeting dict is inspected, then it contains no `text_size`, `text_font`, `text_bold`, or `text_italic` key.
2. Given a call to `create_holiday_greeting` with `text_size=120`, `text_font="handwritten"`, `text_bold=True`, and `text_italic=True`, when the returned greeting dict is inspected, then it contains `text_size` 120, `text_font` `"handwritten"`, `text_bold` `True`, and `text_italic` `True`.
3. Given a greeting dict with no non-default styling keys, when `encode_greeting_to_url` is called, then the returned URL query contains no `ws`, `wf`, `wb`, or `wi` parameter.
4. Given a greeting dict with `text_size=120`, `text_font="handwritten"`, `text_bold=True`, and `text_italic=True`, when `encode_greeting_to_url` is called, then the returned URL query contains `ws=120`, `wf=h`, `wb=1`, and `wi=1`.
5. Given a greeting dict with `text_font="classic"`, when `encode_greeting_to_url` is called, then the returned URL query contains `wf=c`.
6. Given a greeting dict with `text_size=500`, when `encode_greeting_to_url` is called, then the returned URL query contains `ws=160`.
7. Given a greeting dict with `text_size=79`, when `encode_greeting_to_url` is called, then the returned URL query contains `ws=80`.
8. Given a greeting dict with `text_size=100`, when `encode_greeting_to_url` is called, then the returned URL query contains no `ws` parameter.
9. Given a greeting dict whose `text_font` is neither `"classic"` nor `"handwritten"`, whose `text_bold` is not `True`, or whose `text_italic` is not `True`, when `encode_greeting_to_url` is called, then the corresponding `wf`, `wb`, or `wi` parameter is absent.
10. Given query parameters containing a non-empty `m` plus `ws=120`, `wf=h`, `wb=1`, and `wi=1`, when `decode_greeting_from_url` is called, then the returned dict contains `text_size` 120, `text_font` `"handwritten"`, `text_bold` `True`, and `text_italic` `True`.
11. Given query parameters containing a non-empty `m` plus `wf=c`, when `decode_greeting_from_url` is called, then the returned dict contains `text_font` `"classic"`.
12. Given query parameters containing a non-empty `m` plus `ws=500`, when `decode_greeting_from_url` is called, then the returned dict contains `text_size` 160.
13. Given query parameters containing a non-empty `m` plus `ws=79`, when `decode_greeting_from_url` is called, then the returned dict contains `text_size` 80.
14. Given query parameters containing a non-empty `m` plus `ws=100`, when `decode_greeting_from_url` is called, then the returned dict contains no `text_size` key.
15. Given query parameters containing a non-empty `m` plus `ws=abc`, `wf=z`, `wb=yes`, and `wi=yes`, when `decode_greeting_from_url` is called, then the returned dict contains no `text_size`, `text_font`, `text_bold`, or `text_italic` key.
16. Given query parameters containing a non-empty `m` with no `ws`, `wf`, `wb`, or `wi`, when `decode_greeting_from_url` is called, then the returned dict contains no `text_size`, `text_font`, `text_bold`, or `text_italic` key.
17. Given a greeting created with `text_size=120`, `text_font="handwritten"`, `text_bold=True`, and `text_italic=True`, when it is encoded to a URL and decoded back, then the decoded dict contains the same four non-default values.
18. Given a greeting created with default styling, when it is encoded to a URL and decoded back, then the decoded dict contains no `text_size`, `text_font`, `text_bold`, or `text_italic` key.
19. Given `build_greeting_qr` is called with `text_size=120`, `text_font="classic"`, `text_bold=True`, and `text_italic=True`, when it returns, then the returned URL query contains `ws=120`, `wf=c`, `wb=1`, and `wi=1`.
20. Given `build_greeting_qr` is called with default styling, when it returns, then the returned URL query contains no `ws`, `wf`, `wb`, or `wi` parameter.
21. Given the Send step is rendered for a card with or without a background, when the controls are inspected, then the text size slider, text style segmented control, and emphasis segmented control are present after the all-sides checkbox and, when a background exists, before the position controls.
22. Given fresh guided state, when the Send step is rendered, then the text size slider shows 100, the text style selection is Clean, and the emphasis selection is empty.
23. Given the sender sets 120, Classic, and Bold on the Send step, when the step reruns, then `guided_g_text_size` is 120, `guided_g_text_font` is `"classic"`, `guided_g_text_bold` is `True`, and `guided_g_text_italic` is `False`.
24. Given the Send step has no background and the sender sets 120, Classic, and Bold, when the step is rendered, then the shown URL query contains `ws=120`, `wf=c`, and `wb=1`, and the letter markup contains `--letter-scale: 1.2`, `--letter-font: 'Lora', serif`, and `--letter-weight: 700`.
25. Given the Send step has default styling, when the step is rendered, then the shown URL query contains no `ws`, `wf`, `wb`, or `wi` parameter and the letter markup contains no `--letter-scale`, `--letter-font`, `--letter-weight`, or `--letter-style`.
26. Given `streamlit/translations.json` is loaded for `en` and `zh`, when each new text-style key is read, then it has the exact value listed in Interfaces.
27. Given `streamlit/greeting_formats.py` is parsed, when its imports are inspected, then it does not import `qr.display`.
28. Given the existing test suite, when pytest runs, then all existing tests pass.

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
    text_align: str = "left",
    text_size: int = 100,
    text_font: str = "clean",
    text_bold: bool = False,
    text_italic: bool = False,
) -> Dict

def encode_greeting_to_url(greeting: Dict, base_url: str = GREETING_APP_URL) -> str

def decode_greeting_from_url(query_params: Dict) -> Optional[Dict]
```

`streamlit/greeting_formats.py` must not import `qr.display`.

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
    text_align: str = "left",
    text_size: int = 100,
    text_font: str = "clean",
    text_bold: bool = False,
    text_italic: bool = False,
) -> Tuple[str, bytes, dict]
```

### `streamlit/tabs/guided_greeting.py`

```python
def _init_fields() -> None
def _render_generate_step() -> None
```

Session-state keys added or changed:

```text
guided_g_text_size: int          default 100
guided_g_text_font: str          default "clean"
guided_g_text_bold: bool         default False
guided_g_text_italic: bool       default False
```

Widget keys:

```text
guided_g_text_size_input
guided_g_text_font_input
guided_g_text_emphasis_input
```

### `streamlit/translations.json`

Add under `en` and `zh`:

```text
guided.flow.text.size = "Text size" / "文字大小"
guided.flow.text.font = "Text style" / "字体"
guided.flow.text.font_clean = "Clean" / "简洁"
guided.flow.text.font_classic = "Classic" / "经典"
guided.flow.text.font_handwritten = "Handwritten" / "手写"
guided.flow.text.emphasis = "Emphasis" / "强调"
guided.flow.text.bold = "Bold" / "粗体"
guided.flow.text.italic = "Italic" / "斜体"
```

## Out of scope
- No changes to `card_html`, `stamp_html`, the stamp image, the date footer, or the plain recipient card.
- No changes to the Marketing Funnel, Batch, `qr/generator.py`, or the position slider's behaviour.
- No new colours, themes, or font packages; the existing Lora and Caveat assets and `qr/display.py` styling rules from piece 2 are consumed as-is.
- No network access, secrets, or manual steps in tests.

## Open questions
None
