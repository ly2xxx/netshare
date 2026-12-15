<!-- sdlc stage=plan model=deepseek-v4.1-flash:cloud from=intent.md,spec.md,docs/message-position.md#rules-for-every-piece,docs/message-position.md#facts-the-plan-must-not-guess,docs/message-position.md#piece-1@4f9b436 -->
## Approach
Add two small pure helpers in `streamlit/qr/display.py` and change only the background branch of `display_greeting_letter` into a flex-column letter with optional local-image aspect ratio, top/bottom spacers, compact message markup, background-only CSS, and a narrow-width rule. Prove the helpers with unit tests and the rendered HTML through `AppTest` and the iframe `srcdoc`, while leaving the no-background `st.markdown` branch untouched.

## Coverage
| Done when (intent.md) | Spec behaviours | Phase |
| :-- | :-- | :-- |
| A local picture background such as `seeberger.jpg` keeps its 1752:2336 shape in a centred card; a video or web background has no forced aspect ratio. | 1, 2, 3 | 1 (helper), 2 (render) |
| With no stored position, the message sits directly below To and From and is centred; a stored position from 0 to 100 moves it proportionally from top to bottom, and left/center/right aligns it; missing, invalid or out-of-range values fall back safely to top/centre and 0–100. | 4, 5, 6, 7, 8, 9, 10 | 1 (helper), 2 (render) |
| A background letter’s message starts with the message itself, with no leading blank line, is drawn above the theme icon, and the date footer follows after the message instead of overlapping it. | 5, 11, 12, 13, 14 | 2 |
| A letter without a background has exactly today’s appearance and behaviour, with no position space or aspect-ratio effects. | 15 | 2 |
| At narrow widths the card keeps readable padding and message sizing, with the existing airmail colours, overlay, shadow and fonts, and no screen adds a colour literal. | 16, 17, 18 | 2 |
| The existing tests still pass. | 17, 18, 19 | 2 |

## Phase 1: Helper functions for image size and letter position
<!-- phase: 1 -->
<!-- targets: streamlit/qr/display.py, streamlit/tests/test_letter_position.py -->
<!-- frozen: streamlit/tests/conftest.py, streamlit/tests/test_letter_stationery_style.py, streamlit/tests/test_link_safety.py, streamlit/tests/test_theme_config.py, streamlit/tests/test_view_page_background.py, streamlit/tests/test_guided_greeting.py -->

**Goal:** `display.py` exposes `_image_size` and `letter_position` with the exact fallback and clamping behaviour the spec names.

**Changes:**
- `streamlit/qr/display.py`: ensure the module imports `Optional` and `Tuple` from `typing` and `Image` from `PIL` (the module already uses Pillow for QR images). Add exactly:
  ```python
  def _image_size(path: str) -> Optional[Tuple[int, int]]:
      try:
          image = Image.open(path)
          try:
              return image.size
          finally:
              image.close()
      except Exception:
          return None
  ```
- `streamlit/qr/display.py`: add exactly:
  ```python
  def letter_position(greeting: Dict) -> tuple[int, str]:
      raw_y = greeting.get("text_y")
      if isinstance(raw_y, int) and not isinstance(raw_y, bool):
          y = max(0, min(100, raw_y))
      else:
          y = 0
      raw_align = greeting.get("text_align")
      align = raw_align if raw_align in ("left", "center", "right") else "center"
      return y, align
  ```
- Do not change `display_greeting_letter` in this phase.
- `streamlit/tests/test_letter_position.py`: create the file with `from pathlib import Path`, `from qr.display import _image_size, letter_position`, and `STREAMLIT_DIR = Path(__file__).resolve().parents[1]`. Add only the helper tests below.

**Definition of done:**
- [ ] `streamlit/tests/test_letter_position.py`, test `test_image_size_returns_none_for_unreadable_path`: call `_image_size(str(STREAMLIT_DIR / "gif" / "definitely-missing.jpg"))` and assert the result `is None`. This proves spec behaviour 3 without creating a file.
- [ ] `streamlit/tests/test_letter_position.py`, test `test_image_size_reads_seeberger_dimensions`: call `_image_size(str(STREAMLIT_DIR / "gif" / "seeberger.jpg"))` and assert `== (1752, 2336)`. This proves the reference image shape used by spec behaviour 1.
- [ ] `streamlit/tests/test_letter_position.py`, test `test_letter_position_defaults_to_top_center`: assert `letter_position({}) == (0, "center")` and `letter_position({"text_y": None, "text_align": None}) == (0, "center")`. This proves spec behaviour 9/10 missing-value fallbacks.
- [ ] `streamlit/tests/test_letter_position.py`, test `test_letter_position_clamps_and_rejects_non_integers`: assert `letter_position({"text_y": 150}) == (100, "center")`, `letter_position({"text_y": -5}) == (0, "center")`, `letter_position({"text_y": "x"}) == (0, "center")`, and `letter_position({"text_y": 40.5}) == (0, "center")`. This proves spec behaviours 8 and 9.
- [ ] `streamlit/tests/test_letter_position.py`, test `test_letter_position_accepts_valid_alignment`: assert `"left"`, `"center"`, and `"right"` are returned unchanged; assert `"justify"`, `"x"`, and `None` return `"center"`. This proves spec behaviour 10.
- [ ] No test starts a process, writes a file, uses the network, or needs teardown. `AppTest` is not imported in this phase.

