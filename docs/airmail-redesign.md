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
- `tabs.components.build_greeting_qr(from_name, to_name, message, theme,
  background="", visible_message="", all_sides=False) -> (url, png_bytes,
  stats)` builds the greeting (`create_holiday_greeting`), its URL
  (`encode_greeting_to_url`), stats (`get_greeting_stats(url)`: `char_count`,
  `byte_size`, `recommended_qr_version`, `fits_in_qr`) and the PNG
  (`qr.generator.generate_qr_code`, colours from `config.THEME_COLORS`).
  `components.render_qr_generation_flow(...)` calls it for the URL and stats,
  then builds the QR again for its own animated or static display, a download
  button and a donation link. Its only caller is `tabs/create_tab.py`, as are
  `components.render_theme_selector()` and
  `components.validate_custom_url_callback()` (reads
  `custom_video_url_input`; `is_web_url`, then `classify_background` with the
  YouTube, Google Drive, Facebook and Instagram converters; writes
  `custom_url_validation_status` (`"valid"`, `"invalid"` or `None`) and
  `custom_url_validation_message`).
- Theme names for display: `components.themes.<theme>` translation keys exist
  for every `THEME_ICONS` theme (`burn_after_read` uses `components.themes.burn`).
- `create_tab.load_params_from_url()` reads `from`, `to`, `message` (with
  `url` appended on a new line), `theme`, and `background` (web URL, a name in
  `get_available_gifs()`, or a private name in
  `utils.file_utils.get_available_backgrounds()`).
- The guided flow since piece 2 (`tabs/demo_tab.py`): `render()` shows the
  title and subtitle, calls `_start_greeting()` when there is no
  `guided_path`, and on the greeting path draws `stepper_html(_step_labels(),
  step)`, `guided_greeting.render_step(step)`, the Words "Please fill in"
  warning, `_render_navigation(step)` (Back `guided_back_btn`, primary
  "Next: <step>" `guided_next_btn` disabled by `_can_go_next()`, tertiary
  `guided_start_over_btn`) and the tertiary `guided_choose_funnel_btn`. The
  funnel path is still the old shell, `_render_funnel_path()`: `st.progress`,
  the "Step n of 4" caption (`guided.progress`), `guided_funnel.render_step`,
  a step-specific missing-fields warning and a three-column Back / Next /
  Start over row (same keys, `guided.buttons.*` labels), then the tertiary
  `guided_choose_greeting_btn`. `FUNNEL_STEPS = ["content", "offer",
  "branding", "generate"]`; the funnel's Send step still has its own
  `guided_generate_btn`. `utils.wizard` callbacks take the state:
  `args=(st.session_state,)`, plus `total` for `go_next`.
- Greeting steps (`tabs/guided_greeting.py`, `GREETING_STEPS = ["theme",
  "background", "message", "generate"]`): stored values `guided_g_theme`,
  `guided_g_background` (`""` = none), `guided_g_from`, `guided_g_to`,
  `guided_g_message`, `guided_g_visible`; steps read these, never `*_input`
  keys, and `_init_fields()` seeds them from `get_seasonal_demo()` with
  `setdefault`. `_render_background_step` sets `guided_g_background` from the
  selectbox (`guided_g_background_select`: the translated "No background",
  then `get_available_gifs()`) on every render, so a value that is not one of
  those options (a video URL, a private `keep/` name) is replaced by `""` as
  soon as Look is shown. `_render_generate_step` calls
  `components.build_greeting_qr(..., all_sides=False)` on every render.
- Tab keys: `utils/navigation.py` `ALL_TABS = ["demo", "create", "scan",
  "examples", "funnel", "batch", "about"]`, and a digits-only `_tab`/`tab` is
  an index into `ALL_TABS`, so removing `"create"` from that list would shift
  old numeric links (`?_tab=2` must still open Scan). `app.py` names
  `create_tab` in its import line, the label map (`"create":
  _("app.tabs.create")`) and the renderer map.
