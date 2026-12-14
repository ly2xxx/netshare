<!-- sdlc stage=plan model=deepseek-v4.1-flash:cloud from=intent.md,spec.md,docs/guided-get-started.md#rules-for-every-piece,docs/guided-get-started.md#facts-the-plan-must-not-guess,docs/guided-get-started.md#done,docs/guided-get-started.md#piece-2@8bdf386 -->
## Approach
Enable the existing chooser’s funnel path by reusing the current guided-flow navigation and the Marketing Funnel tab’s real result renderer. First extract and unit-test the reusable funnel result and pure funnel helpers, then add the four-step guided funnel screens and chooser/navigation wiring, then apply the approved greeting review fixes. Every phase proves itself with focused pytest/AppTest commands, and the final phase confirms translation parity and greeting behaviour.

## Coverage

| Done when (intent.md) | Spec behaviours | Phase |
| :-- | :-- | :-- |
| The Get Started tab’s Marketing Funnel choice is enabled and starts a four-step funnel path: content, offer, branding, generate. | 1, 2, 3, 9 | 2 |
| The content step requires a landing page URL, treats a URL without `http://` or `https://` as missing, and shows validation for an optional video URL; the offer step requires headline, offer description, and CTA text, with promo code and urgency optional; Next is disabled with a warning naming missing fields. | 10, 11, 12, 13, 14, 15 | 2 |
| The branding step offers the Marketing Funnel tab’s five themes, and the generate step shows a summary then exactly one downloadable funnel QR using the same result rendering as the Marketing Funnel tab. | 16, 17, 18, 19, 20, 21, 22, 23 | 1, 2 |
| Back, Next, and Start over follow the guided-flow rules, and Start over clears every guided funnel value. | 4, 5, 6, 7, 8, 9 | 2 |
| The guided greeting review fixes are included: displayed names are HTML-escaped, HTML removed from the message leaves clean text in the input and shows the warning once, and theme help uses the translated theme text; automated tests cover the funnel helpers, guided funnel walkthrough, funnel result download, and greeting fixes. | 24, 25, 26, 27, 28, 29, 30 | 1, 2, 3 |
| The existing tests still pass. | 30 | 1, 2, 3 |

## Phase 1: Funnel helpers and reusable result renderer
<!-- phase: 1 -->
<!-- targets: streamlit/utils/wizard.py, streamlit/tabs/funnel_tab.py, streamlit/tests/test_wizard.py, streamlit/tests/test_funnel_tab.py -->
<!-- frozen: streamlit/tests/test_baseline.py, streamlit/tests/test_guided_greeting.py, streamlit/tabs/demo_tab.py, streamlit/tabs/guided_greeting.py, streamlit/translations.json -->

**Goal:** The pure funnel helpers exist and the Marketing Funnel tab renders its result through a reusable `render_funnel_result` function without changing its output.

**Changes:**
- `streamlit/utils/wizard.py`: add `FUNNEL_STEPS = ["content", "offer", "branding", "generate"]` next to `GREETING_STEPS`. Add exactly:
  ```python
  def is_http_url(url: str) -> bool:
      return isinstance(url, str) and url.strip().startswith(("http://", "https://"))

  def missing_funnel_fields(fields: Mapping[str, Any]) -> List[str]:
      missing = []
      for name in ("landing_url", "headline", "offer_text", "cta_text"):
          value = fields.get(name)
          if name == "landing_url":
              if not is_http_url(str(value or "")):
                  missing.append(name)
          elif value is None or not str(value).strip():
              missing.append(name)
      return missing
  ```
  Keep `wizard.py` Streamlit-free and keep all existing helper signatures unchanged.
