<!-- sdlc stage=plan model=deepseek-v4.1-flash:cloud from=intent.md,spec.md,docs/examples-refresh.md#rules-for-every-piece,docs/examples-refresh.md#facts-the-plan-must-not-guess,docs/examples-refresh.md#piece-1@a202ea2 -->
## Approach
Add the approved `EXAMPLES` data and bilingual copy, then replace the old Examples rendering with keyed expanders that only build the QR and letter when open, placing the letter left and the stamp/download/tip right. Prove the data round-trips through Scan with zxing, and prove the Streamlit render through `AppTest` spies and assertions.

## Coverage

| Done when (intent.md) | Spec behaviours | Phase |
| :-- | :-- | :-- |
| The Examples tab shows `examples_tab.header` as a title and the new intro copy, followed by the seven examples in the approved order: christmas, newyear, wedding, farewell, valentine, marketing, mission. | 1, 3, 4, 5, 10, 11 | 1, 2 |
| Each example is an expander; while open, the letter with its background is on the left and its stamp, `Download QR code` button, and one-line Scan QR Code tip are on the right. | 10, 11, 15, 16, 17, 18, 20 | 2 |
| Closed examples build no QR code or letter and show no download button; opening `examples_open_christmas` shows exactly one secondary download button (`examples_download_christmas`) and a `qg-stamp`. | 12, 13, 14, 19, 21 | 2 |
| Each example's downloaded PNG decodes through the Scan QR Code path to that example's from, to, message, theme, and background, and clicking the Christmas download logs `example-christmas.png`. | 22, 23, 24 | 1, 2 |
| New and changed strings exist in both `en` and `zh`, and the Examples tab adds no colour literal or inline style; the page has no `main-header`. | 2, 4, 5, 6, 7, 8, 9, 25, 26, 27 | 1, 2 |
| The existing tests still pass. | 28 | 1, 2 |

## Phase 1: Examples data, copy, and QR round-trip
<!-- phase: 1 -->
<!-- targets: streamlit/tabs/examples_tab.py, streamlit/translations.json, streamlit/tests/test_examples_tab.py -->
<!-- frozen: streamlit/tests/test_guided_greeting.py, streamlit/tests/test_theme_config.py -->

**Goal:** `EXAMPLES` and `translations.json` contain the approved seven examples and bilingual copy, and every example’s QR decodes back through `parse_greeting`.

**Changes:**
- `streamlit/tabs/examples_tab.py`: add a module-level `EXAMPLES: tuple[dict, ...]` in this exact order and with these exact values. Keep the existing `render()` unchanged in this phase.
```python
EXAMPLES: tuple[dict, ...] = (
    {
        "key": "christmas",
        "title": "examples_tab.christmas.title",
        "from": "examples_tab.christmas.from",
        "to": "examples_tab.christmas.to",
        "message": "examples_tab.christmas.message",
        "theme": "snowflake",
        "background": "Christmas-Animation1.gif",
        "all_sides": False,
    },
    {
        "key": "newyear",
        "title": "examples_tab.newyear.title",
        "from": "examples_tab.newyear.from",
        "to": "examples_tab.newyear.to",
        "message": "examples_tab.newyear.message",
        "theme": "fireworks",
        "background": "NewYear-Animation2.gif",
        "all_sides": False,
    },
    {
        "key": "wedding",
        "title": "examples_tab.wedding.title",
        "from": "examples_tab.wedding.from",
        "to": "examples_tab.wedding.to",
        "message": "examples_tab.wedding.message",
        "theme": "champagne",
        "background": "letter-background-design-01.jpg",
        "all_sides": False,
    },
    {
        "key": "farewell",
        "title": "examples_tab.farewell.title",
        "from": "examples_tab.farewell.from",
        "to": "examples_tab.farewell.to",
        "message": "examples_tab.farewell.message",
        "visible_message": "examples_tab.farewell.visible_message",
        "theme": "farewell",
        "background": "Valentine-Animation2.jpg",
        "all_sides": False,
    },
    {
        "key": "valentine",
        "title": "examples_tab.valentine.title",
        "from": "examples_tab.valentine.from",
        "to": "examples_tab.valentine.to",
        "message": "examples_tab.valentine.message",
        "visible_message": "examples_tab.valentine.visible_message",
        "theme": "valentine",
        "background": "Valentine-Animation1.jpg",
        "all_sides": False,
    },
    {
        "key": "marketing",
        "title": "examples_tab.marketing.title",
        "from": "examples_tab.marketing.from",
        "to": "examples_tab.marketing.to",
        "message": "examples_tab.marketing.message",
        "visible_message": "examples_tab.marketing.visible_message",
        "theme": "lights",
        "background": "https://youtu.be/dQw4w9WgXcQ",
        "all_sides": False,
    },
    {
        "key": "mission",
        "title": "examples_tab.mission.title",
        "from": "examples_tab.mission.from",
        "to": "examples_tab.mission.to",
        "message": "examples_tab.mission.message",
        "visible_message": "examples_tab.mission.visible_message",
        "theme": "burn_after_read",
        "background": "",
        "all_sides": True,
    },
)
```
- `streamlit/translations.json`: under both flat `"en"` and `"zh"` keys, set or add exactly:
  - `examples_tab.intro`:
    - `en`: `Open an example to see the card its QR code opens. Download the code, then upload it in Scan QR Code to try it.`
    - `zh`: `打开一个示例，查看其二维码打开的卡片。下载二维码，然后在“扫描二维码”中上传试试。`
  - `examples_tab.download`:
    - `en`: `Download QR code`
    - `zh`: `下载二维码`
  - `examples_tab.scan_tip`:
    - `en`: `To try it, upload this file in Scan QR Code.`
    - `zh`: `要试一试，请在“扫描二维码”中上传此文件。`
  Keep all existing `examples_tab.<key>.title|from|to|message` and `visible_message` entries unchanged.
