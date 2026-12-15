<!-- sdlc stage=plan model=deepseek-v4.1-flash:cloud from=intent.md,spec.md,docs/airmail-redesign.md#rules-for-every-piece,docs/airmail-redesign.md#facts-the-plan-must-not-guess,docs/airmail-redesign.md#done,docs/airmail-redesign.md#piece-3@5f82eee -->
## Approach
Retire the Create tab path and move its one-off capabilities into the existing four-step flow: keep legacy links working through a legacy tab order, prefill once from URL parameters, preserve video/private backgrounds in Look, pass the all-sides choice from Send to QR generation, and give the funnel the same stepper/navigation row. Tests stay in pytest and AppTest, reusing existing keys and helpers.

## Coverage

| Done when (intent.md) | Spec behaviours | Phase |
| :-- | :-- | :-- |
| The Create Greeting tab and its now-unused helpers are gone; `?tab=create` and `?_tab=1` open Write a card, and `?_tab=2` still opens Scan. | 1, 2, 3, 4, 30, 31, 32 | 1, 3 |
| A link carrying `from`, `to`, `message`, `theme`, or `background` prefills the Write a card fields once and opens Words; an unknown background produces a warning, a private `keep/` background is kept, and `url` is appended to the message. | 5, 6, 7, 8, 9, 10, 11, 12, 13, 14 | 1 (behaviour 5), 2 |
| Look offers “Use a video link”; only a valid URL is used, a valid URL survives a visit to Look, and linked video/private backgrounds are not overwritten by the background selectbox unless the person changes it. | 15, 16, 17, 18, 19, 20, 21 | 3 |
| Send offers “Print the label on all four sides” and the choice reaches QR generation. | 22, 23, 24 | 3 |
| The guided funnel uses the same stepper and navigation row, shows no progress bar or “Step n of 4” caption, and keeps Next disabled while the funnel step’s required fields are missing. | 25, 26, 27, 28, 29, 33 | 4 |
| The existing tests still pass. | 34 | 1, 2, 3, 4 |

## Phase 1: Retire Create tab and keep legacy links working
<!-- phase: 1 -->
<!-- targets: streamlit/utils/navigation.py, streamlit/app.py, streamlit/tabs/create_tab.py, streamlit/tabs/guided_greeting.py, streamlit/tests/test_navigation.py, streamlit/tests/test_create_tab_retirement.py -->
<!-- frozen: streamlit/tests/test_app_navigation.py, streamlit/tests/test_greeting_qr_builder.py, streamlit/tests/test_guided_greeting.py, streamlit/tests/test_guided_funnel.py, streamlit/tests/test_stationery.py, streamlit/tests/test_theme_config.py -->

**Goal:** The Create tab file is gone, `ALL_TABS` no longer contains `"create"`, and legacy numeric/name links still resolve to Write a card or Scan.

**Changes:**
- `streamlit/utils/navigation.py`: set `ALL_TABS = ["demo", "scan", "examples", "funnel", "batch", "about"]` and add `LEGACY_TAB_ORDER = ["demo", "create", "scan", "examples", "funnel", "batch", "about"]`. Add a private `_first_text(value: Any) -> str` that returns the first list/tuple item when needed, returns `""` for `None`, and otherwise returns `str(value).strip()`. In `_resolve`, use `_first_text`; for digits, index `LEGACY_TAB_ORDER`, not `ALL_TABS`; after indexing, map `"create"` to `"demo"`; also map a literal `"create"` to `"demo"`; return the key only if it is in `visible`. In `initial_tab`, resolve `_tab`, then `tab`; if neither resolves, return `"demo"` when `_first_text(params.get("from"))` or `_first_text(params.get("message"))` is non-empty and `"demo"` is visible; only then try `remembered`; final fallback is `"demo"`.
- `streamlit/app.py`: remove `create_tab` from the `from tabs import ...` line; remove the `"create": _("app.tabs.create")` label-map entry; remove the `"create": create_tab.render` renderer-map entry. Do not change the `st.tabs` contract or `_remember_tab`.
- `streamlit/tabs/create_tab.py`: delete the file.
- `streamlit/tabs/guided_greeting.py`: change `_render_theme_step(emoji: str) -> None` to `_render_theme_step() -> None`; remove the unused `emoji` argument from the `render_step` call.
- `streamlit/tests/test_navigation.py`: update `test_all_tabs_and_visible_tabs` and `test_legacy_integer_indexes` to the new lists and mappings; add `test_from_or_message_opens_demo_before_remembered`.
- `streamlit/tests/test_create_tab_retirement.py`: new source-contract/signature test file.