- Tests that name the Create tab or today's funnel shell:
  `test_navigation.py` (`ALL_TABS`/`visible_tabs` lists with `"create"`,
  `initial_tab({"tab": 1}, ...) == "create"`, `{"_tab": ["scan",
  "create"]}`), `test_guided_greeting.py::test_get_started_labels_and_tab_key`
  (the `visible_tabs(False)` list), `test_greeting_qr_builder.py`
  (`render_qr_generation_flow` source), `test_guided_funnel.py`
  (`test_chooser_starts_funnel_content_step` asserts the progress value 25 and
  "Step 1 of 4"). AppTest sets URL parameters with `at.query_params["from"] =
  "A"` before `run()`.

- The recipient view (`tabs/view_page.py`): `app.py` applies `CSS_STYLES`,
  then for `?tab=view` calls `view_page.render()` and `st.stop()`. In the
  greeting branch, `decode_greeting_from_url(query_params)` gives a dict with
  `to`, `from`, `message`, `theme`; today `message` and `from` are passed
  through `escape_text` and then into one of twelve
  `get_greeting_html_style_N` functions picked by `get_random_greeting_style`
  (`import random`), with an inline `<style>` block (`.mobile-greeting-container`,
  `.greeting-from`, `.view-full-link`, literal `#666`/`#888`), a
  `view_page.from` line and a secondary `common.buttons.create_greeting`
  button that clears the query and reruns. `card_html` escapes every value
  itself, so it must get the raw decoded values (escaping twice shows
  `&amp;lt;`). `render_funnel_view` is the funnel branch and stays as it is.
  `test_link_safety.py::test_greeting_view_escapes_message_and_from` runs
  `view_page.render()` with `m="<i>X</i>", f="<b>Y</b>"` and expects
  `&lt;i&gt;X` and `&lt;b&gt;Y` in the markdown.
- `qr.display.display_greeting_letter(greeting)`: with no background it renders
  `.letter-container` markup through `st.markdown` (styled by `CSS_STYLES`,
  already on palette variables, `font-family: 'Georgia', serif`); with a
  background it renders the same markup with an inline `<style>` (literal
  `#fdfbf7`, `#333`, `#e0e0e0`, the `with-background` dark overlay and white
  text) through `components.html` (an iframe: no app CSS, so fonts and colours
  must be in that inline style; fonts load from `app/static/fonts/...`).
  `test_link_safety.py` checks its escaping in both paths.
- Scan tab: `scan_tab.render()` starts with
  `st.markdown('<div class="main-header"><h1>…</h1></div>')` and shows a
  decoded greeting with `display_greeting_letter`.
- Since piece 3: a background from a shared link is stored if it is a gif, a
  private name or any http(s) URL. Look pre-selects "Use a video link" for an
  http(s) value and warns when `check_background_url` rejects it, but the value
  stays in `guided_g_background` and Send builds with it. A private name shows
  as "No background" on Look.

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

Piece 2 (PR #59):
- `streamlit/utils/stationery.py`: `stepper_html`, `card_html`, `stamp_html`
  (escaped; no streamlit import). `components.build_greeting_qr`.
- `demo_tab.py`: auto-start, stepper, navigation row, tertiary funnel entry and
  return; the dead demo code is gone. `guided_greeting.py`: theme tiles five per
  row (label is the translated name, which already starts with the emoji), Look
  and Words with the card beside them, the counter, and a Send step that builds
  on arrival: stamp, primary `guided_download_btn` (`qr-greeting.png`,
  `log_download`), letter, link, phone tip, donation link.
- `translations.json`: `app.tabs.demo` and `guided.header` are "✉️ Write a
  card"; new `guided.flow.*` keys (subtitle, steps, next, back, start_over,
  funnel_entry, back_to_greeting, counter, download, phone_tip).
- `_remember_tab` deletes a stale `_tab`; the colour test uses a fixed
  `ALLOWED_COLOUR_LITERALS`.
- Tests: `test_stationery.py`, `test_greeting_qr_builder.py`, the guided
  greeting and funnel tests updated.