- `streamlit/tests/test_examples_tab.py`: new pytest file. Import `io`, `json`, `Path`, `zxingcpp`, `PIL.Image`, `greeting_formats.parse_greeting`, `i18n.get_text`, `tabs.components.build_greeting_qr`, `tabs.examples_tab.EXAMPLES`, and `utils.file_utils.get_all_available_backgrounds`.

**Definition of done:**
- [ ] `streamlit/tests/test_examples_tab.py`, test `test_examples_data_new_copy_values`: load `Path(__file__).parents[1] / "translations.json"` with `json.loads(..., encoding="utf-8")`; assert the exact `en` and `zh` values for `examples_tab.intro`, `examples_tab.download`, and `examples_tab.scan_tip`.
- [ ] `streamlit/tests/test_examples_tab.py`, test `test_examples_data_translation_keys_exist_in_en_and_zh`: for every `EXAMPLES` entry, assert `title`, `from`, `to`, `message`, and optional `visible_message` keys exist under both `translations["en"]` and `translations["zh"]`; assert `examples_tab.header` still exists in both.
- [ ] `streamlit/tests/test_examples_tab.py`, test `test_examples_data_tuple_matches_approved_order_and_schema`: assert `[e["key"] for e in EXAMPLES]` equals `["christmas", "newyear", "wedding", "farewell", "valentine", "marketing", "mission"]`; for each entry assert exact `theme`, `background`, `all_sides`, exact translation-key strings (`f"examples_tab.{key}.title"`, etc.), and `visible_message` present only for `farewell`, `valentine`, `marketing`, `mission`.
- [ ] `streamlit/tests/test_examples_tab.py`, test `test_examples_data_backgrounds_are_available`: `available = get_all_available_backgrounds()[0]`; for each non-empty, non-`http://`/`https://` background, assert it is in `available`.
- [ ] `streamlit/tests/test_examples_tab.py`, test `test_examples_data_qr_decodes_back_to_greeting`: for each entry, translate values with `get_text(example["from"])`, `get_text(example["to"])`, `get_text(example["message"])`, and optional `get_text(example["visible_message"])` or `""`; call `build_greeting_qr(from_name=..., to_name=..., message=..., theme=..., background=..., visible_message=..., all_sides=...)`; decode with `zxingcpp.read_barcodes(Image.open(io.BytesIO(png)).convert("L"))[0].text`; call `parse_greeting(decoded)`; assert `parsed["from"]`, `parsed["to"]`, `parsed["message"]`, `parsed["theme"]`, and `parsed.get("background", "")` equal the translated/example values.

**Verify:**
```bash
python -m pytest streamlit/tests/test_examples_tab.py -v -k "examples_data"
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Phase 2: Examples gallery rendering
<!-- phase: 2 -->
<!-- targets: streamlit/tabs/examples_tab.py, streamlit/tests/test_examples_tab.py -->
<!-- frozen: streamlit/translations.json, streamlit/tests/test_theme_config.py, streamlit/tests/test_guided_greeting.py -->

**Goal:** `render()` shows the title, intro, and seven keyed expanders; only an open expander builds and displays its letter, stamp, download, and Scan tip.

**Changes:**
- `streamlit/tabs/examples_tab.py`: replace the old imports and inline `examples` list. Use exactly these imports:
```python
from datetime import date

