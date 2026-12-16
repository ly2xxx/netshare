<!-- sdlc stage=plan model=deepseek-v4.1-flash:cloud from=intent.md,spec.md,docs/text-style.md#rules-for-every-piece,docs/text-style.md#facts-the-plan-must-not-guess,docs/text-style.md#done,docs/text-style.md#piece-3@b010d8a -->
## Approach
The smallest change is to add validated text-style fields to the existing greeting link path (`create_holiday_greeting`, `encode_greeting_to_url`, `decode_greeting_from_url`, and `build_greeting_qr`), add the eight approved translation keys, then add the three Send-step widgets and persist their values in the four new session keys. The Send step passes only non-default text-style values into the existing builder and letter-dict paths, so display, card, stamp, and position code stay untouched.

## Coverage

| Done when (intent.md) | Spec behaviours | Phase |
| :-- | :-- | :-- |
| The Send step shows text size, text style, and emphasis controls for every card, after the all-sides checkbox and before the position controls. | 21, 22 | Phase 3 |
| A greeting link round-trips non-default text size, font, bold, and italic settings, while defaults add no `ws`, `wf`, `wb`, or `wi` parameter; size is clamped to 80–160, style is accepted only as `c` or `h`, bold and italic only as `1`, and invalid values leave no key. | 1–20 | Phase 1 |
| Choosing 120, Classic, and Bold on the Send step puts `ws=120`, `wf=c`, and `wb=1` in the shown URL and applies `--letter-scale: 1.2`, `'Lora', serif`, and `--letter-weight: 700` to the letter markup. | 23, 24 | Phase 3 |
| The new English and Chinese labels for text size, text style, clean, classic, handwritten, emphasis, bold, and italic exist under the requested translation keys. | 26 | Phase 2 |
| The new link and Send-step tests pass, and `greeting_formats.py` does not import `qr.display`. | 27; new tests named in Piece 3 | Phase 1, Phase 3 |
| The existing tests still pass. | 28 | Phase 1–3 (final whole-suite run) |

## Phase 1: Link text-style round-trip
<!-- phase: 1 -->
<!-- targets: streamlit/greeting_formats.py, streamlit/tabs/components.py, streamlit/tests/test_text_style_link.py -->
<!-- frozen: streamlit/tests/test_greeting_qr_builder.py, streamlit/tests/test_message_position_link.py, streamlit/tests/test_message_position_builder.py, streamlit/tests/test_text_style_left_default.py, streamlit/tests/test_letter_text_style.py, streamlit/tests/test_link_safety.py -->

**Goal:** The greeting dict, URL encoder/decoder, and QR builder round-trip non-default text styling and omit defaults or invalid values.

