<!-- sdlc stage=plan model=deepseek-v4.1-flash:cloud from=intent.md,spec.md,docs/recipient-and-stamp.md#rules-for-every-piece,docs/recipient-and-stamp.md#facts-the-plan-must-not-guess,docs/recipient-and-stamp.md#done,docs/recipient-and-stamp.md#piece-2@c731974 -->
## Approach
Add one pure `utils.stamp_image.stamp_png` helper that wraps the existing QR PNG in the approved airmail stamp layout, then wire it into the Send step and each open example as a secondary download, with two translation keys and tests. The helper is tested with real `build_greeting_qr` output; screen tests use `AppTest` and monkeypatched `log_download`, while existing fake-PNG tests stay frozen and rely on `stamp_png` raising `ValueError`.

## Coverage

| Done when (intent.md) | Spec behaviours | Phase |
| :-- | :-- | :-- |
| `stamp_png` returns a PNG stamp larger than the source QR for real `build_greeting_qr` output, including plain and densest all-sides images; the stamp decodes as Scan does and `parse_greeting` returns the same from, to and theme. | 1, 2, 3, 4, 12 | 1 |
| The stamp uses only `config.PALETTE` and the approved stamp layout: an opaque envelope background, perforated paper stamp, rule border, “For <to>” label, and an ink postmark that does not cover QR modules; the QR keeps its native pixel size and the top-left pixel is `PALETTE["envelope"]`. | 5, 6, 7, 8, 9, 10, 11 | 1 |
| `stamp_png(b"PNG", ...)` raises `ValueError`, and the Send step shows the secondary `guided_download_stamp_btn` under the QR download only when generation succeeds; clicking it logs `qr-greeting-stamp.png`. | 13, 14, 15, 16, 17 | 1, 2 |
| Each open example shows the secondary `examples_download_stamp_{key}` after its QR download only when generation succeeds; clicking it logs `example-{key}-stamp.png`. | 18, 19, 20, 21 | 3 |
| The new translation keys `guided.flow.download_stamp` and `examples_tab.download_stamp` exist in `en` (“Download stamp”) and `zh` (“下载邮票”). | 22 | 2 |
| The existing tests still pass. | 23 | 1–3; frozen tests in 2 and 3, whole suite at final verification |

## Phase 1: Pure stamp image generation
<!-- phase: 1 -->
<!-- targets: streamlit/utils/stamp_image.py, streamlit/tests/test_stamp_image.py -->
<!-- frozen: streamlit/tests/test_theme_config.py -->

**Goal:** `stamp_png` turns real QR PNG bytes into a larger, decodable, palette-only stamp PNG and raises `ValueError` for unreadable bytes.

**Changes:**
- `streamlit/utils/stamp_image.py`: new pure module. Imports exactly `from io import BytesIO`, `from pathlib import Path`, `from PIL import Image, ImageColor, ImageDraw, ImageFont`, and `from config import PALETTE`. It must not import Streamlit.
- Define `_rgb(value: str | tuple[int, int, int] | int) -> tuple[int, int, int]`: convert `PALETTE` values to an RGB tuple; use `ImageColor.getrgb(value)[:3]` for strings, bit shifts for integers, otherwise `tuple(value)[:3]`.
- Define `_load_font(size: int, weight: int = 700, text: str = "") -> ImageFont.ImageFont`:
  - If `text` contains any character with `ord(ch) > 255`, try `ImageFont.truetype(candidate, size)` in this exact order: `"NotoSansCJK-Regular.ttc"`, `"WenQuanYiMicroHei.ttf"`, `"msyh.ttf"`, `"simhei.ttf"`.
  - Otherwise, or after CJK candidates fail, try the bundled Bricolage file: `Path(__file__).resolve().parent.parent / "static" / "fonts" / ("bricolage-grotesque-latin-700-normal.woff2" if weight == 700 else "bricolage-grotesque-latin-600-normal.woff2")`.
  - Catch `OSError` and `ValueError` around every `ImageFont.truetype` call. If all attempts fail, return `ImageFont.load_default(size=size)`.