- `streamlit/tabs/funnel_tab.py`: add `def render_funnel_result(funnel_data: Dict, visible_message: str) -> None:` above `render()`. Move the existing result-rendering block currently under `if generate_btn and can_generate:` after `funnel_data = {...}` into that function unchanged. In `render()`, keep building `funnel_data` and call `render_funnel_result(funnel_data, visible_message)` instead of keeping the render code inline. The moved body must read funnel values only from `funnel_data` and use the `visible_message` parameter; do not change labels, download-button count, or QR generation behaviour.
- `streamlit/tests/test_wizard.py`: append imports for `FUNNEL_STEPS`, `is_http_url`, and `missing_funnel_fields`. Add `test_funnel_steps_and_is_http_url` asserting `FUNNEL_STEPS == ["content", "offer", "branding", "generate"]`, `is_http_url("http://example.com") is True`, `is_http_url("https://example.com") is True`, `is_http_url("example.com") is False`, `is_http_url("ftp://example.com") is False`, and `is_http_url("") is False`. Add `test_missing_funnel_fields_order_http_and_optional_fields` asserting `missing_funnel_fields({}) == ["landing_url", "headline", "offer_text", "cta_text"]`, that `{"landing_url": "https://example.com", "headline": " ", "offer_text": "Deal", "cta_text": "Buy"}` returns `["headline"]`, and that optional `promo_code`/`urgency` values never affect the result.
- `streamlit/tests/test_funnel_tab.py`: create this file with `from streamlit.testing.v1 import AppTest`. Add `def _render_sample_funnel_result(): from tabs.funnel_tab import render_funnel_result; render_funnel_result({"brand": "Acme", "theme": "fireworks", "video_url": "", "offer_text": "Big sale", "headline": "Spring offer", "cta_text": "Shop Now →", "landing_url": "https://example.com", "promo_code": "SAVE10", "urgency": "Today only"}, "Scan me")`. Add `test_render_funnel_result_shows_one_download_button` using `AppTest.from_function(_render_sample_funnel_result).run(timeout=30)`, asserting `not at.exception` and `len(at.get("download_button")) == 1`.

**Definition of done:**
- [ ] `streamlit/tests/test_wizard.py`, tests `test_funnel_steps_and_is_http_url` and `test_missing_funnel_fields_order_http_and_optional_fields`: prove the funnel helper order, HTTP-only landing URL rule, blank handling, and optional-field behaviour from spec behaviours 10, 13, 14, 15, 30.
- [ ] `streamlit/tests/test_funnel_tab.py`, test `test_render_funnel_result_shows_one_download_button`: proves the extracted result renderer produces exactly one download button for sample funnel data, covering spec behaviour 22.
- [ ] Existing `streamlit/tests/test_wizard.py` tests and `streamlit/tests/test_baseline.py` remain unchanged and pass; the Marketing Funnel tab still uses `encode_funnel_to_url` and the moved result code via `render_funnel_result`.

