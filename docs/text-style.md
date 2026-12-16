# Text Size and Style

The sender can line up the card's words and move them, but not change how big
they are or what they look like, and the words start centred, which most senders
change to Left. This epic makes Left the default, then lets the sender set the
text size (80–160%) and style (Clean, Classic or Handwritten, plus Bold and
Italic) for the card's words: "Dear …,", the message and the sign-off. The choice
travels in the link like the position does. It is built in 3 pieces, in order.
Each piece builds on the code the earlier one merged.

## Rules for every piece

- **One letter**: every view draws the letter through
  `qr.display.display_greeting_letter`. Change it there, never in a view.
- **Defaults cost nothing**: a default value adds no key to the greeting dict,
  no URL parameter, no inline style and no class, so a default card's markup and
  link are exactly as before. The Send step passes only non-default values to
  `build_greeting_qr` and to the letter's dict (as it already does for
  position), so `tests/test_guided_greeting.py` keeps passing unchanged.
- **What the style changes**: the three word elements `.letter-to`,
  `.letter-body`, `.letter-from`. The date footer, the stamp and the plain
  recipient card (`card_html`) never change.
- **Look and feel**: the existing airmail stationery. New fonts are bundled
  only from `@fontsource` packages (OFL), like the existing ones. No new colour.
  Screens add no colour literal to `app.py` or `tabs/*.py`.
- **Safety**: values from a link reach HTML or CSS only after validation:
  integers clamped to a range, names from a fixed list, booleans as `True`.
- **Text**: every new string is a key in `streamlit/translations.json`, in `en`
  and `zh`, read with `get_text as _`. Sentence case, no "→".
- **Tests**: pytest in `streamlit/tests/`, `AppTest` for screens. Tests never
  run `app.py`, need no network and write no files. A test an earlier epic wrote
  may be updated only where this document says so.
- **Never in scope**: `card_html`, `stamp_html`, the stamp image, the Marketing
  Funnel, Batch, `qr/generator.py`, the position slider's behaviour.

## Facts the plan must not guess

Read from the code on 2026-12-16 (Streamlit 1.68.0).

- `streamlit/qr/display.py`: `letter_position(greeting) -> tuple[int, str]`
  returns `align` from `("left", "center", "right")`, else `"center"`.
  `display_greeting_letter` writes `style="text-align: {align}"` on the
  background `.letter-to` and `.letter-body`; the plain `.letter-to` is always
  `text-align: left`. The background container opens as
  `<div class="letter-container with-background" style="...">`; the plain
  one as exactly `<div class="letter-container">` when it has no background.
  The background `<style>` block declares `@font-face` for Bricolage Grotesque
  (600, 700) and Atkinson Hyperlegible Next (400/700, normal/italic) from
  `app/static/fonts/...`, then the letter CSS, including
  `.letter-from, .letter-to { font-family: 'Bricolage Grotesque'...; font-weight:
  600; font-size: 1.1em; }`, `.letter-body { font-size: 1.25em; ... }` and
  `@media (max-width: 420px) { ... .letter-body { font-size: 1.05em; ... } }`.
- Plain letters are styled by `config.CSS_STYLES` (same `.letter-from,
  .letter-to` and `.letter-body` rules) and get their fonts from
  `streamlit/.streamlit/config.toml`, one `[[theme.fontFaces]]` table per file
  (`family`, `url = "app/static/fonts/<file>"`, `weight`, `style`).
- Font packages (checked with `npm pack` in this session, both OFL-1.1):
  `@fontsource/lora@5.3.1` has `package/files/lora-latin-{400,700}-{normal,italic}.woff2`;
  `@fontsource/caveat@5.3.1` has `package/files/caveat-latin-{400,700}-normal.woff2`
  (no italic: the browser slants it). Each has `package/LICENSE`.
- `streamlit/greeting_formats.py`: `create_holiday_greeting(..., text_y=0,
  text_align="center")` adds `text_align` when not `"center"`;
  since piece 1 `encode_greeting_to_url` writes `wa=c` for centre and `wa=r`
  for right; `decode_greeting_from_url` maps `_ALIGN_PARAMS = {"l": "left", "c":
  "center", "r": "right"}` and sets `text_align` only for center or right; values
  are read with `_message_position_param(query_params, key)`.
- `streamlit/tabs/components.py`: `build_greeting_qr(..., text_y=0,
  text_align="center")`.
- `streamlit/tabs/guided_greeting.py`: `_init_fields()` sets
  `guided_g_text_align` to `"center"`. `_render_generate_step` sets local
  `text_align = "center"`, and with a background draws
  `st.segmented_control(..., options=["left", "center", "right"],
  default=st.session_state.get("guided_g_text_align", "center"),
  required=True, ..., key="guided_g_text_align_input")`, then builds
  `position = {...} if background else {}` and passes `**position`.
