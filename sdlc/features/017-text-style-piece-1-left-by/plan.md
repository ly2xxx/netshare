<!-- sdlc stage=plan model=deepseek-v4.1-flash:cloud from=intent.md,spec.md,docs/text-style.md#rules-for-every-piece,docs/text-style.md#facts-the-plan-must-not-guess,docs/text-style.md#piece-1@6292c63 -->
## Approach
Change the alignment default at its four sources—letter positioning, greeting/QR creation, URL encode/decode, and the guided Send step—while leaving explicit `center` and `right` untouched. Split the work into core data/display/URL changes and guided-screen changes so each review gate proves one coherent layer.

## Coverage

| Done when (intent.md) | Spec behaviours | Phase |
| :-- | :-- | :-- |
| A background letter with a missing or unknown alignment is left aligned: `letter_position({})` returns `(0, "left")`, and the default letter body has `text-align: left`. | 1, 2, 3, 4, 5, 6, 18 | 1 |
| `create_holiday_greeting` and `build_greeting_qr` default `text_align` to `"left"`, and `create_holiday_greeting` adds `text_align` only when it is not `"left"`. | 7, 8, 9, 10, 11 | 1 |
| A greeting URL encodes center as `wa=c` and right as `wa=r`, and writes no `wa` for left; decoding sets `text_align` only for `wa=c` (`center`) or `wa=r` (`right`), while `wa=l`, a missing `wa`, and other values leave it out. | 12, 13, 14, 15, 16, 17 | 1 |
| The Send step’s alignment control starts on `left`, its local default is `left`, and its default URL has no `wa`. | 19, 20, 21, 22, 23, 24, 25, 26 | 2 |
| The existing letter, dear-letter, message-position-link, and guided-message-position tests are updated for left defaults—including `letter_position({}) == (0, "left")`, `text-align: left`, and the link case `(35, "left", "wy=35", "wa=")`—and new tests cover `wa=c` decoding to `center`, `text_align="center"` encoding `wa=c`, and the Send step’s left default. | 1–6, 10–17, 19–27 | 1, 2 |
| The existing tests still pass. | 27 | 1, 2 |

## Phase 1: Core left defaults, display, and links
<!-- phase: 1 -->
<!-- targets: streamlit/qr/display.py, streamlit/greeting_formats.py, streamlit/tabs/components.py, streamlit/tests/test_letter_position.py, streamlit/tests/test_letter_dear.py, streamlit/tests/test_message_position_link.py, streamlit/tests/test_text_style_left_default.py -->
<!-- frozen: streamlit/tests/test_guided_message_position.py, streamlit/tests/test_guided_greeting.py, streamlit/tests/test_greeting_qr_builder.py, streamlit/tests/test_message_position_builder.py -->

**Goal:** Background letters, greeting creation, QR building, and greeting URLs default to left while explicit center/right still render and round-trip.

**Changes:**
- `streamlit/qr/display.py`: in `def letter_position(greeting: Dict) -> tuple[int, str]`, keep the existing `text_y` clamping logic unchanged, but set `align = "left"` when `greeting.get("text_align")` is not in `("left", "center", "right")`. Explicit `"left"`, `"center"`, and `"right"` continue to return themselves. `display_greeting_letter` needs no structural change; it already applies the returned alignment to background `.letter-to` and `.letter-body`.
- `streamlit/greeting_formats.py`: change `create_holiday_greeting` exactly to `def create_holiday_greeting(from_name: str, to_name: str, message: str, theme: str = "general", background: str = "", text_y: int = 0, text_align: str = "left") -> Dict`, and replace `if text_align != "center": greeting["text_align"] = text_align` with `if text_align != "left": greeting["text_align"] = text_align`. Keep `text_y` behavior unchanged.
- `streamlit/greeting_formats.py`: in `def encode_greeting_to_url(greeting: Dict, base_url: str = GREETING_APP_URL) -> str`, replace the current `wa=l` / `wa=r` block with: `text_align = greeting.get("text_align")`; if `text_align == "center"` set `params["wa"] = "c"`; elif `text_align == "right"` set `params["wa"] = "r"`; do not write `wa` for `"left"`, absent, or any other value. Keep the existing `wy` block unchanged.
- `streamlit/greeting_formats.py`: in `def decode_greeting_from_url(query_params: Dict) -> Optional[Dict]`, keep `_ALIGN_PARAMS = {"l": "left", "c": "center", "r": "right"}` exactly. Resolve `text_align = _ALIGN_PARAMS.get(_message_position_param(query_params, "wa"))` and set `greeting["text_align"] = text_align` only when `text_align in ("center", "right")`. Do not add `text_align` for `wa=l`, missing `wa`, unknown `wa`, or an empty `wa`.
- `streamlit/tabs/components.py`: change `def build_greeting_qr(from_name: str, to_name: str, message: str, theme: str, background: str = "", visible_message: str = "", all_sides: bool = False, text_y: int = 0, text_align: str = "left") -> Tuple[str, bytes, dict]`. It continues to pass `text_align` to `create_holiday_greeting` unchanged.
- `streamlit/tests/test_letter_position.py`: update the existing default/background render assertions so `letter_position({})` and unknown values return `(0, "left")`, and default background `.letter-to` / `.letter-body` styles contain `text-align: left`. Keep explicit center/right cases expecting center/right.
- `streamlit/tests/test_letter_dear.py`: update the default background DEAR and Friend/escape expected HTML strings from `text-align: center` to `text-align: left`. Keep any explicit alignment cases.
- `streamlit/tests/test_message_position_link.py`: change the existing link case to `(35, "left", "wy=35", "wa=")` and update the decode/encode cases for `wa=c` → `center`, `wa=r` → `right`, `wa=l`/missing/other → no key, and `text_align="center"` → `wa=c`.
- `streamlit/tests/test_text_style_left_default.py`: new focused tests for creation, QR default, and URL round-trips, using `urllib.parse.urlparse` and `parse_qs`. No processes, files, threads, or network.

