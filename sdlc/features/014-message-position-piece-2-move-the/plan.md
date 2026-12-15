<!-- sdlc stage=plan model=deepseek-v4.1-flash:cloud from=intent.md,spec.md,docs/message-position.md#rules-for-every-piece,docs/message-position.md#facts-the-plan-must-not-guess,docs/message-position.md#done,docs/message-position.md#piece-2@c5a096a -->
## Approach
Add optional `text_y`/`text_align` to greeting creation, encode only non-default `wy`/`wa`, decode them with the same clamp/validation rules as `letter_position`, pass them through `build_greeting_qr`, and draw conditional Send-step controls plus English/Chinese labels. New pytest files prove the pure helpers and the `AppTest` screen; existing tests and the theme colour test stay untouched.

## Coverage
| Done when (intent.md) | Spec behaviours | Phase |
| :-- | :-- | :-- |
| On the Send step with a background, a sender can set the message position from 0 to 100 and align it left, centre or right; the letter preview and the generated URL reflect both choices, and with no background neither control is drawn and the defaults are used. | 1–7 | Phase 3 |
| A link keeps non-default `text_y` and `text_align` through encode and decode; default values add neither `wy` nor `wa`; `wy=500` decodes to 100; `wy=abc`, `wa=z`, and a link without them leave position and alignment unset; old links decode as today. | 8–16 | Phase 1 |
| `build_greeting_qr(..., text_y=35, text_align="right")` returns a URL containing `wy=35` and `wa=r`. | 17–18 | Phase 2 |
| An `AppTest` of the Send step with a background finds the slider and segmented control; setting 60 and right gives `wy=60` and `wa=r` in the shown URL and `flex-grow: 60` and `text-align: right` in the letter’s `srcdoc`; with no background neither control is present. | 1–3, 6 | Phase 3 |
| The new `guided.flow.position.*` strings exist in `streamlit/translations.json` in `en` and `zh`, and no screen adds a colour literal. | 19–21 | Phase 3 |
| The existing tests still pass. | 22 | Phase 3 (final suite) |

## Phase 1: Link position parameters
<!-- phase: 1 -->
<!-- targets: streamlit/greeting_formats.py, streamlit/tests/test_message_position_link.py -->
<!-- frozen: streamlit/tests/test_link_safety.py, streamlit/tests/test_greeting_qr_builder.py, streamlit/tests/test_letter_position.py, streamlit/tests/test_guided_greeting.py, streamlit/tests/test_theme_config.py -->

**Goal:** Greeting links preserve non-default `text_y`/`text_align`, reject invalid position values, and leave old/default links unchanged.

**Changes:**
- `streamlit/greeting_formats.py`: change `create_holiday_greeting` to exactly:
  `def create_holiday_greeting(from_name: str, to_name: str, message: str, theme: str = "general", background: str = "", text_y: int = 0, text_align: str = "center") -> Dict:`
  Keep the existing returned keys and values unchanged. Add `"text_y"` only when `text_y != 0`; add `"text_align"` only when `text_align != "center"`.
- `streamlit/greeting_formats.py`: keep `encode_greeting_to_url(greeting: Dict, base_url: str = GREETING_APP_URL) -> str`. Read `text_y = greeting.get("text_y")`; when it is an `int` and not `bool`, clamp it with `max(0, min(100, text_y))`, and if the clamped value is not `0`, add query parameter `wy` with that decimal string. Read `text_align = greeting.get("text_align")`; add `wa=l` only for `"left"` and `wa=r` only for `"right"`. Add neither key for `0` or `"center"`. Do not change existing `tab`, `f`, `t`, `th`, `bg`, `m`, `mc` writing.
- `streamlit/greeting_formats.py`: keep `decode_greeting_from_url(query_params: Dict) -> Optional[Dict]`. Add a module-level helper `_message_position_param(query_params: Dict, key: str) -> str` that returns `""` for missing/empty values, `str(value)` for scalars, and `str(value[0])` for non-empty list/tuple values. After the existing message/field decoding and before returning the dict, read `wy = _message_position_param(query_params, "wy")`; only when `wy` is non-empty and `wy.isdigit()`, set `text_y = max(0, min(100, int(wy)))` only if the result is not `0`. Read `wa = _message_position_param(query_params, "wa")`; map `"l"` to `"left"`, `"c"` to `"center"`, `"r"` to `"right"`; set `"text_align"` only for `"left"` or `"right"`. Invalid/missing values leave the keys absent. Return `None` only under the existing no-message condition. Do not import `qr.display`.
- `streamlit/tests/test_message_position_link.py`: add the tests listed below. Use `urllib.parse.urlparse` and `urllib.parse.parse_qs(..., keep_blank_values=True)` to inspect encoded URLs; no fixtures, servers, files, or network are needed.

