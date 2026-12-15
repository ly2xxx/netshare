<!-- sdlc stage=plan model=deepseek-v4.1-flash:cloud from=intent.md,spec.md,docs/recipient-and-stamp.md#rules-for-every-piece,docs/recipient-and-stamp.md#facts-the-plan-must-not-guess,docs/recipient-and-stamp.md#done,docs/recipient-and-stamp.md#piece-2@6c90192 -->
## Approach
Add one pure Pillow helper, `stamp_png`, that wraps the existing QR bytes in the approved stamp layout without scaling, then wire it into the Send step and open examples through tiny render helpers that quietly omit the stamp button on `ValueError`. Existing fake-PNG tests keep passing because those inputs still fail image opening before any new download button is rendered.

## Coverage

| Done when (intent.md) | Spec behaviours | Phase |
| :-- | :-- | :-- |
| `stamp_png` returns a PNG stamp larger than the source QR for real `build_greeting_qr` output, including plain and densest all-sides images; the stamp decodes as Scan does and `parse_greeting` returns the same from, to and theme. | 1, 2, 3, 4, 12 | 1 |
| The stamp uses only `config.PALETTE` and the approved stamp layout: an opaque envelope background, perforated paper stamp, rule border, “For <to>” label, and an ink postmark that does not cover QR modules; the QR keeps its native pixel size and the top-left pixel is `PALETTE["envelope"]`. | 5, 6, 7, 8, 9, 10, 11 | 1 |
| `stamp_png(b"PNG", ...)` raises `ValueError`, and the Send step shows the secondary `guided_download_stamp_btn` under the QR download only when generation succeeds; clicking it logs `qr-greeting-stamp.png`. | 13, 14, 15, 16, 17 | 2 |
| Each open example shows the secondary `examples_download_stamp_{key}` after its QR download only when generation succeeds; clicking it logs `example-{key}-stamp.png`. | 18, 19, 20, 21 | 3 |
| The new translation keys `guided.flow.download_stamp` and `examples_tab.download_stamp` exist in `en` (“Download stamp”) and `zh` (“下载邮票”). | 22 | 2 |
| The existing tests still pass. | 23 | 3 |

## Phase 1: Stamp image helper
<!-- phase: 1 -->
<!-- targets: streamlit/utils/stamp_image.py, streamlit/tests/test_stamp_image.py -->
<!-- frozen: streamlit/tests/test_guided_greeting.py, streamlit/tests/test_examples_tab.py, streamlit/tests/test_theme_config.py -->

**Goal:** A pure `stamp_png` function turns a real QR PNG into a larger, decodable stamp PNG with the approved layout and native QR pixels.

