<!-- sdlc stage=plan model=deepseek-v4.1-flash:cloud from=intent.md,spec.md,docs/airmail-redesign.md#rules-for-every-piece,docs/airmail-redesign.md#facts-the-plan-must-not-guess,docs/airmail-redesign.md#done,docs/airmail-redesign.md#piece-4@a2e77de -->
## Approach
Replace the random recipient greeting styles with the existing `utils.stationery.card_html` card, add the quiet “Write your own card” action, make the letter CSS and background iframe CSS use the same stationery, switch the Scan heading to `st.title`, and close the guided-background gaps so rejected http(s) backgrounds are sent as `background=""` and private linked backgrounds are named instead of silently becoming “No background”.

## Coverage

| Done when (intent.md) | Spec behaviours | Phase |
| :-- | :-- | :-- |
| A greeting view from a shared link shows exactly one centered `qg-card` (max width 36rem) with the theme emoji and a quiet “Write your own card” button below it; no `get_greeting_html_style` functions remain. | 1, 2, 3, 7, 8, 9 | 1 |
| The card shows “Dear” when `to` is present, and `m="<i>X</i>"` shows `&lt;i&gt;X` once, not `&amp;lt;`; the existing escaping tests still pass. | 2, 4, 5, 6 | 1 |
| `.letter-container`, in both `config.CSS_STYLES` and the inline CSS of `display_greeting_letter`, is stationery (paper, airmail-stripe edge, app fonts) and keeps the dark contrast overlay for backgrounds. | 10, 11, 12 | 2 |
| The Scan tab uses `st.title` instead of the `main-header` block, and a decoded greeting is shown with the stationery letter. | 13, 14 | 3 |
| When `guided_g_background` is an http(s) value that `check_background_url` rejects, Send builds with `background=""` and says no background was used; Send with an invalid link background passes `background=""`; Look shows a caption naming a private linked background instead of only “No background”. | 15, 16, 17, 18, 19, 20 | 4 |
| The existing tests still pass. | 21 and existing suite | 1–4 |

## Phase 1: Recipient stationery card
<!-- phase: 1 -->
<!-- targets: streamlit/tabs/view_page.py, streamlit/config.py, streamlit/translations.json, streamlit/tests/test_view_page_card.py -->
<!-- frozen: streamlit/tests/test_link_safety.py, streamlit/tests/test_stationery.py, streamlit/tests/test_theme_config.py -->

**Goal:** A shared greeting renders one centered stationery card with the theme emoji and a tertiary “Write your own card” button, and all random HTML-style helpers are gone.

**Changes:**
- `streamlit/tabs/view_page.py`:
  - Remove `import random`, `get_random_greeting_style`, and all `get_greeting_html_style_1` through `get_greeting_html_style_12`.
  - Keep `render_funnel_view(params: dict) -> None` unchanged.
  - Add imports if not already present: `from tabs import components`, `from utils import stationery`, `from i18n import get_text as _`.
  - In `render() -> None`, on the greeting branch after `decode_greeting_from_url(query_params)`:
    - Read raw decoded values with `to_name = greeting.get("to") or ""`, `from_name = greeting.get("from") or ""`, `message = greeting.get("message") or ""`, `theme = greeting.get("theme") or "general"`.
    - Compute `emoji = components.THEME_ICONS.get(theme, "")`.
    - Emit exactly one card: `st.markdown(stationery.card_html(from_name, to_name, message, emoji), unsafe_allow_html=True)`.
    - Immediately below it emit `if st.button(_("view.write_your_own_card"), type="tertiary", key="view_write_own_card"): st.query_params.clear(); st.rerun()`.
  - Do not call `escape_text` on `from`, `to`, or `message` before passing them to `stationery.card_html`; `card_html` escapes internally.
- `streamlit/config.py`: in `CSS_STYLES`, ensure the `.qg-card` rule contains exactly `max-width: 36rem;`, `margin-left: auto;`, and `margin-right: auto;` (or equivalent `margin: 0 auto;` plus `max-width: 36rem;`). Keep all colours as palette variables.
- `streamlit/translations.json`: add `view.write_your_own_card` under `en` as `"Write your own card"` and under `zh` as `"写一张你自己的贺卡"`.
- `streamlit/tests/test_view_page_card.py`: new AppTest/source tests listed below.