- Define `_stamp_geometry(qr_width: int, qr_height: int) -> dict[str, int]` returning exactly these keys and formulas:
  - `u = max(8, qr_width // 40)`
  - `postmark_d = max(1, int(round(0.42 * qr_width)))`
  - `paper_margin = 3 * u`
  - `label_band = 5 * u`
  - `perforation_band = 3 * u`
  - `paper_w = qr_width + 2 * paper_margin`
  - `paper_h = qr_height + paper_margin + label_band + paper_margin`
  - `extra = 2 * postmark_d + 2 * u`
  - `paper_x = 0`
  - `paper_y = extra`
  - `qr_x = paper_x + paper_margin`
  - `qr_y = paper_y + paper_margin`
  - `label_y = qr_y + qr_height`
  - `canvas_w = paper_w + extra`
  - `canvas_h = paper_h + extra`
- Define `stamp_png(qr_png: bytes, to_name: str, date_text: str) -> bytes`:
  - Open `qr_png` with `Image.open(BytesIO(qr_png))`, call `.load()`, and convert to `RGBA`. Catch any exception from opening/loading and raise `ValueError("Unreadable QR image") from exc`.
  - If width or height is `<= 0`, raise `ValueError`.
  - Create an opaque `RGBA` canvas of `_stamp_geometry` size filled with `PALETTE["envelope"]`.
  - Draw the paper stamp rectangle using `PALETTE["paper"]` at `[paper_x, paper_y, paper_x + paper_w - 1, paper_y + paper_h - 1]`.
  - Draw perforation half-circles of radius `u`, spaced `2 * u`, centred on all four paper edges, filled with `PALETTE["envelope"]`.
  - Draw a rule rectangle outline using `PALETTE["rule"]` at the paper rectangle with width `max(1, u // 2)`.
  - Paste the source QR at `(qr_x, qr_y)` without resizing; width and height must remain exactly the source QR width and height.
  - Draw `f"For {to_name}"` right-aligned at `paper_x + paper_w - 3 * u`, vertically centred in the `5u` label band, using `_load_font(max(8, 3 * u), weight=700, text=to_name)` and fill `PALETTE["postbox"]`.
  - Draw the postmark with diameter `postmark_d` on a transparent layer: outer ring, inner ring, `date_text`, and literal `"QR Greeting"`, using `_load_font(max(8, postmark_d // 10), weight=600, text=date_text + " QR Greeting")` and ink `PALETTE["ink"]` with alpha `153`. Rotate the layer `14` degrees anticlockwise with `Image.Resampling.BICUBIC` and expansion, then paste it centred at `(paper_w + extra // 2, extra // 2)` so it stays above and right of the paper and never covers the QR area.
  - Convert the final canvas to `RGB`, save to `BytesIO` with `format="PNG"`, and return the bytes.
- `streamlit/tests/test_stamp_image.py`: new pytest file with the tests listed below. Use `from streamlit.testing.v1 import AppTest` nowhere in this file; these are plain unit tests. Use no server, no background thread, and no file writes.