**Verify:**
```bash
python -m pytest streamlit/tests/test_letter_position.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Phase 2: Background letter flex layout, compact message, and CSS
<!-- phase: 2 -->
<!-- targets: streamlit/qr/display.py, streamlit/tests/test_letter_position.py -->
<!-- frozen: streamlit/tests/conftest.py, streamlit/tests/test_letter_stationery_style.py, streamlit/tests/test_link_safety.py, streamlit/tests/test_theme_config.py, streamlit/tests/test_view_page_background.py, streamlit/tests/test_guided_greeting.py -->

**Goal:** A background letter renders with the picture-first flex layout, correct default or stored message position/alignment, compact message text, and the narrow-width CSS, while a no-background letter still takes the unchanged `st.markdown` branch.

**Changes:**
- `streamlit/qr/display.py`, `display_greeting_letter(greeting: Dict) -> None`: leave the no-background `st.markdown` branch byte-for-byte unchanged. In the background branch only:
  - Compute `y, align = letter_position(greeting)`.
  - Build the two spacers exactly as:
    ```python
    top_space = f'<div class="letter-space" style="flex-grow: {y}"></div>'
    bottom_space = f'<div class="letter-space" style="flex-grow: {100 - y}"></div>'
    ```
  - Replace the current multi-line `.letter-body` markup with exactly:
    ```python
    body_html = (
        f'<div class="letter-body" style="text-align: {align}">'
        f'{message_html}'
        '</div>'
    )
    ```
    There must be no newline or space between the opening `<div ...>` and `message_html`, and none before `</div>`. Keep the existing escaping that produces `message_html`.
  - Inline container style: keep the existing `min-height: 400px` and the existing background-image/background_html setup. Append exactly `display: flex; flex-direction: column; margin: 20px auto 0;` to the background container’s inline style.
  - Local image only: in the existing local-image sub-branch where `background_path` is used to build the base64 `background-image`, call `size = _image_size(background_path)`. When `size is not None`, set `width, height = size` and append exactly:
    ```python
    f"aspect-ratio: {width} / {height}; max-width: calc(560px * {width} / {height});"
    ```
    Do not call `_image_size` in the video/web `background_html` sub-branch, and do not add `aspect-ratio` there.
  - Background order: output the existing `.letter-header`, then `top_space`, then `body_html`, then `bottom_space`, then the existing `.letter-footer`, then the existing `.letter-watermark`. Keep the existing header/footer/watermark contents and the existing absolute-position video/web background element and its CSS unchanged.
  - Add this CSS only inside the background branch’s `<style>` block, after the existing base rules:
    ```css
    .letter-space { min-height: 0; }
    .letter-header { margin-bottom: 12px; }
    .letter-body { margin-bottom: 0; z-index: 2; }
    .letter-footer { bottom: auto; left: auto; margin-top: 12px; }
    @media (max-width: 420px) {
      .letter-container { padding: 1.25rem; }
      .letter-body { font-size: 1.05em; line-height: 1.45; }
    }
    ```
  - Keep `components.html(html_content, height=600, scrolling=True)` unchanged.
- `streamlit/tests/test_letter_position.py`: extend the Phase 1 file. Add imports `re` and `from streamlit.testing.v1 import AppTest`. Add a module-level helper:
  ```python
  def _render_html(greeting):
      script = (
          "from qr.display import display_greeting_letter\n"
          f"display_greeting_letter({greeting!r})\n"
      )
      at = AppTest.from_string(script).run()
      assert not at.exception
      iframes = at.get("iframe")
      assert iframes
      return iframes[0].proto.srcdoc
  ```
  Also add:
  ```python
  def _run_app(greeting):
      script = (
          "from qr.display import display_greeting_letter\n"
          f"display_greeting_letter({greeting!r})\n"
      )
      return AppTest.from_string(script).run()
  ```
  These helpers run in-process, start no server, make no network request, write no file, and need no teardown. Add the render tests below.

**Definition of done:**
- [ ] `streamlit/tests/test_letter_position.py`, test `test_background_letter_uses_local_image_aspect_ratio`: render `{"message": "Hello", "from": "A", "to": "B", "theme": "general", "background": "seeberger.jpg"}` with `_render_html`. Assert `"aspect-ratio: 1752 / 2336"` and `"max-width: calc(560px * 1752 / 2336)"` are in the srcdoc, and assert the container style contains `margin: 20px auto 0`. This proves spec behaviours 1 and 4.
- [ ] `streamlit/tests/test_letter_position.py`, test `test_video_background_has_no_aspect_ratio`: render the same greeting with `"background": "https://example.com/clip.mp4"`. Assert `"aspect-ratio"` is not in the srcdoc and `"display: flex; flex-direction: column"` is present. This proves spec behaviour 2.
- [ ] `streamlit/tests/test_letter_position.py`, test `test_background_letter_default_layout_and_message`: render a background greeting with `"message": "Hello"` and no `text_y`/`text_align`. Assert the srcdoc contains `'<div class="letter-space" style="flex-grow: 0"></div>'`, `'<div class="letter-body" style="text-align: center">Hello</div>'`, `'<div class="letter-space" style="flex-grow: 100"></div>'` in that order, and a CSS rule matching `\.letter-header\s*\{\s*margin-bottom:\s*12px;`. This proves spec behaviours 5 and 11.
- [ ] `streamlit/tests/test_letter_position.py`, test `test_background_letter_stored_position_and_alignment`: render `{"message": "Hello", "from": "A", "to": "B", "theme": "general", "background": "seeberger.jpg", "text_y": 40, "text_align": "right"}`. Assert the first spacer has `flex-grow: 40`, the second has `flex-grow: 60`, and the body is exactly `'<div class="letter-body" style="text-align: right">Hello</div>'`. This proves spec behaviour 6.
- [ ] `streamlit/tests/test_letter_position.py`, test `test_background_letter_alignment_values`: loop `"left"`, `"center"`, `"right"` in `text_align`, render each, and assert the body opening tag contains `text-align: <value>`. This proves spec behaviour 7.
- [ ] `streamlit/tests/test_letter_position.py`, test `test_background_letter_empty_message_has_no_blank_line`: render `"message": ""` with a background. Assert the srcdoc contains `'<div class="letter-body" style="text-align: center"></div>'` and does not contain `'<div class="letter-body" style="text-align: center">\n'`. This proves spec behaviour 12.
- [ ] `streamlit/tests/test_letter_position.py`, test `test_background_letter_css_layering_and_footer`: render a background greeting. Assert the srcdoc contains CSS matching `.letter-body` with `margin-bottom: 0` and `z-index: 2`, `.letter-watermark` with `z-index: 1`, and `.letter-footer` with `bottom: auto`, `left: auto`, and `margin-top: 12px`. Assert the index of `'<div class="letter-space" style="flex-grow: 100"></div>'` is less than the index of `'<div class="letter-body"'`, which is less than the index of `'<div class="letter-footer"'`. This proves spec behaviours 13 and 14.
- [ ] `streamlit/tests/test_letter_position.py`, test `test_background_letter_narrow_media_query`: render a background greeting. Assert the srcdoc contains `"@media (max-width: 420px)"`, a `.letter-container` rule with `padding: 1.25rem`, and a `.letter-body` rule with `font-size: 1.05em; line-height: 1.45`. This proves spec behaviour 16.
- [ ] `streamlit/tests/test_letter_position.py`, test `test_no_background_letter_has_no_position_markup`: call `_run_app({"message": "Hello", "from": "A", "to": "B", "theme": "general"})`. Assert `not at.exception`, `len(at.get("iframe")) == 0`, and the joined `at.markdown[...].value` text contains neither `"letter-space"` nor `"aspect-ratio"`. This proves spec behaviour 15.
- [ ] The existing `test_letter_stationery_style.py`, `test_link_safety.py`, and `test_theme_config.py` remain unchanged and pass in the Verify block, proving spec behaviours 17 and 18.

**Verify:**
```bash
python -m pytest streamlit/tests -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Risks
- `_image_size` may receive the wrong background path in the real rendering branch; the Phase 2 aspect-ratio test catches this through `display_greeting_letter`, not just the helper unit test.
- Making the background container a flex column could disturb the absolute-position video/web background element; the Phase 2 no-aspect test checks the video branch, and the existing view/guided tests catch broader regressions.
- CSS specificity may leave the old header margin, footer offset, or body margin in force; the Phase 2 CSS assertions and `test_letter_stationery_style.py` catch this.
- Whitespace around `message_html` may survive; the exact body-tag assertions for `"Hello"` and `""` catch this.
- The no-background branch may accidentally receive new markup or CSS; `test_no_background_letter_has_no_position_markup` and the full suite catch this.
- AppTest may not expose the iframe as expected; the Phase 2 helper asserts `iframes` is non-empty before reading `proto.srcdoc`.

## Open questions
None.

## Hand back
When every phase is built and its Verify block passes:
1. Create `sdlc/features/013-message-position-piece-1-words-clear/build-log.md` with one section per phase, in order. Head each
   one `## Phase <n>: <title>`, then list the files changed, the Verify command
   you ran and its result, and any deviation from this plan (or "none").
2. Commit it and push it to `feature/013-message-position-piece-1-words-clear`.

Commit only this plan's targets and `build-log.md`. Leave every other file alone,
including other features' documents under `sdlc/features/`, even for formatting;
verification fails on any file outside the targets.

The pipeline waits for this file. Once it has a section for every phase, it
verifies the whole branch and opens the pull request.

