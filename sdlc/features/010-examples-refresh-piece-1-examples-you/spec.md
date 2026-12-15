<!-- sdlc stage=spec model=deepseek-v4.1-flash:cloud from=intent.md,docs/examples-refresh.md#rules-for-every-piece,docs/examples-refresh.md#facts-the-plan-must-not-guess,docs/examples-refresh.md#piece-1@747e31f -->
## Summary
The Examples tab becomes a scannable gallery: seven examples in the approved order, each opening to its letter with background on the left and its QR stamp, download, and Scan QR Code tip on the right. Only open examples build QR codes or letters, new copy is available in English and Chinese, and the tab drops the `main-header` markup and old detail lines.

## Behaviour
1. Given the Examples tab is rendered, when the page is inspected, then `at.title[0].value` is `_("examples_tab.header")`.
2. Given the Examples tab is rendered, when the page HTML is inspected, then no element with class `main-header` is present.
3. Given the Examples tab is rendered, when the page text is inspected, then the intro text is `_("examples_tab.intro")`.
4. Given `streamlit/translations.json` is loaded for `en`, when `examples_tab.intro` is read, then its value is `Open an example to see the card its QR code opens. Download the code, then upload it in Scan QR Code to try it.`
5. Given `streamlit/translations.json` is loaded for `zh`, when `examples_tab.intro` is read, then its value is `打开一个示例，查看其二维码打开的卡片。下载二维码，然后在“扫描二维码”中上传试试。`
6. Given `streamlit/translations.json` is loaded for `en`, when `examples_tab.download` is read, then its value is `Download QR code`.
7. Given `streamlit/translations.json` is loaded for `zh`, when `examples_tab.download` is read, then its value is `下载二维码`.
8. Given `streamlit/translations.json` is loaded for `en`, when `examples_tab.scan_tip` is read, then its value is `To try it, upload this file in Scan QR Code.`
9. Given `streamlit/translations.json` is loaded for `zh`, when `examples_tab.scan_tip` is read, then its value is `要试一试，请在“扫描二维码”中上传此文件。`
10. Given the Examples tab is rendered, when expanders are inspected, then the seven expander keys appear in order `examples_open_christmas`, `examples_open_newyear`, `examples_open_wedding`, `examples_open_farewell`, `examples_open_valentine`, `examples_open_marketing`, `examples_open_mission`.
11. Given any example expander is inspected, when its label is read, then it equals `_(example["title"])`.
12. Given all example expanders are closed, when `render()` runs, then no download button for any example is present.
13. Given all example expanders are closed, when `render()` runs, then `build_greeting_qr` is not called.
14. Given all example expanders are closed, when `render()` runs, then `display_greeting_letter` is not called.
15. Given exactly one example expander is open, when `render()` runs, then `build_greeting_qr` is called exactly once with that example’s `from_name`, `to_name`, `message`, `theme`, `background`, `visible_message` or `""`, and `all_sides`.
16. Given exactly one example expander is open, when `render()` runs, then `display_greeting_letter` is called with that example’s `to`, `from`, `message`, `theme`, `background`, and `created` equal to today’s ISO date.
17. Given exactly one example expander is open, when `render()` runs, then `stamp_html` is called with the built PNG bytes, that example’s `to`, `THEME_ICONS.get(theme) or "✉️"`, and today’s ISO date.
18. Given exactly one example expander is open, when `render()` runs, then the expander body creates a left column containing `display_greeting_letter` and a right column containing the stamp, download button, and Scan QR Code tip.
19. Given exactly one example expander is open, when `render()` runs, then its download button has label `_("examples_tab.download")`, `data=png`, `file_name=f"example-{key}.png"`, `mime="image/png"`, `key=f"examples_download_{key}"`, `type="secondary"`, `on_click=log_download`, and `args=(file_name,)`.
20. Given exactly one example expander is open, when `render()` runs, then a caption using `_("examples_tab.scan_tip")` is present under the stamp/download.
21. Given `examples_open_christmas` is open, when `render()` runs, then exactly one secondary download button with key `examples_download_christmas` exists and the page contains a `qg-stamp`.
22. Given `examples_open_christmas` is open, when the `examples_download_christmas` button is clicked, then monkeypatched `log_download` is called with `example-christmas.png`.
23. Given `EXAMPLES` is inspected, when each non-empty, non-http background is checked, then it is in `get_all_available_backgrounds()[0]`.
24. Given each example in `EXAMPLES`, when its `build_greeting_qr` PNG is decoded with zxing as Scan does and passed to `parse_greeting`, then the returned `from`, `to`, `message`, `theme`, and `background` equal the example’s values, with an empty background treated as `""`.
25. Given `streamlit/tabs/examples_tab.py`, when its direct calls are inspected, then it does not call `generate_qr_code`, `create_holiday_greeting`, `encode_greeting_to_url`, or `display_qr_with_protection`.
26. Given `streamlit/tabs/examples_tab.py`, when its translation-key usage is inspected, then it does not read `common.labels.from`, `common.labels.to`, or `create_tab.step1.title`.
27. Given `streamlit/tabs/examples_tab.py`, when the theme test scans `tabs/*.py`, then it adds no colour literal outside the allowed set and no inline style.
28. Given the existing test suite, when it is run, then all pre-existing tests pass.

