# Airmail Redesign

The QR Greeting app (`streamlit/`) has two ways to write a card (Get Started's
guided steps and the long Create Greeting page), a purple-gradient look shared
with countless templates, and tab links that stopped working on Streamlit 1.68.
This epic gives it one look, airmail stationery, and one smooth way to write a
card: four named steps with a live card beside the form, ending with the QR
shown as a postage stamp. It is built in 4 pieces, one SDLC feature each, in
order. Each piece builds on the code the earlier ones merged.

## Rules for every piece

- **Look and feel**: airmail stationery. Colours, only from `config.PALETTE`:
  envelope `#F6F7F9` (page), paper `#FFFFFF` (card, stamp), ink `#1D2B4F`
  (text), postbox `#C7303C` (primary actions, current step), airmail
  `#2F5DA8` (links, card stripe), pine `#2C6A55` (success), rule `#D3D9E3`
  (borders), muted `#5D6A88` (secondary text). Type: Bricolage Grotesque 600/700
  for headings, the stepper and the stamp; Atkinson Hyperlegible Next for
  everything else. Both are bundled in `streamlit/static/fonts/` (OFL), never
  loaded from a CDN. The card has a thin red/blue airmail-stripe edge; the
  finished QR is a perforated stamp with a dated postmark. The stamp is the one
  bold element: no gradients, no glow, no hover animations elsewhere. The
  postmark never covers QR modules. Below 640px the stepper shows only the
  current step's name. Motion respects `prefers-reduced-motion`. The reference
  is `docs/airmail-redesign/prototype_app.py` with its screenshots.
- **CSS** lives only in `config.CSS_STYLES` (classes prefixed `qg-`), built
  from `PALETTE`. Screens use those classes; no new inline colour values.
- **HTML builders** live in `streamlit/utils/stationery.py`: pure functions
  that return strings, escape every value they are given with
  `utils.safe_html.escape_text`, and never import streamlit.
- **Keys stay**: the tab key `"demo"`, the `guided_*` session keys, widget keys
  and button keys (`guided_next_btn`, `guided_back_btn`, `guided_start_over_btn`,
  `guided_choose_funnel_btn`, `guided_theme_<theme>`,
  `guided_g_background_select`, `guided_g_*_input`) keep their names, so
  existing tests keep their handles. When a piece changes behaviour a test
  pins, the piece updates that test and says so.
- **Text**: every new string is a key in `streamlit/translations.json`, in `en`
  and `zh`, read with `get_text as _`. Copy is plain sentence case; buttons say
  what happens ("Download QR code", "Next: Words"); no "→" in new labels.
- **Tests**: pytest in `streamlit/tests/`; pure helpers get unit tests, screens
  get `AppTest` tests. Tests never run `app.py` (it starts the keepalive
  daemon). No network, no files written.
- **Never in scope**: the Marketing Funnel tab's own form, the funnel recipient
  view (`render_funnel_view`), Batch, Examples, About, NetShare (`netshare/`),
  QR encoding (`greeting_formats.py`), the animated QR.

## Facts the plan must not guess

Read from the code and Streamlit 1.68.0 (installed) on 2026-12-15.

- Run tests with `python -m pytest -q` from the repository root.
  `streamlit/tests/conftest.py` puts `streamlit/` on `sys.path`; the pipeline
  runs Python 3.12, so `tomllib` is available.
- Streamlit 1.68 tabs are `[data-testid="stTab"]`, so the
  `button[data-baseweb="tab"]` script in `app.py` finds nothing and
  `?tab=create` no longer opens its tab. `st.tabs(labels, *, default=None,
  key=None, on_change="ignore")`: `default` is a label; with a `key` and
  `on_change` set, `st.session_state[key]` holds the active label.
