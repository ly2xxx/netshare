<!-- sdlc stage=plan model=deepseek-v4.1-flash:cloud from=intent.md,spec.md,docs/airmail-redesign.md#rules-for-every-piece,docs/airmail-redesign.md#facts-the-plan-must-not-guess,docs/airmail-redesign.md#done,docs/airmail-redesign.md#piece-2@99da42f -->
## Approach
Add the pure stationery helpers and their structural/escaping tests first, then extract the existing greeting QR construction into `components.build_greeting_qr`, then replace the first tab’s chooser/progress flow with the auto-start four-step greeting flow using those helpers and shared builder, and finally clean up `_remember_tab` plus the fixed colour allow-list. Each gate keeps existing keys and runs only the phase’s tests, so the final suite still proves the whole feature.

## Coverage

| Done when (intent.md) | Spec behaviours | Phase |
| :-- | :-- | :-- |
| The first tab label is "✉️ Write a card" in `en` and "✉️ 写贺卡" in `zh`; with no `guided_path` the first tab starts the greeting path itself with no chooser, the tertiary `guided_choose_funnel_btn` starts the funnel path, and `guided_choose_greeting_btn` returns from that path. The stepper replaces `st.progress` and the "Step n of 4" caption, with Back on the left, a primary "Next: <step>" on the right, and Start over as a tertiary button below. | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 38 | 3 |
| Occasion shows theme tiles with emoji plus translated name, five per row, and the selected tile is primary. Look shows the background selectbox and its preview with the card preview beside them. Words shows the form on the left, the `card_html` preview on the right, and the counter "{count} of 300 characters. Shorter messages make a code that is easier to scan." | 15, 16, 17, 18, 19, 20, 21 | 3 |
| Send generates on arrival without `guided_generate_btn` and shows `stamp_html`, a primary `guided_download_btn` that calls `log_download`, the link in `st.code`, the tip "Test it with your phone camera before you send it", the donation link, and `display_greeting_letter` beside it. | 23, 24, 25, 26 | 3 |
| `streamlit/utils/stationery.py` provides pure, Streamlit-free `stepper_html`, `card_html`, and `stamp_html` that escape every value with `utils.safe_html.escape_text`; `components.build_greeting_qr` is moved out of `render_qr_generation_flow`, which then calls it. Airmail rules hold: only `config.PALETTE` colours with no new inline colour values, `qg-` CSS only in `config.CSS_STYLES`, bundled fonts, the card stripe, the perforated stamp with a postmark that never covers QR modules, no gradients/glow/hover animations outside the stamp, the stepper below 640px showing only the current step's name, reduced-motion support, and all new copy in `en`/`zh` read through `get_text as _` with existing keys preserved, plain sentence-case labels, and no "→" in new labels. | 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38 | 1, 2, 3, 4 |
| From piece 1's review, `_remember_tab` also deletes a stale `_tab` query parameter, and `test_screens_add_no_new_inline_colour_values` compares against a fixed allow-list in the test instead of `git show` of a tag. Tests include `test_stationery.py` for structure, escaping, and step classes, plus updated guided greeting and funnel tests for auto-start, the stepper, the unquoted preview, and the auto-generated Send step; pure helpers are unit-tested, screens use `AppTest`, tests never run `app.py`, and use no network or written files. | 34, 39, 40 | 1, 2, 3, 4 |
| The existing tests still pass. | 40 | 1, 2, 3, 4 |

## Phase 1: Stationery helpers and CSS rules
<!-- phase: 1 -->
<!-- targets: streamlit/utils/stationery.py, streamlit/tests/test_stationery.py, streamlit/config.py, streamlit/tests/test_theme_config.py -->
<!-- frozen: streamlit/tests/test_guided_greeting.py, streamlit/tests/test_guided_funnel.py, streamlit/tests/test_app_navigation.py, streamlit/tests/test_navigation.py -->

**Goal:** A reviewer can call the three pure stationery helpers and see escaped, class-driven HTML; `config.CSS_STYLES` contains the required small-screen and reduced-motion rules.