**Changes:**
- `streamlit/utils/stamp_image.py`: create the pure module.
  - Imports: `from io import BytesIO`, `from pathlib import Path`, `from typing import Iterable`, `from PIL import Image, ImageColor, ImageDraw, ImageFont`, and `import config`.
  - Font constants:
    - `_FONT_DIR = Path(__file__).resolve().parent.parent / "static" / "fonts"`
    - `_LATIN_FONT_700 = _FONT_DIR / "bricolage-grotesque-latin-700-normal.woff2"`
    - `_LATIN_FONT_600 = _FONT_DIR / "bricolage-grotesque-latin-600-normal.woff2"`
    - `_CJK_FONT_NAMES = ("NotoSansCJK-Regular.ttc", "WenQuanYiMicroHei.ttf", "msyh.ttf", "simhei.ttf")`
  - `def _stamp_geometry(w: int, h: int) -> dict:` returns exactly these integer keys:
    - `u = max(8, w // 40)`
    - `margin = 3 * u`, `label_band = 5 * u`, `perforation_band = 2 * u`
    - `postmark_d = round(0.42 * w)`, `postmark_offset = postmark_d // 4`
    - `panel_w = w + 2 * margin`, `panel_h = h + margin + label_band + margin`
    - `paper_w = panel_w + 2 * perforation_band`, `paper_h = panel_h + 2 * perforation_band`
    - `paper_x = u`, `paper_y = postmark_d // 2 + postmark_offset + u`
    - `panel_x = paper_x + perforation_band`, `panel_y = paper_y + perforation_band`
    - `qr_x = panel_x + margin`, `qr_y = panel_y + margin`
    - `label_y = qr_y + h`
    - `postmark_cx = paper_x + paper_w + postmark_offset`
    - `postmark_cy = paper_y - postmark_offset`
    - `canvas_w = paper_x + paper_w + postmark_offset + postmark_d // 2 + u`
    - `canvas_h = paper_y + paper_h + u`
  - `def _rgba(value: object, alpha: int) -> tuple[int, int, int, int]:` converts a `config.PALETTE` value to RGBA. If `value` is a string, use `ImageColor.getrgb(value)`. If it is a 3-tuple, append `alpha`. If it is a 4-tuple, replace its alpha with `alpha`.
  - `def _load_font(candidates: Iterable[Path | str], size: int) -> ImageFont.ImageFont:` tries each candidate with `ImageFont.truetype(str(candidate), size)`. Catch `OSError`, `TypeError`, and `ValueError` per candidate. If none load, try `ImageFont.load_default(size=size)`, catch the same exceptions, then return `ImageFont.load_default_imagefont()`.
  - `def _label_font(to_name: str, size: int) -> ImageFont.ImageFont:` if `to_name` cannot encode as Latin-1, try `_CJK_FONT_NAMES` in order; otherwise try only `_LATIN_FONT_700`.
  - `def _postmark_font(size: int) -> ImageFont.ImageFont:` tries only `_LATIN_FONT_600`.
  - `def _draw_perforations(draw: ImageDraw.ImageDraw, g: dict) -> None:` fills envelope-coloured half-circle bites of radius `u`, spaced every `2u`, centred on all four paper edges.
    - Top edge: `for x in range(g["paper_x"] + u, g["paper_x"] + g["paper_w"], 2 * u): draw.pieslice((x-u, y-u, x+u, y+u), 0, 180, fill=config.PALETTE["envelope"])` where `y = g["paper_y"]`.
    - Bottom edge: same boxes with `y = g["paper_y"] + g["paper_h"] - 1`, angles `180, 360`.
    - Left edge: `for y in range(g["paper_y"] + u, g["paper_y"] + g["paper_h"], 2 * u): draw.pieslice((x-u, y-u, x+u, y+u), 270, 90, fill=config.PALETTE["envelope"])` where `x = g["paper_x"]`.
    - Right edge: same boxes with `x = g["paper_x"] + g["paper_w"] - 1`, angles `90, 270`.
  - `def _draw_postmark(g: dict, date_text: str) -> Image.Image:` creates an RGBA image of size `(postmark_d, postmark_d)`, transparent background, draws an outer ring `(0, 0, d-1, d-1)` and an inner ring inset by `d // 10`, both outlined with `_rgba(config.PALETTE["ink"], 153)` and width `max(2, d // 50)`. Draw `date_text` centred at `(d/2, d*0.38)` and `"QR Greeting"` centred at `(d/2, d*0.62)` with `_postmark_font(max(1, d // 10))`, using `anchor="mm"` and the same ink RGBA. Rotate `14` degrees anticlockwise with `Image.Resampling.BICUBIC` and `expand=True`.
  - `def stamp_png(qr_png: bytes, to_name: str, date_text: str) -> bytes:`
    - Open with `Image.open(BytesIO(qr_png))`, call `load()`, then `qr = src.convert("RGB")`. Catch `OSError`, `ValueError`, `SyntaxError`, and `TypeError` and raise `ValueError("unreadable QR PNG") from exc`.
    - Build `g = _stamp_geometry(qr.width, qr.height)`.
    - Create `canvas = Image.new("RGB", (g["canvas_w"], g["canvas_h"]), config.PALETTE["envelope"])`.
    - Draw paper rectangle from `(paper_x, paper_y)` to `(paper_x + paper_w - 1, paper_y + paper_h - 1)` filled with `config.PALETTE["paper"]`.
    - Call `_draw_perforations`.
    - Draw panel outline from `(panel_x, panel_y)` to `(panel_x + panel_w - 1, panel_y + panel_h - 1)`, `outline=config.PALETTE["rule"]`, `width=max(2, u // 4)`.
    - Paste `qr` at `(qr_x, qr_y)` with no resize.
    - Draw `f"For {to_name}"` in `config.PALETTE["postbox"]` using `_label_font(to_name, 3 * u)`, anchor `"rm"` at `(qr_x + qr.width, label_y + label_band // 2)`.
    - Paste `_draw_postmark(g, date_text)` centred on `(postmark_cx, postmark_cy)` with the postmark image as its own mask.
    - Save `canvas` to `BytesIO` as `format="PNG"` and return `getvalue()`.
