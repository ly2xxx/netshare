<!-- sdlc stage=plan model=deepseek-v4.1-flash:cloud from=intent.md,spec.md,docs/airmail-redesign.md#rules-for-every-piece,docs/airmail-redesign.md#facts-the-plan-must-not-guess,docs/airmail-redesign.md#done,docs/airmail-redesign.md#piece-2@143caee -->
## Approach
Extract the stationery HTML helpers and the shared greeting QR builder first, then replace the first-tab chooser with an auto-started stepper/navigation shell, then restyle Occasion/Look/Words, and finally make Send generate automatically and present the stamp. Each phase keeps the app importable and updates only the tests that prove that phase.

## Coverage

| Done when (intent.md) | Spec behaviours | Phase |
| :-- | :-- | :-- |
| The first tab label is `"✉️ Write a card"` / `"✉️ 写贺卡"`; no `guided_path` starts greeting with no chooser; tertiary `guided_choose_funnel_btn` starts funnel and `guided_choose_greeting_btn` returns; stepper replaces `st.progress` and the "Step n of 4" caption, with Back left, primary `"Next: <step>"` right, Start over tertiary below. | 1–14, 38 | 2 |
| Occasion shows emoji plus translated-name theme tiles five per row and selected primary; Look shows background selectbox/preview with card preview beside; Words shows form left, `card_html` preview right, and the exact counter. | 15–21 | 3 |
| Send generates on arrival without `guided_generate_btn` and shows `stamp_html`, primary `guided_download_btn` calling `log_download`, link in `st.code`, the exact phone-camera tip, donation link, and `display_greeting_letter` beside. | 23–26, 32 | 4 |
| `streamlit/utils/stationery.py` provides pure Streamlit-free `stepper_html`, `card_html`, `stamp_html` escaping with `escape_text`; `components.build_greeting_qr` is moved out and called by `render_qr_generation_flow`; all airmail rules, translations, existing keys and plain labels hold. | 22, 27–38 | 1, 2, 3, 4 |
| `_remember_tab` deletes stale `_tab`; `test_screens_add_no_new_inline_colour_values` uses a fixed allow-list; `test_stationery.py` covers structure/escaping/classes and guided greeting/funnel tests cover auto-start, stepper, unquoted preview and auto Send; tests use pure helpers/AppTest, never `app.py`, no network/files. | 29–30, 34, 39–40 | 1, 2, 3, 4 |
| The existing tests still pass. | 40 | 1–4 |

## Phase 1: Pure stationery helpers and shared greeting QR builder
<!-- phase: 1 -->
<!-- targets: streamlit/utils/stationery.py, streamlit/tests/test_stationery.py, streamlit/tabs/components.py, streamlit/tests/test_greeting_qr_builder.py -->
<!-- frozen: streamlit/tests/test_guided_greeting.py, streamlit/tests/test_guided_funnel.py, streamlit/tests/test_theme_config.py, streamlit/tests/test_app_navigation.py -->

**Goal:** New pure HTML helpers return the exact stationery markup, and `render_qr_generation_flow` gets its URL/PNG/stats through `build_greeting_qr`.

**Changes:**
- `streamlit/utils/stationery.py`: new file. It must import only `base64`, `typing.Sequence`, and `from utils.safe_html import escape_text`; it must not import `streamlit`.
  - `def stepper_html(labels: Sequence[str], current: int) -> str`: return one `<ol class="qg-steps">...</ol>`. For each index `i`, set class `done` when `i < current`, `now` when `i == current`, else `""`; the number text is `✓` for done, otherwise `str(i + 1)`; wrap the number in `<span class="n">...</span>` and put the escaped label outside the span.
  - `def card_html(from_name: str, to_name: str, message: str, emoji: str) -> str`: return `<div class="qg-card"><div class="qg-card-inner">...` with `.emblem` containing escaped `emoji`, `.to` containing `Dear ` + escaped `to_name` + `,`, `.msg` containing escaped `message`, and `.from` containing `— ` + escaped `from_name`. Empty inputs stay empty strings; never render `None`.
  - `def stamp_html(png_bytes: bytes, to_name: str, emoji: str, date_text: str) -> str`: base64-encode `png_bytes` with `base64.b64encode(...).decode("ascii")`. Return `.qg-stampwrap` containing `.qg-stamp > .qg-stamp-inner` with `<img src="data:image/png;base64,{b64}" alt="QR code for {escaped_to}">`, then `.val` containing escaped `emoji` + `" For "` + escaped `to_name`. Put `.qg-postmark` as a sibling of `.qg-stamp` inside `.qg-stampwrap`, containing escaped `date_text` + `" QR Greeting"`.