**Definition of done:**
- [ ] `streamlit/tests/test_view_page_card.py`, test `test_greeting_view_renders_one_centered_stationery_card`: build an `AppTest` from a script containing `from tabs import view_page` and `view_page.render()`, set `at.query_params["from"]="A"`, `["to"]="B"`, `["message"]="Hello"`, `["theme"]="general"` before `run()`, then assert exactly one markdown value contains `class="qg-card"`, contains `Dear B,`, `Hello`, `— A`, and `components.THEME_ICONS["general"]`. Also assert `config.CSS_STYLES` matches `\.qg-card\s*\{[^}]*max-width:\s*36rem` and the same rule contains `margin-left:\s*auto` and `margin-right:\s*auto` (or `margin:\s*0\s+auto`). Teardown is automatic; no background threads or servers.
- [ ] `streamlit/tests/test_view_page_card.py`, test `test_greeting_view_escapes_once_and_handles_missing_values`: run the same AppTest with `m="<i>X</i>"` and `f="<b>Y</b>"`; assert the card markdown contains `&lt;i&gt;X` exactly once, `&lt;b&gt;Y` exactly once, and does not contain `&amp;lt;`. Run another AppTest with only `from=A` and assert exactly one `qg-card` and no `None` text inside the card markdown. This proves spec behaviours 2, 4, 5, 6 with raw values passed to `card_html`.
- [ ] `streamlit/tests/test_view_page_card.py`, test `test_write_your_own_button_is_tertiary_and_clears_query`: assert `view_page.py` source contains `type="tertiary"`, `key="view_write_own_card"`, and `st.query_params.clear()`. Run AppTest with greeting params, locate the button whose `.label == "Write your own card"`, call `.click().run()`, and assert the greeting query parameters are cleared (`at.query_params.get("from")` is `None`). This proves spec behaviours 8 and 9.
- [ ] `streamlit/tests/test_view_page_card.py`, test `test_no_random_greeting_style_functions_remain`: read `streamlit/tabs/view_page.py` with `Path`; assert `"get_random_greeting_style"` is absent and `re.search(r"get_greeting_html_style_\d+", source)` is `None`. This proves spec behaviour 7.
- [ ] `streamlit/tests/test_link_safety.py::test_greeting_view_escapes_message_and_from` still passes unchanged. This proves the existing escaping contract.

**Verify:**
```bash
python -m pytest streamlit/tests/test_view_page_card.py streamlit/tests/test_link_safety.py::test_greeting_view_escapes_message_and_from -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Phase 2: Stationery letter CSS
<!-- phase: 2 -->
<!-- targets: streamlit/config.py, streamlit/qr/display.py, streamlit/tests/test_letter_stationery_style.py -->
<!-- frozen: streamlit/tests/test_link_safety.py, streamlit/tests/test_theme_config.py -->

**Goal:** The `display_greeting_letter` letter and its background iframe both use the paper/airmail-edge/app-font stationery while preserving the contrast overlay.

**Changes:**
- `streamlit/config.py`: replace or update the `.letter-container` rule in `CSS_STYLES` to:
  - `max-width: 36rem; margin: 0 auto; padding: 2rem;`
  - `background: var(--paper); color: var(--ink);`
  - `border: 6px solid transparent; border-image: repeating-linear-gradient(45deg, var(--postbox) 0 12px, var(--paper) 12px 24px, var(--airmail) 24px 36px, var(--paper) 36px 48px) 6;`
  - `font-family: 'Atkinson Hyperlegible Next', sans-serif;`
  - Add `.letter-container .greeting-from { font-family: 'Bricolage Grotesque', sans-serif; font-weight: 600; }`.
  - Leave the existing `.letter-container.with-background` dark contrast `background` and `color` declarations in place; do not remove or replace them.
- `streamlit/qr/display.py`: in `display_greeting_letter(greeting: Dict) -> None`, update the inline `<style>` used in the background branch only. It must contain:
  - `@font-face` blocks for `Bricolage Grotesque` weights `600` and `700` using `url('app/static/fonts/bricolage-grotesque-latin-600-normal.woff2')` and `url('app/static/fonts/bricolage-grotesque-latin-700-normal.woff2')`.
  - `@font-face` blocks for `Atkinson Hyperlegible Next` weights `400 normal`, `400 italic`, `700 normal`, `700 italic` using the four existing filenames in `streamlit/static/fonts/`.
  - `.letter-container` using `background: #FFFFFF; color: #1D2B4F;`, the same `border-image` repeating gradient with `#C7303C`, `#FFFFFF`, `#2F5DA8`, and `font-family: 'Atkinson Hyperlegible Next', sans-serif;`.
  - `.letter-container .greeting-from { font-family: 'Bricolage Grotesque', sans-serif; font-weight: 600; }`.
  - `.letter-container.with-background { background: rgba(0, 0, 0, 0.65); color: #FFFFFF; }`.
  - Keep the existing markup and `components.html(...)` call shape; only replace/add CSS/`@font-face` text.