**Definition of done:**
- [ ] `streamlit/tests/test_message_position_link.py`, test `test_create_holiday_greeting_adds_position_only_when_non_default`: call `create_holiday_greeting("A", "B", "Hello")` and assert neither `text_y` nor `text_align` is in the dict; call it again with `text_y=35, text_align="left"` and assert `text_y == 35` and `text_align == "left"`. No teardown needed.
- [ ] `streamlit/tests/test_message_position_link.py`, test `test_encode_decode_round_trips_non_default_position`: encode `{"message": "Hello", "from": "A", "to": "B", "theme": "general", "text_y": 35, "text_align": "left"}`, assert the URL query contains `wy=35` and `wa=l`, decode with `decode_greeting_from_url(parse_qs(urlparse(url).query))`, and assert decoded `text_y == 35` and `text_align == "left"`. No teardown needed.
- [ ] `streamlit/tests/test_message_position_link.py`, test `test_default_position_writes_neither_wy_nor_wa`: encode a greeting from `create_holiday_greeting("A", "B", "Hello")`; assert `"wy=" not in url` and `"wa=" not in url`. No teardown needed.
- [ ] `streamlit/tests/test_message_position_link.py`, test `test_encode_writes_only_non_default_position_keys`: parameterized cases assert `text_y=0, text_align="left"` writes `wa=l` but not `wy=`; `text_y=35, text_align="center"` writes `wy=35` but not `wa=`. No teardown needed.
- [ ] `streamlit/tests/test_message_position_link.py`, test `test_decode_clamps_wy_to_100`: decode `{"m": ["Hello"], "wy": ["500"]}`; assert `decoded["text_y"] == 100`. No teardown needed.
- [ ] `streamlit/tests/test_message_position_link.py`, test `test_decode_rejects_non_digit_wy`: decode `{"m": ["Hello"], "wy": ["abc"]}`; assert `"text_y" not in decoded`. No teardown needed.
- [ ] `streamlit/tests/test_message_position_link.py`, test `test_decode_rejects_unknown_alignment`: decode `{"m": ["Hello"], "wa": ["z"]}`; assert `"text_align" not in decoded`. No teardown needed.
- [ ] `streamlit/tests/test_message_position_link.py`, test `test_decode_missing_position_params_leaves_keys_absent`: decode `{"m": ["Hello"]}`; assert neither `text_y` nor `text_align` is present. No teardown needed.
- [ ] `streamlit/tests/test_message_position_link.py`, test `test_decode_old_style_link_has_no_position_keys`: decode `{"f": ["A"], "t": ["B"], "th": ["general"], "bg": ["seeberger.jpg"], "m": ["Hello"]}`; assert existing fields decode and neither new key is present. No teardown needed.