**Changes:**
- `streamlit/utils/stationery.py` (new): add `import base64`, `from typing import Sequence`, and `from utils.safe_html import escape_text`.
  - `def _escape(value: object) -> str:` return `""` for `None`, otherwise `escape_text(str(value))`.
  - `def stepper_html(labels: Sequence[str], current: int) -> str:` return `'<ol class="qg-steps">' + "".join(items) + "</ol>"`. For each zero-based index: before `current` use `<li class="done"><span class="n">✓ {escaped_label}</span></li>`; at `current` use `<li class="now"><span class="n">{index + 1} {escaped_label}</span></li>`; after `current` use `<li><span class="n">{index + 1} {escaped_label}</span></li>`.
  - `def card_html(from_name: str, to_name: str, message: str, emoji: str) -> str:` return `<div class="qg-card"><div class="qg-card-inner"><div class="emblem">{emoji}</div><div class="to">Dear {to_name},</div><div class="msg">{message}</div><div class="from">— {from_name}</div></div></div>` with every value passed through `_escape`.
  - `def stamp_html(png_bytes: bytes, to_name: str, emoji: str, date_text: str) -> str:` base64-encode `bytes(png_bytes)` with `base64.b64encode(...).decode("ascii")`; return `<div class="qg-stampwrap"><div class="qg-stamp"><div class="qg-stamp-inner"><img src="data:image/png;base64,{b64}" alt="{escaped_alt}"><div class="qg-postmark"><span class="val">{escaped_postmark}</span></div></div></div></div>`, where `alt` is `f"QR code for {to_name}"` and `postmark` is `f"{emoji} {date_text}".strip()`, each escaped with `_escape`. The `<div class="qg-postmark">` is a sibling after the `<img>`, never inside the image tag.
  - This module must not import `streamlit`.
- `streamlit/config.py`: keep existing `PALETTE` and `CSS_STYLES`; append these exact rules if not already present, with no new colour literals:
  - `@media (max-width: 640px) { .qg-steps .n { display: none; } .qg-steps li.now .n { display: inline; } }`
  - `@media (prefers-reduced-motion: reduce) { *, *::before, *::after { animation-duration: 0.01ms !important; animation-iteration-count: 1 !important; transition-duration: 0.01ms !important; scroll-behavior: auto !important; } }`
- `streamlit/tests/test_stationery.py` (new): import `base64`, `inspect`, `pytest`, and `from utils.stationery import card_html, stamp_html, stepper_html`.
- `streamlit/tests/test_theme_config.py`: add a new test `test_css_has_small_screen_step_and_reduced_motion_rules` that reads `config.CSS_STYLES` and asserts the regexes for `@media (max-width: 640px)`, `.qg-steps .n` with `display: none`, `.qg-steps li.now .n` with `display: inline`, `prefers-reduced-motion: reduce`, `animation-duration`, and `transition-duration`.

**Definition of done:**
- [ ] `streamlit/tests/test_stationery.py`, test `test_stepper_html_marks_done_now_and_escapes`: call `stepper_html(["Occasion", "Look", "<script>"], 1)`; assert `'<ol class="qg-steps">'`, `'class="done"'`, `"✓"`, `'class="now"'`, `"&lt;script&gt;"`, and no raw `"<script>"`.
- [ ] `streamlit/tests/test_stationery.py`, test `test_card_html_contains_dear_message_from_and_escapes`: call `card_html("A <b>", "B & C", "Hello <script>", "❄️")`; assert `"Dear B &amp; C,"`, `"Hello &lt;script&gt;"`, `"— A &lt;b&gt;"`, `"❄️"`, and no raw `"<script>"`.
- [ ] `streamlit/tests/test_stationery.py`, test `test_card_html_renders_empty_values_without_none`: call `card_html("", "", "", "")`; assert `"None" not in out` and the card contains the empty `Dear ,` and `— ` fragments produced by the template.
- [ ] `streamlit/tests/test_stationery.py`, test `test_stamp_html_base64_img_alt_postmark_and_escaping`: use `png = b"\x89PNG\r\n\x1a\n"`, call `stamp_html(png, "B <b>", "❄️", "2026-01-01 <x>")`; assert `'src="data:image/png;base64,'`, the exact base64 string, `"B &lt;b&gt;"` in the `alt`, `"2026-01-01 &lt;x&gt;"` in the postmark, `'<div class="qg-postmark">'`, and that the postmark markup appears after the closing `>` of the `<img>` tag.
- [ ] `streamlit/tests/test_stationery.py`, test `test_stationery_module_imports_no_streamlit`: `inspect.getsource(streamlit.utils.stationery)` contains neither `"import streamlit"` nor `"from streamlit"`.
- [ ] `streamlit/tests/test_theme_config.py`, test `test_css_has_small_screen_step_and_reduced_motion_rules`: assertions described above pass with `config.CSS_STYLES`.
- [ ] No teardown needed: these are pure function tests and a source/config read; no app run, no network, no files written.