**Definition of done:**
- [ ] `streamlit/tests/test_stamp_image.py`, test `test_stamp_png_plain_round_trips_and_grows`: build a real QR with `build_greeting_qr(from_name="Ana", to_name="Li", message="Hello", theme="general", background="", visible_message="", all_sides=False)`, call `stamp_png(png, "Li", "2026-01-02")`, assert PNG magic bytes, assert the stamp image is larger than the source QR, assert `zxingcpp.read_barcodes(stamp_img.convert("L"))` returns at least one result, and assert `parse_greeting(result.text)["from"] == "Ana"`, `["to"] == "Li"`, `["theme"] == "general"`.
- [ ] `streamlit/tests/test_stamp_image.py`, test `test_stamp_png_dense_all_sides_round_trips_and_grows`: same pattern with `build_greeting_qr(..., message="A dense greeting " * 80, visible_message="A visible message", all_sides=True)`; assert larger, decodable, and matching `from`/`to`/`theme`.
- [ ] `streamlit/tests/test_stamp_image.py`, test `test_stamp_png_unreadable_bytes_raise_value_error`: loop over `b"PNG"` and `b""`; assert each call raises `ValueError`.
- [ ] `streamlit/tests/test_stamp_image.py`, test `test_stamp_png_top_left_and_opaque_png`: open the returned PNG, assert `.mode == "RGB"`, and assert `.getpixel((0, 0)) == stamp_image._rgb(PALETTE["envelope"])`.
- [ ] `streamlit/tests/test_stamp_image.py`, test `test_stamp_png_keeps_qr_native_pixels_and_postmark_outside`: open the source QR and stamp, call `_stamp_geometry`, crop the stamp at `(m["qr_x"], m["qr_y"], m["qr_x"] + source.width, m["qr_y"] + source.height)`, and assert the crop bytes equal the source RGB bytes exactly. This also proves the postmark did not overwrite QR modules.
- [ ] `streamlit/tests/test_stamp_image.py`, test `test_stamp_png_layout_metrics`: call `_stamp_geometry(400, 300)` and assert `u == max(8, 400 // 40)`, `paper_margin == 3 * u`, `label_band == 5 * u`, `perforation_band == 3 * u`, `postmark_d == round(0.42 * 400)`, `paper_w == 400 + 6 * u`, `paper_h == 300 + 11 * u`, `qr_x == 3 * u`, and `qr_y == m["extra"] + 3 * u`.
- [ ] `streamlit/tests/test_stamp_image.py`, test `test_stamp_png_label_is_right_aligned_postbox`: crop the label band, collect x positions whose RGB equals `stamp_image._rgb(PALETTE["postbox"])`, assert at least one exists, assert `max(x) <= paper_w - 3 * u`, and assert `max(x) >= paper_w - 3 * u - max(4, u)`.
- [ ] `streamlit/tests/test_stamp_image.py`, test `test_stamp_png_font_fallback_returns_png`: monkeypatch `stamp_image.ImageFont.truetype` to raise `OSError`, call `stamp_png` on a real QR, and assert the result starts with the PNG magic bytes.
- [ ] `streamlit/tests/test_stamp_image.py`, test `test_stamp_png_non_latin_to_name_returns_png`: call `stamp_png(real_qr, "李明", "2026-01-02")` and assert PNG magic bytes; this exercises the CJK-font fallback chain without requiring a specific font on the host.
- [ ] No other observable check is needed; all checks are in-process pytest assertions with no cleanup fixtures.