**Definition of done:**
- [ ] `streamlit/tests/test_navigation.py`, `test_all_tabs_and_visible_tabs`: asserts `ALL_TABS == ["demo", "scan", "examples", "funnel", "batch", "about"]`, `visible_tabs(False) == ["demo", "scan", "examples", "funnel", "about"]`, and `visible_tabs(True) == ALL_TABS`.
- [ ] `streamlit/tests/test_navigation.py`, `test_legacy_integer_indexes`: asserts `initial_tab({"_tab": "2"}, visible_tabs(False)) == "scan"`, `initial_tab({"tab": 1}, visible_tabs(False)) == "demo"`, and `initial_tab({"tab": "create"}, visible_tabs(False)) == "demo"`.
- [ ] `streamlit/tests/test_navigation.py`, `test_from_or_message_opens_demo_before_remembered`: asserts `initial_tab({"from": "A"}, visible_tabs(False), remembered="about") == "demo"`, the same for `{"message": "Hi"}`, and that `{"_tab": "scan", "from": "A"}` still resolves to `"scan"`. No teardown needed; pure dict calls.
- [ ] `streamlit/tests/test_create_tab_retirement.py`, `test_create_tab_file_is_absent`: uses `Path(__file__).resolve().parents[2] / "streamlit" / "tabs" / "create_tab.py"` and asserts `not path.exists()`.
- [ ] `streamlit/tests/test_create_tab_retirement.py`, `test_app_source_has_no_create_tab_reference`: reads `streamlit/app.py` as UTF-8 and asserts `"create_tab" not in source` and `'"create":' not in source`.
- [ ] `streamlit/tests/test_create_tab_retirement.py`, `test_theme_step_has_no_emoji_parameter`: imports `tabs.guided_greeting` and asserts `"emoji" not in inspect.signature(guided_greeting._render_theme_step).parameters`. No teardown; import-only test.