import streamlit as st

from config import THEME_ICONS
from i18n import get_text as _
from qr.display import display_greeting_letter
from tabs.components import build_greeting_qr
from utils.download_tracker import log_download
from utils.stationery import stamp_html
```
- `streamlit/tabs/examples_tab.py`: keep `EXAMPLES` from Phase 1 and replace `render()` with exactly this shape:
```python
def render() -> None:
    st.title(_("examples_tab.header"))
    st.write(_("examples_tab.intro"))
    today = date.today().isoformat()

    for example in EXAMPLES:
        key = example["key"]
        with st.expander(
            _(example["title"]),
            key=f"examples_open_{key}",
            on_change="rerun",
        ) as expander:
            if not expander.open:
                continue

            from_name = _(example["from"])
            to_name = _(example["to"])
            message = _(example["message"])
            visible_message = (
                _(example["visible_message"])
                if "visible_message" in example
                else ""
            )
            theme = example["theme"]
            background = example["background"]

            _, png = build_greeting_qr(
                from_name=from_name,
                to_name=to_name,
                message=message,
                theme=theme,
                background=background,
                visible_message=visible_message,
                all_sides=example["all_sides"],
            )[:2]

            left, right = st.columns([1, 1])

            with left:
                display_greeting_letter(
                    {
                        "to": to_name,
                        "from": from_name,
                        "message": message,
                        "theme": theme,
                        "background": background,
                        "created": today,
                    }
                )

            with right:
                emoji = THEME_ICONS.get(theme) or "✉️"
                st.markdown(
                    stamp_html(png, to_name, emoji, today),
                    unsafe_allow_html=True,
                )
                file_name = f"example-{key}.png"
                st.download_button(
                    _("examples_tab.download"),
                    data=png,
                    file_name=file_name,
                    mime="image/png",
                    key=f"examples_download_{key}",
                    type="secondary",
                    on_click=log_download,
                    args=(file_name,),
                )
                st.caption(_("examples_tab.scan_tip"))
