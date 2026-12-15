# Recipient Card and Stamp

A card sent with a background shows it to the sender on the Send step and in
Scan QR Code. The person who scans the code with a phone camera lands on the
recipient page instead (`?tab=view`), and that page draws a plain airmail card
that ignores the link's `bg`. This epic shows the background on the recipient
page. It also lets the sender download the finished QR code as the perforated
stamp with its postmark, the way the Send step shows it, as a PNG that still
scans. It is built in 2 pieces, in order. Each piece builds on the code the
earlier one merged.

## Rules for every piece

- **Reuse, don't redraw**:
  - The background letter is `qr.display.display_greeting_letter`, unchanged.
  - The QR code is `tabs.components.build_greeting_qr`, unchanged.
  - The on-screen stamp stays `utils.stationery.stamp_html`. The stamp image
    copies its layout.
- **Look and feel**: the existing airmail stationery (`docs/airmail-redesign.md`).
  No new visual direction is in scope.
  - The stamp image uses only `config.PALETTE` colours: envelope behind,
    paper stamp, rule border, postbox label, ink postmark at 60% opacity.
  - It uses the bundled Bricolage Grotesque from `streamlit/static/fonts/`.
  - The postmark never covers QR modules.
  - Screens add no colour literal to `app.py` or `tabs/*.py`
    (`tests/test_theme_config.py`).
- **Safety**: values from a link are drawn only through
  `display_greeting_letter`, `card_html` or `stamp_html`, which already escape
  them and allow only known backgrounds. No new raw HTML.
- **Text**: every new string is a key in `streamlit/translations.json`, in `en`
  and `zh`, read with `get_text as _`. Sentence case, no "→".
- **Tests**: pytest in `streamlit/tests/`. `AppTest` for screens, plain unit
  tests for pure helpers.
  - Tests never run `app.py`, and they need no network.
  - Tests write no files: monkeypatch `log_download`.
- **Never in scope**:
  - the Marketing Funnel's flow and its view (`render_funnel_view`);
  - Batch;
  - `greeting_formats.py` and `qr/generator.py`;
  - new background files.

## Facts the plan must not guess

Read from the code on 2026-12-15 (Streamlit 1.68.0, Pillow 13.0.0). Use these
exactly.

- `streamlit/tabs/view_page.py`, `render()`, greeting branch:
  - `greeting = decode_greeting_from_url(query_params)`. `greeting["background"]`
    is present only when the link has `bg`.
  - It then draws `st.markdown(card_html(from, to, message, emoji),
    unsafe_allow_html=True)`, then the tertiary button `view_write_own_card`
    ("Write your own card"), which clears the query.
- `qr.display.display_greeting_letter(greeting)`:
  - It reads `to`, `from`, `message`, `theme`, `background` and `created`.
  - When it draws a background, it renders through `components.html(...,
    height=600, scrolling=True)`. In `AppTest` that is `at.get("iframe")[0]`,
    whose `proto.srcdoc` contains `with-background`. This was checked in this
    session.
  - With an unknown background it draws the letter with no background.
- **A throwaway check in this session**: a Pixel 7 opened a link with
  `bg=seeberger.jpg` (a file in `streamlit/gif/`). The letter with its
  background fits the 600px frame at phone width.
- `tests/test_view_page_card.py` pins one `qg-card` for links without `bg`.
  It must keep passing unchanged.
- `stamp_html(png_bytes, to_name, emoji, date_text)` draws:
  - the QR on paper with a `rule` border;
  - a perforated edge;
  - "For <to>" in postbox red under the code;
  - a postmark ring (ink, 60% opacity, rotated -14°) with the date and
    "QR Greeting", on the stamp's top-right edge.
- **Send step** (`tabs/guided_greeting.py`, `_render_generate_step`):
  - `url, png_bytes, _stats = components.build_greeting_qr(...)`.
  - `date_text = date.today().isoformat()`.
  - `st.download_button(_("guided.flow.download"), data=png_bytes,
    file_name="qr-greeting.png", mime="image/png", key="guided_download_btn",
    type="primary", width="stretch", on_click=log_download,
    args=(filename,))` sits in `stamp_col` under the stamp.
- **Examples** (`tabs/examples_tab.py`): inside an open example's right column
  there is the stamp, then `st.download_button(_("examples_tab.download"),
  ..., file_name=f"example-{key}.png", key=f"examples_download_{key}",
  type="secondary", ...)`, then `st.caption(_("examples_tab.scan_tip"))`.
- **Test fakes are not images**: `tests/test_guided_greeting.py` uses
  `FAKE_PNG = b"\x89PNG\r\n\x1a\n"` and `tests/test_examples_tab.py` uses
  `b"PNG"`. Those tests count download buttons (`len(at.download_button) ==
  1`) and click `at.download_button[0]`.