- `config.PALETTE`: use only role keys `envelope`, `paper`, `rule`, `postbox`, and `ink`; add no colour literal in this module.
- `streamlit/tests/test_stamp_image.py`: add pure pytest tests. All work is in-memory with `BytesIO`; no files, threads, servers, or fixtures needing teardown.

**Definition of done:**
- [ ] `streamlit/tests/test_stamp_image.py`, `test_stamp_png_plain_roundtrip`: build a plain QR with `from_name="Mia"`, `to_name="Noah"`, `message="Hello from the test"`, `theme="general"`, `background=""`, `visible_message=""`, `all_sides=False`. Assert `stamp_png(png, "Noah", "2026-12-15")` returns bytes that open as `RGB` PNG, with width and height larger than the source. Decode with `zxingcpp.read_barcodes(stamp_img.convert("L"))`, take `[0].text`, call `parse_greeting`, and assert `from`, `to`, and `theme` equal the source values. Crop the stamp at `(geo["qr_x"], geo["qr_y"], geo["qr_x"] + qr_w, geo["qr_y"] + qr_h)` and assert its RGB bytes equal the source QR RGB bytes.
- [ ] `streamlit/tests/test_stamp_image.py`, `test_stamp_png_dense_all_sides_roundtrip`: same pattern with `theme="burn_after_read"`, `visible_message="This message is visible"`, `all_sides=True`; assert larger stamp, zxing decode, same `from`, `to`, `theme`, and native QR crop.
- [ ] `streamlit/tests/test_stamp_image.py`, `test_stamp_geometry_matches_approved_layout`: call `_stamp_geometry(400, 300)` and assert `u == 10`, `margin == 30`, `label_band == 50`, `perforation_band == 20`, `postmark_d == 168`, `postmark_offset == 42`, `panel_w == 460`, `panel_h == 300 + 30 + 50 + 30 == 410`, `paper_w == 500`, `paper_h == 450`, `paper_x == 10`, `paper_y == 168 // 2 + 42 + 10 == 136`, `qr_x == 10 + 20 + 30 == 60`, `qr_y == 136 + 20 + 30 == 186`, `label_y == 486`, and the canvas formulas.
- [ ] `streamlit/tests/test_stamp_image.py`, `test_stamp_png_rejects_unreadable_input`: assert `stamp_png(b"PNG", "Noah", "2026-12-15")` and `stamp_png(b"", "Noah", "2026-12-15")` both raise `ValueError`.
- [ ] `streamlit/tests/test_stamp_image.py`, `test_stamp_png_top_left_is_envelope`: assert the returned image pixel `(0, 0)` equals `ImageColor.getrgb(config.PALETTE["envelope"])` when the palette value is a string, otherwise equals the tuple value.
- [ ] `streamlit/tests/test_stamp_image.py`, `test_stamp_png_postmark_does_not_reach_middle_of_paper`: compute geometry for the real QR; assert `stamp_img.getpixel((geo["postmark_cx"], geo["paper_y"] + geo["paper_h"] // 2))` is not equal to the normalised `config.PALETTE["ink"]`.
- [ ] `streamlit/tests/test_stamp_image.py`, `test_stamp_png_uses_cjk_font_for_non_latin1_name`: monkeypatch `stamp_image.ImageFont.truetype` to record candidate strings and return `ImageFont.load_default()` only for `"NotoSansCJK-Regular.ttc"`, raising `OSError` otherwise. Call `stamp_png(real_png, "李", "2026-12-15")` and assert the first recorded candidate is `"NotoSansCJK-Regular.ttc"`.
- [ ] `streamlit/tests/test_stamp_image.py`, `test_stamp_png_falls_back_when_bundled_font_missing`: monkeypatch `stamp_image.ImageFont.truetype` to always raise `OSError`, and monkeypatch `stamp_image.ImageFont.load_default` to return `ImageFont.load_default_imagefont()`. Assert `stamp_png(real_png, "Noah", "2026-12-15")` starts with the PNG signature `b"\x89PNG\r\n\x1a\n"`.
- [ ] No teardown needed: all tests use `BytesIO`, `Image` objects, and monkeypatch scopes only.

