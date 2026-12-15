<!-- sdlc stage=spec model=deepseek-v4.1-flash:cloud from=intent.md,docs/message-position.md#rules-for-every-piece,docs/message-position.md#facts-the-plan-must-not-guess,docs/message-position.md#piece-1@1989cd9 -->
## Summary
Changes the background branch of `display_greeting_letter` in `streamlit/qr/display.py` so a background letter lays out its picture and message as a flex column: local images keep their aspect ratio, and the message sits between top and bottom using optional `text_y`/`text_align` values. Letters without a background and the plain recipient card stay unchanged, and the existing airmail styling is preserved.

## Behaviour
1. Given a background greeting with `background` set to `"seeberger.jpg"` from `streamlit/gif/seeberger.jpg`, when `display_greeting_letter` renders it, then the background container’s inline style contains `aspect-ratio: 1752 / 2336` and `max-width: calc(560px * 1752 / 2336)`.
2. Given a background greeting with an `http(s)` video or web `background`, when rendered, then the background container has the background flex layout and no `aspect-ratio` property.
3. Given a path Pillow cannot open, when `_image_size(path)` is called, then it returns `None`.
4. Given any background greeting, when rendered, then the background container has `display: flex; flex-direction: column`, keeps `min-height: 400px`, and has `margin: 20px auto 0`.
5. Given a background greeting with no `text_y` and no `text_align`, when rendered, then the order is `.letter-header`, first `.letter-space` with `flex-grow: 0`, `.letter-body` with `text-align: center`, second `.letter-space` with `flex-grow: 100`, `.letter-footer`; and `.letter-header` has `margin-bottom: 12px`.
6. Given a background greeting with `text_y=40` and `text_align="right"`, when rendered, then the first `.letter-space` has `flex-grow: 40`, the second has `flex-grow: 60`, and `.letter-body` has `text-align: right`.
7. Given a background greeting with `text_align` set to `"left"`, `"center"`, or `"right"`, when rendered, then `.letter-body` has the matching `text-align` value.
8. Given `letter_position` is called with `text_y=150` and `text_y=-5`, when the results are read, then `y` is `100` and `0` respectively.
9. Given `letter_position` is called with `text_y` values `"x"`, `None`, or `40.5`, when each result is read, then `y` is `0`.
10. Given `letter_position` is called with `text_align` values `"justify"`, `"x"`, or `None`, when each result is read, then `align` is `"center"`.
11. Given a background greeting with message `"Hello"`, when rendered, then `.letter-body` text starts with `"Hello"` and there is no whitespace between the opening `.letter-body` tag and `"Hello"`.
12. Given a background greeting with `message=""`, when rendered, then `.letter-body` has no text and no leading blank line.
13. Given a background letter, when rendered, then `.letter-body` has `margin-bottom: 0` and `z-index: 2`, while `.letter-watermark` has `z-index: 1`.
14. Given a background letter, when rendered, then `.letter-footer` appears after the second `.letter-space` and `.letter-body`, and the background `.letter-footer` has `bottom: auto; left: auto; margin-top: 12px`.
15. Given a greeting with no `background`, when `display_greeting_letter` renders it, then its output contains no `letter-space` and no `aspect-ratio`, and it follows the existing `st.markdown` branch unchanged.
16. Given a rendered background letter, when its CSS is inspected, then it contains an `@media (max-width: 420px)` rule setting `.letter-container { padding: 1.25rem; }` and `.letter-body { font-size: 1.05em; line-height: 1.45; }`.
17. Given the changed rendering, when `tests/test_letter_stationery_style.py` and `tests/test_link_safety.py` run, then both pass, preserving the existing airmail colours, overlay, shadow, fonts, and text escaping.
18. Given `app.py` and `tabs/*.py`, when `tests/test_theme_config.py` runs, then it passes, so no screen adds a colour literal.
19. Given the existing test suite, when pytest runs, then all existing tests pass.

## Interfaces
All code changes are in `streamlit/qr/display.py`.

```python
def _image_size(path: str) -> Optional[Tuple[int, int]]:
    """Return Pillow's Image.open(path).size, or None on any error."""


def letter_position(greeting: Dict) -> tuple[int, str]:
    """Return (y, align): y is an int clamped to 0..100 and is 0 for a
    non-integer; align is one of "left", "center", "right" and is "center"
    otherwise. A missing key gives (0, "center")."""


def display_greeting_letter(greeting: Dict) -> None:
    """Unchanged signature. In the background branch only, read
    greeting.get("text_y") and greeting.get("text_align") and use
    _image_size for local image files."""
```

Background-branch HTML/CSS contract in the same function:

- Container inline style additions: `display: flex; flex-direction: column; margin: 20px auto 0;`, keeping `min-height: 400px`.
- Local image only, when `_image_size(path)` is not `None`: `aspect-ratio: W / H; max-width: calc(560px * W / H);`.
- Spacers: `<div class="letter-space" style="flex-grow: A"></div>` and `<div class="letter-space" style="flex-grow: B"></div>`, where `A` is the position and `B` is `100 - A`.
- Message: `<div class="letter-body" style="text-align: ALIGN">{message_html}</div>`, with no whitespace between the opening tag and `{message_html}`, or before `</div>`.
- Background-only CSS: `.letter-space { min-height: 0; }`, `.letter-header { margin-bottom: 12px; }`, `.letter-body { margin-bottom: 0; z-index: 2; }`, `.letter-footer { bottom: auto; left: auto; margin-top: 12px; }`.
- Narrow-width CSS: `@media (max-width: 420px) { .letter-container { padding: 1.25rem; } .letter-body { font-size: 1.05em; line-height: 1.45; } }`.
- Frame remains `components.html(html_content, height=600, scrolling=True)`.

`create_holiday_greeting`, `encode_greeting_to_url`, `decode_greeting_from_url`, and `build_greeting_qr` signatures are unchanged; this piece only reads optional `text_y` and `text_align` keys on the `greeting` dict supplied to `display_greeting_letter`.

## Out of scope
- Sender-facing controls for choosing message position or alignment, and pointer dragging.
- URL encoding/decoding or schema changes for `text_y` and `text_align`.
- Changing the plain no-background `st.markdown` letter branch or the `card_html` recipient card.
- The Marketing Funnel (`render_funnel_view`, `funnel_tab.py`), Batch, `qr/generator.py`, the stamp image, new background files, or a new visual direction.
- Content-aware placement, face detection or logo detection.
- Changing the `components.html` height or scrolling behaviour.
- New user-facing strings or translation keys for position and alignment.

## Open questions
None. The approved design settles the intent’s questions: `text_y` and `text_align` are optional caller-supplied keys defaulting to `(0, "center")`; all background letters use the layout while only local image files receive an aspect ratio; and the approved `seeberger.jpg` reference with default top-centre placement defines acceptance.