**Verify:**
```bash
python -m pytest streamlit/tests/test_wizard.py streamlit/tests/test_funnel_tab.py streamlit/tests/test_baseline.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Phase 2: Guided funnel path, steps, navigation, and download
<!-- phase: 2 -->
<!-- targets: streamlit/tabs/guided_funnel.py, streamlit/tabs/demo_tab.py, streamlit/translations.json, streamlit/tests/test_guided_funnel.py, streamlit/tests/test_guided_greeting.py -->
<!-- frozen: streamlit/utils/wizard.py, streamlit/tabs/funnel_tab.py, streamlit/tabs/guided_greeting.py, streamlit/tests/test_wizard.py, streamlit/tests/test_funnel_tab.py, streamlit/tests/test_baseline.py -->

**Goal:** Choosing Marketing Funnel opens a four-step guided path with stored funnel fields, required-field warnings, navigation rules, and a generated funnel QR that uses the same result renderer as the Marketing Funnel tab.

**Changes:**
- Create `streamlit/tabs/guided_funnel.py`. Import `streamlit as st`, `from tabs.funnel_tab import render_funnel_result, theme_options`, `from utils.video_utils import validate_video_url`, `from utils.wizard import FUNNEL_STEPS`, and `from i18n import get_text as _`.
  - Add `_DEFAULTS = {"guided_f_video_url": "", "guided_f_landing_url": "", "guided_f_headline": "🎁 EXCLUSIVE OFFER", "guided_f_offer_text": "", "guided_f_cta_text": "Shop Now →", "guided_f_promo_code": "", "guided_f_urgency": "", "guided_f_brand": "", "guided_f_theme": "fireworks", "guided_f_visible": ""}`.
  - Add `def _init_fields() -> None:` that calls `st.session_state.setdefault(key, value)` for every `_DEFAULTS` item.
  - Add `def _mark_generated() -> None:` that sets `st.session_state.guided_generated = True`.
  - Add `def _render_content_step() -> None:` with `st.subheader(_("guided.funnel.content_title"))`, `st.text_input(_("guided.funnel.video_url"), value=st.session_state.get("guided_f_video_url", ""), key="guided_f_video_url_input")`, then write the returned value to `guided_f_video_url`. If the stored video URL is non-blank, call `validate_video_url(video_url)` and display `st.success(_("guided.funnel.video_valid", video_type=video_type))` when valid, otherwise `st.warning(_("guided.funnel.video_invalid", error=error_msg or ""))`. Then render `st.text_input(_("guided.funnel.landing_url"), value=st.session_state.get("guided_f_landing_url", ""), key="guided_f_landing_url_input")` and write the returned value to `guided_f_landing_url`.
  - Add `def _render_offer_step() -> None:` with `st.subheader(_("guided.funnel.offer_title"))` and widgets in this order: headline text input key `guided_f_headline_input`, offer description text area height `100` key `guided_f_offer_text_input`, CTA text input key `guided_f_cta_text_input`, promo code input key `guided_f_promo_code_input`, urgency input key `guided_f_urgency_input`. Each widget uses `value=st.session_state.get("<stored key>", <default>)` and writes its returned value back to the corresponding `guided_f_*` key.
  - Add `def _render_branding_step() -> None:` with `st.subheader(_("guided.funnel.branding_title"))`, brand text input key `guided_f_brand_input`, the theme selector built exactly like `funnel_tab.render()`’s existing `theme_options` selector with widget key `guided_f_theme_input` and initial value `guided_f_theme` (default `"fireworks"`), and QR label text input key `guided_f_visible_input`. Write returned values back to `guided_f_brand`, `guided_f_theme`, and `guided_f_visible`.
  - Add `def _render_generate_step() -> None:` with `st.subheader(_("guided.funnel.generate_title"))`. Read all ten stored `guided_f_*` values into local variables. Render `st.write(_("guided.funnel.summary", landing_url=..., headline=..., offer_text=..., cta_text=..., brand=..., theme=..., promo_code=..., urgency=...))`. If `not st.session_state.get("guided_generated", False)`, render `st.info(_("guided.funnel.not_generated"))`, render `st.button(_("guided.funnel.generate_button"), key="guided_generate_btn", type="primary", on_click=_mark_generated)`, and return. Otherwise build exactly:
    ```python
    funnel_data = {
        "brand": st.session_state.get("guided_f_brand", ""),
        "theme": st.session_state.get("guided_f_theme", "fireworks"),
        "video_url": st.session_state.get("guided_f_video_url", ""),
        "offer_text": st.session_state.get("guided_f_offer_text", ""),
        "headline": st.session_state.get("guided_f_headline", ""),
        "cta_text": st.session_state.get("guided_f_cta_text", ""),
        "landing_url": st.session_state.get("guided_f_landing_url", ""),
        "promo_code": st.session_state.get("guided_f_promo_code", ""),
        "urgency": st.session_state.get("guided_f_urgency", ""),
    }
    render_funnel_result(funnel_data, st.session_state.get("guided_f_visible", ""))
    ```
  - Add `_STEP_RENDERERS = {"content": _render_content_step, "offer": _render_offer_step, "branding": _render_branding_step, "generate": _render_generate_step}` and `def render_step(step: int) -> None:` that calls `_init_fields()` then `_STEP_RENDERERS[FUNNEL_STEPS[step]]()`. Do not call `st.rerun()`.
- `streamlit/tabs/demo_tab.py`: keep `init_demo_state`, `generate_demo_qr_code`, `get_step_container_style`, `display_greeting_card_preview`, `display_theme_buttons`, `render_step_1_theme`, `render_step_2_preview`, `render_step_3_generate`, and `render_step_4_result` unchanged. Change only `render() -> None`. Keep the existing chooser when `st.session_state.get("guided_path") not in ("greeting", "funnel")`, but remove the funnel button’s `disabled=True` and remove the `st.caption(_("guided.choose.funnel_soon"))` call. Keep `guided_choose_greeting_btn` and `guided_choose_funnel_btn`; both must call `start_path` through `on_click`, with args `(st.session_state, "greeting")` and `(st.session_state, "funnel")` respectively. Leave the existing greeting-path rendering and navigation unchanged. Add an `elif st.session_state.get("guided_path") == "funnel":` branch that sets `steps = FUNNEL_STEPS`, reads `step = get_step(st.session_state)`, renders `st.progress(progress_fraction(step, len(steps)))`, renders the existing `guided.progress` caption above the step, calls `guided_funnel.render_step(step)`, computes `missing_funnel = [name for name in missing_funnel_fields(st.session_state) if (step == 0 and name == "landing_url") or (step == 1 and name != "landing_url")]`, shows `st.warning(_("guided.missing_fields", fields=", ".join(missing_funnel)))` when non-empty, renders `guided_back_btn` only when `step > 0` with `on_click=go_back, args=(st.session_state,)`, renders `guided_next_btn` only when `step < len(steps) - 1` with `on_click=go_next, args=(st.session_state, len(steps)), disabled=bool(missing_funnel)`, and always renders `guided_start_over_btn` with `on_click=reset_guided, args=(st.session_state,)`. Do not call `st.rerun()`.
- `streamlit/translations.json`: add these new flat dotted keys under both `"en"` and `"zh"` with identical key sets: `guided.funnel.content_title`, `guided.funnel.offer_title`, `guided.funnel.branding_title`, `guided.funnel.generate_title`, `guided.funnel.video_url`, `guided.funnel.landing_url`, `guided.funnel.video_valid` (`{video_type}` placeholder), `guided.funnel.video_invalid` (`{error}` placeholder), `guided.funnel.headline`, `guided.funnel.offer_text`, `guided.funnel.cta_text`, `guided.funnel.promo_code`, `guided.funnel.urgency`, `guided.funnel.brand`, `guided.funnel.theme`, `guided.funnel.visible`, `guided.funnel.summary` (placeholders `landing_url`, `headline`, `offer_text`, `cta_text`, `brand`, `theme`, `promo_code`, `urgency`), `guided.funnel.not_generated`, and `guided.funnel.generate_button`. Use natural English and Chinese text; do not remove `guided.choose.funnel_soon`.
- `streamlit/tests/test_guided_greeting.py`: update the existing chooser test to `test_chooser_shows_guided_greeting_and_enabled_funnel`. It must assert `guided_choose_funnel_btn` exists, `at.button(key="guided_choose_funnel_btn").disabled is False`, and no rendered caption value equals `_("guided.choose.funnel_soon")`. Do not change greeting-step tests in this phase.
- `streamlit/tests/test_guided_funnel.py`: create with helpers `_app()` importing `demo_tab` and calling `demo_tab.render()`, `_run()` returning `AppTest.from_function(_app).run(timeout=30)`, and `_open_funnel()` clicking `guided_choose_funnel_btn` and running. Add these tests:
  - `test_chooser_starts_funnel_content_step`: assert funnel button is enabled; after click assert `at.session_state["guided_path"] == "funnel"`, `at.session_state["guided_step"] == 0`, `at.session_state["guided_generated"] is False`, and `at.get("progress")[0].proto.value == 25`.
  - `test_content_requires_http_landing_url_and_shows_video_validation`: open funnel, set `guided_f_landing_url_input` to `example.com`, assert `guided_next_btn` is disabled and a warning contains `landing_url`; set it to `https://example.com`, assert Next is enabled. Use `monkeypatch` to set `guided_funnel.validate_video_url = lambda url: (True, "youtube", "")`, set `guided_f_video_url_input` to `https://example.com/video`, and assert a success message contains `youtube`.
  - `test_offer_required_fields_warning_order_and_optional_fields`: open funnel, set landing to `https://example.com`, click Next. Clear `guided_f_headline_input`, `guided_f_offer_text_input`, and `guided_f_cta_text_input`; assert Next disabled and the warning contains `headline, offer_text, cta_text` in that order. Fill those three and leave promo/urgency blank; assert Next enabled.
  - `test_branding_theme_options_and_stores_values`: open funnel, set landing, click Next twice to branding. Assert `list(at.selectbox(key="guided_f_theme_input").options)` is exactly `["fireworks", "lights", "confetti", "stars", "champagne"]`. Set brand to `Acme`, select theme `lights`, set visible label to `Scan me`, and assert the three `guided_f_*` stored keys hold those values.
  - `test_back_next_and_start_over_clear_guided_funnel_keys`: open funnel, set landing to `https://example.com`, click Next, click Back, and assert step returns to 0 and `guided_generated` is False. Set several funnel field widgets, click `guided_start_over_btn`, and assert none of the ten `guided_f_*` keys nor `guided_path` remain in `at.session_state`; assert the chooser funnel button is visible again.
  - `test_generate_step_summary_no_download_then_one_download`: open funnel, set landing and offer fields, navigate to generate. Assert `guided_generate_btn` is present and `len(at.get("download_button")) == 0`. Click `guided_generate_btn`, then assert `at.session_state["guided_generated"] is True` and `len(at.get("download_button")) == 1`.
  - `test_generate_uses_stored_values_and_visible_message`: monkeypatch `guided_funnel.render_funnel_result` to capture `(funnel_data, visible_message)`. Open funnel, fill landing/offer/brand/visible fields, navigate to generate, click `guided_generate_btn`. Assert the captured dict has `landing_url == "https://example.com"`, `headline`, `offer_text`, `cta_text`, `brand`, and `theme` equal to the stored values, and `visible_message` equals the stored QR label.