**Verify:**
```bash
python -m pytest streamlit/tests/test_stamp_image.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Phase 2: Send stamp download
<!-- phase: 2 -->
<!-- targets: streamlit/tabs/guided_greeting.py, streamlit/translations.json, streamlit/tests/test_guided_download_stamp.py -->
<!-- frozen: streamlit/tests/test_guided_greeting.py, streamlit/tests/test_stamp_image.py, streamlit/tests/test_theme_config.py -->

**Goal:** The Send step shows a secondary stamp-download button under the QR download only when `stamp_png` succeeds, and clicking it logs `qr-greeting-stamp.png`.

**Changes:**
- `streamlit/tabs/guided_greeting.py`:
  - Add `from utils.stamp_image import stamp_png` next to the existing imports.
  - Add `def _render_stamp_download(png_bytes: bytes, to_name: str, date_text: str) -> None:` exactly:
    ```python
    try:
        stamp = stamp_png(png_bytes, to_name, date_text)
    except ValueError:
        return
    st.download_button(
        _("guided.flow.download_stamp"),
        data=stamp,
        file_name="qr-greeting-stamp.png",
        mime="image/png",
        key="guided_download_stamp_btn",
        type="secondary",
        width="stretch",
        on_click=log_download,
        args=("qr-greeting-stamp.png",),
    )
    ```
  - In `_render_generate_step`, immediately after the existing `st.download_button(... key="guided_download_btn" ...)` call, call `_render_stamp_download(png_bytes, to_name, date_text)`. `png_bytes`, `to_name`, and `date_text` are already in scope there.
- `streamlit/translations.json`:
  - Add `"guided.flow.download_stamp": "Download stamp"` and `"examples_tab.download_stamp": "Download stamp"` to the `en` object.
  - Add `"guided.flow.download_stamp": "下载邮票"` and `"examples_tab.download_stamp": "下载邮票"` to the `zh` object.
  - Keep the file’s existing key style: if existing keys are flat dotted strings, add flat dotted strings; if nested, add the same nesting shape as `guided.flow.download` and `examples_tab.download`.
- `streamlit/tests/test_guided_download_stamp.py`: new AppTest + pure translation tests. No files, threads, servers, or network.

**Definition of done:**
- [ ] `streamlit/tests/test_guided_download_stamp.py`, `test_guided_stamp_download_renders_and_logs`: define a top-level AppTest script function `_guided_stamp_script(png: bytes, to_name: str, date_text: str) -> None` that imports `streamlit as st` and `from tabs.guided_greeting import _render_stamp_download`, renders a first download button with `key="guided_download_btn"`, `type="primary"`, `file_name="qr-greeting.png"`, then calls `_render_stamp_download(png, to_name, date_text)`. In the test, build a real PNG via `build_greeting_qr(from_name="Mia", to_name="Noah", message="Hello from the test", theme="general", background="", visible_message="", all_sides=False)`, monkeypatch `guided_greeting.log_download` with a list recorder, run `AppTest.from_function(_guided_stamp_script, kwargs={"png": png, "to_name": "Noah", "date_text": "2026-12-15"})` with `timeout=10`, assert two download buttons, first key `guided_download_btn`, second key `guided_download_stamp_btn`, second label `"Download stamp"`, second `proto.type == "secondary"`, second `proto.file_name == "qr-greeting-stamp.png"`, second `proto.mime == "image/png"`. Click `at.download_button[1]`, run, and assert the recorder is `["qr-greeting-stamp.png"]`.
- [ ] `streamlit/tests/test_guided_download_stamp.py`, `test_guided_stamp_download_omitted_for_invalid_png`: same AppTest script with `png=b"PNG"`, monkeypatched `log_download` recorder, assert exactly one download button with key `guided_download_btn`, and the recorder stays empty.
- [ ] `streamlit/tests/test_guided_download_stamp.py`, `test_download_stamp_translation_keys`: load `Path(__file__).resolve().parents[1] / "translations.json"` with `json.loads(..., encoding="utf-8")`, resolve a key by checking flat membership first and then walking dotted parts, and assert both `en` and `zh` values for `guided.flow.download_stamp` and `examples_tab.download_stamp` are `"Download stamp"` / `"下载邮票"`.
- [ ] No teardown needed: AppTest scripts are in-process, monkeypatches are scoped, and no files are written.

**Verify:**
```bash
python -m pytest streamlit/tests/test_guided_download_stamp.py streamlit/tests/test_guided_greeting.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Phase 3: Example stamp downloads
<!-- phase: 3 -->
<!-- targets: streamlit/tabs/examples_tab.py, streamlit/tests/test_examples_download_stamp.py -->
<!-- frozen: streamlit/tests/test_examples_tab.py, streamlit/tests/test_guided_download_stamp.py, streamlit/tests/test_stamp_image.py, streamlit/tests/test_theme_config.py -->

