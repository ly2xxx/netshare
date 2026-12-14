<!-- sdlc stage=plan model=deepseek-v4.1-flash:cloud from=intent.md,spec.md,docs/guided-get-started.md#rules-for-every-piece,docs/guided-get-started.md#facts-the-plan-must-not-guess,docs/guided-get-started.md#piece-1@7752930 -->
## Approach
Add pure wizard helpers first, then replace only the first tab’s renderer with a translated chooser and a new guided greeting renderer. The guided renderer is built one step group at a time: theme/background, then message/preview/validation, then generation/letter/start-over, with AppTest coverage proving each screen and helper tests proving all state rules.

## Coverage

| Done when (intent.md) | Spec behaviours | Phase |
| :-- | :-- | :-- |
| The first tab is labelled “🚀 Get Started” in English and “🚀 开始使用” in Chinese, keeps the `"demo"` tab key, and shows a chooser with a guided greeting option plus a disabled funnel option with its coming-soon caption. | 1–5 | Phase 2 |
| Choosing the greeting option opens the four-step flow (theme, background, message, generate) with progress, Back and Next, a missing-required-fields warning, and Start over. | 6–17, 23–25, 33–34 | Phases 2–4 |
| The message step previews the greeting, strips HTML from text with a warning, and disables Next while From, To, or Message is empty; the generate step produces one downloadable QR and shows the greeting letter preview. | 18–32 | Phases 3–4 |
| Guided state is confined to `guided_` keys, Start over clears only those keys, and helper tests cover step clamping, progress, HTML stripping, missing-field detection, and reset preserving unrelated keys. | 33–46 | Phases 1, 4 |
| All new user-facing strings are present as matching `guided.*` translation keys in English and Chinese. | 47 | Phases 2–4 |
| The existing tests still pass. | 48 | Phases 1–4 |

## Phase 1: Pure wizard helpers
<!-- phase: 1 -->
<!-- targets: streamlit/utils/wizard.py, streamlit/tests/test_wizard.py -->
<!-- frozen: streamlit/app.py, streamlit/tabs/demo_tab.py, streamlit/tabs/create_tab.py, streamlit/tabs/funnel_tab.py, streamlit/translations.json, streamlit/tests/test_baseline.py -->

**Goal:** A reviewer can run the new helper tests and see every wizard state/navigation/validation rule proven with plain dictionaries.

**Changes:**
- `streamlit/utils/wizard.py` (new): create a streamlit-free module with exactly:
  - `GREETING_STEPS = ["theme", "background", "message", "generate"]`
  - `def start_path(state: MutableMapping[str, Any], path: str) -> None` — sets `state["guided_path"] = path`, `state["guided_step"] = 0`, `state["guided_generated"] = False`.
  - `def get_step(state: Mapping[str, Any]) -> int` — returns `int(state.get("guided_step", 0))`.
  - `def go_next(state: MutableMapping[str, Any], total: int) -> None` — clamps to `0..total-1`, sets `guided_generated = False`.
  - `def go_back(state: MutableMapping[str, Any]) -> None` — clamps at 0, sets `guided_generated = False`.
  - `def reset_guided(state: MutableMapping[str, Any]) -> None` — deletes every key whose string starts with `guided_`, iterating over `list(state.keys())`.
  - `def progress_fraction(step: int, total: int) -> float` — returns `(step + 1) / total`.
  - `def strip_html(text: str) -> tuple[str, bool]` — removes `<...>` tags with `re.sub(r"<[^>]+>", "", text)` and returns `(clean_text, clean_text != text)`.
  - `def missing_greeting_fields(fields: Mapping[str, Any]) -> list[str]` — checks `"from"`, `"to"`, `"message"` in that order and appends names whose value is missing, `None`, empty, or whitespace-only.
  - Imports: `re`, `typing.Any`, `typing.Mapping`, `typing.MutableMapping`, `typing.Tuple`. Do not import `streamlit`.
- `streamlit/tests/test_wizard.py` (new): pytest tests against plain `dict` state. No fixtures beyond local dicts; no threads, servers, or files.

