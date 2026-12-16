# Dear Letter and No Theme

Two changes that make a card read like a letter and start plain. The picture
letter heads a card with "To: Andreas / From: Linda" and a rule, while the plain
recipient card already reads "Dear Andreas," … "— Linda". The letter will open
with "Dear Andreas," just above the message and end with "Linda" under it, and
the three move together with the message position slider. The Occasion step
always picks a theme (the seasonal one, Snowflake in December); it will offer
"No theme" as its first tile and start with it selected. It is built in 2
pieces, in order. Each piece builds on the code the earlier one merged.

## Rules for every piece

- **One letter**: every view draws the letter through
  `qr.display.display_greeting_letter` (Send, Scan, the recipient page,
  Examples). Change it there, never in a view.
- **"No theme" is the existing theme `general`**: no icon in the QR code, no
  icon on the letter, ✉️ on the stamp, the existing `THEME_COLORS["general"]`.
  No new theme name, and links keep writing `th=general`.
- **Look and feel**: the existing airmail stationery (`docs/airmail-redesign.md`)
  and the letter layout of `docs/message-position.md`. No new colour or font.
  Screens add no colour literal to `app.py` or `tabs/*.py`
  (`tests/test_theme_config.py`).
- **Safety**: names and the message are escaped as today (`escape_text`); a
  translation may wrap an escaped name but never adds raw input.
- **Text**: every new string is a key in `streamlit/translations.json`, in `en`
  and `zh`, read with `get_text as _`. Sentence case, no "→". Leave unused keys
  in place.
- **Tests**: pytest in `streamlit/tests/`. `AppTest` for screens. Tests never
  run `app.py`, need no network and write no files.
- **Never in scope**: `card_html`, `stamp_html`, the stamp image, the Marketing
  Funnel, Batch, `qr/generator.py`, `greeting_formats.py`, Examples' list of
  themes.

## Facts the plan must not guess

Read from the code on 2026-12-16 (Streamlit 1.68.0).

- `streamlit/qr/display.py`, `display_greeting_letter(greeting)`:
  - `to_name = escape_text(greeting.get('to', 'Friend'))`,
    `from_name = escape_text(greeting.get('from', 'Me'))`.
  - Both branches start with
    `<div class="letter-header">` holding
    `<div class="letter-to"><strong>{_('display.to_label')}</strong> {to_name}</div>`
    and the same for `letter-from` with `display.from_label`.
  - Background branch, after the header:
    `{top_space}{body_html}{bottom_space}`, the `.letter-footer`, then
    `{icon_html}`. `body_html` is exactly
    `<div class="letter-body" style="text-align: {align}">{message_html}</div>`.
    Its CSS has `.letter-from, .letter-to` (Bricolage Grotesque, 600,
    `margin: 5px 0`), `.letter-container.with-background .letter-to` and
    `.letter-from` get `position: relative; z-index: 1` and the white text
    shadow, and `.letter-container.with-background .letter-body` has
    `z-index: 2`.
  - The no-background branch (`st.markdown`) uses `config.CSS_STYLES`, which
    styles `.letter-header`, `.letter-from, .letter-to`, `.letter-body`.
- `i18n.get_text` formats keyword arguments (`_('display.created', date=...)`)
  and reads the language from `st.session_state["language"]` (`en` or
  `zh`, default `en`); a test sets it before running.
- Tests that pin today's letter and must keep passing:
  `tests/test_letter_stationery_style.py` (asserts a `.letter-from,
  .letter-to` CSS rule with Bricolage Grotesque, and for the plain letter
  `'<div class="letter-container">'` and no `#` before `letter-body`) and
  `tests/test_letter_position.py` (asserts a `.letter-header { margin-bottom:
  12px; }` CSS rule, the exact `body_html`, and top spacer < body < bottom
  spacer < footer).
- `tests/test_guided_message_position.py::test_position_translations_exist_in_english_and_chinese`
  pins the exact text of `guided.flow.position.help`.
- `streamlit/tabs/guided_greeting.py`:
  - `_init_fields()` sets `guided_g_theme` with
    `st.session_state.setdefault("guided_g_theme", demo.theme)`, where
    `demo = get_seasonal_demo()`; `from`, `to` and `message` also come from
    `demo`.
  - `_render_theme_step()` draws `themes = [t for t in THEME_ICONS if t !=
    "general"]`, five `st.columns(5)` per row, each
    `st.button(_(_theme_name_key(theme)), key=f"guided_theme_{theme}",
    help=_("guided.greeting.theme_help", theme=...), width='stretch',
    type="primary" if theme == current else "secondary", on_click=_set_theme,
    args=(theme,))`.
  - `_render_generate_step` uses `THEME_ICONS.get(theme) or "✉️"` for the
    stamp.
- `streamlit/config.py`: `THEME_ICONS` lists ten themes, then
  `"general": None`. `qr/generator.py` adds a centre icon only when
  `THEME_ICONS[theme]` is truthy.