**Goal:** Each open example shows a secondary `examples_download_stamp_{key}` after its QR download only when `stamp_png` succeeds, and clicking it logs `example-{key}-stamp.png`.

**Changes:**
- `streamlit/tabs/examples_tab.py`:
  - Add `from utils.stamp_image import stamp_png` next to the existing imports.
  - Add `def _render_example_stamp_download(key: str, png_bytes: bytes, to_name: str, date_text: str) -> None:` exactly:
    ```python
    try:
        stamp = stamp_png(png_bytes, to_name, date_text)
    except ValueError:
        return
    file_name = f"example-{key}-stamp.png"
    st.download_button(
        _("examples_tab.download_stamp"),
        data=stamp,
        file_name=file_name,
        mime="image/png",
        key=f"examples_download_stamp_{key}",
        type="secondary",
        on_click=log_download,
        args=(file_name,),
    )
    ```
  - In `render()`, after the existing `st.download_button(... key=f"examples_download_{key}" ...)` call and before `st.caption(_("examples_tab.scan_tip"))`, call `_render_example_stamp_download(key, png, to_name, today)`. `png`, `to_name`, and `today` are already in scope.
- `streamlit/tests/test_examples_download_stamp.py`: new AppTest tests. No files, threads, servers, or network.

**Definition of done:**
- [ ] `streamlit/tests/test_examples_download_stamp.py`, `test_example_stamp_download_renders_and_logs`: define a top-level AppTest script function `_example_stamp_script(png: bytes, key: str, to_name: str, date_text: str) -> None` that imports `streamlit as st` and `from tabs.examples_tab import _render_example_stamp_download`, renders a first download button with `key=f"examples_download_{key}"`, `type="secondary"`, `file_name=f"example-{key}.png"`, then calls `_render_example_stamp_download(key, png, to_name, date_text)`. In the test, build a real PNG via `build_greeting_qr(from_name="Tom", to_name="Mia", message="Hello from the test", theme="snowflake", background="", visible_message="", all_sides=False)`, monkeypatch `examples_tab.log_download` with a list recorder, run `AppTest.from_function(_example_stamp_script, kwargs={"png": png, "key": "christmas", "to_name": "Mia", "date_text": "2026-12-15"})` with `timeout=10`, assert two download buttons, first key `examples_download_christmas`, second key `examples_download_stamp_christmas`, second label `"Download stamp"`, second `proto.type == "secondary"`, second `proto.file_name == "example-christmas-stamp.png"`, second `proto.mime == "image/png"`. Click `at.download_button[1]`, run, and assert the recorder is `["example-christmas-stamp.png"]`.
- [ ] `streamlit/tests/test_examples_download_stamp.py`, `test_example_stamp_download_omitted_for_invalid_png`: same AppTest script with `png=b"PNG"`, monkeypatched `log_download` recorder, assert exactly one download button with key `examples_download_christmas`, and the recorder stays empty.
- [ ] `streamlit/tests/test_examples_download_stamp.py`, `test_existing_fake_png_screens_still_pass`: this is proven by the Verify command running the existing `test_examples_tab.py` and `test_guided_greeting.py`; both must exit 0 unchanged because `stamp_png` raises `ValueError` on their fake PNGs and the stamp button is omitted.
- [ ] No teardown needed: AppTest scripts are in-process, monkeypatches are scoped, and no files are written.

