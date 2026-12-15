# Message Position

A card sent with a background picture draws its message over the middle of the
picture. On a phone the message covers what sits there, such as a logo. The
cause is in the letter itself: the message box keeps line breaks and starts with
a blank line, the gap under the To and From rule is 30px, and the picture is
cropped to a frame. This epic shows the whole picture in its own shape, lifts the
message to sit just under To and From, and centres it. It then lets the sender
move the message up or down and line it up left, centre or right, with the
choice carried in the card's link. It is built in 2 pieces, in order. Each piece
builds on the code the earlier one merged.

## Rules for every piece

- **One letter**: every view draws a background letter through
  `qr.display.display_greeting_letter` (Send, Scan, the recipient page,
  Examples). Change it there, never in a view.
- **Only background letters change.** A letter with no background (the
  `st.markdown` branch) looks and behaves exactly as today. The plain recipient
  card (`card_html`) is unchanged.
- **What moves is the message only.** To and From stay at the top; the date
  footer stays at the bottom; the theme icon stays bottom right.
- **Look and feel**: the existing airmail stationery (`docs/airmail-redesign.md`),
  no new visual direction. The picture is the point of the card: the words step
  out of its way. Keep the airmail border, the dark overlay, the white text with
  its shadow, and the fonts. No new colour or font.
  - Screens add no colour literal to `app.py` or `tabs/*.py`
    (`tests/test_theme_config.py`).
- **Safety**: values from a link reach the HTML only as numbers clamped to 0–100
  and as one of `left`, `center`, `right`. Text is escaped as today.
- **Text**: every new string is a key in `streamlit/translations.json`, in `en`
  and `zh`, read with `get_text as _`. Sentence case, no "→".
- **Tests**: pytest in `streamlit/tests/`. `AppTest` for screens, plain unit
  tests for pure helpers. Tests never run `app.py`, need no network and write no
  files.
- **Never in scope**: the Marketing Funnel (`render_funnel_view`,
  `funnel_tab.py`); Batch; `qr/generator.py`; the stamp image; new background
  files; dragging the message with a pointer.

## Facts the plan must not guess

Read from the code on 2026-12-15 (Streamlit 1.68.0, Pillow 13.0.0). Use these
exactly.

- `streamlit/qr/display.py`, `display_greeting_letter(greeting)`:
  - With a background it builds one HTML string and calls
    `components.html(html_content, height=600, scrolling=True)`. In `AppTest`
    that is `at.get("iframe")[0].proto.srcdoc`.
  - A local image is set as an inline style on the container:
    `background-image: url(data:image/<ext>;base64,...); background-size: cover;
    background-position: center;`. Its file is `background_path`, under
    `streamlit/keep/` or `streamlit/gif/`. Video and web backgrounds are a
    `background_html` element instead, and have no file to measure.
  - The message is written as `<div class="letter-body">` + newline +
    `{message_html}` + newline + spaces + `</div>`. `.letter-body` has
    `white-space: pre-wrap`, so the message starts with a blank line. A
    throwaway check in this session saw its text begin `"\nWi"`.
  - `.letter-header` has `margin-bottom: 30px`; `.letter-body` has
    `font-size: 1.25em; line-height: 1.6; margin-bottom: 60px`.
  - `.letter-footer` is `position: absolute; bottom: 20px; left: 20px`, but for
    background letters `.letter-container.with-background .letter-footer` sets
    `position: relative`, so the footer sits in the flow and is drawn 20px up and
    20px right of its place. `.letter-watermark` is absolute, bottom right,
    100×100, `z-index: 1`, and comes after the body in the markup.
  - The CSS holds two lines that start with `#` (a commented-out rule). They are
    invalid CSS and change nothing; leave or remove them.
- `streamlit/gif/seeberger.jpg` is 1752×2336. Its logo is about 42–62% of the
  picture's height, centred.
- **A throwaway check in this session** (Chromium, `seeberger.jpg`, the
  101-character Christmas message): today at 340px wide the message spans
  137–329px of a 442px box, over the logo. With Piece 1's layout the box is
  340×453 (420×560 in a 600px frame) and the message spans 107–180px
  (119–215px) at position 0 and 327–400px (399–495px) at 100: clear of the
  logo either way.