- `streamlit/tests/test_letter_stationery_style.py`: new source/behaviour tests listed below.

**Definition of done:**
- [ ] `streamlit/tests/test_letter_stationery_style.py`, test `test_css_letter_container_is_stationery`: read `config.CSS_STYLES`; extract the `.letter-container { ... }` block and assert it contains `var(--paper)`, `var(--ink)`, `var(--postbox)`, `var(--airmail)`, `repeating-linear-gradient`, `Bricolage Grotesque`, and `Atkinson Hyperlegible Next`. Extract `.letter-container.with-background { ... }` and assert it still contains both a `background` declaration and a `color` declaration. This proves spec behaviour 10.
- [ ] `streamlit/tests/test_letter_stationery_style.py`, test `test_inline_letter_style_has_fonts_and_stationery`: monkeypatch `qr.display.components.html` with a fake that stores its `html` argument, call `qr.display.display_greeting_letter({"to": "B", "from": "A", "message": "Hello", "theme": "general", "background": "letter-background-design-01.jpg"})`, and assert the captured HTML contains all six `app/static/fonts/...woff2` URLs, `.letter-container`, `#C7303C`, `#2F5DA8`, `.letter-container.with-background`, and `rgba(0, 0, 0, 0.65)`. Monkeypatch teardown is automatic.
- [ ] `streamlit/tests/test_letter_stationery_style.py`, test `test_no_background_letter_uses_css_styles_markup`: monkeypatch `qr.display.st.markdown` to capture its first argument, call `qr.display.display_greeting_letter({"to": "B", "from": "A", "message": "Hello", "theme": "general"})`, and assert the captured markup contains `.letter-container` and `Dear B,` and that `qr.display.components.html` was not called. This proves spec behaviour 11.
- [ ] Existing `test_link_safety.py` letter escaping tests still pass unchanged.

**Verify:**
```bash
python -m pytest streamlit/tests/test_letter_stationery_style.py streamlit/tests/test_link_safety.py::test_letter_escapes_message_and_keeps_https_link streamlit/tests/test_link_safety.py::test_letter_escapes_to_and_from streamlit/tests/test_link_safety.py::test_letter_escapes_web_background_url_in_iframe -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Phase 3: Scan tab title
<!-- phase: 3 -->
<!-- targets: streamlit/tabs/scan_tab.py, streamlit/tests/test_scan_tab_title.py -->
<!-- frozen: streamlit/tests/test_baseline.py, streamlit/tests/test_link_safety.py -->

**Goal:** The Scan tab emits its title with `st.title(...)` and no `main-header` markdown block, while still showing decoded greetings through `display_greeting_letter`.

**Changes:**
- `streamlit/tabs/scan_tab.py`: in `render() -> None`, replace the opening `st.markdown('<div class="main-header"><h1>…</h1></div>', unsafe_allow_html=True)` block with `st.title(<the exact translated title expression currently inside the <h1>>)`. Preserve the current translated Scan title text/key exactly; do not change text, key, or other render logic.
- Leave the existing decoded-greeting call `display_greeting_letter(greeting)` unchanged.
- `streamlit/tests/test_scan_tab_title.py`: new source and AppTest tests listed below.

**Definition of done:**
- [ ] `streamlit/tests/test_scan_tab_title.py`, test `test_scan_tab_uses_st_title_not_main_header`: read `streamlit/tabs/scan_tab.py` source; assert `"st.title("` is present and `"main-header"` is absent. This proves spec behaviour 13.
- [ ] `streamlit/tests/test_scan_tab_title.py`, test `test_scan_render_emits_title_and_no_main_header_markdown`: build `AppTest.from_string("from tabs import scan_tab\nscan_tab.render()\n", default_timeout=5)`, run it, assert `len(at.title) == 1`, and assert no markdown value contains `main-header`.
- [ ] `streamlit/tests/test_scan_tab_title.py`, test `test_scan_result_calls_stationery_letter`: read the source and assert `"display_greeting_letter(greeting)"` is present. This proves spec behaviour 14.

**Verify:**
```bash
python -m pytest streamlit/tests/test_scan_tab_title.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Phase 4: Guided background fallback and private caption
<!-- phase: 4 -->
<!-- targets: streamlit/tabs/guided_greeting.py, streamlit/translations.json, streamlit/tests/test_guided_background_fallback.py -->
<!-- frozen: streamlit/tests/test_guided_greeting.py, streamlit/tests/test_guided_funnel.py, streamlit/tests/test_link_safety.py -->