**Definition of done:**
- [ ] `streamlit/tests/test_wizard.py`, `test_start_path_sets_greeting_state`: proves spec 35; assert `guided_path == "greeting"`, `guided_step == 0`, `guided_generated is False`.
- [ ] `streamlit/tests/test_wizard.py`, `test_get_step_defaults_to_zero_and_returns_stored_value`: proves spec 36–37; assert default `0`, then stored `2`.
- [ ] `streamlit/tests/test_wizard.py`, `test_go_back_clamps_at_zero_and_clears_generated`: proves spec 38–39; start with `{ "guided_step": 0, "guided_generated": True }`, assert step stays `0` and generated becomes `False`; then `{ "guided_step": 2, "guided_generated": True }`, assert step becomes `1` and generated `False`.
- [ ] `streamlit/tests/test_wizard.py`, `test_go_next_clamps_at_last_step_and_clears_generated`: proves spec 40–41; `total=4`, step `3` stays `3`, step `1` becomes `2`, generated becomes `False`.
- [ ] `streamlit/tests/test_wizard.py`, `test_progress_fraction`: proves spec 42–43; assert `progress_fraction(0, 4) == 0.25` and `progress_fraction(3, 4) == 1.0`.
- [ ] `streamlit/tests/test_wizard.py`, `test_strip_html_without_tags_and_with_tags`: proves spec 44–45; assert `("plain", False)` and `("Hello world", True)` for `"<b>Hello</b> world"`.
- [ ] `streamlit/tests/test_wizard.py`, `test_missing_greeting_fields_order_and_whitespace`: proves spec 46; assert `["from", "to", "message"]` for `{"from": " ", "to": "", "message": None}` and `[]` when all are non-empty.
- [ ] `streamlit/tests/test_wizard.py`, `test_reset_guided_deletes_only_guided_keys`: proves spec 33–34 helper side; state `{"guided_path": "greeting", "guided_step": 1, "unrelated": "keep"}` becomes `{"unrelated": "keep"}`.
- [ ] No AppTest teardown needed in this phase.