**Verify:**
```bash
python -m pytest streamlit/tests/test_message_position_link.py streamlit/tests/test_link_safety.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Phase 2: QR builder pass-through
<!-- phase: 2 -->
<!-- targets: streamlit/tabs/components.py, streamlit/tests/test_message_position_builder.py -->
<!-- frozen: streamlit/greeting_formats.py, streamlit/tests/test_greeting_qr_builder.py, streamlit/tests/test_message_position_link.py, streamlit/tests/test_link_safety.py, streamlit/tests/test_letter_position.py -->

**Goal:** `build_greeting_qr` forwards position and alignment into the greeting link without changing its return shape.

**Changes:**
- `streamlit/tabs/components.py`: change `build_greeting_qr` to exactly:
  `def build_greeting_qr(from_name: str, to_name: str, message: str, theme: str, background: str = "", visible_message: str = "", all_sides: bool = False, text_y: int = 0, text_align: str = "center") -> Tuple[str, bytes, dict]:`
  Keep the existing body and return `(greeting_url, png_bytes, stats)` unchanged. Pass `text_y=text_y` and `text_align=text_align` into the existing `create_holiday_greeting(...)` call. Do not change QR generation, stats, or other arguments.
- `streamlit/tests/test_message_position_builder.py`: add the tests listed below. No fixtures, files, or network are needed; QR generation is in-process.

**Definition of done:**
- [ ] `streamlit/tests/test_message_position_builder.py`, test `test_build_greeting_qr_passes_non_default_position`: call `build_greeting_qr("A", "B", "Hello", "general", text_y=35, text_align="right")`; assert `"wy=35" in url`, `"wa=r" in url`, `isinstance(png, bytes)`, `png`, and `isinstance(stats, dict)`. No teardown needed.
- [ ] `streamlit/tests/test_message_position_builder.py`, test `test_build_greeting_qr_default_position_omits_params`: call `build_greeting_qr("A", "B", "Hello", "general")`; assert `"wy=" not in url` and `"wa=" not in url`. No teardown needed.

**Verify:**
```bash
python -m pytest streamlit/tests/test_message_position_builder.py streamlit/tests/test_greeting_qr_builder.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Phase 3: Send-step controls and labels
<!-- phase: 3 -->
<!-- targets: streamlit/tabs/guided_greeting.py, streamlit/translations.json, streamlit/tests/test_guided_message_position.py -->
<!-- frozen: streamlit/greeting_formats.py, streamlit/tabs/components.py, streamlit/tests/test_guided_greeting.py, streamlit/tests/test_guided_background_fallback.py, streamlit/tests/test_guided_download_stamp.py, streamlit/tests/test_letter_position.py, streamlit/tests/test_theme_config.py, streamlit/tests/test_message_position_link.py, streamlit/tests/test_message_position_builder.py -->

**Goal:** The Send step shows position and alignment controls only for background letters, and the chosen values reach both the shown URL and the iframe letter.

**Changes:**
- `streamlit/tabs/guided_greeting.py`, `_init_fields() -> None`: keep existing defaults; add `st.session_state.setdefault("guided_g_text_y", 0)` and `st.session_state.setdefault("guided_g_text_align", "center")`.
- `streamlit/tabs/guided_greeting.py`, `_render_generate_step() -> None`: keep the existing background rejection logic, all-sides checkbox, builder call, stamp/download column, and letter column. Initialise local `text_y = 0` and `text_align = "center"`. Only when the post-rejection `background` is non-empty, after the `guided_g_all_sides_input` checkbox and before `build_greeting_qr`, draw exactly:
  - `text_y = st.slider(_("guided.flow.position.label"), min_value=0, max_value=100, value=st.session_state.get("guided_g_text_y", 0), step=5, key="guided_g_text_y_input", help=_("guided.flow.position.help"))`
  - `text_align = st.segmented_control(_("guided.flow.position.align"), options=["left", "center", "right"], default=st.session_state.get("guided_g_text_align", "center"), required=True, format_func=lambda value: {"left": _("guided.flow.position.align_left"), "center": _("guided.flow.position.align_center"), "right": _("guided.flow.position.align_right")}[value], key="guided_g_text_align_input")`
  If `text_align is None`, use `"center"`. Write back with `st.session_state.guided_g_text_y = int(text_y)` and `st.session_state.guided_g_text_align = text_align`. Pass `text_y=text_y` and `text_align=text_align` into the existing `build_greeting_qr(...)` call. Extend the existing dict passed to `display_greeting_letter({...})` with `"text_y": text_y` and `"text_align": text_align`; do not change its other keys. With no background, draw neither control and keep the local defaults `0`/`"center"`. Add no colour literal.
- `streamlit/translations.json`: add these exact keys under both the `en` and `zh` objects:
  - `guided.flow.position.label`: `"Move the message up or down"` / `"上下移动祝福语"`
  - `guided.flow.position.help`: `"0 sits under To and From. 100 sits just above the date."` / `"0 在收件人和寄件人下方，100 在日期上方。"`
  - `guided.flow.position.align`: `"Line up the message"` / `"祝福语对齐"`
  - `guided.flow.position.align_left`: `"Left"` / `"左"`
  - `guided.flow.position.align_center`: `"Centre"` / `"居中"`
  - `guided.flow.position.align_right`: `"Right"` / `"右"`