- Theme options exist in 1.68: `font`, `headingFont`, `headingFontWeights`,
  `baseRadius`, `buttonRadius`, `borderColor`, `showWidgetBorder`, `linkColor`,
  and `[[theme.fontFaces]]` tables with `family`, `url`, `weight`, `style`.
  With `server.enableStaticServing = true`, `streamlit/static/x` is served at
  `app/static/x` (`.woff2` as `font/woff2`, checked here).
- Font files, from `npm pack @fontsource/bricolage-grotesque@5.3.2` and
  `@fontsource/atkinson-hyperlegible-next@5.3.1`, `package/files/`:
  `bricolage-grotesque-latin-{600,700}-normal.woff2`,
  `atkinson-hyperlegible-next-latin-{400,700}-{normal,italic}.woff2`; licence
  `package/LICENSE` (OFL-1.1). Chinese text falls back to system fonts.
- `tabs.components.render_qr_generation_flow(from_name, to_name, message,
  theme, background="", visible_message="", all_sides=False, ...)` builds the
  greeting with `create_holiday_greeting`, its URL with
  `encode_greeting_to_url`, stats with `get_greeting_stats(url)` (keys
  `byte_size`, `recommended_qr_version`, `fits_in_qr`), the image with
  `qr.generator.generate_qr_code(url, theme=, visible_message=, all_sides=,
  module_color=, position_ring_color=)` (colours from `config.THEME_COLORS`),
  then a download button (`log_download`) and a donation link.
- Theme names for display: `components.themes.<theme>` translation keys exist
  for every `THEME_ICONS` theme (`burn_after_read` uses `components.themes.burn`).
- `create_tab.load_params_from_url()` reads `from`, `to`, `message` (with
  `url` appended on a new line), `theme`, and `background` (web URL, a name in
  `get_available_gifs()`, or a private name in
  `utils.file_utils.get_available_backgrounds()`).
- The guided flow today: `demo_tab.render()` draws the header, the path
  chooser and the navigation row (buttons use `on_click` with
  `utils.wizard.start_path`, `go_next`, `go_back`, `reset_guided`);
  `guided_greeting.render_step(step)` draws the step from `GREETING_STEPS =
  ["theme", "background", "message", "generate"]` through `_render_theme_step`,
  `_render_background_step`, `_render_message_step`, `_render_generate_step`.
  Stored values: `guided_g_theme`, `guided_g_background` (`""` = none; the
  selectbox `guided_g_background_select` shows a translated "no background"
  label), `guided_g_from`, `guided_g_to`, `guided_g_message`, `guided_g_visible`
  (the QR label). Steps read stored values, never `*_input` widget keys.
  `demo_tab.py` lines 40-323 (`init_demo_state` to `render_step_4_result`) are
  dead code from the old demo.
- Tests pinning today's behaviour: `test_guided_greeting.py`
  (`test_get_started_labels_and_tab_key` asserts the `app.tabs.demo` label and
  the literal `tab_keys = [...]` line in `app.py`; the chooser tests; the
  quoted `'"Hello world"'` preview; `guided_generate_btn` tests), and
  `test_guided_funnel.py` (chooser start). AppTest sets URL parameters with
  `at.query_params["from"] = "A"` before `run()`.

## Done