Piece 3 (PR #66):
- The Create Greeting tab is gone (`tabs/create_tab.py` deleted). `ALL_TABS`
  has no `"create"`; numeric links index `LEGACY_TAB_ORDER`, `"create"` maps to
  `"demo"`, and a link with `from` or `message` opens `"demo"`.
- `wizard.prefill_from_params` fills the card from a link once
  (`guided_prefilled`) and opens Words; a background it does not know gives a
  warning.
- `components.check_background_url(url) -> (status, message)` (per-site
  messages from `components.video_validation.*`); `render_qr_generation_flow`,
  `render_theme_selector`, `validate_custom_url_callback` deleted.
- Look: "Use a video link" with `guided_g_video_url_input`; `guided_g_background`
  changes only through the selectbox's `on_change` or a valid link. Send:
  `guided_g_all_sides_input`.
- The funnel uses the stepper (Content, Offer, Branding, Get QR) and the shared
  navigation row; `demo_tab._start_over` keeps the path and `guided_prefilled`
  and restores the seasonal sender.

Piece 4 (PR #73):
- `view_page.render()`, greeting branch: one centred `card_html` card (raw
  decoded values; `.qg-card` is 36rem wide) and a tertiary "Write your own
  card" (`view_write_own_card`); the twelve random styles are gone.
- `.letter-container` is stationery in `CSS_STYLES` and in the background
  frame's inline style (which loads the bundled fonts from
  `app/static/fonts/`); the dark overlay stays.
- Scan tab: `st.title`.
- Send leaves out a link background that `check_background_url` rejects (and
  says so); Look names a private background.

The epic is complete.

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
- The guided funnel uses the same stepper and navigation row: new keys
  `guided.flow.funnel_steps.content|offer|branding|generate` ("Content",
  "Offer", "Branding", "Get QR"; zh "内容", "优惠", "品牌", "生成二维码"),
  `_render_funnel_path` drops `st.progress` and the "Step n of 4" caption and
  uses `_render_navigation`'s row (its Next disabled while the step's funnel
  fields are missing, as today).
- Look keeps a video link or a private background that came from a link: the
  step only overwrites `guided_g_background` from the selectbox when the
  person changes it (or when the stored value is a gif or `""`).
- With `create_tab.py` gone, `components.render_qr_generation_flow`,
  `render_theme_selector` and `validate_custom_url_callback` have no caller
  and are deleted, with
  `test_greeting_qr_builder.py::test_render_qr_generation_flow_calls_build_greeting_qr`.
- From piece 2's review: `_render_theme_step` loses its unused `emoji`; the
  Start over test asserts that `guided_g_from` is back to the seasonal sample.
- `ALL_TABS` loses `"create"`, but numeric `_tab`/`tab` values keep indexing
  the old order (a separate `LEGACY_TAB_ORDER` with `"create"` at 1), so
  `?_tab=2` still opens Scan and `?_tab=1` opens `"demo"`.
- Tests: `prefill_from_params` cases (each field, the `url` append, unknown
  background warning, a private `keep/` name kept, runs once); AppTest:
  `?from=A&to=B&message=Hi` opens Words with those values; an invalid video URL
  is not used; a valid one survives a visit to Look; all four sides reaches
  `build_greeting_qr`; `?tab=create` and `?_tab=1` open Write a card and
  `?_tab=2` opens Scan; the funnel shows the stepper and no progress bar.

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
- From piece 3's review: Send builds with no background (and says so) when
  `guided_g_background` is an http(s) value that `check_background_url`
  rejects; Look shows a caption naming a private background that came from a
  link instead of only "No background".
- Tests: the escaping tests still pass; a greeting view shows exactly one
  `qg-card`, with "Dear" when `to` is present, no `get_greeting_html_style`
  functions remain, and `m="<i>X</i>"` shows `&lt;i&gt;X` once (not
  `&amp;lt;`); Send with an invalid link background passes `background=""`.