**Verify:**
```bash
python -m pytest streamlit/tests/test_navigation.py streamlit/tests/test_create_tab_retirement.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Phase 2: Prefill Write a card from link parameters
<!-- phase: 2 -->
<!-- targets: streamlit/utils/wizard.py, streamlit/tabs/demo_tab.py, streamlit/translations.json, streamlit/tests/test_wizard.py, streamlit/tests/test_guided_greeting.py -->
<!-- frozen: streamlit/tests/test_navigation.py, streamlit/tests/test_create_tab_retirement.py, streamlit/tests/test_app_navigation.py, streamlit/tests/test_greeting_qr_builder.py, streamlit/tests/test_guided_funnel.py, streamlit/tests/test_stationery.py, streamlit/tests/test_theme_config.py -->

**Goal:** URL parameters fill the guided greeting fields exactly once, open Words (`guided_step == 2`), append `url` to `message`, and show a warning for a rejected background.

**Changes:**
- `streamlit/utils/wizard.py`: add `_param_text(params: Mapping, key: str) -> str` using the same first-list-item/trim rules as navigation. Add `def prefill_from_params(state: MutableMapping[str, Any], params: Mapping, gifs: Sequence[str], kept: Sequence[str]) -> list[str]:`. Return `[]` immediately when `state.get("guided_prefilled")` is truthy. Return `[]` without setting `guided_prefilled` when none of `from`, `to`, `message`, `url`, `theme`, `background` has a non-empty text value. Set `state["guided_g_from"]`, `["guided_g_to"]`, `["guided_g_theme"]` only for non-empty params; set `state["guided_g_message"] = message + ("\n" + url if url else "")` only when `message` is non-empty. For non-empty `background`: if it is in `gifs`, or in `kept`, or `is_http_url(background)` is true, set `state["guided_g_background"] = background`; otherwise append `_("guided.flow.background_rejected").format(background=background)` to warnings and leave the field unchanged. After processing any relevant param, set `state["guided_prefilled"] = True` and `state["guided_step"] = 2`; return warnings. Import `get_text as _` from `i18n`.
- `streamlit/tabs/demo_tab.py`: import `prefill_from_params` from `utils.wizard`, `get_available_gifs` from the same module already used by `guided_greeting`, and `get_available_backgrounds` from `utils.file_utils`. In `render()`, after ensuring a greeting path exists via `_start_greeting()` when `guided_path` is absent, call `prefill_from_params(st.session_state, st.query_params, get_available_gifs(), get_available_backgrounds())`; for each returned warning call `st.warning(warning)` before rendering the stepper.
- `streamlit/translations.json`: add `guided.flow.background_rejected` in both `en` and `zh`; en: `"That background link was not used: {background}"`, zh: `"未使用该背景链接：{background}"`.
- `streamlit/tests/test_wizard.py`: add pure tests for fields, `url` append, omission, once-only, unknown background, and private `keep/` preservation.
- `streamlit/tests/test_guided_greeting.py`: add AppTest coverage that sets `at.query_params["from"] = "A"` etc. before `at.run()` and asserts the Words widgets show those values, plus a warning test.

**Definition of done:**
- [ ] `streamlit/tests/test_wizard.py`, `test_prefill_from_params_sets_fields_appends_url_and_opens_words`: calls `prefill_from_params(state, {"from": "A", "to": "B", "message": "Hi", "url": "https://e.test", "theme": "general", "background": "Christmas-Animation1.gif"}, ["Christmas-Animation1.gif"], [])`; asserts the five `guided_g_*` fields, `guided_g_message == "Hi\nhttps://e.test"`, `guided_prefilled is True`, `guided_step == 2`, and `warnings == []`. No teardown; plain dicts.
- [ ] `streamlit/tests/test_wizard.py`, `test_prefill_from_params_runs_once_and_leaves_omitted_fields`: seeds `guided_g_to = "Old"`, calls once with `from`, then calls again with different params; asserts the second call returns `[]` and the state dict is unchanged. No teardown.
- [ ] `streamlit/tests/test_wizard.py`, `test_prefill_unknown_background_warns_without_setting_and_private_kept_is_kept`: for `{"background": "missing.gif"}` asserts `"guided_g_background" not in state` and returned warnings are non-empty; for `{"background": "keep/letter-background-design-01.jpg"}` with `kept=["keep/letter-background-design-01.jpg"]` asserts the field is set and warnings are empty. No teardown.
- [ ] `streamlit/tests/test_guided_greeting.py`, `test_url_params_prefill_words_step`: create the existing AppTest helper, set `at.query_params["from"] = "A"`, `["to"] = "B"`, `["message"] = "Hi"` before `at.run()`, then assert `at.session_state["guided_step"] == 2` and `at.text_input(key="guided_g_from_input").value == "A"`, same for `to` and `message`. No teardown; in-process AppTest.
- [ ] `streamlit/tests/test_guided_greeting.py`, `test_unknown_prefill_background_shows_warning`: set `at.query_params["background"] = "missing.gif"` before `at.run()`, then assert `at.warning` is non-empty and `"not used"` appears in `at.warning[0].value`. No teardown.

**Verify:**
```bash
python -m pytest streamlit/tests/test_wizard.py streamlit/tests/test_guided_greeting.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Phase 3: Look video links and Send all-sides choice
<!-- phase: 3 -->
<!-- targets: streamlit/tabs/components.py, streamlit/tabs/guided_greeting.py, streamlit/translations.json, streamlit/tests/test_greeting_qr_builder.py, streamlit/tests/test_guided_greeting.py, streamlit/tests/test_background_url.py -->
<!-- frozen: streamlit/tests/test_navigation.py, streamlit/tests/test_create_tab_retirement.py, streamlit/tests/test_wizard.py, streamlit/tests/test_app_navigation.py, streamlit/tests/test_guided_funnel.py, streamlit/tests/test_stationery.py, streamlit/tests/test_theme_config.py -->

**Goal:** Look can accept a valid video URL and keeps linked video/private backgrounds, while Send passes the four-sides checkbox value into `build_greeting_qr`.

