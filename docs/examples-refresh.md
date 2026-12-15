# Examples Refresh

The Examples tab shows seven sample greetings, but their QR codes leave out
the background: `examples_tab.py` never passes one to `create_holiday_greeting`,
so a scanned example opens a plain letter. This epic gives each example a
picture from the app's own background pool, shows the letter exactly as the
recipient sees it, and adds a small download per example, so a person can
download the code and play it back through Scan QR Code. It is built in 1
piece, one SDLC feature.

## Rules for every piece

- **The screen** is `streamlit/tabs/examples_tab.py`, its one public function
  `render()`. Build each QR code with `tabs.components.build_greeting_qr`,
  show it with `utils.stationery.stamp_html`, and show the letter with
  `qr.display.display_greeting_letter`. Don't write new QR, stamp or
  letter code, and don't change those three functions.
- **Look and feel**: the airmail stationery from `docs/airmail-redesign.md`,
  which is already in `config.CSS_STYLES`. No new visual direction is in
  scope.
  - Each example is an expander. Inside it, the letter (with its background)
    sits on the left and the stamp sits on the right, with the download and a
    one-line tip under the stamp. The stamp stays the one bold element.
  - Below 640px Streamlit stacks the two columns.
  - `tabs/*.py` adds no colour literal (`tests/test_theme_config.py` pins
    the allowed set) and no inline style.
- **Light by default**: an example builds its QR code and letter only while
  its expander is open. `app.py` renders every tab on every rerun, and the
  backgrounds are embedded as base64.
- **Text**: every new or changed string is a key in
  `streamlit/translations.json`, in `en` and `zh`, read with `get_text as _`.
  Copy is plain sentence case, with no "→" in labels.
- **Tests**: pytest in `streamlit/tests/`, in `AppTest` style. Copy
  `tests/test_guided_greeting.py`.
  - Tests never run `app.py`, and they need no network.
  - Tests write no files: monkeypatch `log_download`, because it appends to
    `track.csv`.
- **Never in scope**: other tabs, `greeting_formats.py`, `qr/generator.py`,
  `qr/display.py`, `utils/stationery.py`, the background files themselves
  (none added, renamed or resized), the examples' existing names and
  messages.

## Facts the plan must not guess

Read from the code on 2026-12-15 (Streamlit 1.68.0). Use these exactly.

- `streamlit/tabs/components.py`: `build_greeting_qr(from_name, to_name,
  message, theme, background="", visible_message="", all_sides=False)`
  returns `(url, png_bytes, stats)`. It passes `background` into the URL as
  `bg=`.
- `streamlit/utils/stationery.py`: `stamp_html(png_bytes, to_name, emoji,
  date_text) -> str` returns HTML for `st.markdown(..., unsafe_allow_html=True)`.
- `streamlit/config.py`: `THEME_ICONS[theme]` gives the theme's emoji. Use
  `THEME_ICONS.get(theme) or "✉️"`.
- `streamlit/qr/display.py`: `display_greeting_letter(greeting)` takes the
  keys `to`, `from`, `message`, `theme`, `background` and `created`.
  - A local background is drawn only when its file name is in
    `utils.file_utils.get_all_available_backgrounds()[0]` (the `keep/` and
    `gif/` folders).
  - A YouTube link is drawn as an embedded video.
- `streamlit/utils/download_tracker.py`: `log_download(filename)`. The Send
  step calls it through `st.download_button(..., on_click=log_download,
  args=(filename,))`.
- Scan (`streamlit/tabs/scan_tab.py`) reads an upload with
  `zxingcpp.read_barcodes(image.convert('L'))[0].text`. It then calls
  `greeting_formats.parse_greeting(text)`, which uses
  `decode_greeting_from_url` and turns `bg` back into `greeting["background"]`.
  `zxing-cpp` is in `streamlit/requirements.txt`.
- **Prototype, run in this session.** All seven examples below were built with
  `build_greeting_qr` and decoded with zxing as above, and each gave back its
  theme and background. The largest code, mission (all sides), is 1784×1448 px
  and 83 KB.
- `st.expander(label, key=..., on_change="rerun")` returns a container whose
  `.open` is `True` or `False`. With the default `on_change="ignore"`, `.open`
  is `None` and the body always runs.
  - In `AppTest`, `at.session_state["<key>"] = True` followed by `at.run()`
    opens it. This was checked in this session.
  - The source is `.venv/lib/python3.13/site-packages/streamlit/elements/layouts.py`.