**Verify:**
```bash
python -m pytest streamlit/tests/test_wizard.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Phase 2: Get Started chooser, translations, navigation, theme and background
<!-- phase: 2 -->
<!-- targets: streamlit/tabs/demo_tab.py, streamlit/tabs/guided_greeting.py, streamlit/translations.json, streamlit/tests/test_guided_greeting.py -->
<!-- frozen: streamlit/app.py, streamlit/utils/wizard.py, streamlit/tests/test_wizard.py, streamlit/tests/test_baseline.py, streamlit/tabs/create_tab.py, streamlit/tabs/funnel_tab.py, streamlit/utils/demo_data.py -->

**Goal:** The first tab shows the Get Started chooser, the greeting path opens on the theme step with progress/navigation, and theme/background selections are persisted in `guided_*` state.

**Changes:**
- `streamlit/translations.json`: change `app.tabs.demo` to `en: "🚀 Get Started"`, `zh: "🚀 开始使用"`. Add these matching keys in both `en` and `zh`:
  - `guided.header` — en `"🚀 Get Started"`, zh `"🚀 开始使用"`
  - `guided.subtitle` — en `"Choose a guided path and create a greeting in four quick steps."`, zh `"选择一个引导路径，四步快速制作问候语。"`
  - `guided.choose.title` — en `"Choose how to get started"`, zh `"选择开始方式"`
  - `guided.choose.greeting` — en `"🎁 Create a greeting"`, zh `"🎁 制作问候语"`
  - `guided.choose.funnel` — en `"📈 Marketing funnel"`, zh `"📈 营销漏斗"`
  - `guided.choose.funnel_soon` — en `"Coming soon"`, zh `"即将推出"`
  - `guided.buttons.back` — en `"Back"`, zh `"上一步"`
  - `guided.buttons.next` — en `"Next"`, zh `"下一步"`
  - `guided.buttons.start_over` — en `"Start over"`, zh `"重新开始"`
  - `guided.progress` — en `"Step {step} of {total}"`, zh `"第 {step} 步，共 {total} 步"`
  - `guided.missing_fields` — en `"Please fill in: {fields}"`, zh `"请填写：{fields}"`
  - `guided.greeting.no_background` — en `"No background"`, zh `"无背景"`
  - `guided.greeting.background_label` — en `"Background"`, zh `"背景"`
  - `guided.greeting.from` — en `"From"`, zh `"来自"`
  - `guided.greeting.to` — en `"To"`, zh `"致"`
  - `guided.greeting.message` — en `"Message"`, zh `"留言"`
  - `guided.greeting.visible_label` — en `"QR label (optional)"`, zh `"二维码标签（可选）"`
  - `guided.greeting.html_removed` — en `"HTML tags were removed from the message."`, zh `"已从留言中移除 HTML 标签。"`
  - `guided.steps.theme.title` — en `"Choose a theme"`, zh `"选择主题"`
  - `guided.steps.background.title` — en `"Choose a background"`, zh `"选择背景"`
  - `guided.steps.message.title` — en `"Write your greeting"`, zh `"编写问候语"`
  - `guided.steps.generate.title` — en `"Generate your QR"`, zh `"生成二维码"`
  - `guided.generate.summary` — en `"From {from_name} to {to_name} · Theme: {theme} · Background: {background}"`, zh `"来自 {from_name}，致 {to_name} · 主题：{theme} · 背景：{background}"`
  - `guided.generate.not_generated` — en `"Your QR code will appear here after you generate it."`, zh `"生成后二维码将显示在这里。"`
  - `guided.generate.button` — en `"Generate QR code"`, zh `"生成二维码"`
- `streamlit/tabs/demo_tab.py`: add imports `from tabs import guided_greeting` and `from utils.wizard import GREETING_STEPS, get_step, go_back, go_next, missing_greeting_fields, progress_fraction, reset_guided, start_path`. Keep existing old helper functions in the file but replace only `def render() -> None:` with:
  - `st.title(_("guided.header"))`; `st.caption(_("guided.subtitle"))`.
  - If `st.session_state.get("guided_path") != "greeting"`: `st.subheader(_("guided.choose.title"))`; two columns; greeting button `key="guided_choose_greeting_btn"`, `on_click=start_path`, `args=(st.session_state, "greeting")`; funnel button `key="guided_choose_funnel_btn"`, `disabled=True`; then `st.caption(_("guided.choose.funnel_soon"))`; return.
  - Otherwise compute `step = get_step(st.session_state)`, `total = len(GREETING_STEPS)`, render `st.progress(progress_fraction(step, total))` and `st.caption(_("guided.progress", step=step + 1, total=total))`, then call `guided_greeting.render_step(step)`.
  - After the step renders, compute `missing = []`; when `step == 2`, call `missing_greeting_fields({"from": st.session_state.get("guided_g_from", ""), "to": st.session_state.get("guided_g_to", ""), "message": st.session_state.get("guided_g_message", "")})`.
  - Render three columns: Back button `key="guided_back_btn"` only when `step > 0`, `on_click=go_back`, `args=(st.session_state,)`; Next button `key="guided_next_btn"` only when `step < total - 1`, `disabled=bool(missing)`, `on_click=go_next`, `args=(st.session_state, total)`; Start over button `key="guided_start_over_btn"`, `on_click=reset_guided`, `args=(st.session_state,)`.
- `streamlit/tabs/guided_greeting.py` (new): imports `os`, `streamlit as st`, `from config import THEME_ICONS`, `from i18n import get_text as _`, `from utils.demo_data import get_seasonal_demo`, `from utils.file_utils import get_available_gifs`, `from utils.wizard import GREETING_STEPS`. Define `APP_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))`.
  - `_init_fields() -> None`: call `demo = get_seasonal_demo()` and `st.session_state.setdefault("guided_g_theme", demo.theme)`, `setdefault("guided_g_from", demo.from_name)`, `setdefault("guided_g_to", demo.to_name)`, `setdefault("guided_g_message", demo.message)`, `setdefault("guided_g_background", "")`, `setdefault("guided_g_visible", "")`.
  - `_set_theme(theme: str) -> None`: `st.session_state.guided_g_theme = theme`.
  - `_render_theme_step() -> None`: `st.subheader(_("guided.steps.theme.title"))`; `themes = [t for t in THEME_ICONS if t != "general"]`; `cols = st.columns(8)`; for each theme call `st.button(THEME_ICONS.get(theme) or theme, key=f"guided_theme_{theme}", type="primary" if st.session_state.get("guided_g_theme") == theme else "secondary", on_click=_set_theme, args=(theme,))`.
  - `_render_background_step() -> None`: `st.subheader(_("guided.steps.background.title"))`; `no_background = _("guided.greeting.no_background")`; `options = [no_background] + get_available_gifs()`; current stored background; `index = options.index(current) if current in options else 0`; `chosen = st.selectbox(_("guided.greeting.background_label"), options=options, index=index, key="guided_g_background_select")`; set `st.session_state.guided_g_background = "" if chosen == no_background else chosen`; if non-empty call `st.image(os.path.join(APP_DIR, "gif", background), caption=background)`.
  - `_render_message_step() -> None`: placeholder in this phase, only `st.subheader(_("guided.steps.message.title"))`.
  - `_render_generate_step() -> None`: placeholder in this phase, only `st.subheader(_("guided.steps.generate.title"))`.
  - `def render_step(step: int) -> None:` call `_init_fields()` then dispatch `0 -> _render_theme_step()`, `1 -> _render_background_step()`, `2 -> _render_message_step()`, `3 -> _render_generate_step()`.
- `streamlit/tests/test_guided_greeting.py` (new): use the verified AppTest pattern:
  ```python
  from streamlit.testing.v1 import AppTest

  def _app():
      from tabs import demo_tab
      demo_tab.render()

  def _run():
      return AppTest.from_function(_app).run(timeout=30)
  ```
  Also import `json`, `os`, `conftest.APP_DIR`, `config.THEME_ICONS`, `utils.demo_data.get_seasonal_demo`, `utils.file_utils.get_available_gifs`.

**Definition of done:**
- [ ] `streamlit/tests/test_guided_greeting.py`, `test_get_started_labels_and_tab_key`: proves spec 1–3; read `translations.json` and assert exact `app.tabs.demo` values; read `streamlit/app.py` from `APP_DIR` and assert it still contains `tab_keys = ["demo", "create", "scan", "examples"]`.
- [ ] `streamlit/tests/test_guided_greeting.py`, `test_chooser_shows_guided_greeting_and_disabled_funnel`: proves spec 4–5; run `_run()`; assert no exception, title is `"🚀 Get Started"`, `guided_choose_greeting_btn` is enabled, `guided_choose_funnel_btn.disabled is True`, and a caption contains `"Coming soon"`.
- [ ] `streamlit/tests/test_guided_greeting.py`, `test_choosing_greeting_opens_theme_step_with_progress`: proves spec 6–9, 33; click `guided_choose_greeting_btn`; assert `guided_path == "greeting"`, `guided_step == 0`, `guided_generated is False`, progress element value `0.25`, caption contains `"Step 1 of 4"`, no `guided_back_btn`, `guided_next_btn` enabled, `guided_start_over_btn` present.
- [ ] `streamlit/tests/test_guided_greeting.py`, `test_theme_buttons_exclude_general_and_selected_is_primary`: proves spec 10–11; after opening greeting, filter buttons whose key starts `guided_theme_`; assert set equals all `THEME_ICONS` keys except `general`; assert the seasonal demo theme button has `type == "primary"` and another theme button has `type == "secondary"`.
- [ ] `streamlit/tests/test_guided_greeting.py`, `test_background_options_and_preview`: proves spec 12–15; click greeting then `guided_next_btn`; assert `guided_step == 1`; assert selectbox options are `["No background"] + get_available_gifs()`; select `"No background"` and assert `guided_g_background == ""`; select the first GIF and assert `guided_g_background == gifs[0]` and `len(at.get("image")) == 1`.
- [ ] `streamlit/tests/test_guided_greeting.py`, `test_navigation_back_and_next_clamp`: proves spec 8–9 navigation shell; navigate to step 0, click Next, click Back; assert step returns to 0 and Back disappears; click Next three times and assert step 3 has no `guided_next_btn` and has `guided_back_btn`.
- [ ] `streamlit/tests/test_guided_greeting.py`, `test_translations_cover_guided_keys`: proves spec 47 for Phase 2 keys; assert `en` and `zh` have identical key sets and every `guided.*` key used by this phase exists in both.
- [ ] AppTest runs in-process; no teardown, background thread, or server cleanup is required.

**Verify:**
```bash
python -m pytest streamlit/tests/test_guided_greeting.py -v -k "labels or chooser or theme or background or navigation or translations"
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Phase 3: Message step, live preview, HTML stripping and required-field validation
<!-- phase: 3 -->
<!-- targets: streamlit/tabs/guided_greeting.py, streamlit/tests/test_guided_greeting.py -->
<!-- frozen: streamlit/utils/wizard.py, streamlit/tabs/demo_tab.py, streamlit/translations.json, streamlit/app.py, streamlit/tests/test_wizard.py, streamlit/tests/test_baseline.py, streamlit/tabs/create_tab.py, streamlit/tabs/funnel_tab.py -->