**Verify:**
```bash
python -m pytest streamlit/tests/test_stationery.py streamlit/tests/test_theme_config.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Phase 2: Shared greeting QR builder
<!-- phase: 2 -->
<!-- targets: streamlit/tabs/components.py, streamlit/tests/test_components_qr.py -->
<!-- frozen: streamlit/tests/test_guided_greeting.py, streamlit/tests/test_guided_funnel.py, streamlit/tests/test_theme_config.py, streamlit/tests/test_stationery.py, streamlit/utils/stationery.py -->

**Goal:** `components.build_greeting_qr` is callable on its own and `render_qr_generation_flow` delegates greeting QR construction to it.

**Changes:**
- `streamlit/tabs/components.py`: add `import io` if it is not already imported.
  - Add `def build_greeting_qr(from_name: str, to_name: str, message: str, theme: str, background: str = "", visible_message: str = "", all_sides: bool = False) -> tuple[str, bytes, dict]:`.
  - Move the existing greeting QR construction block out of `render_qr_generation_flow` into this function without changing its external calls: `create_holiday_greeting(...)`, `encode_greeting_to_url(...)`, `get_greeting_stats(url)`, `qr.generator.generate_qr_code(...)`, and the existing `config.THEME_COLORS` colour lookup. Encode the resulting image to PNG bytes with an in-memory `io.BytesIO()` and `image.save(buffer, format="PNG")`; return `(url, buffer.getvalue(), stats)`.
  - In `render_qr_generation_flow`, replace only the removed construction block with `url, png_bytes, stats = build_greeting_qr(from_name, to_name, message, theme, background=background, visible_message=visible_message, all_sides=all_sides)` and keep the existing UI, download button, `log_download` call, donation link, and function signature unchanged.
- `streamlit/tests/test_components_qr.py` (new): import `inspect`, `pytest`, and `from tabs import components`.

**Definition of done:**
- [ ] `streamlit/tests/test_components_qr.py`, test `test_build_greeting_qr_returns_url_png_bytes_and_stats`: call `components.build_greeting_qr("A", "B", "Hi", "general")`; assert `isinstance(url, str) and url`, `png_bytes.startswith(b"\x89PNG\r\n\x1a\n")`, and `set(stats) >= {"byte_size", "recommended_qr_version", "fits_in_qr"}`.
- [ ] `streamlit/tests/test_components_qr.py`, test `test_render_qr_generation_flow_delegates_to_build_greeting_qr`: use `inspect.getsource(components.render_qr_generation_flow)` and assert `"build_greeting_qr("` is present.
- [ ] No teardown needed: the first test is in-process and writes no files; the second inspects source only.

**Verify:**
```bash
python -m pytest streamlit/tests/test_components_qr.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Phase 3: Four-step card-writing flow
<!-- phase: 3 -->
<!-- targets: streamlit/tabs/demo_tab.py, streamlit/translations.json, streamlit/tests/test_guided_greeting.py, streamlit/tests/test_guided_funnel.py -->
<!-- frozen: streamlit/tests/test_navigation.py, streamlit/tests/test_app_navigation.py, streamlit/tests/test_theme_config.py, streamlit/tests/test_stationery.py, streamlit/tests/test_components_qr.py, streamlit/app.py, streamlit/utils/stationery.py, streamlit/tabs/components.py -->

**Goal:** The first tab auto-starts the greeting path, shows the four named steps with the card preview, auto-generates the Send stamp, and keeps the funnel entry/return path working.