**Changes:**
- `streamlit/tabs/components.py`: add `def check_background_url(url) -> tuple[str | None, str]:`. Copy the validation branch of `validate_custom_url_callback` into it, keeping the existing `is_web_url` and `classify_background(...)` calls and converter arguments unchanged; replace writes to `custom_url_validation_status`/`custom_url_validation_message` with `return (status, message)`. Empty/whitespace input returns `(None, "")`; invalid returns `("invalid", _("guided.flow.video_url_invalid"))`; valid returns `("valid", _("guided.flow.video_url_valid"))`. Delete `render_qr_generation_flow`, `render_theme_selector`, and `validate_custom_url_callback`.
- `streamlit/tabs/guided_greeting.py`: add `_background_none_label()` returning the same `_()` call already used for the no-background option, `_background_video_label()` returning `_("guided.flow.use_video_link")`, and `_on_background_select_change() -> None` that reads `st.session_state["guided_g_background_select"]`; if it equals the video label, return without changing `guided_g_background`; otherwise set `guided_g_background` to `""` for the no-background label or to the selected gif name. In `_render_background_step`, build `options = [none_label] + get_available_gifs() + [video_label]`; choose `index` from the stored gif or no-background value, or the video option when `components.check_background_url(stored)[0] == "valid"`; render `st.selectbox(..., key="guided_g_background_select", on_change=_on_background_select_change)`; when the video option is selected, render `st.text_input(_("guided.flow.video_url"), key="guided_g_video_url_input")`, call `components.check_background_url`, set `guided_g_background` only when the status is `"valid"`, and show the returned message with `st.success` for valid or `st.warning` for invalid.
- `streamlit/tabs/guided_greeting.py`: in `_render_generate_step`, render `st.checkbox(_("guided.flow.all_sides"), key="guided_g_all_sides_input")` before building and pass `all_sides=bool(st.session_state.get("guided_g_all_sides_input", False))` to `components.build_greeting_qr`.
- `streamlit/translations.json`: add `guided.flow.use_video_link` = `"Use a video link"` / `"使用视频链接"`, `guided.flow.video_url` = `"Video URL"` / `"视频链接"`, `guided.flow.video_url_valid` = `"Video link looks good."` / `"视频链接有效。"`, `guided.flow.video_url_invalid` = `"Enter a valid video URL."` / `"请输入有效的视频链接。"`, and `guided.flow.all_sides` = `"Print the label on all four sides"` / `"在四边打印标签"`.
- `streamlit/tests/test_greeting_qr_builder.py`: delete `test_render_qr_generation_flow_calls_build_greeting_qr`.
- `streamlit/tests/test_guided_greeting.py`: update the background test to expect the video option; add AppTest tests for valid/invalid video URLs, private preservation, gif selection, and the all-sides checkbox.
- `streamlit/tests/test_background_url.py`: new pure tests for `check_background_url` and absence of deleted helpers.

**Definition of done:**
- [ ] `streamlit/tests/test_background_url.py`, `test_check_background_url_empty_invalid_valid`: asserts `components.check_background_url("") == (None, "")`, `components.check_background_url("not-a-url")[0] == "invalid"`, and `components.check_background_url("https://www.youtube.com/watch?v=dQw4w9WgXcQ")[0] == "valid"`. No teardown.
- [ ] `streamlit/tests/test_background_url.py`, `test_old_component_helpers_are_absent`: asserts `not hasattr(components, "render_qr_generation_flow")`, `not hasattr(components, "render_theme_selector")`, and `not hasattr(components, "validate_custom_url_callback")`. No teardown.
- [ ] `streamlit/tests/test_guided_greeting.py`, `test_look_background_select_has_video_option_and_video_input`: opens Look with the existing helpers, asserts `"Use a video link" in at.selectbox(key="guided_g_background_select").options`, selects it with `.set_value("Use a video link").run()`, and asserts `at.text_input(key="guided_g_video_url_input")` exists. No teardown; in-process AppTest.
- [ ] `streamlit/tests/test_guided_greeting.py`, `test_valid_video_url_sets_background_and_survives_look`: set the video input to `"https://www.youtube.com/watch?v=dQw4w9WgXcQ"`, run, assert `guided_g_background` equals that URL; rerun Look without changing the selectbox and assert it is unchanged. No teardown.
- [ ] `streamlit/tests/test_guided_greeting.py`, `test_invalid_video_url_is_not_used`: set the video input to `"not-a-url"`, run, and assert `guided_g_background` is not set to `"not-a-url"`. No teardown.
- [ ] `streamlit/tests/test_guided_greeting.py`, `test_private_keep_background_survives_look`: set `guided_g_background = "keep/letter-background-design-01.jpg"`, render Look, and assert it is unchanged. No teardown.
- [ ] `streamlit/tests/test_guided_greeting.py`, `test_background_select_change_sets_gif`: opens Look, sets `guided_g_background_select` to `"Christmas-Animation1.gif"`, runs, and asserts `guided_g_background == "Christmas-Animation1.gif"`. No teardown.
- [ ] `streamlit/tests/test_guided_greeting.py`, `test_send_all_sides_checkbox_passes_true_and_default_false`: monkeypatch `components.build_greeting_qr` with a recorder returning `("url", b"\x89PNG\r\n\x1a\n", {})`, open Send, assert the unchecked/missing call has `all_sides is False`; check `guided_g_all_sides_input`, rerun, assert the latest call has `all_sides is True`. Use pytest `monkeypatch` so teardown is automatic.