**Changes:**
- `streamlit/greeting_formats.py`: add module constants `_TEXT_SIZE_DEFAULT = 100`, `_TEXT_SIZE_MIN = 80`, `_TEXT_SIZE_MAX = 160`, `_TEXT_FONT_PARAMS = {"classic": "c", "handwritten": "h"}`, and `_TEXT_FONT_DECODE = {"c": "classic", "h": "handwritten"}`. Do not import `qr.display` or any `qr` module.
- `streamlit/greeting_formats.py`: extend the exact signature to `def create_holiday_greeting(from_name: str, to_name: str, message: str, theme: str = "general", background: str = "", text_y: int = 0, text_align: str = "left", text_size: int = 100, text_font: str = "clean", text_bold: bool = False, text_italic: bool = False) -> Dict`. After the existing `text_align` handling, add `greeting["text_size"] = text_size` only when `text_size != 100`; `greeting["text_font"] = text_font` only when `text_font != "clean"`; `greeting["text_bold"] = True` only when `text_bold` is truthy; `greeting["text_italic"] = True` only when `text_italic` is truthy.
- `streamlit/greeting_formats.py`: in `encode_greeting_to_url(greeting: Dict, base_url: str = GREETING_APP_URL) -> str`, after the existing `text_align` block and before `query = urlencode(...)`, add `params["ws"]` only when `greeting.get("text_size")` is an `int` and not a `bool`, clamped with `max(80, min(160, value))`, and only when the clamped value is not `100`; add `params["wf"]` only when `greeting.get("text_font")` is exactly `"classic"` or `"handwritten"`, using `"c"` / `"h"`; add `params["wb"] = "1"` only when `greeting.get("text_bold") is True`; add `params["wi"] = "1"` only when `greeting.get("text_italic") is True`. Invalid values add no key.
- `streamlit/greeting_formats.py`: in `decode_greeting_from_url(query_params: Dict) -> Optional[Dict]`, after the existing `text_align` block, read `ws`, `wf`, `wb`, and `wi` with the existing `_message_position_param(query_params, key)` helper. For `ws`, only when the value is non-empty and `.isdigit()`, clamp with `max(80, min(160, int(value)))` and set `greeting["text_size"]` only when the result is not `100`. For `wf`, set `greeting["text_font"]` only for `"c"` / `"h"` via `_TEXT_FONT_DECODE`. For `wb` / `wi`, set `greeting["text_bold"] = True` / `greeting["text_italic"] = True` only when the value is exactly `"1"`. Never add default keys.
- `streamlit/tabs/components.py`: extend the exact signature to `def build_greeting_qr(from_name: str, to_name: str, message: str, theme: str, background: str = "", visible_message: str = "", all_sides: bool = False, text_y: int = 0, text_align: str = "left", text_size: int = 100, text_font: str = "clean", text_bold: bool = False, text_italic: bool = False) -> Tuple[str, bytes, dict]`. Build a local `text_style = {}` containing only non-default values (`text_size` when not `100`, `text_font` when not `"clean"`, `text_bold` when truthy, `text_italic` when truthy), then pass `**text_style` into the existing `create_holiday_greeting(...)` call. Keep the return tuple `(greeting_url, buf.getvalue(), stats)` unchanged.
- `streamlit/tests/test_text_style_link.py`: create the new test file described below. No teardown is needed; these are pure in-process tests and write no files.

**Definition of done:**
- [ ] `streamlit/tests/test_text_style_link.py`, `test_create_holiday_greeting_defaults_omit_text_style_keys` and `test_create_holiday_greeting_stores_non_default_text_style`: prove spec 1–2. Call `create_holiday_greeting("A", "B", "Hi", text_size=100, text_font="clean", text_bold=False, text_italic=False)` and assert none of `text_size`, `text_font`, `text_bold`, `text_italic` is in the dict; call again with `text_size=120`, `text_font="handwritten"`, `text_bold=True`, `text_italic=True` and assert `120`, `"handwritten"`, `True`, `True`.
- [ ] `streamlit/tests/test_text_style_link.py`, `test_encode_default_text_style_has_no_short_params`, `test_encode_non_default_text_style_writes_short_params`, `test_encode_classic_font_writes_wf_c`, `test_encode_clamps_text_size`, `test_encode_invalid_text_style_leaves_params_absent`: prove spec 3–9. Use a helper `_query(url) -> parse_qs(urlparse(url).query)`. Assert defaults have no `ws`/`wf`/`wb`/`wi`; non-defaults produce `ws == ["120"]`, `wf == ["h"]`, `wb == ["1"]`, `wi == ["1"]`; classic produces `wf == ["c"]`; size `500 → "160"`, `79 → "80"`, `100` absent; inputs like `text_size="120"`, `text_font="z"`, `text_bold=1`, `text_italic="1"` produce none of the four params.
- [ ] `streamlit/tests/test_text_style_link.py`, `test_decode_non_default_text_style`, `test_decode_classic_font`, `test_decode_text_style_rules`: prove spec 10–16. Call `decode_greeting_from_url({"m": ["Hi"], ...})` with list-valued query params matching real `parse_qs` output. Assert non-default values decode to `120`, `"handwritten"`, `True`, `True`; `wf=["c"]` decodes to `"classic"`; `ws=["500"] → 160`, `ws=["79"] → 80`, `ws=["100"]` absent; `ws=["abc"]`, `wf=["z"]`, `wb=["yes"]`, `wi=["yes"]` add no keys; an `m`-only dict adds no text-style keys.
- [ ] `streamlit/tests/test_text_style_link.py`, `test_text_style_round_trip`: prove spec 17–18. Encode/decode a non-default greeting and assert the same four values; encode/decode a default greeting and assert the four keys are absent.
- [ ] `streamlit/tests/test_text_style_link.py`, `test_build_greeting_qr_passes_text_style` and `test_build_greeting_qr_defaults_omit_text_style`: prove spec 19–20. Call `build_greeting_qr("A", "B", "Hi", "general", text_size=120, text_font="classic", text_bold=True, text_italic=True)` and assert `ws=120`, `wf=c`, `wb=1`, `wi=1`; call with defaults and assert none of those params.
- [ ] `streamlit/tests/test_text_style_link.py`, `test_greeting_formats_does_not_import_qr_display`: prove spec 27. Read `Path(__file__).resolve().parents[2] / "streamlit" / "greeting_formats.py"`, parse with `ast.parse`, and assert no `import qr.display`, no `from qr.display import ...`, and no `from qr import display`.
- [ ] No background threads, server instances, mocks requiring cleanup, or files written; tests are in-process.