**Changes:**
- `streamlit/tabs/demo_tab.py`:
  - Add imports: `import datetime`, `from tabs.components import build_greeting_qr`, `from utils.stationery import card_html, stamp_html, stepper_html`, and keep `from i18n import get_text as _`.
  - Add module constants `STEP_KEYS = ("occasion", "look", "words", "send")` and `MAX_MESSAGE_LENGTH = 300`.
  - Add helpers: `_step_labels() -> list[str]` returning `[_(f"guided.steps.{key}") for key in STEP_KEYS]`; `_current_theme() -> str` returning `st.session_state.get("guided_theme", "general")`; `_theme_name(theme: str) -> str` mapping `burn_after_read` to `components.themes.burn` and all others to `components.themes.<theme>`, then calling `_`; `_emoji_for_theme(theme: str) -> str` returning `THEME_ICONS.get(theme, "")`; `_message_text() -> str`, `_from_text() -> str`, `_to_text() -> str` reading the existing `guided_g_*_input` session keys.
  - Add `_reset_guided_state() -> None`: delete every session-state key whose name starts with `"guided_"`, then set `guided_path = "greeting"`, `guided_step = 0`, and `guided_generated = False`.
  - `render() -> None`: call `init_demo_state()`; if `"guided_path"` is absent, set `guided_path="greeting"`, `guided_step=0`, `guided_generated=False`. Render the title `_("guided.greeting.title")` and subtitle `_("guided.greeting.subtitle")`. If `guided_path == "funnel"`, render a tertiary `st.button(_("guided.buttons.choose_greeting"), key="guided_choose_greeting_btn", type="tertiary")` that calls `_reset_guided_state()` and `st.rerun()`, then call `_render_funnel_path()` and return. Otherwise render the greeting flow in `render()` or a new private `_render_greeting_flow()`.
  - Greeting flow: render `st.markdown(stepper_html(_step_labels(), st.session_state.guided_step), unsafe_allow_html=True)`; dispatch `guided_step` 0→`render_step_1_theme()`, 1→`render_step_2_preview()`, 2→`render_step_3_generate()`, 3→`render_step_4_result()`. Do not call `st.progress` and do not render any caption containing `"Step n of 4"`.
  - Navigation: render `cols = st.columns([1, 1])`; if `guided_step > 0`, put `st.button(_("guided.buttons.back"), key="guided_back_btn")` in `cols[0]` and on click decrement `guided_step` and `st.rerun()`; if `guided_step < 3`, put `st.button(_("guided.buttons.next_step", step=_step_labels()[st.session_state.guided_step + 1]), key="guided_next_btn", type="primary")` in `cols[1]` and on click increment `guided_step` and `st.rerun()`. After the row, render `st.button(_("guided.buttons.start_over"), key="guided_start_over_btn", type="tertiary")` that calls `_reset_guided_state()` and `st.rerun()`.
  - In the greeting flow, render `st.button(_("guided.buttons.choose_funnel"), key="guided_choose_funnel_btn", type="tertiary")` that sets `guided_path="funnel"`, `guided_step=0`, `guided_generated=False`, and `st.rerun()`.
  - `display_theme_buttons(current_theme: str) -> None`: loop over `THEME_ICONS` excluding `"general"` in chunks of five using `st.columns(5)`; in each column render `st.button(f"{_emoji_for_theme(theme)} {_theme_name(theme)}", key=f"guided_theme_{theme}", type="primary" if theme == current_theme else "secondary")`; on click set `st.session_state.guided_theme = theme` and `st.rerun()`.
  - `render_step_1_theme()`: render the Occasion title and `display_theme_buttons(_current_theme())`.
  - `render_step_2_preview()`: use `left, right = st.columns([1, 1])`; left renders the existing background selectbox with `key="guided_g_background_select"` and its existing preview logic; right renders `st.markdown(card_html(_from_text(), _to_text(), _message_text(), _emoji_for_theme(_current_theme())), unsafe_allow_html=True)`.
  - `render_step_3_generate()`: use `left, right = st.columns([1, 1])`; left keeps the existing form widgets with keys `guided_g_from_input`, `guided_g_to_input`, and `guided_g_message_input`, keeps the existing HTML stripping/warning logic, and renders `st.caption(_("guided.words.counter", count=len(_message_text())))`; right renders `st.markdown(card_html(_from_text(), _to_text(), _message_text(), _emoji_for_theme(_current_theme())), unsafe_allow_html=True)`. Do not wrap the message in quotes in the preview.
  - `render_step_4_result()`: compute `signature = (_from_text(), _to_text(), _message_text(), _current_theme(), st.session_state.get("guided_g_background_select", ""))`. If `st.session_state.get("guided_qr_signature") != signature`, call `url, png_bytes, stats = build_greeting_qr(_from_text(), _to_text(), _message_text(), _current_theme(), background=st.session_state.get("guided_g_background_select", ""), visible_message=_message_text(), all_sides=False)`, store `guided_qr_url`, `guided_qr_png`, `guided_qr_stats`, and `guided_qr_signature`, and set `guided_generated = True`. Use `left, right = st.columns([1, 1])`; left renders `st.markdown(stamp_html(st.session_state.guided_qr_png, _to_text(), _emoji_for_theme(_current_theme()), datetime.date.today().strftime("%b %d, %Y")), unsafe_allow_html=True)`; right keeps the existing `display_greeting_letter(...)` call and arguments unchanged. Below, render `st.code(st.session_state.guided_qr_url)`, `st.caption(_("guided.send.tip"))`, a primary `st.download_button(_("guided.send.download"), data=st.session_state.guided_qr_png, file_name="greeting-qr.png", mime="image/png", key="guided_download_btn")` that calls the existing `log_download()` in the same way as the current download button, and the existing donation link. Remove `guided_generate_btn` entirely.