**Definition of done:**
- [ ] `streamlit/tests/test_letter_position.py`, existing default tests and explicit alignment tests: assert `letter_position({}) == (0, "left")`, `letter_position({"text_align": "unknown"}) == (0, "left")`, center/right unchanged, and default background `.letter-to` / `.letter-body` render with `text-align: left`. Teardown: none; pure function and existing render-capture fixture only.
- [ ] `streamlit/tests/test_letter_dear.py`, existing DEAR/Friend/escape default cases: expected HTML contains `text-align: left` for `.letter-to` and `.letter-body`. Teardown: none.
- [ ] `streamlit/tests/test_message_position_link.py`, existing link round-trip case: assert `(35, "left", "wy=35", "wa=")`; assert decoding `wa=c` gives `text_align="center"`, encoding `text_align="center"` gives `wa=c`, encoding right gives `wa=r`, and left/missing/`wa=l`/other values produce no `wa` or no `text_align` key as applicable. Teardown: none.
- [ ] `streamlit/tests/test_text_style_left_default.py::test_create_holiday_greeting_left_default_omits_key`: assert no `"text_align"` key when omitted or `"left"`; assert `"center"` and `"right"` are stored. Teardown: none.
- [ ] `streamlit/tests/test_text_style_left_default.py::test_build_greeting_qr_left_default_has_no_wa`: call `build_greeting_qr("A", "B", "hi", "general")`, parse its returned URL, and assert `"wa"` is absent; call with `text_align="center"` and assert `wa=c`. No teardown; only in-memory PNG bytes.
- [ ] `streamlit/tests/test_text_style_left_default.py::test_encode_decode_center_right_and_left_default`: encode `center` → `wa=c`, `right` → `wa=r`, `left`/absent → no `wa`; decode `wa=c` → `center`, `wa=r` → `right`, `wa=l`/missing/other → no `"text_align"` key. Use `{"m": ["hi"]}` as the required message parameter. Teardown: none.