**Verify:**
```bash
python -m pytest streamlit/tests/test_background_url.py streamlit/tests/test_greeting_qr_builder.py streamlit/tests/test_guided_greeting.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Phase 4: Shared funnel stepper and navigation row
<!-- phase: 4 -->
<!-- targets: streamlit/tabs/demo_tab.py, streamlit/translations.json, streamlit/tests/test_guided_funnel.py, streamlit/tests/test_guided_greeting.py -->
<!-- frozen: streamlit/tests/test_navigation.py, streamlit/tests/test_create_tab_retirement.py, streamlit/tests/test_wizard.py, streamlit/tests/test_background_url.py, streamlit/tests/test_greeting_qr_builder.py, streamlit/tests/test_app_navigation.py, streamlit/tests/test_stationery.py, streamlit/tests/test_theme_config.py -->

**Goal:** The funnel path shows the airmail stepper and the same Back/Next/Start over row as the greeting path, with no progress bar or “Step n of 4” caption, and Start over restores the seasonal sample `from`.

**Changes:**
- `streamlit/translations.json`: add `guided.flow.funnel_steps.content` = `"Content"` / `"内容"`, `guided.flow.funnel_steps.offer` = `"Offer"` / `"优惠"`, `guided.flow.funnel_steps.branding` = `"Branding"` / `"品牌"`, and `guided.flow.funnel_steps.generate` = `"Get QR"` / `"生成二维码"`.
- `streamlit/tabs/demo_tab.py`: add `_funnel_step_labels() -> list[str]` returning those four translated labels in `FUNNEL_STEPS` order. Add `_missing_funnel_fields(step: int) -> list[str]` by extracting the exact per-step `fields` dictionaries currently built in `_render_funnel_path`'s missing-fields branch and returning `wizard.missing_funnel_fields(fields)`. Change `_can_go_next()` to use the active path: for `guided_path == "funnel"` return `not _missing_funnel_fields(wizard.get_step(st.session_state))`; for the greeting path keep the existing Words rule and otherwise `True`. Change `_render_navigation(step)` to choose `_funnel_step_labels()` for the funnel path and `_step_labels()` for greeting when computing the next label, keep keys `guided_back_btn`, `guided_next_btn`, `guided_start_over_btn`, and set the Start over button `on_click` to `_start_over`.
- `streamlit/tabs/demo_tab.py`: add `_start_over() -> None` that reads the current `guided_path`, calls `wizard.reset_guided(st.session_state)`, restores `guided_path` and `guided_step = 0`, and for the greeting path sets `guided_g_from = get_seasonal_demo()["from"]` using `from utils.demo_data import get_seasonal_demo`.
- `streamlit/tabs/demo_tab.py`: replace `_render_funnel_path()`'s `st.progress` and `guided.progress` caption and its three-column Back/Next/Start over row with `st.markdown(stepper_html(_funnel_step_labels(), step), unsafe_allow_html=True)`, `guided_funnel.render_step(step)`, the existing missing-fields warning computed from `_missing_funnel_fields(step)`, `_render_navigation(step)`, and then the existing tertiary `guided_choose_greeting_btn`. Keep no `st.progress` call and no `guided.progress` caption.
- `streamlit/tests/test_guided_funnel.py`: update `test_chooser_starts_funnel_content_step` and add/update tests for stepper labels, absent progress/caption, shared button keys, and Next disabled/enabled by required fields.
- `streamlit/tests/test_guided_greeting.py`: update the Start over test to assert `guided_g_from == get_seasonal_demo()["from"]`.

**Definition of done:**
- [ ] `streamlit/tests/test_guided_funnel.py`, `test_funnel_uses_stepper_and_shared_navigation_without_progress`: uses `_open_funnel()`, asserts the funnel markdown contains `qg-steps`, `"Content"`, and `"Get QR"`; asserts there is no progress element (`at.get("progress") == []` or the equivalent existing AppTest accessor) and `"Step 1 of 4"` is absent; asserts `at.button(key="guided_back_btn")`, `at.button(key="guided_next_btn")`, and `at.button(key="guided_start_over_btn")` exist. No teardown; in-process AppTest.
- [ ] `streamlit/tests/test_guided_funnel.py`, `test_funnel_next_disabled_until_required_fields`: opens funnel content, asserts `at.button(key="guided_next_btn").disabled is True` with the content field empty; sets the required content field through the existing `_set(at, ...)` helper, runs, and asserts `disabled is False`. No teardown.
- [ ] `streamlit/tests/test_guided_funnel.py`, `test_funnel_step_render_has_no_step_caption`: steps the funnel to content/offer/branding/generate using the existing helpers and asserts the `"Step n of 4"` caption string is absent and no `st.progress` value is rendered. No teardown.
- [ ] `streamlit/tests/test_guided_greeting.py`, `test_start_over_clears_only_guided_keys`: after using `guided_start_over_btn`, asserts the existing guided-key clearing assertions still hold and that `guided_g_from == get_seasonal_demo()["from"]`. No teardown; in-process AppTest.

**Verify:**
```bash
python -m pytest streamlit/tests/test_guided_funnel.py streamlit/tests/test_guided_greeting.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Risks
- Legacy numeric tab indexes can shift silently if `_resolve` uses the new `ALL_TABS`; phase 1 tests pin `?_tab=1` to Write a card and `?_tab=2` to Scan.
- Prefill can clobber normal auto-start greeting state; phase 2 tests pin the no-params no-op and once-only behaviour.
- The Look selectbox can overwrite a valid video URL or private `keep/` background on every render; phase 3 AppTest tests pin preservation unless the selectbox changes.
- `check_background_url` can drift from the old Create-tab validation; phase 3 tests pin empty/invalid/valid statuses.
- The funnel Next button can stay enabled while required fields are missing; phase 4 tests pin disabled/enabled states and the shared button keys.
- Deleting `create_tab.py` and unreferenced component helpers can leave imports broken; phase 1 and phase 3 tests assert absence and the existing suite runs in final verification.