- `streamlit/translations.json`: update `app.tabs.demo` to `"✉️ Write a card"` for `en` and `"✉️ 写贺卡"` for `zh`. Add or preserve these keys with non-empty `en` and `zh` values, keeping all existing keys unchanged: `guided.greeting.title`, `guided.greeting.subtitle`, `guided.steps.occasion`, `guided.steps.look`, `guided.steps.words`, `guided.steps.send`, `guided.buttons.back`, `guided.buttons.next_step`, `guided.buttons.start_over`, `guided.buttons.choose_funnel`, `guided.buttons.choose_greeting`, `guided.words.counter`, `guided.send.tip`, `guided.send.download`, `guided.look.background`, `guided.words.from`, `guided.words.to`, `guided.words.message`, `guided.occasion.title`, `guided.look.title`, `guided.words.title`, `guided.send.title`. For `en`, `guided.buttons.next_step` is `"Next: {step}"`, `guided.words.counter` is `"{count} of 300 characters. Shorter messages make a code that is easier to scan."`, and `guided.send.tip` is `"Test it with your phone camera before you send it"`. No new button label contains `"→"`.
- `streamlit/tests/test_guided_greeting.py`: update `_open_greeting()` to run `_app()` and `_run(at)` without clicking a chooser; assert `guided_path == "greeting"`. Delete chooser tests `test_chooser_shows_guided_greeting_and_enabled_funnel` and `test_choosing_greeting_opens_theme_step_with_progress`; replace them with auto-start and stepper tests. Update `_open_message_step()` and `_open_generate_step()` to advance with `guided_next_btn`.
- `streamlit/tests/test_guided_funnel.py`: update `_open_funnel()` to start from the auto-started greeting path, click `guided_choose_funnel_btn`, and assert `guided_path == "funnel"`, `guided_step == 0`, `guided_generated is False`, and `guided_choose_greeting_btn` is present. Keep the existing funnel content/validation tests using this helper.