**Verify:**
```bash
python -m pytest streamlit/tests/test_text_style_link.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Phase 2: Translation labels
<!-- phase: 2 -->
<!-- targets: streamlit/translations.json, streamlit/tests/test_text_style_translations.py -->
<!-- frozen: streamlit/tests/test_wizard.py, streamlit/tests/test_app_navigation.py, streamlit/tests/test_guided_greeting.py -->

**Goal:** The eight text-style labels exist in both `en` and `zh` with the exact approved strings.

**Changes:**
- `streamlit/translations.json`: under the existing top-level `en` and `zh` objects, add the exact entries in the same JSON shape as the adjacent `guided.flow.*` keys:
  - `guided.flow.text.size` = `"Text size"` / `"文字大小"`
  - `guided.flow.text.font` = `"Text style"` / `"字体"`
  - `guided.flow.text.font_clean` = `"Clean"` / `"简洁"`
  - `guided.flow.text.font_classic` = `"Classic"` / `"经典"`
  - `guided.flow.text.font_handwritten` = `"Handwritten"` / `"手写"`
  - `guided.flow.text.emphasis` = `"Emphasis"` / `"强调"`
  - `guided.flow.text.bold` = `"Bold"` / `"粗体"`
  - `guided.flow.text.italic` = `"Italic"` / `"斜体"`
- `streamlit/tests/test_text_style_translations.py`: create the new test file described below. It reads only `streamlit/translations.json` and needs no teardown.

**Definition of done:**
- [ ] `streamlit/tests/test_text_style_translations.py`, `test_text_style_translation_keys`: prove spec 26. Load `json.loads((Path(__file__).resolve().parents[1] / "translations.json").read_text(encoding="utf-8"))`. Use a `_lookup(data, key)` helper that first checks the literal dotted key and then walks `key.split(".")` into nested objects, so the test works with the file’s existing shape. Assert every key/value in the exact `en` and `zh` dictionaries above.
- [ ] No teardown; the test reads one file and writes nothing.

**Verify:**
```bash
python -m pytest streamlit/tests/test_text_style_translations.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Phase 3: Send-step text-style controls
<!-- phase: 3 -->
<!-- targets: streamlit/tabs/guided_greeting.py, streamlit/tests/test_guided_text_style.py -->
<!-- frozen: streamlit/tests/test_guided_greeting.py, streamlit/tests/test_guided_left_default.py, streamlit/tests/test_guided_message_position.py, streamlit/tests/test_guided_background_fallback.py, streamlit/tests/test_guided_download_stamp.py, streamlit/tests/test_guided_funnel.py, streamlit/tests/test_letter_text_style.py -->