## Open questions
- New translation key names are chosen as `guided.flow.use_video_link`, `guided.flow.video_url`, `guided.flow.video_url_valid`, `guided.flow.video_url_invalid`, `guided.flow.all_sides`, and `guided.flow.background_rejected`; assumption: rename consistently if the reviewer prefers different names.
- `check_background_url` returns a translated message string and an empty string when status is `None`; assumption follows the spec open question.
- `initial_tab` gives a valid explicit `_tab`/`tab` precedence over `from`/`message`, then selects `"demo"` for non-empty `from` or `message`, then falls back to `remembered`; assumption follows the spec open question.
- Start over restores `guided_g_from` directly from `get_seasonal_demo()["from"]`; assumption: `get_seasonal_demo` is imported from `utils.demo_data`.
- Funnel required fields for `_can_go_next` are copied from the current `_render_funnel_path` missing-fields branch; assumption: keep those exact field keys and warning order.

## Hand back
When every phase is built and its Verify block passes:
1. Create `sdlc/features/008-airmail-redesign-piece-3-one-way/build-log.md` with one section per phase, in order. Head each
   one `## Phase <n>: <title>`, then list the files changed, the Verify command
   you ran and its result, and any deviation from this plan (or "none").
2. Commit it and push it to `feature/008-airmail-redesign-piece-3-one-way`.

Commit only this plan's targets and `build-log.md`. Leave every other file alone,
including other features' documents under `sdlc/features/`, even for formatting;
verification fails on any file outside the targets.

The pipeline waits for this file. Once it has a section for every phase, it
verifies the whole branch and opens the pull request.