- `streamlit/translations.json` has flat keys under `"en"` and `"zh"`.
  - Existing keys: `examples_tab.header`, `examples_tab.intro`, and
    `examples_tab.<key>.title|from|to|message` for the seven keys below.
  - `.visible_message` exists only for farewell, valentine, marketing and
    mission.
  - `guided.flow.download` is "Download QR code" / "下载二维码".
  - `app.tabs.scan` is "Scan QR Code" / "扫描二维码".

## Done

Piece 1 (#79):
- `streamlit/tabs/examples_tab.py` has a module-level `EXAMPLES`: seven dicts
  with `key`, translation keys for the texts, `theme`, `background` and
  `all_sides`.
- `render()` shows `st.title`, then one lazy expander per example
  (`examples_open_<key>`). An open example shows its letter, its stamp, and a
  `examples_download_<key>` button that saves `example-<key>.png`.
- New translation keys: `examples_tab.download` and `examples_tab.scan_tip`.
  `examples_tab.intro` has new copy.
- Tests are in `streamlit/tests/test_examples_tab.py`. They include the
  download-and-Scan round trip for all seven examples.

The epic is complete.

## Piece 1: Examples you can see and scan

Each example opens to its letter with its background picture, beside its QR
stamp and a download that plays back through Scan QR Code.

- `examples_tab.EXAMPLES` is a module-level tuple of dicts, in this order:

  | `key` | `theme` | `background` | `all_sides` |
  | :-- | :-- | :-- | :-- |
  | `christmas` | `snowflake` | `Christmas-Animation1.gif` | False |
  | `newyear` | `fireworks` | `NewYear-Animation2.gif` | False |
  | `wedding` | `champagne` | `letter-background-design-01.jpg` | False |
  | `farewell` | `farewell` | `Valentine-Animation2.jpg` | False |
  | `valentine` | `valentine` | `Valentine-Animation1.jpg` | False |
  | `marketing` | `lights` | `https://youtu.be/dQw4w9WgXcQ` | False |
  | `mission` | `burn_after_read` | `""` | True |

  The texts stay as translation keys, read at render time.
- `render()` does the following:
  - Shows `st.title(_("examples_tab.header"))`, which replaces the
    `main-header` markup.
  - Then shows `st.write(_("examples_tab.intro"))` with new copy: en "Open an
    example to see the card its QR code opens. Download the code, then upload
    it in Scan QR Code to try it." and zh "打开一个示例，查看其二维码打开的卡片。下载二维码，然后在“扫描二维码”中上传试试。"
  - For each example, in order, it opens `st.expander(_(title key),
    key=f"examples_open_{key}", on_change="rerun")`. Only while `.open` is
    `True` it does the following:
    - Calls `build_greeting_qr` once, with the example's from, to, message,
      theme, background, visible message (or `""`) and `all_sides`.
    - Left column: `display_greeting_letter` with the same fields and
      `created` set to today's ISO date.
    - Right column:
      - the stamp, from `stamp_html(png, to, emoji, today)`;
      - `st.download_button(_("examples_tab.download"), data=png,
        file_name=f"example-{key}.png", mime="image/png",
        key=f"examples_download_{key}", type="secondary",
        on_click=log_download, args=(file_name,))`;
      - `st.caption(_("examples_tab.scan_tip"))`.
- New keys:
  - `examples_tab.download`: en "Download QR code", zh "下载二维码".
  - `examples_tab.scan_tip`: en "To try it, upload this file in Scan QR
    Code.", zh "要试一试，请在“扫描二维码”中上传此文件。"
- Removed:
  - the theme line built from `create_tab.step1.title`, the divider and the
    From/To lines (the letter shows them);
  - the direct `generate_qr_code`, `create_holiday_greeting`,
    `encode_greeting_to_url` and `display_qr_with_protection` calls.
- Tests go in `streamlit/tests/test_examples_tab.py`:
  - Every non-empty, non-http background is in
    `get_all_available_backgrounds()[0]`.
  - For each example, `build_greeting_qr`'s PNG, decoded with zxing as Scan
    does and passed to `parse_greeting`, gives back that example's from, to,
    message, theme and background. This is the download-and-Scan check,
    automated.
  - With every expander closed, there are no download buttons and
    `build_greeting_qr` is never called (spy on it).
  - Opening `examples_open_christmas` shows exactly one download button,
    `examples_download_christmas`, of type `secondary`. Clicking it calls
    `log_download` with `example-christmas.png`. (AppTest's download proto
    has no file name; the logged name stands in for it.) The page has a
    `qg-stamp`.
  - The page has no `main-header`, and `at.title[0].value` is the header.
  - Both new keys and the new intro exist in `en` and `zh`.