- `streamlit/tabs/components.py`: add `def build_greeting_qr(from_name: str, to_name: str, message: str, theme: str, background: str = "", visible_message: str = "", all_sides: bool = False) -> tuple[str, bytes, dict]:`. Move the existing inline greeting construction from `render_qr_generation_flow` into it: `create_holiday_greeting(...)`, `encode_greeting_to_url(greeting)`, `get_greeting_stats(url)`, and `qr.generator.generate_qr_code(url, theme=theme, visible_message=visible_message, all_sides=all_sides, module_color=..., position_ring_color=...)` using the same `config.THEME_COLORS` expressions already in `render_qr_generation_flow`. Convert the returned image to PNG bytes with the same existing conversion/download shape already used by `render_qr_generation_flow`; return `(url, png_bytes, stats)`. Replace the inline construction inside `render_qr_generation_flow` with `url, png_bytes, stats = build_greeting_qr(...)`, keeping its signature and downstream rendering unchanged.
- `streamlit/tests/test_stationery.py`: new tests named `test_stepper_html_marks_done_now_and_future_steps`, `test_stepper_html_escapes_labels`, `test_card_html_structure_empty_values_and_escaping`, `test_stamp_html_embeds_base64_alt_and_postmark_outside_img`.
- `streamlit/tests/test_greeting_qr_builder.py`: new tests named `test_build_greeting_qr_returns_url_png_and_stats` and `test_render_qr_generation_flow_calls_build_greeting_qr`.

**Definition of done:**
- [ ] `streamlit/tests/test_stationery.py::test_stepper_html_marks_done_now_and_future_steps`: `stepper_html(["Occasion", "Look", "Words", "Send"], 2)` contains `<ol class="qg-steps">`, two `class="done"` items with `✓`, one `class="now"` item with `3`, and a later empty-class item with `4`; labels are outside `.n`.
- [ ] `streamlit/tests/test_stationery.py::test_stepper_html_escapes_labels`: a label `<script>` appears as `&lt;script&gt;` and no raw `<script>` remains.
- [ ] `streamlit/tests/test_stationery.py::test_card_html_structure_empty_values_and_escaping`: `card_html("<b>From</b>", "<i>To</i>", "<script>x</script>", "<em>❄️</em>")` contains escaped `Dear &lt;i&gt;To&lt;/i&gt;,`, escaped `— &lt;b&gt;From&lt;/b&gt;`, and no raw `<script>`; `card_html("", "", "", "")` contains `Dear ,`, `— `, and no `None`.
- [ ] `streamlit/tests/test_stationery.py::test_stamp_html_embeds_base64_alt_and_postmark_outside_img`: tiny PNG bytes produce `data:image/png;base64,`, `alt="QR code for &lt;b&gt;Bob&lt;/b&gt;"`, escaped date text in `.qg-postmark`, and `.qg-postmark` occurs after the closing `</img>`/`<img ...>` element.
- [ ] `streamlit/tests/test_greeting_qr_builder.py::test_build_greeting_qr_returns_url_png_and_stats`: real `components.build_greeting_qr("A", "B", "Hello", "general")` returns a non-empty `str`, PNG bytes beginning `b"\x89PNG\r\n\x1a\n"`, and a `dict` with keys exactly `{"byte_size", "recommended_qr_version", "fits_in_qr"}`.
- [ ] `streamlit/tests/test_greeting_qr_builder.py::test_render_qr_generation_flow_calls_build_greeting_qr`: `inspect.getsource(components.render_qr_generation_flow)` contains `build_greeting_qr(` and no longer contains the inline `create_holiday_greeting(` construction.

