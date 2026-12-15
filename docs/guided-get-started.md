# Guided Get Started

New visitors to the QR Greeting app (`streamlit/`) land on the first tab, today a
"Try Demo" that only previews a sample greeting. This epic turns that tab into
**🚀 Get Started**: the visitor picks a path, a greeting or a marketing funnel,
and is walked through it one step at a time, ending with a real QR code they can
download. It is built in 2 pieces, one SDLC feature each, in order. Each piece
builds on the code the earlier ones merged: extend those files, never redesign
them.

## Rules for every piece

- **The tab**: the guided flow lives in `streamlit/tabs/demo_tab.py` (whose
  `render()` is called by `streamlit/app.py` for tab key `"demo"`). Its old
  demo content (seasonal sample card, disabled download) is replaced. Keep the
  tab key `"demo"` so `?tab=demo` links keep working; only the label changes.
- **The other tabs stay as they are**: `create_tab.py` and `funnel_tab.py` keep
  their look and behaviour. The guided flow reuses their helpers; the only
  allowed change to them is moving code into a function they then call.
- **Wizard state** lives in `st.session_state` under keys starting `guided_`,
  never under the Create or Funnel tabs' keys. The pure helpers in
  `streamlit/utils/wizard.py` take that mapping as `state` (any
  `MutableMapping`, so tests pass a plain `dict`) and never import streamlit.
- **Widgets and stored values use different keys.** Streamlit drops a widget's
  key when the widget isn't rendered, which happens on every step change. Each
  field is stored in its own `guided_*` key; its widget gets key
  `<that key>_input`, is created with `value=` the stored value, and the
  returned value is written back to the stored key on every run.
- **Navigation**: one step is shown at a time, with `st.progress` and the text
  `guided.progress` above it, a **Back** button (hidden on step 0) and a
  **Next** button (absent on the last step), and **Start over** under them,
  which clears every `guided_` key. Buttons change state through `on_click`
  callbacks, not `st.rerun()`. Next is `disabled` while the step's required
  fields are missing, and an `st.warning` with `guided.missing_fields` names them.
- **Text**: every new user-facing string is a key under `guided.` in
  `streamlit/translations.json`, in both `en` and `zh`, read with
  `get_text as _` from `i18n`. `test_baseline.py` fails when the two languages'
  keys differ.