**Goal:** The Send step shows the three text-style controls in the required order and carries chosen non-default values into the URL and letter markup while defaults leave both unchanged.

**Changes:**
- `streamlit/tabs/guided_greeting.py`: in `_init_fields() -> None`, add `st.session_state.setdefault("guided_g_text_size", 100)`, `st.session_state.setdefault("guided_g_text_font", "clean")`, `st.session_state.setdefault("guided_g_text_bold", False)`, and `st.session_state.setdefault("guided_g_text_italic", False)` alongside the existing guided-state defaults.
- `streamlit/tabs/guided_greeting.py`: in `_render_generate_step() -> None`, immediately after the existing all-sides checkbox and before the existing `if background:` position controls, add:
  - `text_size = st.slider(_("guided.flow.text.size"), min_value=80, max_value=160, value=st.session_state.get("guided_g_text_size", 100), step=10, format="%d%%", key="guided_g_text_size_input")`
  - `text_font = st.segmented_control(_("guided.flow.text.font"), options=["clean", "classic", "handwritten"], default=st.session_state.get("guided_g_text_font", "clean"), required=True, format_func=<font-label lambda>, key="guided_g_text_font_input")`
  - `emphasis = st.segmented_control(_("guided.flow.text.emphasis"), options=["bold", "italic"], selection_mode="multi", default=<["bold"/"italic" for enabled session flags]>, format_func=<emphasis-label lambda>, key="guided_g_text_emphasis_input")`
  - The font-label lambda maps `"clean"` to `_("guided.flow.text.font_clean")`, `"classic"` to `_("guided.flow.text.font_classic")`, and `"handwritten"` to `_("guided.flow.text.font_handwritten")`. The emphasis-label lambda maps `"bold"` to `_("guided.flow.text.bold")` and `"italic"` to `_("guided.flow.text.italic")`.
- `streamlit/tabs/guided_greeting.py`: after the three widgets, write back `st.session_state.guided_g_text_size = int(text_size)`, `st.session_state.guided_g_text_font = str(text_font)`, `st.session_state.guided_g_text_bold = "bold" in (emphasis or [])`, and `st.session_state.guided_g_text_italic = "italic" in (emphasis or [])`. Build `text_style = {}` containing `text_size` only when not `100`, `text_font` only when not `"clean"`, `text_bold` only when true, and `text_italic` only when true.
- `streamlit/tabs/guided_greeting.py`: pass `**text_style` into the existing `build_greeting_qr(...)` call and into the existing letter dict passed to `display_greeting_letter` (or into `create_holiday_greeting` if that is how the letter dict is built). Do not change the existing `text_align`/position logic, `card_html`, `stamp_html`, stamp image, Marketing Funnel, Batch, or `qr/generator.py`.
- `streamlit/tests/test_guided_text_style.py`: create the new test file described below. Reuse the existing AppTest Send-step setup from `streamlit/tests/test_guided_message_position.py` (including its background setup) so tests reach the real Send step without starting servers. No teardown is needed; AppTest is in-process and writes no files.