**Goal:** A reviewer can run the message-step AppTests and see widgets write back to `guided_*`, HTML tags are stripped with a warning, the preview updates, and Next is disabled exactly when From/To/Message are missing.

**Changes:**
- `streamlit/tabs/guided_greeting.py`: add `from utils.wizard import missing_greeting_fields, strip_html` if not already imported. Replace `_render_message_step() -> None` with:
  - `st.subheader(_("guided.steps.message.title"))`.
  - From: `from_value = st.text_input(_("guided.greeting.from"), value=st.session_state.get("guided_g_from", ""), key="guided_g_from_input")`; set `st.session_state.guided_g_from = from_value`.
  - To: same pattern with `guided_g_to_input` and `guided_g_to`.
  - Message: `message_value = st.text_area(_("guided.greeting.message"), value=st.session_state.get("guided_g_message", ""), key="guided_g_message_input")`; `clean_message, changed = strip_html(message_value)`; if `changed` call `st.warning(_("guided.greeting.html_removed"))`; set `st.session_state.guided_g_message = clean_message`.
  - Visible label: `visible_value = st.text_input(_("guided.greeting.visible_label"), value=st.session_state.get("guided_g_visible", ""), key="guided_g_visible_input")`; set `st.session_state.guided_g_visible = visible_value`.
  - Missing: call `missing_greeting_fields({"from": st.session_state.guided_g_from, "to": st.session_state.guided_g_to, "message": st.session_state.guided_g_message})`; if non-empty call `st.warning(_("guided.missing_fields", fields=", ".join(missing)))`.
  - Preview: call new `_render_greeting_card_preview(st.session_state.guided_g_from, st.session_state.guided_g_to, st.session_state.guided_g_message, st.session_state.guided_g_theme)`.