- **Tests**: pytest, in `streamlit/tests/` (copy `test_baseline.py`'s style).
  Pure helpers get plain unit tests; screens get `streamlit.testing.v1.AppTest`
  tests (pattern in the Facts). No network, no secrets, no files written.
- **Never in scope**: custom video URLs as greeting backgrounds, animated QR,
  batch mode, URL prefill (`?from=`, `?landing_url=`) for the guided flow,
  removing the old `demo_tab.*` translation keys, and `utils/demo_data.py`
  changes.

## Facts the plan must not guess

Read from the code on 2026-12-14. Use these exactly.

- Run tests from the repository root with `python -m pytest -q`;
  `pytest.ini` sets `testpaths = streamlit/tests`, and
  `streamlit/tests/conftest.py` puts `streamlit/` on `sys.path`, so tests import
  `tabs.demo_tab`, `utils.wizard`, `config`, `i18n` directly.
- AppTest pattern, verified here:
  ```python
  from streamlit.testing.v1 import AppTest
  def _app():
      from tabs import demo_tab
      demo_tab.render()
  at = AppTest.from_function(_app).run(timeout=30)
  at.button(key="guided_next_btn").click().run(timeout=30)
  assert not at.exception
  assert len(at.get("download_button")) == 1
  ```
- `streamlit/translations.json` is `{"en": {key: text}, "zh": {key: text}}`
  with flat dotted keys. `_(key, **kwargs)` formats `{name}` placeholders and
  falls back to English, then to the key. The tab label is `app.tabs.demo`
  (en `"🎁 Try Demo"`).
- `config.THEME_ICONS`: `snowflake, fireworks, lights, stars, confetti,
  champagne, hearts, valentine, farewell, burn_after_read` map to emojis;
  `general` maps to `None`. `config.THEME_COLORS[theme]` has `"module"` and
  `"ring"` hex colours.
- `utils.demo_data.get_seasonal_demo()` returns a `DemoGreeting` with
  `from_name, to_name, occasion, message, theme, animation`.
- `utils.file_utils.get_available_gifs() -> List[str]`: sorted file names in
  `streamlit/gif/` (`.gif`, `.jpg`, `.jpeg`); the file is at
  `os.path.join(<streamlit dir>, "gif", name)`.
- `tabs.components.render_qr_generation_flow(from_name, to_name, message,
  theme, background="", visible_message="", all_sides=False, ...) -> None`
  draws the QR, its stats, a download button and a donation link.
- `qr.display.display_greeting_letter(greeting: Dict)` takes keys `to, from,
  message, theme, background, created` (`created` as `%Y-%m-%d`).
- `tabs.funnel_tab.encode_funnel_to_url(funnel_data: Dict) -> str` reads keys
  `brand, theme, video_url, offer_text, headline, cta_text, landing_url,
  promo_code, urgency`, and drops empty ones.
- `qr.generator.generate_qr_code(data, theme="general", visible_message=None,
  all_sides=False, ..., module_color=None, position_ring_color=None) -> Image`;
  `qr.display.display_qr_with_protection(qr_img, caption="", width=None)`;
  `utils.download_tracker.log_download(filename)`;
  `utils.video_utils.validate_video_url(url) -> (is_valid, video_type, error_msg)`.
- The funnel tab's themes are exactly `fireworks, lights, confetti, stars,
  champagne`, labelled as in `funnel_tab.py`'s `theme_options`.

## Done

Piece 1 (PR #19):
- `streamlit/utils/wizard.py`: `GREETING_STEPS`, `start_path`, `get_step`,
  `go_next`, `go_back`, `reset_guided`, `progress_fraction`, `strip_html`,
  `missing_greeting_fields`.
- `streamlit/tabs/demo_tab.py`: `render()` shows the chooser when
  `guided_path != "greeting"`, else `st.progress`, `guided.progress` caption,
  `guided_greeting.render_step(step)`, then Back (`guided_back_btn`), Next
  (`guided_next_btn`, disabled from `missing_greeting_fields` on step 2) and
  Start over (`guided_start_over_btn`). Steps total is `len(GREETING_STEPS)`.
- `streamlit/tabs/guided_greeting.py`: `render_step(step)`, `_init_fields`,
  `_render_greeting_card_preview(from_name, to_name, message, theme)`; the
  background selectbox key is `guided_g_background_select`.
- `streamlit/tests/test_wizard.py`, `streamlit/tests/test_guided_greeting.py`
  (helpers `_run`, `_open_greeting`, `_keys`, `_load_translations`). AppTest
  finds `st.image` as `at.get("image")` and `st.progress` value as
  `at.get("progress")[0].proto.value` (a percentage). AppTest session state
  can't be iterated: check keys by name with `in`.

Piece 2 (PR #25, and #26 for capitalised URL schemes):
- `streamlit/utils/wizard.py`: `FUNNEL_STEPS`, `is_http_url` (any letter
  case), `missing_funnel_fields`.
- `streamlit/tabs/funnel_tab.py`: module-level `theme_options` and
  `render_funnel_result(funnel_data, visible_message)`, called by the tab.
- `streamlit/tabs/guided_funnel.py`: `render_step(step)` over ten
  `guided_f_*` fields; the generate step calls `render_funnel_result`.
- `streamlit/tabs/demo_tab.py`: the chooser starts either path;
  `_render_funnel_path()` runs the funnel with Back / Next / Start over.
- `streamlit/tabs/guided_greeting.py`: From/To escaped in the preview, HTML
  stripped inside the message box (`_strip_message_html`), translated theme
  help (`guided.greeting.theme_help`).
- Tests: `test_guided_funnel.py`, `test_funnel_tab.py`, and additions to
  `test_wizard.py` and `test_guided_greeting.py`.

The epic is complete. Later epics built on it: the Airmail redesign
(`docs/airmail-redesign.md`) renamed the tab "✉️ Write a card", removed the
Create Greeting tab and reshaped the guided greeting; Security hardening
(`docs/security-hardening.md`) escapes greeting and funnel links on the
recipient's side.

## Piece 1: Get Started tab with the guided greeting

The first tab is renamed **🚀 Get Started**; the visitor chooses a path and is
walked through creating a greeting in four steps, ending with a downloadable QR.

- `streamlit/utils/wizard.py` (new): `GREETING_STEPS = ["theme", "background",
  "message", "generate"]`; `start_path(state, path)` sets `guided_path`,
  `guided_step = 0`, `guided_generated = False`; `get_step(state) -> int`
  (default 0); `go_next(state, total)` / `go_back(state)` move one step,
  clamped to `0..total-1`, and set `guided_generated = False`;
  `reset_guided(state)` deletes every key starting `guided_`;
  `progress_fraction(step, total) -> float` is `(step + 1) / total`;
  `strip_html(text) -> (clean_text, changed)` removes `<...>` tags;
  `missing_greeting_fields(fields) -> list[str]` returns those of `"from"`,
  `"to"`, `"message"` that are empty or whitespace, in that order.
- `app.tabs.demo` becomes en `"🚀 Get Started"`, zh `"🚀 开始使用"`.
- `demo_tab.render()`: header from `guided.header` and `guided.subtitle`. With
  no `guided_path`, a chooser: button `guided_choose_greeting_btn` (starts path
  `"greeting"`) and button `guided_choose_funnel_btn`, `disabled=True` with the
  caption `guided.choose.funnel_soon` until Piece 2.
- New `streamlit/tabs/guided_greeting.py`, `render_step(step: int)`, called
  by `demo_tab` on the greeting path. Fields start from
  `get_seasonal_demo()`: `guided_g_theme`, `guided_g_background` (`""` = none),
  `guided_g_from`, `guided_g_to`, `guided_g_message`, `guided_g_visible`.
  - **theme**: one button per `THEME_ICONS` theme except `general`, key
    `guided_theme_<theme>`, `type="primary"` for the selected one.
  - **background**: `st.selectbox` of `guided.greeting.no_background` plus
    `get_available_gifs()`, with an `st.image` preview of the chosen file.
  - **message**: From, To, Message, optional QR label (`guided_g_visible`),
    and a live card preview. HTML is stripped with `strip_html` and an
    `st.warning` shown. Next is disabled while `missing_greeting_fields`
    returns anything.
  - **generate**: a summary, then `guided_generate_btn` sets
    `guided_generated = True`; then `render_qr_generation_flow(...)` with the
    stored fields, beside `display_greeting_letter(...)`.
- Tests: `streamlit/tests/test_wizard.py` covers every helper (clamping, and
  `reset_guided` keeping other keys).
  `streamlit/tests/test_guided_greeting.py` (AppTest): the chooser shows, the
  funnel button is disabled, Next walks to step 3, an empty Message disables
  Next, Back returns, generating shows one download button, and Start over
  returns to the chooser.

## Piece 2: Guided marketing funnel

The chooser's marketing funnel path is enabled: four steps that end with a
downloadable funnel QR, the same one the Marketing Funnel tab makes.

- `utils/wizard.py` adds `FUNNEL_STEPS = ["content", "offer", "branding",
  "generate"]`, `is_http_url(url) -> bool` (starts with `http://` or
  `https://`), and `missing_funnel_fields(fields) -> list[str]` over
  `"landing_url"`, `"headline"`, `"offer_text"`, `"cta_text"`, in that order;
  a `landing_url` that fails `is_http_url` counts as missing.
