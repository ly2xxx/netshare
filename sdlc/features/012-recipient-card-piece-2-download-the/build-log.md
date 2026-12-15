# Build log: 012-recipient-card-piece-2-download-the

The plan was re-made (issue #90) after the design gave the stamp's exact geometry (#89). An earlier plan was never built.

## Phase 1: Stamp image helper

- Files changed:
  - `streamlit/utils/stamp_image.py`: new; `stamp_png` and helpers.
  - `streamlit/tests/test_stamp_image.py`: new, with 8 tests.
- Verify: `python -m pytest streamlit/tests/test_stamp_image.py -v`. Result: 8 passed. The full suite: 182 passed.
- Phase PR: #91. Phase check passed.
- Deviations:
  - The label draw catches `UnicodeEncodeError`. With only Pillow's bitmap font left, a name outside Latin-1 (for example "李") cannot be drawn, so the characters it can't draw are replaced instead of failing the stamp. The plan's CJK test exposed this.
  - In that test, the fake `truetype` returns a bitmap font made before patching, not `ImageFont.load_default()`. `load_default()` goes through the patched `truetype` itself.

## Phase 2: Send stamp download

- Files changed:
  - `streamlit/tabs/guided_greeting.py`: adds `_render_stamp_download`, called under the QR download in `_render_generate_step`.
  - `streamlit/translations.json`: adds `guided.flow.download_stamp` and `examples_tab.download_stamp`, in `en` and `zh`.
  - `streamlit/tests/test_guided_download_stamp.py`: new.
- Verify: `python -m pytest streamlit/tests/test_guided_download_stamp.py streamlit/tests/test_guided_greeting.py -v`. Result: 37 passed. The full suite: 185 passed.
- Phase PR: #92. Phase check passed.
- Deviations:
  - AppTest's download-button proto has no `file_name` or `mime` field. The test checks the file name through the logged click instead.
  - The translations are read with `Path.read_text(encoding="utf-8")`, because `json.loads` has no `encoding` argument.

## Phase 3: Example stamp downloads

- Files changed:
  - `streamlit/tabs/examples_tab.py`: adds `_render_example_stamp_download`, called after the QR download in an open example.
  - `streamlit/tests/test_examples_download_stamp.py`: new.
- Verify: `python -m pytest streamlit/tests/test_examples_download_stamp.py streamlit/tests/test_examples_tab.py streamlit/tests/test_guided_greeting.py -v`. Result: 50 passed. The full suite: 188 passed.
- Phase PR: #93. Phase check passed.
- Deviations:
  - The same `file_name`/`mime` proto limit as phase 2.
  - `test_existing_fake_png_screens_still_pass` is a real test: an open example built from a fake PNG keeps its single QR download.
- Manual check (Streamlit 1.68.0, Playwright):
  - Examples → Christmas → "Download stamp" saves `example-christmas-stamp.png`.
  - Uploading that file in Scan QR Code shows the Christmas letter with its background.