- Add `_render_greeting_card_preview(from_name: str, to_name: str, message: str, theme: str) -> None`: uses `THEME_ICONS.get(theme, "🎁")` and `st.markdown(..., unsafe_allow_html=True)` to render a card with `_("guided.greeting.from")`, `_("guided.greeting.to")`, and `message`.
- Do not change `demo_tab.py`; it already computes `missing_greeting_fields` after `guided_greeting.render_step(step)` and passes `disabled=bool(missing)` to `guided_next_btn`.
- `streamlit/tests/test_guided_greeting.py`: add helper `_open_message_step()` that runs `_run()`, clicks `guided_choose_greeting_btn`, clicks `guided_next_btn` twice, and returns the `AppTest` at step 2.

**Definition of done:**
- [ ] `streamlit/tests/test_guided_greeting.py`, `test_message_step_widgets_and_live_preview`: proves spec 18, 20, 26 setup; after `_open_message_step()`, assert step 2, widget keys `guided_g_from_input`, `guided_g_to_input`, `guided_g_message_input`, `guided_g_visible_input` exist; values match `get_seasonal_demo()` fields; preview markdown contains the seasonal message.
- [ ] `streamlit/tests/test_guided_greeting.py`, `test_message_widget_values_write_back`: proves spec 19; use `.input("Alice")`, `.input("Bob")`, `.input("Hello")`, `.input("Scan me")` on the four widgets and assert the matching `guided_g_*` session keys are updated.
- [ ] `streamlit/tests/test_guided_greeting.py`, `test_message_html_is_stripped_with_warning`: proves spec 21–22; input `<b>Hello</b> world`; assert `guided_g_message == "Hello world"`, a warning contains `"HTML tags"`, and preview markdown contains `"Hello world"` without `<b>`.
- [ ] `streamlit/tests/test_guided_greeting.py`, `test_missing_fields_warn_and_disable_next`: proves spec 23–25; set From to `" "`, To to `""`, Message to `""`; assert `guided_next_btn.disabled is True` and a warning contains `"from, to, message"`; fill all three and assert `guided_next_btn.disabled is False`.
- [ ] `streamlit/tests/test_guided_greeting.py`, `test_message_stored_value_survives_navigation`: proves spec 26; set From to `"Stored"`, click Back to step 1, click Next back to step 2, assert `guided_g_from_input.value == "Stored"`.
- [ ] AppTest runs in-process; no teardown, background thread, or server cleanup is required.