- `streamlit/greeting_formats.py`:
  - `create_holiday_greeting(from_name, to_name, message, theme="general",
    background="")` returns a dict with `message`, `from`, `to`, `theme`,
    `created`, and `background` when given.
  - `encode_greeting_to_url(greeting)` writes `tab=view`, `f`, `t`, `th`, `bg`
    (when set), then `m` or `mc`.
  - `decode_greeting_from_url(query_params)` takes values that may be lists and
    returns the dict, or `None` without a message. `parse_greeting` uses it for
    links, so Scan, the recipient page and the Send preview all go through it.
- `streamlit/tabs/components.py`, `build_greeting_qr(from_name, to_name,
  message, theme, background="", visible_message="", all_sides=False)` returns
  `(url, png_bytes, stats)`. It calls `create_holiday_greeting` then
  `encode_greeting_to_url`. Batch calls those two directly and is not changed.
- `streamlit/tabs/guided_greeting.py`, `_render_generate_step()`:
  - It reads `guided_g_*` state, sets `background = ""` when the stored link is
    rejected, draws the `guided_g_all_sides_input` checkbox, calls
    `build_greeting_qr`, then two columns: the stamp and downloads on the left,
    `display_greeting_letter({...})` on the right.
  - `_init_fields()` sets the `guided_g_*` defaults with `setdefault`.
- `st.slider(label, min_value, max_value, value, step, key=, help=)` and
  `st.segmented_control(label, options, *, default=, required=, format_func=,
  key=)` (installed signatures). Checked in `AppTest` in this session: with
  `default="center", required=True` it returns `"center"`; it is
  `at.get("button_group")[0]`, set with `.set_value("right")`; the slider is
  `at.slider[0]`.

## Done