- `streamlit/tests/test_guided_message_position.py`: add the tests listed below. Use `AppTest.from_string` with a script that calls `_init_fields()` and then `_render_generate_step()` after setting `guided_g_from`, `guided_g_to`, `guided_g_message`, `guided_g_theme`, and `guided_g_background`. Add a helper `_shown_url(at)` that scans `at.get("text_input")`, `at.get("code")`, `at.get("markdown")`, and `at.get("caption")` for the first value/body containing `tab=view`. Add a helper `_letter_srcdoc(at)` that returns `at.get("iframe")[0].proto.srcdoc`. No servers, threads, files, or network are needed; all AppTests are in-process and need no teardown.

**Definition of done:**
- [ ] `streamlit/tests/test_guided_message_position.py`, test `test_send_background_shows_position_controls_and_updates_url_and_letter`: run with `guided_g_background="seeberger.jpg"`; assert `len(at.slider) == 1`, `len(at.get("button_group")) == 1`, and no `at.exception`. Set `at.slider[0].set_value(60)` and `at.get("button_group")[0].set_value("right")`, call `at.run()`, assert no exception. Assert `_shown_url(at)` contains `wy=60` and `wa=r`; assert `_letter_srcdoc(at)` contains `style="flex-grow: 60"` and `text-align: right`. No teardown needed.
- [ ] `streamlit/tests/test_guided_message_position.py`, test `test_send_background_defaults_omit_url_params_and_use_default_layout`: run with `guided_g_background="seeberger.jpg"` and default state; assert the shown URL contains neither `wy=` nor `wa=`, and the iframe `srcdoc` contains `style="flex-grow: 0"`, `style="flex-grow: 100"`, and `text-align: center`. No teardown needed.
- [ ] `streamlit/tests/test_guided_message_position.py`, test `test_send_without_background_hides_controls_and_omits_url_params`: run with `guided_g_background=""`; assert `len(at.slider) == 0`, `len(at.get("button_group")) == 0`, and the shown URL contains neither `wy=` nor `wa=`. No teardown needed.
- [ ] `streamlit/tests/test_guided_message_position.py`, test `test_position_translations_exist_in_english_and_chinese`: load `Path(__file__).resolve().parents[1] / "translations.json"`, assert each exact `en` and `zh` value from the six `guided.flow.position.*` keys listed above. No teardown needed.
- [ ] `streamlit/tests/test_theme_config.py`, test `test_screens_add_no_new_inline_colour_values`: run unchanged against the modified `guided_greeting.py`; it proves no screen colour literal was added. No teardown needed.
- [ ] Existing guided tests listed in the Verify block pass unchanged; the final pipeline runs `python -m pytest -q` for the whole suite.

**Verify:**
```bash
python -m pytest streamlit/tests/test_guided_message_position.py streamlit/tests/test_guided_greeting.py streamlit/tests/test_guided_background_fallback.py streamlit/tests/test_guided_download_stamp.py streamlit/tests/test_letter_position.py streamlit/tests/test_theme_config.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Risks
- Link decoding may break compact/old `mc` links while adding `wy`/`wa`; Phase 1’s `test_link_safety.py` run and the new old-link test catch this.
- URL default tests may fail if `wy=0` or `wa=c` is written; Phase 1/Phase 2 default tests catch this.
- `build_greeting_qr` may drop the new arguments or change its return tuple; Phase 2’s builder test and existing `test_greeting_qr_builder.py` catch this.
- Streamlit widget state may not update the letter/URL, or stale values may leak into a no-background letter; Phase 3’s three AppTests catch this.
- Adding controls may break existing guided-flow element expectations; the relevant guided tests and final suite catch this.
- A colour literal could slip into the screen change; `test_theme_config.py::test_screens_add_no_new_inline_colour_values` catches this.

## Open questions
None.

## Hand back
When every phase is built and its Verify block passes:
1. Create `sdlc/features/014-message-position-piece-2-move-the/build-log.md` with one section per phase, in order. Head each
   one `## Phase <n>: <title>`, then list the files changed, the Verify command
   you ran and its result, and any deviation from this plan (or "none").
2. Commit it and push it to `feature/014-message-position-piece-2-move-the`.

Commit only this plan's targets and `build-log.md`. Leave every other file alone,
including other features' documents under `sdlc/features/`, even for formatting;
verification fails on any file outside the targets.

The pipeline waits for this file. Once it has a section for every phase, it
verifies the whole branch and opens the pull request.