- `funnel_tab.py`: the code under `if generate_btn and can_generate:` after
  `funnel_data` is built moves, unchanged, into
  `render_funnel_result(funnel_data: Dict, visible_message: str) -> None`,
  which the tab then calls. The tab looks and behaves the same.
- `guided_choose_funnel_btn` is enabled, starts path `"funnel"`, and the
  `funnel_soon` caption goes; `demo_tab` uses `FUNNEL_STEPS` on that path.
- New `streamlit/tabs/guided_funnel.py` with `render_step(step: int)`. Fields,
  with the funnel tab's defaults: `guided_f_video_url`, `guided_f_landing_url`,
  `guided_f_headline` (`"🎁 EXCLUSIVE OFFER"`), `guided_f_offer_text`,
  `guided_f_cta_text` (`"Shop Now →"`), `guided_f_promo_code`,
  `guided_f_urgency`, `guided_f_brand`, `guided_f_theme` (`"fireworks"`),
  `guided_f_visible`.
  - **content**: video URL (optional; `validate_video_url` result shown),
    landing page URL (required).
  - **offer**: headline, offer description, CTA text (required), promo code,
    urgency (optional).
  - **branding**: brand name, theme (the funnel tab's five), QR label.
  - **generate**: a summary, then `guided_generate_btn`; when
    `guided_generated`, `render_funnel_result(...)` with the stored fields.
  Next is disabled on content while `"landing_url"` is missing, and on offer
  while any of the other three are (`missing_funnel_fields` filtered).
- **Greeting fixes from piece 1's review**, in `guided_greeting.py`:
  `_render_greeting_card_preview` escapes `from_name` and `to_name` with
  `html.escape`; the message `st.text_area` gets an `on_change` callback that
  strips HTML from `st.session_state.guided_g_message_input` itself (so the
  box shows clean text) and sets `guided_g_html_removed = True`, which shows
  the `guided.greeting.html_removed` warning once; the theme buttons' `help`
  is `_("guided.greeting.theme_help", theme=...)`.
- Tests: `test_wizard.py` gains `is_http_url` and `missing_funnel_fields`
  cases; `test_guided_greeting.py` gains: From `<i>X</i>` shows escaped in the
  preview, and the message box holds clean text after stripping.
  `streamlit/tests/test_guided_funnel.py` (AppTest): the funnel path starts,
  a landing URL without `https://` keeps Next disabled, the steps walk
  through, generating shows one download button, and Start over keeps no
  funnel values. `streamlit/tests/test_funnel_tab.py`:
  `render_funnel_result` with sample data shows one download button.