**Definition of done:**
- [ ] `streamlit/tests/test_guided_text_style.py`, `test_send_step_shows_text_style_controls_with_and_without_background`: prove spec 21. Open the Send step once with no background and once with the same valid background used by `tests/test_guided_message_position.py`; assert widget keys `guided_g_text_size_input`, `guided_g_text_font_input`, and `guided_g_text_emphasis_input` exist in both runs, and that the background run also has `guided_g_text_align_input`.
- [ ] `streamlit/tests/test_guided_text_style.py`, `test_send_step_places_text_style_controls_after_all_sides_before_position`: prove spec 21. Use `inspect.getsource(guided_greeting._render_generate_step)` and assert `source.index("all_sides") < source.index("guided_g_text_size_input") < source.index("guided_g_text_font_input") < source.index("guided_g_text_emphasis_input") < source.index("guided_g_text_align_input")`.
- [ ] `streamlit/tests/test_guided_text_style.py`, `test_send_step_default_text_style_values`: prove spec 22. Open a fresh Send step with no background and assert the slider value is `100`, the font segmented control value is `"clean"`, and the emphasis segmented control value is `[]`.
- [ ] `streamlit/tests/test_guided_text_style.py`, `test_send_step_setting_120_classic_bold_updates_session_state`: prove spec 23. Reacquire widgets by key after every `.run()`. Set the size slider to `120`, the font control to `"classic"`, and the emphasis control to `["bold"]`; assert `at.session_state["guided_g_text_size"] == 120`, `at.session_state["guided_g_text_font"] == "classic"`, `at.session_state["guided_g_text_bold"] is True`, and `at.session_state["guided_g_text_italic"] is False`.
- [ ] `streamlit/tests/test_guided_text_style.py`, `test_send_step_non_default_text_style_reaches_url_and_letter_markup`: prove spec 24. Use the same setup and set 120, Classic, Bold. Read the shown URL and letter srcdoc/markup with the same accessors used by `tests/test_guided_message_position.py`. Assert `parse_qs(urlparse(url).query)["ws"] == ["120"]`, `["wf"] == ["c"]`, `["wb"] == ["1"]`, and `"wi" not in params`; assert the markup contains `--letter-scale: 1.2`, `--letter-font: 'Lora', serif`, and `--letter-weight: 700`.
- [ ] `streamlit/tests/test_guided_text_style.py`, `test_send_step_default_text_style_leaves_url_and_markup_unchanged`: prove spec 25. Open a fresh Send step and assert the shown URL query has none of `ws`, `wf`, `wb`, `wi`, and the letter markup contains none of `--letter-scale`, `--letter-font`, `--letter-weight`, `--letter-style`.
- [ ] No background threads, server instances, network calls, secrets, or files written; AppTest runs in-process and needs no teardown.

**Verify:**
```bash
python -m pytest streamlit/tests/test_guided_text_style.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Risks
- Link validation can drift from `qr.display.letter_text_style` if constants or clamp rules differ. Phase 1’s round-trip, clamp, invalid-value, and default-omission tests catch this.
- Existing tests may mock `create_holiday_greeting` strictly. Phase 1 must pass text-style kwargs only when non-default, and the final whole-suite run catches any strict-call breakage.
- Adding a new slider before the position controls can shift index-based AppTest lookups. Phase 3 tests use widget keys, and the frozen existing guided tests plus the final whole-suite run catch regressions.
- The translations file might use flat dotted keys or nested objects. Phase 2’s `_lookup` handles both, and the test asserts exact values in `en` and `zh`.
- The AppTest order check uses source order plus real widget presence. This is deliberate because cross-widget ordering in the AppTest tree is version-sensitive; the source-order assertion proves the required insertion point, and the final suite proves existing screen behaviour.
- If `greeting_formats.py` later gains a `qr.display` import, Phase 1’s AST test fails immediately.

## Open questions
None.

## Hand back
When every phase is built and its Verify block passes:
1. Create `sdlc/features/019-text-style-piece-3-size-and/build-log.md` with one section per phase, in order. Head each
   one `## Phase <n>: <title>`, then list the files changed, the Verify command
   you ran and its result, and any deviation from this plan (or "none").
2. Commit it and push it to `feature/019-text-style-piece-3-size-and`.

Commit only this plan's targets and `build-log.md`. Leave every other file alone,
including other features' documents under `sdlc/features/`, even for formatting;
verification fails on any file outside the targets.

The pipeline waits for this file. Once it has a section for every phase, it
verifies the whole branch and opens the pull request.