**Definition of done:**
- [ ] `streamlit/tests/test_guided_greeting.py`, test `test_get_started_labels_and_tab_key`: load `streamlit/translations.json`; assert `translations["en"]["app.tabs.demo"] == "✉️ Write a card"`, `translations["zh"]["app.tabs.demo"] == "✉️ 写贺卡"`, and remove the old `tab_keys = [...]` source assertion.
- [ ] `streamlit/tests/test_guided_greeting.py`, test `test_render_auto_starts_greeting_without_chooser`: with no `guided_path`, run `_app()`/`_run(at)`; assert `at.session_state["guided_path"] == "greeting"`, `at.session_state["guided_step"] == 0`, `guided_choose_greeting_btn` absent, and `guided_choose_funnel_btn` present.
- [ ] `streamlit/tests/test_guided_greeting.py`, test `test_stepper_replaces_progress_and_caption`: run the first step; assert no progress widget, no caption containing `"Step 1 of 4"`, and at least one rendered markdown contains `"qg-steps"`.
- [ ] `streamlit/tests/test_guided_greeting.py`, test `test_occasion_tiles_are_five_per_row_and_selected_is_primary`: for every non-general `THEME_ICONS` theme assert `guided_theme_<theme>` exists with its emoji and translated `components.themes.*` name; assert the current theme button type is `"primary"` and others are `"secondary"`; assert `demo_tab.py` contains `st.columns(5)` in the theme-tile renderer.
- [ ] `streamlit/tests/test_guided_greeting.py`, test `test_look_has_background_and_card_preview_beside`: open step 1; assert `guided_g_background_select` exists and a rendered markdown contains `"qg-card"`.
- [ ] `streamlit/tests/test_guided_greeting.py`, test `test_words_counter_and_unquoted_preview`: open step 2, set `guided_g_message_input` to `"Hello world"`; assert the caption is exactly `"11 of 300 characters. Shorter messages make a code that is easier to scan."`, the preview markdown contains `"Hello world"`, and it does not contain `'"Hello world"'`.
- [ ] `streamlit/tests/test_guided_greeting.py`, test `test_send_auto_generates_stamp_download_and_letter`: monkeypatch `tabs.demo_tab.build_greeting_qr` to return `("https://example.test/g", b"\x89PNG\r\n\x1a\n", {"byte_size": 1, "recommended_qr_version": 1, "fits_in_qr": True})` and monkeypatch `tabs.demo_tab.display_greeting_letter` and `tabs.demo_tab.log_download`; open step 3; assert `guided_generate_btn` absent, `build_greeting_qr` called once with the stored fields, a markdown contains `"qg-stamp"`, `guided_download_btn` is primary, `at.code` contains the URL, the tip and donation link are present, and `display_greeting_letter` was called. Click the download button and assert `log_download` was called.
- [ ] `streamlit/tests/test_guided_greeting.py`, test `test_start_over_clears_only_guided_keys`: set an unrelated session key, click `guided_start_over_btn`; assert all `guided_*` keys are gone, `guided_path == "greeting"`, `guided_step == 0`, and the unrelated key remains.
- [ ] `streamlit/tests/test_guided_greeting.py`, test `test_funnel_button_switches_and_returns`: from the greeting path click `guided_choose_funnel_btn`; assert `guided_path == "funnel"`, `guided_step == 0`, `guided_generated is False`, and `guided_choose_greeting_btn` is present; click it and assert `guided_path == "greeting"` again.
- [ ] `streamlit/tests/test_guided_greeting.py`, test `test_translations_cover_new_flow_keys`: load `translations.json`; for every new key above assert both `en` and `zh` are non-empty; assert every new button label lacks `"→"`; assert existing keys are not removed.
- [ ] `streamlit/tests/test_guided_greeting.py`, test `test_preview_escapes_from_and_to_names`: set `guided_g_from_input` and `guided_g_to_input` to values containing `<script>`; assert the preview markdown contains the escaped text and not raw `"<script>"`.
- [ ] `streamlit/tests/test_guided_funnel.py`, test `test_funnel_path_opens_from_greeting_and_returns`: run from no `guided_path`, click `guided_choose_funnel_btn`; assert the funnel state and button described above; click `guided_choose_greeting_btn` and assert the greeting path returns.
- [ ] Existing funnel content tests continue to pass through the updated `_open_funnel()` helper; no network, no files written, no `app.py` run.