**Verify:**
```bash
python -m pytest streamlit/tests/test_stationery.py streamlit/tests/test_greeting_qr_builder.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Phase 2: First-tab flow shell, stepper, funnel entry and stale `_tab`
<!-- phase: 2 -->
<!-- targets: streamlit/app.py, streamlit/translations.json, streamlit/tabs/demo_tab.py, streamlit/tests/test_guided_greeting.py, streamlit/tests/test_guided_funnel.py, streamlit/tests/test_app_navigation.py, streamlit/tests/test_theme_config.py -->
<!-- frozen: streamlit/tests/test_stationery.py, streamlit/tests/test_navigation.py -->

**Goal:** The first tab auto-starts the greeting flow, shows the stepper and Back/Next/Start over row, keeps the tertiary funnel entry/return, and removes stale `_tab`.

**Changes:**
- `streamlit/translations.json`: preserve all existing keys. Change `app.tabs.demo` to `"✉️ Write a card"` for `en` and `"✉️ 写贺卡"` for `zh`. Add these keys in both languages: `guided.flow.subtitle` (`"Choose an occasion, make it yours, write a few words, then send it."` / `"选择场合，挑好样式，写下祝福，然后发送。"`), `guided.flow.steps.occasion` (`"Occasion"` / `"场合"`), `guided.flow.steps.look` (`"Look"` / `"样式"`), `guided.flow.steps.words` (`"Words"` / `"文字"`), `guided.flow.steps.send` (`"Send"` / `"发送"`), `guided.flow.next` (`"Next: {step}"` / `"下一步：{step}"`), `guided.flow.back` (`"Back"` / `"返回"`), `guided.flow.start_over` (`"Start over"` / `"重新开始"`), `guided.flow.funnel_entry` (`"Making a marketing QR? Use the guided funnel"` / `"要做营销二维码？使用引导漏斗"`), `guided.flow.back_to_greeting` (`"Back to writing a card"` / `"返回写贺卡"`). Do not put `"→"` in any new button label.
- `streamlit/app.py`: in `_remember_tab()`, after setting `st.session_state.main_tab_key` and `st.query_params["tab"]`, add `if "_tab" in st.query_params: del st.query_params["_tab"]`. Keep the function signature.
- `streamlit/tabs/demo_tab.py`: delete the dead old-demo functions from `init_demo_state` through `render_step_4_result`. Keep `_render_funnel_path() -> None` and `render() -> None`. Import `st`, `_` from `i18n`, `guided_greeting`, `stepper_html` from `utils.stationery`, and `go_back`, `go_next`, `reset_guided` from `utils.wizard`.
  - Add `def _step_labels() -> list[str]` returning translated labels in `guided_greeting.GREETING_STEPS` order using the new `guided.flow.steps.*` keys.
  - Add `def _start_greeting() -> None` setting `guided_path="greeting"`, `guided_step=0`, `guided_generated=False`.
  - Add `def _start_funnel() -> None` setting `guided_path="funnel"`, `guided_step=0`, `guided_generated=False`.
  - Add `def _can_go_next() -> bool` returning `False` only on `guided_step == 2` unless `guided_g_from`, `guided_g_to`, and `guided_g_message` are all non-empty; otherwise `True`.
  - Add `def _render_navigation(step: int) -> None`: use `back_col, next_col = st.columns([1, 1])`; if `step > 0`, render `st.button(_("guided.flow.back"), key="guided_back_btn", on_click=go_back)` in `back_col`; if `step < len(guided_greeting.GREETING_STEPS) - 1`, render `st.button(_("guided.flow.next", step=_step_labels()[step + 1]), key="guided_next_btn", type="primary", on_click=go_next, disabled=not _can_go_next())` in `next_col`; always render `st.button(_("guided.flow.start_over"), key="guided_start_over_btn", type="tertiary", on_click=reset_guided)` below the columns.
  - Replace `render()` body after the existing title header: call `st.caption(_("guided.flow.subtitle"))`; if `not st.session_state.get("guided_path")`, call `_start_greeting()`; if path is `"funnel"`, call `_render_funnel_path()`, render `st.button(_("guided.flow.back_to_greeting"), key="guided_choose_greeting_btn", type="tertiary", on_click=_start_greeting)`, and return; otherwise render `st.markdown(stepper_html(_step_labels(), step), unsafe_allow_html=True)`, then `guided_greeting.render_step(step)`, then `_render_navigation(step)`, then `st.button(_("guided.flow.funnel_entry"), key="guided_choose_funnel_btn", type="tertiary", on_click=_start_funnel)`.
- `streamlit/tests/test_guided_greeting.py`: update `_open_greeting` to run the app without clicking a chooser. Replace chooser/progress tests with `test_first_tab_auto_starts_greeting_without_chooser`, `test_stepper_replaces_progress_and_step_caption`, `test_navigation_back_next_start_over_and_next_label`, and `test_funnel_entry_and_return_preserve_guided_keys`. Update `test_get_started_labels_and_tab_key` for the new `app.tabs.demo` label and remove any obsolete `tab_keys = [...]` source assertion.
- `streamlit/tests/test_guided_funnel.py`: update `_open_funnel(at)` to run the first tab, then click `guided_choose_funnel_btn`; keep the rest of the funnel assertions and add an assertion that `guided_choose_greeting_btn` exists on the funnel path.
- `streamlit/tests/test_app_navigation.py`: add `test_remember_tab_deletes_stale_tracked_tab` asserting the source contains `del st.query_params["_tab"]`.
- `streamlit/tests/test_theme_config.py`: remove `APPROVED_TAG` and the `git show`/`subprocess` comparison. Add a module-level `ALLOWED_COLOUR_LITERALS = frozenset({...})` containing exactly the colour literals already present in `streamlit/app.py` and `streamlit/tabs/*.py` at the approved code state; add a `SCREEN_FILES` list of `APP` plus sorted `streamlit/tabs/*.py`; assert for each file that `set(_colour_literals(source)) <= ALLOWED_COLOUR_LITERALS`.

**Definition of done:**
- [ ] `streamlit/tests/test_guided_greeting.py::test_get_started_labels_and_tab_key`: `en` label is `"✉️ Write a card"`, `zh` label is `"✉️ 写贺卡"`.
- [ ] `streamlit/tests/test_guided_greeting.py::test_first_tab_auto_starts_greeting_without_chooser`: `guided_path == "greeting"`, `guided_step == 0`, `guided_choose_greeting_btn` is absent, `guided_choose_funnel_btn` is present.
- [ ] `streamlit/tests/test_guided_greeting.py::test_stepper_replaces_progress_and_step_caption`: no `progress` widget exists and no caption contains `"Step n of 4"`; the page contains `qg-steps`.
- [ ] `streamlit/tests/test_guided_greeting.py::test_navigation_back_next_start_over_and_next_label`: on step 0, no `guided_back_btn`, `guided_next_btn` label is exactly `"Next: Look"` and primary, and `guided_start_over_btn` is tertiary below; on step 1, `guided_back_btn` is present.
- [ ] `streamlit/tests/test_guided_greeting.py::test_funnel_entry_and_return_preserve_guided_keys`: clicking `guided_choose_funnel_btn` sets `guided_path == "funnel"`, `guided_step == 0`, `guided_generated is False`, shows `guided_choose_greeting_btn`; clicking it sets `guided_path == "greeting"` and unrelated session keys remain.
- [ ] `streamlit/tests/test_guided_funnel.py`: all existing funnel tests still pass through the new `_open_funnel` helper.
- [ ] `streamlit/tests/test_app_navigation.py::test_remember_tab_deletes_stale_tracked_tab`: source contains the stale `_tab` deletion.
- [ ] `streamlit/tests/test_theme_config.py::test_screens_add_no_new_inline_colour_values`: it uses the fixed in-test allow-list and does not call `git show` or `subprocess`.

**Verify:**
```bash
python -m pytest streamlit/tests/test_guided_greeting.py streamlit/tests/test_guided_funnel.py streamlit/tests/test_app_navigation.py streamlit/tests/test_theme_config.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Phase 3: Occasion tiles, Look preview, Words form and counter
<!-- phase: 3 -->
<!-- targets: streamlit/tabs/guided_greeting.py, streamlit/tests/test_guided_greeting.py -->
<!-- frozen: streamlit/tests/test_stationery.py, streamlit/tests/test_guided_funnel.py, streamlit/tests/test_app_navigation.py, streamlit/tests/test_theme_config.py -->

**Goal:** Occasion renders translated theme tiles five per row, Look and Words render the card preview beside their controls, and Words shows the exact counter and unquoted message.

**Changes:**
- `streamlit/tabs/guided_greeting.py`: import `THEME_ICONS` from `config`, `card_html` from `utils.stationery`, and keep the existing `get_text as _` import. Keep `_init_fields`, `_set_theme`, `_strip_message_html`, `_mark_generated`, and all stored keys unchanged.
  - Replace `_render_theme_step() -> None`: read `current = st.session_state.get("guided_g_theme", "general")`; build `themes = [(theme, emoji) for theme, emoji in THEME_ICONS.items() if theme != "general"]`; for each chunk of five themes create `cols = st.columns(5)`; in each column render `st.button(f"{emoji} {_(key)}", key=f"guided_theme_{theme}", type="primary" if theme == current else "secondary", on_click=_set_theme, args=(theme,))`, where `key` is `"components.themes.burn"` for `burn_after_read` and otherwise `f"components.themes.{theme}"`.
  - Replace `_render_greeting_card_preview(from_name: str, to_name: str, message: str, theme: str) -> None`: compute `emoji = THEME_ICONS.get(theme, "✉️")` and call `st.markdown(card_html(from_name, to_name, message, emoji), unsafe_allow_html=True)`.
  - Update `_render_background_step() -> None`: use `form_col, preview_col = st.columns([1, 1])`; keep the existing background selectbox with key `guided_g_background_select`, its translated no-background option, its option source, and its existing preview in `form_col`; call `_render_greeting_card_preview(st.session_state.get("guided_g_from", ""), st.session_state.get("guided_g_to", ""), st.session_state.get("guided_g_message", ""), st.session_state.get("guided_g_theme", "general"))` in `preview_col`.
  - Update `_render_message_step() -> None`: use `form_col, preview_col = st.columns([1, 1])`; keep the existing text inputs/text area and the existing `guided_g_*_input` keys in `form_col`; after the message widget, `count = len(st.session_state.get("guided_g_message", "") or "")` and render `st.caption(_("guided.flow.counter", count=count))`; call `_render_greeting_card_preview(...)` with the stored `guided_g_from`, `guided_g_to`, `guided_g_message`, and `guided_g_theme` in `preview_col`.
- `streamlit/tests/test_guided_greeting.py`: update `test_theme_buttons_exclude_general_and_selected_is_primary` to assert all non-general `THEME_ICONS` themes exist, selected is primary, general is absent, and `inspect.getsource(guided_greeting._render_theme_step)` contains `st.columns(5)`. Update `test_background_options_and_preview` to assert the selectbox and card preview are both present. Update `test_message_step_widgets_and_live_preview`, `test_message_widget_values_write_back`, and `_preview_text` to assert `Hello world` appears without surrounding quotes and the exact counter `"11 of 300 characters. Shorter messages make a code that is easier to scan."`.

**Definition of done:**
- [ ] `streamlit/tests/test_guided_greeting.py::test_theme_buttons_exclude_general_and_selected_is_primary`: every non-general `THEME_ICONS` theme has `guided_theme_<theme>`, its label contains the emoji and translated name, selected theme is primary, other themes are not; source uses `st.columns(5)`.
- [ ] `streamlit/tests/test_guided_greeting.py::test_background_options_and_preview`: `guided_g_background_select` exists; the card preview contains `qg-card` and the stored names/message.
- [ ] `streamlit/tests/test_guided_greeting.py::test_message_step_widgets_and_live_preview`: the `guided_g_*_input` widgets appear; the card preview contains `Hello world` without `"`; the counter is exactly `"11 of 300 characters. Shorter messages make a code that is easier to scan."`; an empty message gives `"0 of 300 characters. Shorter messages make a code that is easier to scan."`.
- [ ] `streamlit/tests/test_guided_greeting.py::test_message_widget_values_write_back`: changing widget values still writes stored `guided_g_from`, `guided_g_to`, and `guided_g_message`.

**Verify:**
```bash
python -m pytest streamlit/tests/test_guided_greeting.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Phase 4: Send step auto-generates the stamp and download
<!-- phase: 4 -->
<!-- targets: streamlit/tabs/guided_greeting.py, streamlit/tests/test_guided_greeting.py -->
<!-- frozen: streamlit/tests/test_stationery.py, streamlit/tests/test_guided_funnel.py, streamlit/tests/test_app_navigation.py, streamlit/tests/test_theme_config.py -->

**Goal:** Arriving at Send builds the QR immediately, shows the stamp and letter, and exposes the primary download with no generate button.

**Changes:**
- `streamlit/tabs/guided_greeting.py`: import `date` from `datetime`, `stamp_html` from `utils.stationery`, and `from tabs import components` if not already imported. Keep the existing `log_download` and `display_greeting_letter` imports/call shapes already used by the current generate/download code; do not invent new arguments.
  - Replace `_render_generate_step() -> None`: read `from_name = st.session_state.get("guided_g_from", "")`, `to_name = st.session_state.get("guided_g_to", "")`, `message = st.session_state.get("guided_g_message", "")`, `theme = st.session_state.get("guided_g_theme", "general")`, `background = st.session_state.get("guided_g_background", "")`, and `visible_message = st.session_state.get("guided_g_visible", "")`. Call `url, png_bytes, stats = components.build_greeting_qr(from_name, to_name, message, theme, background=background, visible_message=visible_message, all_sides=False)`. Call `_mark_generated()`. Set `emoji = THEME_ICONS.get(theme, "✉️")` and `date_text = date.today().isoformat()`.
  - Use `stamp_col, letter_col = st.columns([1, 1])`. In `stamp_col`, render `st.markdown(stamp_html(png_bytes, to_name, emoji, date_text), unsafe_allow_html=True)`, then `st.download_button(_("guided.flow.download"), data=png_bytes, file_name="qr-greeting.png", mime="image/png", key="guided_download_btn", type="primary", on_click=log_download, args=...)` using the exact existing `log_download` import and args shape from `components.render_qr_generation_flow`/the current generate step. In `letter_col`, call the existing `display_greeting_letter(...)` with the same argument shape currently used by the generate/result flow.
  - Below the columns render `st.code(url)`, `st.caption(_("guided.flow.phone_tip"))`, and `st.link_button(_("common.buttons.buy_coffee"), "https://www.paypal.com/ncp/payment/NUQG396UTFRMG")`. Remove `guided_generate_btn` entirely.
- `streamlit/tests/test_guided_greeting.py`: update `_open_generate_step` to set the Send step with filled stored fields and run; add or update `test_send_step_auto_generates_without_generate_button_and_shows_stamp`, `test_send_download_calls_log_download`, `test_send_uses_stored_fields_and_builds_once`, and `test_send_shows_letter_link_tip_and_donation`.

**Definition of done:**
- [ ] `streamlit/tests/test_guided_greeting.py::test_send_step_auto_generates_without_generate_button_and_shows_stamp`: no `guided_generate_btn` exists; with `components.build_greeting_qr` monkeypatched to return `("https://example.test/g", b"\x89PNG\r\n\x1a\n", {"byte_size": 1, "recommended_qr_version": 1, "fits_in_qr": True})`, the page shows `qg-stamp`, `QR code for <recipient>`, `guided_download_btn`, `st.code` with the URL, the exact phone-camera tip, and the donation link.
- [ ] `streamlit/tests/test_guided_greeting.py::test_send_download_calls_log_download`: clicking `guided_download_btn` calls the monkeypatched `log_download` exactly once.
- [ ] `streamlit/tests/test_guided_greeting.py::test_send_uses_stored_fields_and_builds_once`: the fake `components.build_greeting_qr` receives the stored `from_name`, `to_name`, `message`, `theme`, `background`, and `visible_message`, and is called once for the Send render.
- [ ] `streamlit/tests/test_guided_greeting.py::test_send_shows_letter_link_tip_and_donation`: the existing `display_greeting_letter` helper is called beside the stamp, the URL is in `st.code`, the tip is exactly `"Test it with your phone camera before you send it"`, and the donation link is present.
- [ ] Full-file test run for `streamlit/tests/test_guided_greeting.py` passes after the Send changes.

**Verify:**
```bash
python -m pytest streamlit/tests/test_guided_greeting.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Risks
- The QR builder extraction could change the funnel result flow; phase 1’s builder test and phase 2’s guided-funnel tests catch this.
- The new auto-start navigation can break old chooser assumptions; phase 2 updates `_open_greeting`/`_open_funnel` and asserts no chooser on first load.
- The fixed inline-colour allow-list may miss an existing out-of-scope literal; phase 2’s `test_theme_config.py` fails immediately if the frozen set is incomplete.
- The Words preview can regress to quoted text; phase 3 pins the unquoted `Hello world` preview and exact counter.
- The Send step can regress to a generate button; phase 4 asserts `guided_generate_btn` is absent and `guided_download_btn` is present.

## Open questions
- The supplied facts do not enumerate the existing inline colour literals in out-of-scope screen files. Assumption: phase 2 freezes exactly the literals currently present in `streamlit/app.py` and `streamlit/tabs/*.py` into `ALLOWED_COLOUR_LITERALS` and adds no new values.
- The exact `log_download` and `display_greeting_letter` argument shapes are not shown in the supplied facts. Assumption: phase 4 reuses the exact imports and argument shapes already used by `components.render_qr_generation_flow` and the current generate/result path rather than inventing new arguments.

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