## Interfaces
### `streamlit/tabs/examples_tab.py`

Add a module-level tuple in this exact order:

```python
EXAMPLES: tuple[dict, ...]
```

Each dict contains:

```python
# "key": str
# "title": str        # translation key: examples_tab.<key>.title
# "from": str         # translation key: examples_tab.<key>.from
# "to": str           # translation key: examples_tab.<key>.to
# "message": str      # translation key: examples_tab.<key>.message
# "visible_message": str  # only farewell, valentine, marketing, mission
# "theme": str
# "background": str
# "all_sides": bool
```

| `key` | `theme` | `background` | `all_sides` |
| :-- | :-- | :-- | :-- |
| `christmas` | `snowflake` | `Christmas-Animation1.gif` | `False` |
| `newyear` | `fireworks` | `NewYear-Animation2.gif` | `False` |
| `wedding` | `champagne` | `letter-background-design-01.jpg` | `False` |
| `farewell` | `farewell` | `Valentine-Animation2.jpg` | `False` |
| `valentine` | `valentine` | `Valentine-Animation1.jpg` | `False` |
| `marketing` | `lights` | `https://youtu.be/dQw4w9WgXcQ` | `False` |
| `mission` | `burn_after_read` | `""` | `True` |

`visible_message` is present only for `farewell`, `valentine`, `marketing`, and `mission`. Text fields hold translation keys, read at render time.

Keep this public function signature unchanged:

```python
def render() -> None
```

### `streamlit/translations.json`

Add or change these flat keys under both `en` and `zh`:

- `en.examples_tab.intro` = `Open an example to see the card its QR code opens. Download the code, then upload it in Scan QR Code to try it.`
- `zh.examples_tab.intro` = `打开一个示例，查看其二维码打开的卡片。下载二维码，然后在“扫描二维码”中上传试试。`
- `en.examples_tab.download` = `Download QR code`
- `zh.examples_tab.download` = `下载二维码`
- `en.examples_tab.scan_tip` = `To try it, upload this file in Scan QR Code.`
- `zh.examples_tab.scan_tip` = `要试一试，请在“扫描二维码”中上传此文件。`

Existing `examples_tab.<key>.title|from|to|message` keys and the existing `visible_message` keys for `farewell`, `valentine`, `marketing`, and `mission` remain unchanged.

### Used unchanged

- `streamlit/tabs/components.py`: `build_greeting_qr(from_name: str, to_name: str, message: str, theme: str, background: str = "", visible_message: str = "", all_sides: bool = False) -> Tuple[str, bytes, dict]`
- `streamlit/utils/stationery.py`: `stamp_html(png_bytes: bytes, to_name: str, emoji: str, date_text: str) -> str`
- `streamlit/qr/display.py`: `display_greeting_letter(greeting: Dict) -> None`
- `streamlit/utils/download_tracker.py`: `log_download(filename: str) -> None`

## Out of scope
- Other tabs, `app.py`, `greeting_formats.py`, `qr/generator.py`, `qr/display.py`, and `utils/stationery.py`.
- New QR, stamp, or letter code, or changes to `build_greeting_qr`, `stamp_html`, `display_greeting_letter`, or `log_download`.
- The background files themselves, including adding, renaming, or resizing them.
- The examples’ existing names, messages, themes, backgrounds, and order beyond this spec.
- Any new visual direction beyond the existing airmail stationery or new CSS/palette work.
- Network, secrets, file-writing, or manual steps in tests.

## Open questions
None