**Verify:**
```bash
python -m pytest streamlit/tests/test_guided_greeting.py -v -k "message"
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Phase 4: Generate step, downloadable QR, greeting letter and final Start over checks
<!-- phase: 4 -->
<!-- targets: streamlit/tabs/guided_greeting.py, streamlit/tests/test_guided_greeting.py -->
<!-- frozen: streamlit/utils/wizard.py, streamlit/tabs/demo_tab.py, streamlit/translations.json, streamlit/app.py, streamlit/tests/test_wizard.py, streamlit/tests/test_baseline.py, streamlit/tabs/create_tab.py, streamlit/tabs/funnel_tab.py -->

**Goal:** A reviewer can run the final AppTests and see generation produces exactly one download button and calls the greeting-letter renderer with the six required keys, while Start over clears only `guided_*` keys.

**Changes:**
- `streamlit/tabs/guided_greeting.py`: add imports `from datetime import datetime`, `from tabs.components import render_qr_generation_flow`, `from qr.display import display_greeting_letter`. Replace `_render_generate_step() -> None` with:
  - `st.subheader(_("guided.steps.generate.title"))`.
  - Read stored `from_name`, `to_name`, `message`, `theme`, `background`, `visible_message` from `guided_g_*` keys.
  - Render summary `st.write(_("guided.generate.summary", from_name=..., to_name=..., theme=..., background=(background or _("guided.greeting.no_background"))))`.
  - If `st.session_state.get("guided_generated", False)` is false: `st.info(_("guided.generate.not_generated"))` and `st.button(_("guided.generate.button"), key="guided_generate_btn", type="primary", on_click=_mark_generated)`; return.
  - If generated: create `col1, col2 = st.columns(2)`; in `col1` call `render_qr_generation_flow(from_name=..., to_name=..., message=..., theme=..., background=..., visible_message=...)`; in `col2` call `display_greeting_letter({"to": to_name, "from": from_name, "message": message, "theme": theme, "background": background, "created": datetime.now().strftime("%Y-%m-%d")})`.
- Add `_mark_generated() -> None`: sets `st.session_state.guided_generated = True`.
- `streamlit/tests/test_guided_greeting.py`: add helper `_open_generate_step()` that runs `_run()`, clicks `guided_choose_greeting_btn`, then clicks `guided_next_btn` three times.
- `streamlit/tests/test_guided_greeting.py`: add final tests for generation, mock call arguments, Start over, and all `guided.*` translations.

**Definition of done:**
- [ ] `streamlit/tests/test_guided_greeting.py`, `test_generate_step_summary_button_and_one_download`: proves spec 27–29; after `_open_generate_step()`, assert step 3, `guided_generated is False`, no download button, summary markdown contains `"Theme"`, and `guided_generate_btn` exists; click it; assert `guided_generated is True` and `len(at.get("download_button")) == 1`.
- [ ] `streamlit/tests/test_guided_greeting.py`, `test_generate_calls_qr_flow_and_letter_with_stored_fields`: proves spec 30–32; use `unittest.mock.patch("tabs.guided_greeting.render_qr_generation_flow")` and `patch("tabs.guided_greeting.display_greeting_letter")`; after clicking `guided_generate_btn`, assert `qr_flow.call_args.kwargs` has `from_name`, `to_name`, `message`, `theme`, `background`, `visible_message` equal to stored `guided_g_*`; assert `letter.call_args.args[0]` has exactly keys `{"to", "from", "message", "theme", "background", "created"}` and `created == datetime.now().strftime("%Y-%m-%d")`.
- [ ] `streamlit/tests/test_guided_greeting.py`, `test_start_over_clears_only_guided_keys`: proves spec 33–34; open greeting, set `at.session_state["unrelated_key"] = "keep"`, click `guided_start_over_btn`; assert `unrelated_key == "keep"`, no session key whose string starts with `guided_` remains, and `guided_choose_greeting_btn` is shown again.
- [ ] `streamlit/tests/test_guided_greeting.py`, `test_translations_cover_all_guided_keys`: proves spec 47; read `translations.json`; assert `set(en) == set(zh)` and every key used by the final flow exists in both languages, including the six exact named keys from the spec.
- [ ] AppTest runs in-process; mock contexts exit automatically; no teardown, background thread, or server cleanup is required.

**Verify:**
```bash
python -m pytest streamlit/tests/test_guided_greeting.py streamlit/tests/test_wizard.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Risks
- Widget-key persistence across step changes can show stale input values; Phase 3’s `test_message_stored_value_survives_navigation` catches this.
- HTML stripping can update stored state but leave the current widget text dirty; Phase 3 asserts both stored message and preview are clean.
- Next-button disabled state can be computed before fields initialize; the plan computes missing fields after `guided_greeting.render_step(step)`, and Phase 3’s missing-field test catches regressions.
- `render_qr_generation_flow` can accidentally be called more than once or add a second download button; Phase 4’s `len(at.get("download_button")) == 1` catches this.
- Start over can delete unrelated session keys; Phase 1 helper test and Phase 4 AppTest both assert only `guided_*` keys are removed.
- Translation key drift between `en` and `zh` breaks the baseline; Phase 2 and Phase 4 translation tests plus `test_baseline.py` catch it.
- The first tab key could be accidentally changed while relabeling; Phase 2’s source assertion against `tab_keys = ["demo", ...]` catches it.

## Open questions
- Spec open questions are resolved in this plan: additional `guided.*` key names are fixed in Phase 2; `guided_g_visible` starts as `""`; `start_path`, `go_next`, `go_back`, and `reset_guided` mutate state and return `None`.
- Assumption: the pinned Streamlit AppTest exposes standard element accessors used by the tests (`.disabled`, `.type`, `.input(value)`, `.select(value)`, and `at.get("image")`); if the installed version names one differently, use the equivalent AppTest accessor without changing app behaviour.

## Hand back
When every phase is built and its Verify block passes:
1. Create `sdlc/features/001-guided-get-started-piece-1-get/build-log.md` with one section per phase, in order. Head each
   one `## Phase <n>: <title>`, then list the files changed, the Verify command
   you ran and its result, and any deviation from this plan (or "none").
2. Commit it and push it to `feature/001-guided-get-started-piece-1-get`.

Commit only this plan's targets and `build-log.md`. Leave every other file alone,
including other features' documents under `sdlc/features/`, even for formatting;
verification fails on any file outside the targets.

The pipeline waits for this file. Once it has a section for every phase, it
verifies the whole branch and opens the pull request.