**Verify:**
```bash
python -m pytest streamlit/tests/test_examples_download_stamp.py streamlit/tests/test_examples_tab.py streamlit/tests/test_guided_greeting.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Risks
- `config.PALETTE` key names or value formats differ from the assumed role keys; Phase 1’s top-left, postmark, and geometry tests catch missing colours immediately.
- Pillow cannot open the bundled `.woff2` fonts on the verification host; Phase 1’s font-fallback test proves the default-font path still returns PNG bytes.
- The postmark is placed or rotated so it clips or overlaps QR modules; Phase 1’s native-crop test and zxing decode tests catch overlap or pixel changes.
- The QR is accidentally resized by `paste`; Phase 1’s crop-equals-source assertion fails.
- `config.PALETTE` values are strings but tests compare to raw tuples; Phase 1 explicitly normalises palette values with `ImageColor.getrgb` when needed.
- AppTest exposes download-button metadata differently than expected; Phase 2 and Phase 3 tests use the actual element list and `.proto` fields and will fail loudly if the shape changes.
- Existing fake-PNG tests count one download button; the new render helpers must return silently on `ValueError`, and Phase 2/3 Verify runs those existing tests.
- The approved design says `perforation_band = 2u` while spec behaviour 7 says `3u`; Phase 1’s geometry test follows the approved Piece 2 value and would catch a change back to `3u`.

## Open questions
- Spec behaviour 7 says a `3u` perforation band, while the approved `docs/recipient-and-stamp.md#piece-2` says `perforation_band = 2u`. This plan follows the approved Piece 2 value.
- The facts do not print the `paper`, `rule`, `postbox`, and `ink` keys of `config.PALETTE`; the plan uses those role names beside the explicitly named `envelope` key and adds no colour literal. If the mapping uses different key names, use the existing role keys from `config.PALETTE` rather than inventing new colours.

## Hand back
When every phase is built and its Verify block passes:
1. Create `sdlc/features/012-recipient-card-piece-2-download-the/build-log.md` with one section per phase, in order. Head each
   one `## Phase <n>: <title>`, then list the files changed, the Verify command
   you ran and its result, and any deviation from this plan (or "none").
2. Commit it and push it to `feature/012-recipient-card-piece-2-download-the`.

Commit only this plan's targets and `build-log.md`. Leave every other file alone,
including other features' documents under `sdlc/features/`, even for formatting;
verification fails on any file outside the targets.

The pipeline waits for this file. Once it has a section for every phase, it
verifies the whole branch and opens the pull request.

