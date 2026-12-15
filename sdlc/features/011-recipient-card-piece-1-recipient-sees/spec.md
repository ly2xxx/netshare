<!-- sdlc stage=spec model=deepseek-v4.1-flash:cloud from=intent.md,docs/recipient-and-stamp.md#rules-for-every-piece,docs/recipient-and-stamp.md#facts-the-plan-must-not-guess,docs/recipient-and-stamp.md#piece-1@12d8efe -->
## Summary
Recipients opening a greeting link with a background now see the greeting letter with that background instead of the plain airmail card. Links without a background keep the current airmail card, and the “Write your own card” action remains available in both cases.

## Behaviour
1. Given a greeting link with `f=A&t=B&m=Hello&th=snowflake&bg=Christmas-Animation1.gif`, when `view_page.render()` runs in an `AppTest`, then exactly one iframe is rendered.
2. Given the same link, when `view_page.render()` runs, then the iframe’s `srcdoc` contains `with-background`.
3. Given the same link, when `view_page.render()` runs, then the iframe’s `srcdoc` contains `B`.
4. Given the same link, when `view_page.render()` runs, then the iframe’s `srcdoc` contains `Hello`.
5. Given the same link, when `view_page.render()` runs, then no `qg-card` is rendered.
6. Given the same link, when `view_page.render()` runs, then the `view_write_own_card` button is present.
7. Given the same link without `bg`, when `view_page.render()` runs, then exactly one `qg-card` is rendered.
8. Given the same link without `bg`, when `view_page.render()` runs, then no background iframe is rendered.
9. Given the same link without `bg`, when `view_page.render()` runs, then the `view_write_own_card` button is present.
10. Given a greeting link with a background and `m=<i>X</i>`, when `view_page.render()` runs, then the iframe’s `srcdoc` contains `&lt;i&gt;X`.
11. Given a greeting link with a background and `m=<i>X</i>`, when `view_page.render()` runs, then the iframe’s `srcdoc` does not contain raw `<i>X`.
12. Given a greeting link with `bg=../../etc/passwd`, when `view_page.render()` runs, then no `with-background` content is rendered.
13. Given a greeting link with `bg=../../etc/passwd`, when `view_page.render()` runs, then rendering completes without raising an exception.
14. Given a greeting link with no message so `decode_greeting_from_url` returns `None`, when `view_page.render()` runs, then the existing invalid-data error is shown and no background iframe is rendered.
15. Given the unmodified `streamlit/tests/test_view_page_card.py`, when pytest runs it, then it passes unchanged.
16. Given the existing test suite, when pytest runs from the repository root, then all existing tests pass.

## Interfaces
### `streamlit/tabs/view_page.py`
```python
def render() -> None  # existing signature and return type unchanged
def render_funnel_view(params: dict) -> None  # unchanged
```
- Add a module-level import of `display_greeting_letter` from `qr.display`.
- In `render()`, greeting branch, call `display_greeting_letter(greeting)` when `greeting.get("background")` is non-empty; otherwise keep the existing `card_html` markdown path unchanged.
- The `view_write_own_card` button remains after either path, unchanged.

### `streamlit/tests/test_view_page_background.py`
- New pytest module for the Behaviour criteria above. No public production interface is added or changed.

## Out of scope
- Changes to the stamp, Send step, Examples download step, Marketing Funnel recipient view, or Batch.
- Changes to `greeting_formats.py`, `qr/generator.py`, `qr/display.py`, `card_html`, `stamp_html`, or new background files.
- New visual direction, new user-facing strings, or translation changes.
- Changes to `streamlit/tests/test_view_page_card.py`.

## Open questions
None.