- `tests/test_guided_greeting.py::test_theme_buttons_exclude_general_and_selected_is_primary`
  asserts there is no `guided_theme_general` button and that the seasonal
  theme is primary at first. Piece 2 changes what it asserts.

## Done

- **Piece 1** (#113): `display_greeting_letter` has no `.letter-header` div.
  It draws `<div class="letter-to" style="text-align: ALIGN">Dear X,</div>`
  (plain letter: `text-align: left`) and
  `<div class="letter-from" style="text-align: right">NAME</div>`, each left
  out for an empty name. Background order: top spacer, Dear, body, sign-off,
  bottom spacer, footer, icon. `display.dear` is in en/zh. Tests:
  `streamlit/tests/test_letter_dear.py` (9).
- **Piece 2** (#118): `guided_g_theme` defaults to `general`; the Occasion
  step draws `guided_theme_general` first, labelled `guided.theme.none`
  ("✉️ No theme") with help `guided.theme.none_help`. Tests:
  `test_theme_buttons_start_with_no_theme_selected` and
  `test_no_theme_translations_in_english_and_chinese` in
  `test_guided_greeting.py`, and `streamlit/tests/test_no_theme.py` (5).
  The epic is complete.

## Piece 1: Dear and sign-off

The letter opens "Dear Andreas," and ends "Linda", and they move with the
message.

- **No header**: both branches drop the `.letter-header` div with its To/From
  lines. CSS rules for `.letter-header` stay (unused).
- **Greeting line**: when `to_name` is not empty,
  `<div class="letter-to" style="text-align: {align}">{dear}</div>`, where
  `dear = _("display.dear", name=to_name)`. Empty: no line.
- **Sign-off**: when `from_name` is not empty,
  `<div class="letter-from" style="text-align: right">{from_name}</div>`.
  Empty: no line.
- **Background branch order**: `{top_space}`, greeting line, `{body_html}`
  (unchanged), sign-off, `{bottom_space}`, footer, icon. So the slider moves
  all three. Add CSS `.letter-container.with-background .letter-to,
  .letter-container.with-background .letter-from { z-index: 2; }`.
- **Plain branch order**: greeting line (with `text-align: left`), the body as
  today, sign-off, icon, footer.
- **Text** (en / zh): `display.dear` "Dear {name}," / "亲爱的{name}：".
  `guided.flow.position.help` becomes "0 puts the letter at the top. 100 puts
  it just above the date." / "0 在最上方，100 在日期上方。"; update the
  assertion in `test_guided_message_position.py` to the new text.

Tests (new `tests/test_letter_dear.py`, `AppTest` and the iframe `srcdoc` for
background letters, `at.markdown` for plain ones):

- a background letter with to "Andreas", from "Linda": `srcdoc` has `Dear
  Andreas,` in a `letter-to` div and `Linda` in a `letter-from` div with
  `text-align: right`; it has no `To:`, `From:` or `letter-header` div; and
  top spacer < `Dear Andreas,` < body < `Linda` < bottom spacer;
- `text_align="right"` puts `text-align: right` on the greeting line;
- an empty to or from leaves out that line;
- a name `<b>A</b>` appears escaped in the greeting line;
- a plain letter's markdown has `Dear Andreas,` before the body and `Linda`
  after it, and no `To:`;
- `zh`: `display.dear` with name "李" gives `亲爱的李：`.

## Piece 2: No theme

The Occasion step offers "No theme" first and starts with it selected.

- `_init_fields()` sets `guided_g_theme` to `"general"` (from, to and message
  still come from the seasonal sample).
- `_render_theme_step()` draws `["general"]` followed by the other themes in
  `THEME_ICONS` order, five per row as today. The `general` tile's label is
  `_("guided.theme.none")` and its help `_("guided.theme.none_help")`; every
  other tile keeps its label and help. Same key pattern
  (`guided_theme_general`), type and `on_click`.
- **Text** (en / zh): `guided.theme.none` "✉️ No theme" / "✉️ 无主题";
  `guided.theme.none_help` "Send the card without a theme icon" /
  "不带主题图标发送贺卡".
- Update `test_theme_buttons_exclude_general_and_selected_is_primary` in
  `tests/test_guided_greeting.py` to assert the new behaviour (rename it
  `test_theme_buttons_start_with_no_theme_selected`): `guided_theme_general`
  is the first theme button and is primary at first; the ten others are
  secondary with their existing labels; clicking another makes it primary and
  sets `guided_g_theme`.

Tests (new `tests/test_no_theme.py`):

- a fresh greeting path has `guided_g_theme == "general"`;
- the `guided_theme_general` button's label is "✉️ No theme" and its help
  "Send the card without a theme icon";
- choosing Snowflake then No theme sets `guided_g_theme` back to `general`;
- on the Send step with theme `general`, the stamp shows ✉️ and the URL has
  `th=general`;
- both new keys exist in `en` and `zh` with the texts above.