**Goal:** Send never builds with a rejected http(s) background and says no background was used, while Look preserves a private linked background and names it in a caption.

**Changes:**
- `streamlit/tabs/guided_greeting.py`:
  - Add `def _is_private_background(value: str) -> bool` returning `bool(value) and value in utils.file_utils.get_available_backgrounds()`.
  - Add `def _background_link_rejected(value: str) -> bool` returning `value.startswith(("http://", "https://")) and components.check_background_url(value)[0] == "invalid"`.
  - In `_render_background_step() -> None`:
    - Read `current = st.session_state.get("guided_g_background", "")`.
    - Compute `private = current in utils.file_utils.get_available_backgrounds()`.
    - Build the selectbox options exactly as today: translated “No background”, translated “Use a video link”, then `utils.file_utils.get_available_gifs()`.
    - Choose the selectbox `index` from the current value only when `current` is `""`, a gif name, or an http(s) value; for a private name use index `0`.
    - Do not unconditionally assign the selectbox value back to `guided_g_background` on every render. Set `guided_g_background` only through the existing `_on_background_select_change` callback (keep its current behaviour for “No background”, “Use a video link”, and gif selections).
    - If `private` is true, after the selectbox render `st.caption(f'{_("guided.background.private_named")} {current}')`.
  - In `_render_generate_step() -> None`:
    - Read `stored_background = st.session_state.get("guided_g_background", "")`.
    - Compute `rejected = _background_link_rejected(stored_background)` and `build_background = "" if rejected else stored_background`.
    - Call `components.build_greeting_qr(..., background=build_background, ...)` with the existing positional arguments and existing `all_sides` flag.
    - If `rejected`, render `st.warning(_("guided.background.invalid_link_ignored"))`.
- `streamlit/translations.json`: add `guided.background.private_named` and `guided.background.invalid_link_ignored` under `en` and `zh`.
  - `en`: `"Using your saved private background:"`, `"That background link could not be used, so your card will be sent without a background."`.
  - `zh`: `"正在使用已保存的私有背景："`, `"无法使用该背景链接，因此你的贺卡将在无背景的情况下发送。"`.
- `streamlit/tests/test_guided_background_fallback.py`: new AppTest/monkeypatch tests listed below.