- Tests that pin "center" as the default and that the pieces below update:
  `tests/test_letter_position.py` (`letter_position` defaults; default body
  `text-align: center`), `tests/test_letter_dear.py` (`DEAR` and the
  Friend/escape strings with `text-align: center`),
  `tests/test_message_position_link.py` (the `(35, "center", "wy=35", "wa=")`
  case), `tests/test_guided_message_position.py` (default srcdoc has
  `text-align: center`). `tests/test_theme_config.py` pinned exactly six
  `[[theme.fontFaces]]`; since piece 2 it checks the registered faces match the
  `.woff2` files in `static/fonts/` and allows Lora and Caveat. Before piece 3,
  `tests/test_guided_message_position.py` found the position controls by index
  (`at.slider[0]`, one `button_group`); it now finds them by widget key.
- Checked in `AppTest` in this session: `st.segmented_control(...,
  selection_mode="multi", default=[])` returns a list, set with
  `.set_value(["bold", "italic"])`; `st.slider(..., format="%d%%")` runs.
  The slider's `format` is printf-style (`streamlit/elements/widgets/slider.py`).

## Done

- Piece 1 (#124): Left is the default alignment. `letter_position` returns
  `"left"` for a missing or unknown value; `create_holiday_greeting` and
  `build_greeting_qr` default `text_align="left"` and store it only when not
  left; links write `wa=c` / `wa=r` and nothing for left, and decode only
  `c`/`r`. The Send step starts on Left and puts `text_align` in its
  `position` mapping (spread into `build_greeting_qr` and the letter dict)
  only when it is not left. Tests: `tests/test_text_style_left_default.py`,
  `tests/test_guided_left_default.py`; the four center-pinning test files now
  expect left.
- Piece 2 (#131): `qr.display.letter_text_style(greeting) -> (size, font,
  bold, italic)`; `display_greeting_letter` adds `--letter-scale`,
  `--letter-font`, `--letter-weight`, `--letter-style` to the container's
  inline style only when not default (plain: `<div class="letter-container"
  style="...">`). Rules `_LETTER_STYLE_CSS` / `_LETTER_FONT_FACES` in
  `display.py` and the same two rules at the end of `config.CSS_STYLES`. Lora
  and Caveat in `static/fonts/` and `config.toml`. Tests:
  `tests/test_letter_text_style.py` (fixture `captured_markup` patches
  `st.markdown` and `components.html`).
- Piece 3 (#138): `create_holiday_greeting` and `build_greeting_qr` take
  `text_size`, `text_font`, `text_bold`, `text_italic`; links carry `ws`,
  `wf=c|h`, `wb=1`, `wi=1` only when not default. The Send step shows the
  size slider and the style and emphasis controls on every card (keys
  `guided_g_text_size_input`, `guided_g_text_font_input`,
  `guided_g_text_emphasis_input`; state `guided_g_text_size/font/bold/italic`).
  Tests: `test_text_style_link.py`, `test_text_style_translations.py`,
  `test_guided_text_style.py`. The epic is complete.

## Piece 1: Left by default

A new card's words start lined up on the left.

- `letter_position` returns `"left"` for a missing or unknown alignment.
- `create_holiday_greeting` and `build_greeting_qr` default `text_align` to
  `"left"`; `create_holiday_greeting` adds `text_align` only when it is not
  `"left"`.
- `encode_greeting_to_url` writes `wa=c` for centre and `wa=r` for right, and
  nothing for left. `decode_greeting_from_url` sets `text_align` only for `c`
  (`"center"`) or `r` (`"right"`); `wa=l`, a missing `wa` and anything else
  leave it out. A link made before this piece with no `wa` now shows left.
- Send step: `guided_g_text_align` starts as `"left"`; the local default and the
  segmented control's default are `"left"`.
- Update the tests named in the Facts so their default cases expect `left`
  (`text-align: left`, `letter_position({}) == (0, "left")`, the link case
  becomes `(35, "left", "wy=35", "wa=")`), and add tests: `wa=c` decodes to
  `center`; `text_align="center"` encodes `wa=c`; the Send step's alignment
  control starts on `left` and its default URL has no `wa`.

## Piece 2: Size and style on the letter

The letter draws its words at a size and in a style the greeting asks for.

- **Fonts**: copy the six `.woff2` files from the Facts into
  `streamlit/static/fonts/`, with `LICENSE-lora.txt` and `LICENSE-caveat.txt`
  (each package's `LICENSE`). Add a `[[theme.fontFaces]]` table for each to
  `config.toml` (family `Lora` or `Caveat`) and the matching `@font-face`
  lines to the background `<style>` block.
- **Helper** in `display.py`: `letter_text_style(greeting) -> tuple[int, str,
  bool, bool]` returns `(size, font, bold, italic)`: `text_size` an `int` (not
  `bool`) clamped to 80–160, else 100; `text_font` one of `"clean"`,
  `"classic"`, `"handwritten"`, else `"clean"`; `text_bold` and `text_italic`
  are `True` only when the value `is True`.
- **Container style**, added to the container's inline style only for
  non-defaults, in this order: `--letter-scale: S;` (S is `size / 100`
  written with `:g`, e.g. `1.2`), `--letter-font: 'Lora', serif;` (classic)
  or `--letter-font: 'Caveat', cursive;` (handwritten),
  `--letter-weight: 700;`, `--letter-style: italic;`. A plain letter with all
  defaults still opens as exactly `<div class="letter-container">`.
- **CSS**, appended at the end of the background `<style>` block and of
  `config.CSS_STYLES`:
  `.letter-to, .letter-from { font-family: var(--letter-font, 'Bricolage Grotesque', sans-serif); font-size: calc(1.1em * var(--letter-scale, 1)); font-weight: var(--letter-weight, 600); font-style: var(--letter-style, normal); }`
  `.letter-body { font-family: var(--letter-font, 'Atkinson Hyperlegible Next', sans-serif); font-size: calc(1.25em * var(--letter-scale, 1)); font-weight: var(--letter-weight, 400); font-style: var(--letter-style, normal); }`
  and, in the background block only,
  `@media (max-width: 420px) { .letter-body { font-size: calc(1.05em * var(--letter-scale, 1)); } }`.

Tests (new `tests/test_letter_text_style.py`): the helper's defaults, clamping
(`200`→160, `50`→80, `"x"`/`1.5`/`True`→100) and lists; a background letter
with size 120, classic, bold, italic has all four variables in its container
style; Handwritten gives `'Caveat', cursive`; a default letter has no
`--letter-` in its markup and the plain one still opens as
`<div class="letter-container">`; both stylesheets have the rules above; the six
font files exist and `config.toml` names each one.

## Piece 3: Size and style controls

On the Send step the sender sets size and style, sees the letter change, and the
recipient sees the same.

- **Link**: `create_holiday_greeting` and `build_greeting_qr` take
  `text_size=100, text_font="clean", text_bold=False, text_italic=False`;
  the dict gets each only when not the default. `encode_greeting_to_url`
  writes `ws=<int>` (clamped 80–160, not 100), `wf=c` (classic) or `wf=h`
  (handwritten), `wb=1`, `wi=1`, each only when not the default.
  `decode_greeting_from_url` applies the same rules as `letter_text_style`
  (`ws` all digits then clamped; `wf` `c`/`h`; `wb`/`wi` exactly `"1"`) and
  sets a key only when not the default. `greeting_formats.py` must not import
  `qr.display`.
- **Send step**, for every card, after the all-sides checkbox and before the
  position controls: `st.slider(_("guided.flow.text.size"), 80, 160,
  value=<guided_g_text_size>, step=10, format="%d%%",
  key="guided_g_text_size_input")`; `st.segmented_control(_("guided.flow.text.font"),
  ["clean", "classic", "handwritten"], default=<guided_g_text_font>,
  required=True, format_func=<font labels>, key="guided_g_text_font_input")`;
  `st.segmented_control(_("guided.flow.text.emphasis"), ["bold", "italic"],
  selection_mode="multi", default=<the ones on>, format_func=<labels>,
  key="guided_g_text_emphasis_input")`. `_init_fields()` sets
  `guided_g_text_size` 100, `guided_g_text_font` `"clean"`,
  `guided_g_text_bold` and `guided_g_text_italic` `False`. Values go back into
  those keys; non-defaults go to `build_greeting_qr` and the letter's dict.
- **Text** (en / zh): `guided.flow.text.size` "Text size" / "文字大小";
  `guided.flow.text.font` "Text style" / "字体"; `guided.flow.text.font_clean`
  "Clean" / "简洁"; `guided.flow.text.font_classic` "Classic" / "经典";
  `guided.flow.text.font_handwritten` "Handwritten" / "手写";
  `guided.flow.text.emphasis` "Emphasis" / "强调"; `guided.flow.text.bold`
  "Bold" / "粗体"; `guided.flow.text.italic` "Italic" / "斜体".

Tests (new `tests/test_text_style_link.py`, `tests/test_guided_text_style.py`):
round trip of `text_size=120, text_font="handwritten", text_bold=True,
text_italic=True`; defaults write no `ws`/`wf`/`wb`/`wi`; `ws=500` → 160,
`ws=abc`, `wf=z`, `wb=yes` → no key; `build_greeting_qr` passes them; the Send
step without a background shows the three controls, and setting 120, Classic,
Bold puts `ws=120`, `wf=c`, `wb=1` in the shown URL and `--letter-scale: 1.2`,
`'Lora', serif`, `--letter-weight: 700` in the letter's markup; all keys exist
in `en` and `zh`.