**Verify:**
```bash
python -m pytest streamlit/tests/test_letter_position.py streamlit/tests/test_letter_dear.py streamlit/tests/test_message_position_link.py streamlit/tests/test_text_style_left_default.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Phase 2: Guided Send step defaults to left
<!-- phase: 2 -->
<!-- targets: streamlit/tabs/guided_greeting.py, streamlit/tests/test_guided_message_position.py, streamlit/tests/test_guided_left_default.py -->
<!-- frozen: streamlit/qr/display.py, streamlit/greeting_formats.py, streamlit/tabs/components.py, streamlit/tests/test_letter_position.py, streamlit/tests/test_letter_dear.py, streamlit/tests/test_message_position_link.py, streamlit/tests/test_text_style_left_default.py -->

**Goal:** The guided Send step initializes, displays, and generates with left alignment by default, while explicit center/right still produce `wa=c`/`wa=r`.

**Changes:**
- `streamlit/tabs/guided_greeting.py`: in `def _init_fields() -> None`, change `st.session_state.setdefault("guided_g_text_align", "center")` to `st.session_state.setdefault("guided_g_text_align", "left")`.
- `streamlit/tabs/guided_greeting.py`: in `def _render_generate_step() -> None`, change the local initializer `text_align = "center"` to `text_align = "left"`. In the background `st.segmented_control(...)` call, keep `options=["left", "center", "right"]`, `required=True`, and `key="guided_g_text_align_input"`, but change `default=st.session_state.get("guided_g_text_align", "center")` to `default=st.session_state.get("guided_g_text_align", "left")`. After the control call, replace any `None` fallback `text_align = "center"` with `text_align = "left"`.
- `streamlit/tabs/guided_greeting.py`: where the existing code builds the `position` mapping passed as `**position` to `components.build_greeting_qr`, include `"text_align": text_align` only when `text_align != "left"`. For `"left"`, omit the key entirely. Keep existing `background` and `text_y` keys unchanged.
- `streamlit/tabs/guided_greeting.py`: where the existing code builds the letter dict passed to `display_greeting_letter`, include `"text_align": text_align` only when `text_align != "left"`; omit it for left. With no background, do not add `text_align`.
- `streamlit/tests/test_guided_message_position.py`: update the existing default render assertion from `text-align: center` to `text-align: left` for the background letter. Add assertions that the default Send-step URL has no `wa`, and that selecting center/right produces `wa=c`/`wa=r`. Use the file’s existing `AppTest` fixture and URL extraction pattern; do not start servers.
- `streamlit/tests/test_guided_left_default.py`: new unit test for `_init_fields` using monkeypatch, no AppTest, no files, no network.

**Definition of done:**
- [ ] `streamlit/tests/test_guided_left_default.py::test_init_fields_text_align_defaults_left`: monkeypatch `guided_greeting.get_seasonal_demo` to return `SimpleNamespace(from_name="A", to_name="B", message="hi")`, monkeypatch `guided_greeting.st.session_state` to `{}`, call `guided_greeting._init_fields()`, and assert `guided_greeting.st.session_state["guided_g_text_align"] == "left"`. Monkeypatch teardown restores `st.session_state` and `get_seasonal_demo`.
- [ ] `streamlit/tests/test_guided_message_position.py`, updated default background render test: the generated/rendered background letter has `.letter-to` and `.letter-body` with `text-align: left` instead of center. Use the existing fixture teardown; no new processes.
- [ ] `streamlit/tests/test_guided_message_position.py::test_send_step_left_default_has_no_wa`: using the existing background AppTest flow, assert the segmented control with key `guided_g_text_align_input` has value `"left"` and the generated URL has no `wa` query parameter. Use the existing URL extraction in that file.
- [ ] `streamlit/tests/test_guided_message_position.py::test_send_step_center_right_still_encode`: using the same fixture, set the control to `"center"`, generate, and assert `wa=c`; then set `"right"`, generate, and assert `wa=r`. Teardown is the existing AppTest fixture.
- [ ] `streamlit/tests/test_guided_message_position.py::test_send_step_no_background_default_has_no_wa`: using the existing no-background flow, generate and assert the URL has no `wa`. Teardown is the existing AppTest fixture.

**Verify:**
```bash
python -m pytest streamlit/tests/test_guided_message_position.py streamlit/tests/test_guided_left_default.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Risks
- Old links with `wa=l` or no `wa` must now show left and leave `text_align` out; Phase 1’s decode tests and letter render tests catch a regression.
- Explicit center/right may accidentally be dropped or mis-encoded; Phase 1’s `wa=c`/`wa=r` round-trip tests catch this.
- Other existing tests may still assert center as the default; the final full-suite run catches anything outside the named tests.
- The guided Send step may accidentally pass `"left"` through as a key, creating a URL style the rest of the system treats as non-default; Phase 2’s no-`wa` assertion catches this.
- Guided session state from a previous center selection could override the new default; Phase 2’s `_init_fields` test and default control assertion catch this.

## Open questions
None.

## Hand back
When every phase is built and its Verify block passes:
1. Create `sdlc/features/017-text-style-piece-1-left-by/build-log.md` with one section per phase, in order. Head each
   one `## Phase <n>: <title>`, then list the files changed, the Verify command
   you ran and its result, and any deviation from this plan (or "none").
2. Commit it and push it to `feature/017-text-style-piece-1-left-by`.

Commit only this plan's targets and `build-log.md`. Leave every other file alone,
including other features' documents under `sdlc/features/`, even for formatting;
verification fails on any file outside the targets.

The pipeline waits for this file. Once it has a section for every phase, it
verifies the whole branch and opens the pull request.