```
  Note: `build_greeting_qr` returns `(url, png_bytes, stats)`; the `[:2]` unpack above keeps only `png`. Do not add any colour literal, inline `style=`, `main-header`, or old detail lines.
- `streamlit/tests/test_examples_tab.py`: append render tests. Define module-level helpers `_render_examples()`, `_render_with_expander_spy()`, `_render_with_layout_spy()`, and `_render_with_download_spy()` for `AppTest.from_function`.

**Definition of done:**
- [ ] `streamlit/tests/test_examples_tab.py`, test `test_examples_render_shows_title_intro_and_no_main_header`: `at = AppTest.from_function(_render_examples)`, `at.run()`, assert `not at.exception`; assert `at.title[0].value == get_text("examples_tab.header")`; assert `get_text("examples_tab.intro") in [m.value for m in at.markdown]`; assert every `m.value` in `at.markdown` has no `"main-header"`.
- [ ] `streamlit/tests/test_examples_tab.py`, test `test_examples_render_expanders_are_keyed_in_order`: use `_render_with_expander_spy`; `at.run()`; read `at.session_state["_expander_calls"]` as tuples `(label, key, on_change)`; assert keys equal `[f"examples_open_{e['key']}" for e in EXAMPLES]`, labels equal `[get_text(e["title"]) for e in EXAMPLES]`, and every `on_change == "rerun"`.
- [ ] `streamlit/tests/test_examples_tab.py`, test `test_examples_render_closed_builds_nothing_and_has_no_downloads`: monkeypatch `examples_tab.build_greeting_qr` and `examples_tab.display_greeting_letter` to append to counters; run `_render_examples`; assert both counters are `0` and `len(at.download_button) == 0`.
- [ ] `streamlit/tests/test_examples_tab.py`, test `test_examples_render_open_christmas_builds_once_with_expected_fields`: monkeypatch `build_greeting_qr` to return `("url", b"PNG", {})` and record keyword arguments; monkeypatch `display_greeting_letter` and `stamp_html` to record calls; set `at.session_state["examples_open_christmas"] = True`; run; assert exactly one build call with `from_name=get_text("examples_tab.christmas.from")`, `to_name=get_text("examples_tab.christmas.to")`, `message=get_text("examples_tab.christmas.message")`, `theme="snowflake"`, `background="Christmas-Animation1.gif"`, `visible_message=""`, `all_sides=False`; assert one letter call with `to`, `from`, `message`, `theme`, `background`, and `created == date.today().isoformat()`; assert one stamp call with `(b"PNG", to_name, THEME_ICONS.get("snowflake") or "✉️", date.today().isoformat())`; assert one `at.download_button` with `.key == "examples_download_christmas"`, `.label == get_text("examples_tab.download")`, `.type == "secondary"`; assert `at.caption[0].value == get_text("examples_tab.scan_tip")`; assert some `at.markdown` value contains `"qg-stamp"`.
- [ ] `streamlit/tests/test_examples_tab.py`, test `test_examples_render_christmas_download_click_logs_file_name`: monkeypatch `build_greeting_qr` to return `("url", b"PNG", {})`; monkeypatch `examples_tab.log_download` with `logged.append`; set `at.session_state["examples_open_christmas"] = True`; run; call `at.download_button[0].click().run()`; assert `logged == ["example-christmas.png"]`.
- [ ] `streamlit/tests/test_examples_tab.py`, test `test_examples_render_download_button_kwargs_are_exact`: use `_render_with_download_spy`, set Christmas open, run; read `at.session_state["_download_calls"][0]`; assert positional label is `get_text("examples_tab.download")`, `kwargs["data"] == b"PNG"`, `kwargs["file_name"] == "example-christmas.png"`, `kwargs["mime"] == "image/png"`, `kwargs["key"] == "examples_download_christmas"`, `kwargs["type"] == "secondary"`, `kwargs["on_click"] is examples_tab.log_download`, `kwargs["args"] == ("example-christmas.png",)`.
- [ ] `streamlit/tests/test_examples_tab.py`, test `test_examples_render_places_letter_left_and_stamp_download_tip_right`: use `_render_with_layout_spy`, set Christmas open, run; read `at.session_state["_layout_events"]`; assert `("display_greeting_letter", "left")`, `("stamp_html", "right")`, `("download_button", "right")`, and `("caption", "right")` are present, and the display event occurs before the right-column events.
- [ ] `streamlit/tests/test_examples_tab.py`, test `test_examples_render_source_has_no_banned_calls_keys_or_inline_style`: read `Path(__file__).parents[1] / "tabs/examples_tab.py"`; assert the source contains none of `"generate_qr_code("`, `"create_holiday_greeting("`, `"encode_greeting_to_url("`, `"display_qr_with_protection("`, `"common.labels.from"`, `"common.labels.to"`, `"create_tab.step1.title"`, `"main-header"`, `"style="`.

**Verify:**
```bash
python -m pytest streamlit/tests/test_examples_tab.py streamlit/tests/test_theme_config.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Risks
- `st.expander` state/key handling can silently run the body or fail to open; `test_examples_render_expanders_are_keyed_in_order`, `test_examples_render_closed_builds_nothing_and_has_no_downloads`, and the Christmas-open tests catch this.
- QR round-trip can fail for the YouTube background or the empty mission background; `test_examples_data_qr_decodes_back_to_greeting` catches it in Phase 1.
- Translation keys or Chinese copy can drift from the spec; `test_examples_data_new_copy_values` and `test_examples_data_translation_keys_exist_in_en_and_zh` catch it.
- A colour literal or inline style in `examples_tab.py` can break the existing theme scan; Phase 2 Verify runs `streamlit/tests/test_theme_config.py`, and the static source test catches old keys/banned calls.
- `AppTest` download-button click/type APIs are used exactly as the spec requires; the click and button-shape tests are the first checks to catch an API mismatch.

## Open questions
None.

## Hand back
When every phase is built and its Verify block passes:
1. Create `sdlc/features/010-examples-refresh-piece-1-examples-you/build-log.md` with one section per phase, in order. Head each
   one `## Phase <n>: <title>`, then list the files changed, the Verify command
   you ran and its result, and any deviation from this plan (or "none").
2. Commit it and push it to `feature/010-examples-refresh-piece-1-examples-you`.

Commit only this plan's targets and `build-log.md`. Leave every other file alone,
including other features' documents under `sdlc/features/`, even for formatting;
verification fails on any file outside the targets.

The pipeline waits for this file. Once it has a section for every phase, it
verifies the whole branch and opens the pull request.