**Definition of done:**
- [ ] `streamlit/tests/test_guided_greeting.py`, test `test_chooser_shows_guided_greeting_and_enabled_funnel`: proves spec behaviour 1 and the obsolete “coming soon” path is gone.
- [ ] `streamlit/tests/test_guided_funnel.py`, tests `test_chooser_starts_funnel_content_step`, `test_content_requires_http_landing_url_and_shows_video_validation`, and `test_offer_required_fields_warning_order_and_optional_fields`: prove spec behaviours 2, 3, 10, 11, 12, 13, 14, 15.
- [ ] `streamlit/tests/test_guided_funnel.py`, tests `test_branding_theme_options_and_stores_values`, `test_back_next_and_start_over_clear_guided_funnel_keys`, and `test_generate_step_summary_no_download_then_one_download`: prove spec behaviours 4, 5, 6, 7, 8, 9, 16, 17, 18, 19, 20, 21.
- [ ] `streamlit/tests/test_guided_funnel.py`, test `test_generate_uses_stored_values_and_visible_message`: proves spec behaviour 20’s stored-field and `visible_message` wiring.
- [ ] `streamlit/tests/test_baseline.py` still passes, proving `translations.json` keeps identical `en`/`zh` key sets.

**Verify:**
```bash
python -m pytest streamlit/tests/test_guided_funnel.py streamlit/tests/test_guided_greeting.py streamlit/tests/test_baseline.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Phase 3: Greeting review fixes
<!-- phase: 3 -->
<!-- targets: streamlit/tabs/guided_greeting.py, streamlit/translations.json, streamlit/tests/test_guided_greeting.py -->
<!-- frozen: streamlit/tests/test_baseline.py, streamlit/tests/test_wizard.py, streamlit/tests/test_funnel_tab.py, streamlit/tests/test_guided_funnel.py, streamlit/tabs/demo_tab.py, streamlit/tabs/guided_funnel.py, streamlit/tabs/funnel_tab.py, streamlit/utils/wizard.py -->

**Goal:** Guided greeting names are HTML-escaped in the preview, HTML in the message is stripped once into the text box with one warning, and theme help uses the translated help text.

**Changes:**
- `streamlit/tabs/guided_greeting.py`: add `import html`. In `_render_greeting_card_preview(from_name: str, to_name: str, message: str, theme: str) -> None`, compute `safe_from = html.escape(from_name)` and `safe_to = html.escape(to_name)` before building the Markdown f-string, and interpolate `safe_from`/`safe_to` instead of raw `from_name`/`to_name`. Do not change the message interpolation or the signature.
- `streamlit/tabs/guided_greeting.py`: add `def _strip_message_html() -> None:` before `_render_message_step()`. It reads `raw = st.session_state.get("guided_g_message_input", "")`, calls `clean, changed = strip_html(raw)`, sets `st.session_state.guided_g_message = clean`, and only when `changed` sets `st.session_state.guided_g_message_input = clean` and `st.session_state.guided_g_html_removed = True`.
- `streamlit/tabs/guided_greeting.py`: in `_render_message_step()`, pass `on_change=_strip_message_html` to the `guided_g_message_input` `st.text_area`. Remove the old inline `clean_message, changed = strip_html(message_value)` warning block. After the text area, do `if st.session_state.pop("guided_g_html_removed", False): st.warning(_("guided.greeting.html_removed"))`, then store `st.session_state.guided_g_message = message_value`. This makes the widget show the cleaned value and shows the warning once, because the flag is popped on the render that displays it.
- `streamlit/tabs/guided_greeting.py`: in `_render_theme_step()`, change the theme button `help` argument to `help=_("guided.greeting.theme_help", theme=theme.replace("_", " ").title())`. Keep the same button key, icon label, `type`, and `on_click=_set_theme`.
- `streamlit/translations.json`: add `guided.greeting.html_removed` and `guided.greeting.theme_help` under both `"en"` and `"zh"`. Use `{theme}` as the placeholder in `guided.greeting.theme_help`. Keep all existing keys.
- `streamlit/tests/test_guided_greeting.py`: add these tests using the existing `_run`, `_open_greeting`, `_open_message_step`, and `_preview_text` helpers:
  - `test_preview_escapes_from_and_to_names`: open the message step, set `guided_g_from_input` to `<i>X</i>` and `guided_g_to_input` to `<b>Y</b>`, run, and assert `_preview_text(at)` contains `&lt;i&gt;X&lt;/i&gt;` and `&lt;b&gt;Y&lt;/b&gt;`, and does not contain the raw `<i>X</i>` or `<b>Y</b>`.
  - `test_message_html_is_stripped_once_in_widget_and_warning`: open the message step, set `guided_g_message_input` to `<b>Hello</b> world`, run, assert `at.text_area(key="guided_g_message_input").value == "Hello world"`, `at.session_state["guided_g_message"] == "Hello world"`, and exactly one warning value equals `_("guided.greeting.html_removed")`. Then call `at.run()` again without changing the message and assert no warning value equals that text.
  - `test_message_without_html_does_not_warn`: open the message step, set `guided_g_message_input` to `plain text`, run, and assert no warning value equals `_("guided.greeting.html_removed")`.
  - `test_theme_help_uses_translated_theme_text`: monkeypatch `tabs.guided_greeting._` with a fake that records calls where `key == "guided.greeting.theme_help"` and returns the formatted fallback string. Open the greeting theme step and assert recorded theme values include `"Fireworks"` and `"Lights"`.

**Definition of done:**
- [ ] `streamlit/tests/test_guided_greeting.py`, test `test_preview_escapes_from_and_to_names`: proves spec behaviour 24.
- [ ] `streamlit/tests/test_guided_greeting.py`, test `test_message_html_is_stripped_once_in_widget_and_warning`: proves spec behaviours 25 and 26, including clean widget value, clean stored value, and one-time warning.
- [ ] `streamlit/tests/test_guided_greeting.py`, test `test_message_without_html_does_not_warn`: proves spec behaviour 27.
- [ ] `streamlit/tests/test_guided_greeting.py`, test `test_theme_help_uses_translated_theme_text`: proves spec behaviour 28.
- [ ] `streamlit/tests/test_baseline.py` still passes, proving translations still have identical `en`/`zh` key sets after adding `guided.greeting.html_removed` and `guided.greeting.theme_help`.

**Verify:**
```bash
python -m pytest streamlit/tests/test_guided_greeting.py streamlit/tests/test_baseline.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Risks
- Moving funnel result code can accidentally change the Marketing Funnel tab’s visible result or download-button count; Phase 1’s `test_render_funnel_result_shows_one_download_button` and `test_baseline.py` catch that.
- The old chooser test expects a disabled funnel button, so it must be updated with the new enabled behaviour; Phase 2’s updated `test_chooser_shows_guided_greeting_and_enabled_funnel` catches regressions.
- Required-field filtering can warn on the wrong step or in the wrong order; Phase 2’s content/offer tests assert `landing_url` on content and `headline, offer_text, cta_text` on offer.
- Widget keys and stored `guided_f_*` keys can drift, losing values after Back/Next; Phase 2’s branding/persistence and back/next/start-over tests catch that.
- The generate step could render zero or multiple download buttons; Phase 2’s no-download-before-generation and one-download-after-generation test catches that.
- HTML escaping could be omitted or applied twice; Phase 3’s preview test catches raw names and double escaping.
- The message warning could repeat on every rerun; Phase 3’s second `at.run()` assertion catches that.
- Translation keys can be added to only one language; `test_baseline.py` runs in Phases 2 and 3 and catches key-set drift.

## Open questions
None.

## Hand back
When every phase is built and its Verify block passes:
1. Create `sdlc/features/002-guided-get-started-piece-2-guided/build-log.md` with one section per phase, in order. Head each
   one `## Phase <n>: <title>`, then list the files changed, the Verify command
   you ran and its result, and any deviation from this plan (or "none").
2. Commit it and push it to `feature/002-guided-get-started-piece-2-guided`.

Commit only this plan's targets and `build-log.md`. Leave every other file alone,
including other features' documents under `sdlc/features/`, even for formatting;
verification fails on any file outside the targets.

The pipeline waits for this file. Once it has a section for every phase, it
verifies the whole branch and opens the pull request.