**Definition of done:**
- [ ] `streamlit/tests/test_guided_background_fallback.py`, test `test_rejected_http_background_builds_with_empty_background_and_warns`: monkeypatch `guided_greeting.components.check_background_url` to return `("invalid", "bad")` and `guided_greeting.components.build_greeting_qr` to record `kwargs` and return `("https://example.test/?d=abc", b"\x89PNG\r\n\x1a\n", {"char_count": 1, "byte_size": 1, "recommended_qr_version": 1, "fits_in_qr": True})`. Run an `AppTest` script `from tabs import guided_greeting\n guided_greeting._render_generate_step()` after setting `guided_g_from`, `guided_g_to`, `guided_g_message`, `guided_g_theme`, `guided_g_visible`, and `guided_g_background="https://bad.example/x"`. Assert captured `kwargs["background"] == ""` and at least one warning contains `"without a background"`. This proves spec behaviours 15 and 16.
- [ ] `streamlit/tests/test_guided_background_fallback.py`, test `test_accepted_http_background_is_passed_unchanged`: same pattern but `check_background_url` returns `("valid", "")`; assert captured `kwargs["background"] == "https://ok.example/x"`. This proves spec behaviour 17.
- [ ] `streamlit/tests/test_guided_background_fallback.py`, test `test_private_background_survives_look_and_caption_names_it`: run an `AppTest` script calling `guided_greeting._render_background_step()` with `guided_g_background="letter-background-design-01.jpg"`; assert `at.session_state["guided_g_background"] == "letter-background-design-01.jpg"` and at least one caption contains `"letter-background-design-01.jpg"`. This proves spec behaviours 18 and 19.
- [ ] `streamlit/tests/test_guided_background_fallback.py`, test `test_empty_background_shows_no_private_caption`: run `_render_background_step()` with `guided_g_background=""`; assert no caption contains `"letter-background-design-01.jpg"`. This proves spec behaviour 20.
- [ ] Existing guided tests in `streamlit/tests/test_guided_greeting.py` still pass unchanged.

**Verify:**
```bash
python -m pytest streamlit/tests/test_guided_background_fallback.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Risks
- Phase 1: `st.query_params.clear()` may behave differently under `AppTest` reruns; the button test will catch it.
- Phase 1: `components.THEME_ICONS` may not contain every decoded theme; the fallback `""` keeps rendering valid and the theme-emoji test pins the known `general` key.
- Phase 2: `test_theme_config.py` may scan for colour literals; using palette variables in `CSS_STYLES` and palette literals only in the existing inline iframe style limits the risk. Phase 2’s Verify includes the existing letter escaping tests.
- Phase 2: iframe font URLs must exactly match bundled files under `streamlit/static/fonts/`; the source/behaviour test checks all six filenames.
- Phase 3: the current Scan title key/text could be missed when replacing the `<h1>` expression; the AppTest title assertion catches an empty or wrong title.
- Phase 4: `check_background_url`’s rejection token is assumed to be `"invalid"`; if the existing Look code uses a different rejection predicate, Phase 4’s monkeypatched tests and the existing Look warning test will catch it.
- Phase 4: removing the unconditional selectbox write can break gif selection if `_on_background_select_change` is not the only writer; existing `test_background_select_change_sets_gif` and `test_private_keep_background_survives_look` catch this.

## Open questions
- Translation keys and the new view button key are not in the approved facts. Assumed: `view.write_your_own_card`, `guided.background.private_named`, `guided.background.invalid_link_ignored`, and button key `view_write_own_card`; tests locate the button by its English label and assert captions/warnings by the chosen English text.
- The exact theme-emoji lookup in `view_page` is not shown. Assumed: use `components.THEME_ICONS.get(theme, "")`, the existing metadata used by guided theme tiles; no new mapping is added.
- The exact rejection status token from `components.check_background_url` is not shown. Assumed: rejected http(s) URLs return status `"invalid"` and accepted URLs return `"valid"`; the helper reuses that predicate and Phase 4 tests monkeypatch the function.
- The exact Scan title key/text is not shown. Assumed: preserve the expression currently inside the `main-header` `<h1>` and move only the rendering widget to `st.title(...)`.

## Hand back
When every phase is built and its Verify block passes:
1. Create `sdlc/features/009-airmail-redesign-piece-4-the-card/build-log.md` with one section per phase, in order. Head each
   one `## Phase <n>: <title>`, then list the files changed, the Verify command
   you ran and its result, and any deviation from this plan (or "none").
2. Commit it and push it to `feature/009-airmail-redesign-piece-4-the-card`.

Commit only this plan's targets and `build-log.md`. Leave every other file alone,
including other features' documents under `sdlc/features/`, even for formatting;
verification fails on any file outside the targets.

The pipeline waits for this file. Once it has a section for every phase, it
verifies the whole branch and opens the pull request.