**Verify:**
```bash
python -m pytest streamlit/tests/test_stamp_image.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Phase 2: Send-step stamp download and translations
<!-- phase: 2 -->
<!-- targets: streamlit/translations.json, streamlit/tabs/guided_greeting.py, streamlit/tests/test_download_stamp_guided.py -->
<!-- frozen: streamlit/tests/test_guided_greeting.py, streamlit/tests/test_theme_config.py -->

**Goal:** The Send step renders `guided_download_stamp_btn` under the QR download only for real QR bytes, logs `qr-greeting-stamp.png` on click, and both new translation keys exist in `en` and `zh`.

**Changes:**
- `streamlit/tabs/guided_greeting.py`: import `from utils.stamp_image import stamp_png`.
- Add `_render_download_buttons(png_bytes: bytes, to_name: str, date_text: str) -> None` before `_render_generate_step`. It must call `st.download_button` for the existing QR download with exactly the existing parameters: label `_("guided.flow.download")`, `data=png_bytes`, `file_name="qr-greeting.png"`, `mime="image/png"`, `key="guided_download_btn"`, `type="primary"`, `width="stretch"`, `on_click=log_download`, `args=("qr-greeting.png",)`. Then:
  - Try `stamp = stamp_png(png_bytes, to_name, date_text)`.
  - Catch only `ValueError` and return without rendering a stamp button.
  - On success call `st.download_button(label=_("guided.flow.download_stamp"), data=stamp, file_name="qr-greeting-stamp.png", mime="image/png", key="guided_download_stamp_btn", type="secondary", width="stretch", on_click=log_download, args=("qr-greeting-stamp.png",))`.
- In `_render_generate_step`, inside the existing `stamp_col` block, replace the existing QR `st.download_button(...)` call with `_render_download_buttons(png_bytes, to_name, date_text)`. Keep the existing `url`, `png_bytes`, `_stats`, `date_text`, and layout unchanged. Do not add any colour literal.
- `streamlit/translations.json`: under the existing `en` object add flat keys `"guided.flow.download_stamp": "Download stamp"` and `"examples_tab.download_stamp": "Download stamp"`. Under the existing `zh` object add `"guided.flow.download_stamp": "下载邮票"` and `"examples_tab.download_stamp": "下载邮票"`. Preserve JSON validity and existing keys.
- `streamlit/tests/test_download_stamp_guided.py`: new pytest/AppTest file with the tests below. Use `from streamlit.testing.v1 import AppTest`. Do not write files. Monkeypatch `guided_greeting.log_download` for click tests.

**Definition of done:**
- [ ] `streamlit/tests/test_download_stamp_guided.py`, test `test_translation_keys`: load `streamlit/translations.json`, assert `data["en"]["guided.flow.download_stamp"] == "Download stamp"`, `data["zh"]["guided.flow.download_stamp"] == "下载邮票"`, `data["en"]["examples_tab.download_stamp"] == "Download stamp"`, and `data["zh"]["examples_tab.download_stamp"] == "下载邮票"`.
- [ ] `streamlit/tests/test_download_stamp_guided.py`, test `test_guided_real_qr_shows_stamp_button_under_qr`: define a module-level script function that imports `date`, `build_greeting_qr`, and `_render_download_buttons`, builds a real plain QR, and calls `_render_download_buttons(png, "Li", date.today().isoformat())`; run it with `AppTest.from_function(script).run()`, assert `len(at.download_button) == 2`, assert `at.download_button[0].key == "guided_download_btn"`, assert `at.download_button[1].key == "guided_download_stamp_btn"`, and assert `at.download_button[1].label == "Download stamp"`.
- [ ] `streamlit/tests/test_download_stamp_guided.py`, test `test_guided_fake_png_omits_stamp_button`: run a script calling `_render_download_buttons(b"PNG", "Li", "2026-01-02")`; assert `len(at.download_button) == 1`, `at.download_button[0].key == "guided_download_btn"`.
- [ ] `streamlit/tests/test_download_stamp_guided.py`, test `test_guided_stamp_click_logs`: monkeypatch `guided_greeting.log_download` to append names to a list, run the real-QR script, call `at.download_button[1].click()` then `at.run()`, and assert the list equals `["qr-greeting-stamp.png"]`.
- [ ] `streamlit/tests/test_download_stamp_guided.py`, test `test_guided_stamp_button_kwargs`: monkeypatch `guided_greeting._` to a lambda mapping `"guided.flow.download"` and `"guided.flow.download_stamp"` to fixed strings, monkeypatch `guided_greeting.st.download_button` to append `(args, kwargs)`, build a real QR, call `_render_download_buttons(png, "Li", "2026-01-02")`, assert two calls, and assert the second call has `kwargs["label"] == "Download stamp"`, `isinstance(kwargs["data"], bytes)`, `kwargs["file_name"] == "qr-greeting-stamp.png"`, `kwargs["mime"] == "image/png"`, `kwargs["key"] == "guided_download_stamp_btn"`, `kwargs["type"] == "secondary"`, `kwargs["width"] == "stretch"`, `kwargs["on_click"] is guided_greeting.log_download`, and `kwargs["args"] == ("qr-greeting-stamp.png",)`.
- [ ] The frozen existing `streamlit/tests/test_guided_greeting.py` still passes unchanged, including the fake-PNG test that expects one download button.
- [ ] No CLI/HTTP check is needed; all checks are in-process pytest assertions. No cleanup fixtures are needed.

**Verify:**
```bash
python -m pytest streamlit/tests/test_download_stamp_guided.py streamlit/tests/test_guided_greeting.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Phase 3: Example stamp downloads
<!-- phase: 3 -->
<!-- targets: streamlit/tabs/examples_tab.py, streamlit/tests/test_download_stamp_examples.py -->
<!-- frozen: streamlit/tests/test_examples_tab.py, streamlit/tests/test_theme_config.py -->

**Goal:** Every open example renders `examples_download_stamp_{key}` after its QR download only for readable QR bytes, and clicking it logs `example-{key}-stamp.png`.

**Changes:**
- `streamlit/tabs/examples_tab.py`: import `from utils.stamp_image import stamp_png`.
- Add `_render_example_downloads(key: str, png: bytes, to_name: str, date_text: str) -> None` before `render()`. It must call the existing QR download exactly as now: `st.download_button(_("examples_tab.download"), data=png, file_name=f"example-{key}.png", mime="image/png", key=f"examples_download_{key}", type="secondary", on_click=log_download, args=(f"example-{key}.png",))`. Then:
  - Try `stamp = stamp_png(png, to_name, date_text)`.
  - Catch only `ValueError` and return without rendering a stamp button.
  - On success call `st.download_button(label=_("examples_tab.download_stamp"), data=stamp, file_name=f"example-{key}-stamp.png", mime="image/png", key=f"examples_download_stamp_{key}", type="secondary", on_click=log_download, args=(f"example-{key}-stamp.png",))`.