**Verify:**
```bash
python -m pytest streamlit/tests/test_guided_greeting.py streamlit/tests/test_guided_funnel.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Phase 4: Query cleanup and fixed colour allow-list
<!-- phase: 4 -->
<!-- targets: streamlit/app.py, streamlit/tests/test_app_navigation.py, streamlit/tests/test_theme_config.py -->
<!-- frozen: streamlit/tests/test_guided_greeting.py, streamlit/tests/test_guided_funnel.py, streamlit/tests/test_stationery.py, streamlit/tests/test_components_qr.py, streamlit/tests/test_navigation.py, streamlit/tabs/demo_tab.py, streamlit/tabs/components.py, streamlit/utils/stationery.py, streamlit/translations.json -->

**Goal:** `_remember_tab` removes stale `_tab`, and the screen colour test uses a fixed in-test allow-list instead of `git show`.

**Changes:**
- `streamlit/app.py`: in `_remember_tab`, after `st.query_params["tab"] = active_key`, add:
  - `if "_tab" in st.query_params:`
  - `    del st.query_params["_tab"]`
  Keep the function signature and all existing tab-state updates unchanged.
- `streamlit/tests/test_app_navigation.py`: add `test_remember_tab_deletes_stale_tab_query_parameter`; read `_source()`, slice from `source.index("def _remember_tab")` to `source.index("def main")`, and assert `'del st.query_params["_tab"]'` is in that function body.
- `streamlit/tests/test_theme_config.py`: remove `import subprocess` and the `APPROVED_TAG` constant. Change `_colour_literals(text)` to return uppercase values: `{value.upper() for value in re.findall(r"#[0-9A-Fa-f]{3,8}\b|rgba?\([^)]*\)", text)}`. Define a fixed `ALLOWED_COLOUR_LITERALS = {"#F6F7F9", "#FFFFFF", "#1D2B4F", "#C7303C", "#2F5DA8", "#2C6A55", "#D3D9E3", "#5D6A88", "#E9EDF3"}` in the test. Rewrite `test_screens_add_no_new_inline_colour_values` to loop over `[APP] + sorted((ROOT / "streamlit/tabs").glob("*.py"))`, compute current literals, and assert `_colour_literals(current) <= ALLOWED_COLOUR_LITERALS`, with the relative path in the assertion message. No `git show` call remains.

**Definition of done:**
- [ ] `streamlit/tests/test_app_navigation.py`, test `test_remember_tab_deletes_stale_tab_query_parameter`: source slice contains `'del st.query_params["_tab"]'` and `"_tab"`.
- [ ] `streamlit/tests/test_theme_config.py`, test `test_screens_add_no_new_inline_colour_values`: runs against the fixed `ALLOWED_COLOUR_LITERALS` constant, does not import `subprocess`, and does not call `git show`.
- [ ] Existing `test_theme_config.py` palette, CSS, font, and source tests still pass.
- [ ] No teardown needed: these are source/config tests; no app run, no network, no files written.

**Verify:**
```bash
python -m pytest streamlit/tests/test_app_navigation.py streamlit/tests/test_theme_config.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Risks
- Stationery escaping or quote handling is wrong; Phase 1’s `test_stationery.py` catches raw `<script>`, missing `Dear`, wrong step classes, and postmark/image ordering.
- Extracting `build_greeting_qr` changes the QR construction arguments or return shape; Phase 2’s direct builder test and delegation source test catch it, and the existing create flow tests still exercise the UI path.
- AppTest lookups for buttons, captions, and columns are brittle; Phase 3 updates the existing helpers and pins the required labels, keys, and state transitions.
- A missing or renamed translation key breaks the new flow; Phase 3’s translation test fails on missing `en`/`zh` entries, but it does not prove runtime formatting beyond the `{step}` and `{count}` kwargs.
- The fixed colour allow-list may omit a legacy literal in an out-of-scope screen; Phase 4’s `test_screens_add_no_new_inline_colour_values` fails immediately and names the file.
- `st.query_params` deletion syntax could drift from Streamlit 1.68; Phase 4 pins the source contract, but the app is not run by tests because importing `app.py` starts the keepalive daemon.

## Open questions
- The exact legacy inline colour literals in out-of-scope screens were not supplied. Phase 4 assumes `ALLOWED_COLOUR_LITERALS` is the eight `config.PALETTE` values plus `#E9EDF3`; if the approved tree still contains other literals in `streamlit/app.py` or `streamlit/tabs/*.py`, add those exact uppercase literals to the constant before running Phase 4. This is a test-data assumption only and does not change behaviour.
- The import path and argument list of `display_greeting_letter` are not shown in the facts. Phase 3 deliberately keeps the existing call and arguments already present in `demo_tab.py` and only moves it into the right-hand Send column.

## Hand back
When every phase is built and its Verify block passes:
1. Create `sdlc/features/007-airmail-redesign-piece-2-write-a/build-log.md` with one section per phase, in order. Head each
   one `## Phase <n>: <title>`, then list the files changed, the Verify command
   you ran and its result, and any deviation from this plan (or "none").
2. Commit it and push it to `feature/007-airmail-redesign-piece-2-write-a`.

Commit only this plan's targets and `build-log.md`. Leave every other file alone,
including other features' documents under `sdlc/features/`, even for formatting;
verification fails on any file outside the targets.

The pipeline waits for this file. Once it has a section for every phase, it
verifies the whole branch and opens the pull request.