Piece 1 (PR #50):
- `streamlit/utils/navigation.py`: `ALL_TABS`, `visible_tabs(show_batch)`,
  `initial_tab(params, visible, remembered=None)`.
- `app.py`: `st.tabs(..., default=, key="main_tabs", on_change=_remember_tab)`
  over `visible_tabs`, tabs rendered from a key-to-renderer map;
  `st.session_state.main_tab_key`, `main_tabs_label_to_key`. No Quick Tips, no
  funnel checkbox. `requirements.txt`: `streamlit>=1.68`.
- `config.PALETTE`, `PAGE_CONFIG` ("QR Greeting", "✉️"), `CSS_STYLES`
  (`% PALETTE`, so a literal percent is `%%`) with the `qg-` rules;
  `.streamlit/config.toml` theme and six `fontFaces` (integer weights work);
  fonts and `OFL.txt` in `streamlit/static/fonts/`.
- Tests: `test_navigation.py`, `test_app_navigation.py`, `test_theme_config.py`.

## Piece 1: Airmail look and working tab links

The whole app takes on the airmail look, and links such as `?tab=scan` open
their tab again.

- Fonts: the six files and `OFL.txt` copied into `streamlit/static/fonts/`.
- `streamlit/.streamlit/config.toml`: `enableStaticServing = true`; theme
  `primaryColor` postbox, `backgroundColor` envelope,
  `secondaryBackgroundColor = "#E9EDF3"`, `textColor` ink, `linkColor`
  airmail, `borderColor` rule, `baseRadius`/`buttonRadius = "0.4rem"`, `font`
  and `headingFont` as above, one `[[theme.fontFaces]]` per file. Keep the
  existing `[server]` settings.
- `config.py`: `PALETTE` (the eight names above); `PAGE_CONFIG` title
  `"QR Greeting"`, icon `"✉️"`; `CSS_STYLES` with `:root` variables from
  `PALETTE`, the prototype's `qg-steps`, `qg-card`, `qg-stamp`,
  `qg-postmark` rules, a visible `:focus-visible` outline, and the reduced-motion
  rule. The existing classes stay but use the palette (`.main-header`: ink
  background, no gradient).
- `streamlit/utils/navigation.py` (new, no streamlit): `ALL_TABS = ["demo",
  "create", "scan", "examples", "funnel", "batch", "about"]`;
  `visible_tabs(show_batch: bool) -> list[str]` (all but `batch` unless asked);
  `initial_tab(params, visible, remembered=None) -> str`: `_tab` (a key, or a
  legacy integer index), then `tab`, then `remembered`, else `"demo"`; values not
  in `visible` are skipped.
- `app.py`: the tab script and its `components.html` call go. `st.tabs(labels,
  default=<label of initial_tab>, key="main_tabs", on_change=_remember_tab)`;
  `_remember_tab` stores the active key in `st.session_state.main_tab_key` and
  sets `st.query_params["tab"]`. Sidebar: the Quick Tips block and the Marketing
  Funnel checkbox go (the funnel tab always shows); language, title, tagline,
  support and the Batch checkbox stay.
- `streamlit/requirements.txt`: `streamlit>=1.68`.
- Tests: `test_navigation.py` (each priority rule, legacy index, unknown values);
  `test_theme_config.py` (config parses with `tomllib`, every font URL is a file
  under `streamlit/static/`, `primaryColor == PALETTE["postbox"]`, `app.py` has
  no `data-baseweb`); `test_get_started_labels_and_tab_key` asserts
  `visible_tabs(False)` instead of the `tab_keys` line.

## Piece 2: Write a card in four named steps

The first tab opens straight into writing a card: Occasion, Look, Words, Send,
with the card beside the form and the QR as a stamp at the end.

- `utils/stationery.py` (new), markup as the prototype, styled by piece 1's
  CSS (no CSS changes): `stepper_html(labels, current)`: `<ol class="qg-steps">`
  of `<li class="done|now|"><span class="n">✓ or number</span>label</li>`, the
  label outside the span; `card_html(from_name, to_name, message, emoji)`:
  `.qg-card > .qg-card-inner` with `.emblem`, `.to` "Dear <to>,", `.msg`,
  `.from` "— <from>"; `stamp_html(png_bytes, to_name, emoji, date_text)`:
  `.qg-stampwrap` holding `.qg-stamp > .qg-stamp-inner` (`<img>` with alt "QR
  code for <to>", then `.val` with the emoji and "For <to>") and, as a sibling
  of `.qg-stamp`, `.qg-postmark` with the date and "QR Greeting".
- `components.build_greeting_qr(from_name, to_name, message, theme,
  background="", visible_message="", all_sides=False) -> (url, png_bytes,
  stats)`, moved out of `render_qr_generation_flow`, which then calls it.
- `app.tabs.demo` becomes en `"✉️ Write a card"`, zh `"✉️ 写贺卡"`.
  `demo_tab.render()`: title, one-line subtitle; with no `guided_path` it starts
  the greeting path itself (no chooser). A tertiary button
  `guided_choose_funnel_btn` ("Making a marketing QR? Use the guided funnel")
  starts the funnel path; on that path, `guided_choose_greeting_btn` returns.
- The stepper replaces `st.progress` and the "Step n of 4" caption. Navigation
  row: Back on the left, primary `"Next: <step>"` on the right, Start over as a
  tertiary button below.
- The steps stay in `guided_greeting.py` (its four renderers, same stored
  keys); `demo_tab.py` keeps `render()` and the navigation row and loses its
  dead demo code.
- Occasion: theme tiles, emoji plus translated name, five per row; the selected one
  is primary. Look: the background selectbox and its preview, with the card
  preview beside them. Words: form on the left, `card_html` preview on the
  right, and a counter: "{count} of 300 characters. Shorter messages make a code
  that is easier to scan."
- Send generates on arrival (no `guided_generate_btn`): `stamp_html`, a primary
  download button `guided_download_btn` (calls `log_download`), the link in
  `st.code`, the tip "Test it with your phone camera before you send it", the
  donation link; `display_greeting_letter` beside it.
- From piece 1's review: `_remember_tab` also deletes a stale `_tab` query
  parameter; `test_screens_add_no_new_inline_colour_values` compares with a
  fixed allow-list in the test instead of `git show` of a tag.
- Tests: `test_stationery.py` (structure, escaping, step classes); the guided
  greeting and funnel tests updated for the auto-start, the stepper, the
  unquoted preview and the auto-generated Send step.

## Piece 3: One way to write a card

The Create Greeting tab goes; everything it could do now happens in the four
steps, and old links still land in the right place.

- Look: a "Use a video link" option in the background selectbox shows
  `guided_g_video_url_input`, checked by `components.check_background_url(url)
  -> (status, message)` (the logic of `validate_custom_url_callback`, which it
  replaces; status `"valid"`, `"invalid"` or `None`). Only a valid URL is used.
- Send: checkbox `guided_g_all_sides_input` ("Print the label on all four
  sides"), passed to `build_greeting_qr`.
- `utils/wizard.py`: `prefill_from_params(state, params, gifs, kept) ->
  list[str]` sets the `guided_g_*` fields from `from`, `to`, `message` (+`url`),
  `theme`, `background` once (`guided_prefilled`), opens Words (step 2) and
  returns warnings for a background it rejected. `demo_tab.render()` calls it.
- `"create"` leaves `ALL_TABS`; `initial_tab` maps `create` to `"demo"`, and
  opens `"demo"` when `from` or `message` is present. `tabs/create_tab.py` is
  deleted.
- The guided funnel uses the same stepper and navigation row.
- Tests: `prefill_from_params` cases (each field, the `url` append, unknown
  background warning, runs once); AppTest: `?from=A&to=B&message=Hi` opens Words
  with those values; an invalid video URL is not used; all four sides reaches
  `generate_qr_code`.

## Piece 4: The card your recipient opens

What someone sees after scanning matches the card they were promised.

- `view_page.render()`, greeting branch: the twelve random styles go; one centred
  `card_html` card (max width 36rem), its theme emoji, and below it a quiet
  "Write your own card" button. Escaping stays as today.
- `.letter-container` (in `CSS_STYLES` and the inline CSS of
  `display_greeting_letter`) becomes stationery: paper, airmail-stripe edge,
  the app's fonts; the dark overlay on backgrounds stays for contrast.
- Scan tab: `st.title` instead of the `main-header` block; the result shows the
  stationery letter.
- Tests: the escaping tests still pass; a greeting view shows exactly one
  `qg-card`, with "Dear" when `to` is present.