- In `render()`, inside the open-example `with right:` block, replace the existing `file_name = f"example-{key}.png"` and `st.download_button(...)` block with `_render_example_downloads(key, png, to_name, today)`, keeping `st.caption(_("examples_tab.scan_tip"))` after it. Use the existing `today` variable as `date_text`; do not add a new date. Do not add any colour literal.
- `streamlit/tests/test_download_stamp_examples.py`: new pytest/AppTest file with the tests below. Use `from streamlit.testing.v1 import AppTest`. Do not write files. Monkeypatch `examples_tab.log_download` for click tests.

**Definition of done:**
- [ ] `streamlit/tests/test_download_stamp_examples.py`, test `test_example_real_qr_shows_stamp_button_after_qr`: define a module-level script function that imports `date`, `build_greeting_qr`, and `_render_example_downloads`, builds a real plain QR, and calls `_render_example_downloads("christmas", png, "Li", date.today().isoformat())`; run it with `AppTest.from_function(script).run()`, assert `len(at.download_button) == 2`, assert `at.download_button[0].key == "examples_download_christmas"`, assert `at.download_button[1].key == "examples_download_stamp_christmas"`, and assert `at.download_button[1].label == "Download stamp"`.
- [ ] `streamlit/tests/test_download_stamp_examples.py`, test `test_example_fake_png_omits_stamp_button`: run a script calling `_render_example_downloads("christmas", b"PNG", "Li", "2026-01-02")`; assert `len(at.download_button) == 1` and `at.download_button[0].key == "examples_download_christmas"`.
- [ ] `streamlit/tests/test_download_stamp_examples.py`, test `test_example_stamp_click_logs`: monkeypatch `examples_tab.log_download` to append names to a list, run the real-QR script, call `at.download_button[1].click()` then `at.run()`, and assert the list equals `["example-christmas-stamp.png"]`.
- [ ] `streamlit/tests/test_download_stamp_examples.py`, test `test_example_stamp_button_kwargs`: monkeypatch `examples_tab._` to a lambda mapping `"examples_tab.download"` and `"examples_tab.download_stamp"` to fixed strings, monkeypatch `examples_tab.st.download_button` to append `(args, kwargs)`, build a real QR, call `_render_example_downloads("christmas", png, "Li", "2026-01-02")`, assert two calls, and assert the second call has `kwargs["label"] == "Download stamp"`, `isinstance(kwargs["data"], bytes)`, `kwargs["file_name"] == "example-christmas-stamp.png"`, `kwargs["mime"] == "image/png"`, `kwargs["key"] == "examples_download_stamp_christmas"`, `kwargs["type"] == "secondary"`, `kwargs["on_click"] is examples_tab.log_download`, and `kwargs["args"] == ("example-christmas-stamp.png",)`. Assert the second call does not pass `width`.
- [ ] The frozen existing `streamlit/tests/test_examples_tab.py` still passes unchanged, including the fake-`b"PNG"` example that expects one download button.
- [ ] No CLI/HTTP check is needed; all checks are in-process pytest assertions. No cleanup fixtures are needed.

**Verify:**
```bash
python -m pytest streamlit/tests/test_download_stamp_examples.py streamlit/tests/test_examples_tab.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Risks
- Pillow font handling varies by host. Phase 1’s `test_stamp_png_font_fallback_returns_png` forces `ImageFont.truetype` to fail and still requires PNG bytes, so a broken fallback is caught.
- The postmark could overwrite QR modules if the extra top/right space is too small. Phase 1’s exact QR-crop assertion catches any overlap or scaling.
- Real QR decode can be sensitive to image mode. Phase 1 uses `zxingcpp.read_barcodes(stamp_img.convert("L"))`, matching Scan’s behaviour.
- Translation JSON shape could be wrong. Phase 2’s `test_translation_keys` fails immediately if the dotted keys are not under `en`/`zh`.
- AppTest download-button order could change. Phases 2 and 3 assert both index order and exact keys; key assertions are the real contract.
- Existing fake-PNG tests depend on `stamp_png` raising `ValueError`. Phases 2 and 3 run the frozen existing guided/examples tests in their Verify blocks.

## Open questions
None.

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