- **Piece 1** (#101): `streamlit/qr/display.py` has `_image_size(path)` and
  `letter_position(greeting) -> (y, align)`: `y` is an `int` (not `bool`)
  clamped to 0–100, else 0; `align` is `left`/`center`/`right`, else `center`.
  A background letter's `srcdoc` now has, after the header,
  `<div class="letter-space" style="flex-grow: Y"></div>`,
  `<div class="letter-body" style="text-align: ALIGN">MESSAGE</div>`,
  `<div class="letter-space" style="flex-grow: 100-Y"></div>`, the footer, then
  the icon. A local image adds `aspect-ratio: W / H` to the container style.
  Tests: `streamlit/tests/test_letter_position.py` (14).
- **Piece 2** (#107): links carry `wy` (1–100) and `wa` (`l`/`r`), written
  only when not the default; `create_holiday_greeting` and `build_greeting_qr`
  take `text_y`/`text_align`. The Send step shows `guided_g_text_y_input`
  (slider, step 5) and `guided_g_text_align_input` (segmented control) only
  with a background. Tests: `test_message_position_link.py` (10),
  `test_message_position_builder.py` (2), `test_guided_message_position.py` (4).
  The epic is complete.

## Piece 1: Words clear of the picture

The recipient sees the whole picture, with the message just under To and From,
centred.

All in `display_greeting_letter`, background branch only:

- **Picture shape**: for a local image file, read its size with a helper
  `_image_size(path)` (Pillow `Image.open(path).size`, `None` on any error). Add to the container's inline style
  `aspect-ratio: W / H; max-width: calc(560px * W / H);`. Video and web
  backgrounds get no aspect ratio. The container keeps `min-height: 400px` and
  gets `margin: 20px auto 0` so a narrower box is centred.
- **Layout**: the background container is `display: flex; flex-direction:
  column`. Between the header and the footer there are, in order, a spacer
  `<div class="letter-space" style="flex-grow: A">`, the message, and a spacer
  with `flex-grow: B`, where A is the message position and B is 100 − A.
  `.letter-space` has `min-height: 0`.
- **Message position**: `display_greeting_letter` reads `greeting.get("text_y")`
  and `greeting.get("text_align")`. A helper `letter_position(greeting) ->
  tuple[int, str]` returns `(y, align)`: `y` is an int clamped to 0–100, and
  anything that isn't a whole number gives 0; `align` is `"left"`, `"center"`
  or `"right"`, and anything else gives `"center"`. A missing key gives
  `(0, "center")`.
- **The message**: `<div class="letter-body" style="text-align: ALIGN">` with
  the message right after the tag and `</div>` right after it, with no space or
  newline between. For background letters `.letter-body` has
  `margin-bottom: 0` and `z-index: 2`, so it is drawn above the theme icon.
- **Header**: `.letter-header` `margin-bottom` is 12px.
- **Footer**: for background letters the footer stays in the flow, after the
  second spacer, with `bottom: auto; left: auto; margin-top: 12px`.
- **Narrow letters**: `@media (max-width: 420px)` sets `.letter-container`
  `padding: 1.25rem` and `.letter-body` `font-size: 1.05em; line-height: 1.45`.
- The frame stays `components.html(..., height=600, scrolling=True)`.

Tests (new `tests/test_letter_position.py`, through `AppTest` and the iframe's
`srcdoc`, and unit tests for `letter_position`):

- the body's text starts with the message, not a newline;
- `seeberger.jpg` gives `aspect-ratio: 1752 / 2336`; a web video background
  gives no `aspect-ratio`;
- no position gives spacers `flex-grow: 0` and `flex-grow: 100` and
  `text-align: center`; `text_y=40, text_align="right"` gives 40, 60 and
  `right`;
- `letter_position` clamps `150` to 100 and `-5` to 0, and turns `"x"`,
  `None` and `"justify"` into the defaults;
- a letter with no background has no `letter-space` and no `aspect-ratio`;
  `tests/test_letter_stationery_style.py` and `tests/test_link_safety.py` pass.

## Piece 2: Move the message

On the Send step, the sender moves the message up or down and lines it up, sees
it move on the letter, and the recipient sees it in the same place.

- **Link**: `create_holiday_greeting` takes `text_y: int = 0` and
  `text_align: str = "center"`, and adds `text_y` and `text_align` to the dict
  only when they differ from those defaults. `encode_greeting_to_url` adds
  `wy=<int>` when `text_y` is set, and `wa=l`, `wa=r` when `text_align` is
  `left` or `right`; a default writes neither, so links stay as short as today.
  `decode_greeting_from_url` reads `wy` and `wa` with the same rules as
  `letter_position` (`wy` must be all digits, then clamped to 0–100; `wa` is
  `l`, `c` or `r`), applied in `greeting_formats.py` itself, which must not
  import `qr.display`. It sets `text_y`/`text_align` only when they are not
  the defaults. Old links decode as today.
- **QR builder**: `build_greeting_qr` takes `text_y: int = 0,
  text_align: str = "center"` and passes them to `create_holiday_greeting`.
- **Send step**: `_init_fields()` sets `guided_g_text_y` to 0 and
  `guided_g_text_align` to `"center"`. In `_render_generate_step`, only when
  `background` is not empty, after the all-sides checkbox and before
  `build_greeting_qr`, draw:
  - `st.slider(_("guided.flow.position.label"), 0, 100, value=<guided_g_text_y>,
    step=5, key="guided_g_text_y_input", help=_("guided.flow.position.help"))`;
  - `st.segmented_control(_("guided.flow.position.align"),
    ["left", "center", "right"], default=<guided_g_text_align>, required=True,
    format_func=<the align_left/align_center/align_right keys>,
    key="guided_g_text_align_input")`;
  - their values go back into `guided_g_text_y`/`guided_g_text_align`, to
    `build_greeting_qr`, and into the letter's dict as `text_y`/`text_align`.
  With no background neither control is drawn and the defaults are used.
- **Text** (en / zh): `guided.flow.position.label` "Move the message up or
  down" / "上下移动祝福语"; `guided.flow.position.help` "0 sits under To and
  From. 100 sits just above the date." / "0 在收件人和寄件人下方，100 在日期上方。";
  `guided.flow.position.align` "Line up the message" / "祝福语对齐";
  `guided.flow.position.align_left` "Left" / "左";
  `guided.flow.position.align_center` "Centre" / "居中";
  `guided.flow.position.align_right` "Right" / "右".

Tests (new `tests/test_message_position_link.py` and
`tests/test_guided_message_position.py`):

- encode then decode keeps `text_y=35, text_align="left"`; defaults add no
  `wy`/`wa`; `wy=500` decodes to `text_y=100`; `wy=abc`, `wa=z` and a link without
  them give no `text_y` or `text_align` key;
- `build_greeting_qr(..., text_y=35, text_align="right")` returns a URL with
  `wy=35` and `wa=r`;
- `AppTest` on the Send step with a background: the slider and segmented
  control are there; setting 60 and `right` puts `wy=60` and `wa=r` in the
  shown URL and `flex-grow: 60` and `text-align: right` in the letter's
  `srcdoc`; with no background neither control is drawn.