- **Pillow 13 here opens the bundled `.woff2` fonts** with
  `ImageFont.truetype`. Pillow on another host may not, so fall back to
  `ImageFont.load_default(size=...)`.
- **The stamp prototype was run in this session.** A stamp built from
  `build_greeting_qr` output was decoded with `zxingcpp.read_barcodes(img.convert("L"))`,
  as Scan does. It decoded for a plain code, a code with a visible message,
  and the densest one (all sides, 1961×1877 px, 169 KB).

## Done

Piece 1 (#86):
- `tabs/view_page.py` imports `display_greeting_letter`. A greeting link with
  a non-empty `bg` draws that letter, in one iframe. Without `bg` it draws the
  `card_html` card as before. `view_write_own_card` follows in both cases.
- Tests are in `tests/test_view_page_background.py`.

## Piece 1: The recipient sees the background

Scanning a card that has a background opens a page that shows it, as Send and
Scan do.

- In `view_page.render()`, greeting branch:
  - When `greeting.get("background")` is non-empty, call
    `display_greeting_letter(greeting)` instead of the `card_html` markdown.
  - Otherwise draw the card exactly as today.
  - The `view_write_own_card` button follows in both cases, unchanged.
- Import `display_greeting_letter` at module level in `view_page.py`.
- Tests go in `streamlit/tests/test_view_page_background.py`:
  - A link with `f=A&t=B&m=Hello&th=snowflake&bg=Christmas-Animation1.gif`
    gives one iframe whose srcdoc contains `with-background`, `B` and `Hello`,
    no `qg-card`, and the `view_write_own_card` button.
  - The same link without `bg` still gives one `qg-card` and no iframe.
  - `m=<i>X</i>` with a `bg` shows `&lt;i&gt;X` in the srcdoc and no raw
    `<i>X`.
  - A `bg` that isn't a known background or a web link
    (`bg=../../etc/passwd`) draws no background: no `with-background`, and
    no exception.
- `tests/test_view_page_card.py` is frozen.

## Piece 2: Download the stamp

Next to "Download QR code", the sender can download the stamp as a PNG that
still scans.

- **New module `streamlit/utils/stamp_image.py`**, with
  `stamp_png(qr_png: bytes, to_name: str, date_text: str) -> bytes`.
  - Pure: imports PIL and `config.PALETTE`, never streamlit.
  - It raises `ValueError` when `qr_png` isn't a readable image.
  - The QR keeps its native pixel size; nothing is scaled.
  - Layout, with `u = max(8, qr_width // 40)`:
    - a paper stamp with a `3u` margin and a `5u` label band, inside a `rule`
      border;
    - a `3u` perforation band of envelope-coloured half-circles on all four
      edges;
    - "For <to_name>", right-aligned in postbox red (Bricolage 700) under
      the code. A name outside Latin-1 uses the first of
      `NotoSansCJK-Regular.ttc`, `WenQuanYiMicroHei.ttf`, `msyh.ttf` or
      `simhei.ttf` that loads, else the default font;
    - a postmark with diameter `0.42 × qr_width` at the image's top-right:
      a double ring with the date and "QR Greeting" (Bricolage 600), ink at
      alpha 153, rotated 14° anticlockwise, placed in the space the image
      adds above and to the right of the stamp, so it never overlaps the
      code;
    - an opaque envelope background. Saved as PNG.
- **Send step**: under the QR download, add
  `st.download_button(_("guided.flow.download_stamp"), data=stamp,
  file_name="qr-greeting-stamp.png", mime="image/png",
  key="guided_download_stamp_btn", type="secondary", width="stretch",
  on_click=log_download, args=("qr-greeting-stamp.png",))`.
  - `stamp = stamp_png(png_bytes, to_name, date_text)`. If it raises
    `ValueError`, leave this button out.
- **Examples**: after `examples_download_{key}`, add
  `examples_download_stamp_{key}`.
  - Label `_("examples_tab.download_stamp")`, file `example-{key}-stamp.png`,
    type `secondary`, with the same `ValueError` rule.
- **New keys**: `guided.flow.download_stamp` and `examples_tab.download_stamp`,
  both en "Download stamp", zh "下载邮票".
- Tests:
  - `tests/test_stamp_image.py`:
    - For a real `build_greeting_qr` PNG (plain, and all sides with a
      visible message), the stamp is larger than the QR, decodes with zxing
      as Scan does, and `parse_greeting` gives back the same from, to and
      theme.
    - `stamp_png(b"PNG", ...)` raises `ValueError`.
    - The top-left pixel is `PALETTE["envelope"]`.
  - `AppTest`: with a real PNG builder, the Send step and an open example
    each show the stamp button with the right key and type, and clicking it
    logs the stamp file name.
  - Existing tests with fake PNGs keep passing unchanged.
