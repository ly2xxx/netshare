<!-- sdlc stage=plan model=deepseek-v4.1-flash:cloud from=intent.md,spec.md,docs/dear-and-no-theme.md#rules-for-every-piece,docs/dear-and-no-theme.md#facts-the-plan-must-not-guess,docs/dear-and-no-theme.md#done,docs/dear-and-no-theme.md#piece-2@dd14999 -->
## Approach
Make the guided Occasion step render the existing `general` theme as “No theme” first, default `guided_g_theme` to `"general"`, add the two approved translation keys in English and Chinese, update the existing guided theme test, and add a focused `test_no_theme.py` that proves the default, ordering/layout, reset, Send-step stamp/URL, and translations. No other modules or dependencies change.

## Coverage

| Done when (intent.md) | Spec behaviours | Phase |
| :-- | :-- | :-- |
| A fresh guided greeting path starts with `guided_g_theme == "general"`, while from, to and message still come from the seasonal sample. | 1, 2 | Phase 1, Phase 2 |
| The Occasion step lists No theme first, then the other `THEME_ICONS` themes in order, five per row; No theme uses “✉️ No theme” and “Send the card without a theme icon”, and every other tile keeps its existing label and help. | 3, 4, 5, 6, 7, 8 | Phase 1, Phase 2 |
| The guided theme test is renamed to `test_theme_buttons_start_with_no_theme_selected` and asserts that `guided_theme_general` is the first theme button and primary at first, the ten others are secondary with their existing labels, clicking another makes it primary and sets `guided_g_theme`, and choosing Snowflake then No theme sets it back to `general`. | 3, 5, 7, 8, 9, 10 | Phase 1 |
| On the Send step with theme `general`, the stamp shows ✉️ and the generated URL contains `th=general`. | 11, 12 | Phase 2 |
| `guided.theme.none` and `guided.theme.none_help` exist in `en` and `zh` with “✉️ No theme” / “✉️ 无主题” and “Send the card without a theme icon” / “不带主题图标发送贺卡”. | 13, 14 | Phase 1, Phase 2 |
| The existing tests still pass. | 15 | Phase 1, Phase 2; final whole-suite verification |

## Phase 1: No theme default and Occasion tile
<!-- phase: 1 -->
<!-- targets: streamlit/tabs/guided_greeting.py, streamlit/translations.json, streamlit/tests/test_guided_greeting.py -->
<!-- frozen: streamlit/tests/test_letter_dear.py, streamlit/tests/test_letter_position.py, streamlit/tests/test_letter_stationery_style.py, streamlit/tests/test_theme_config.py, streamlit/tests/test_guided_message_position.py -->

**Goal:** A fresh guided path starts on `general`, the Occasion step shows “✉️ No theme” first with the approved help text, and the updated guided theme test proves selection and reset.

**Changes:**
- `streamlit/tabs/guided_greeting.py`: in `_init_fields() -> None`, keep `demo = get_seasonal_demo()` and keep `guided_g_from`, `guided_g_to`, and `guided_g_message` initialized from `demo.from_name`, `demo.to_name`, and `demo.message`; change only the theme default to:
  ```python
  st.session_state.setdefault("guided_g_theme", "general")
  ```
- `streamlit/tabs/guided_greeting.py`: in `_render_theme_step() -> None`, build:
  ```python
  current = st.session_state.get("guided_g_theme", "general")
  themes = ["general"] + [theme for theme in THEME_ICONS if theme != "general"]
  ```
  Render rows with `for start in range(0, len(themes), 5): columns = st.columns(5); for column, theme in zip(columns, themes[start:start + 5]): with column: ...`. For each theme, call:
  ```python
  st.button(
      label,
      key=f"guided_theme_{theme}",
      help=help_text,
      width="stretch",
      type="primary" if theme == current else "secondary",
      on_click=_set_theme,
      args=(theme,),
  )
  ```
  For `theme == "general"`, use `label = _("guided.theme.none")` and `help_text = _("guided.theme.none_help")`. For every other theme, keep the existing label/help exactly as today: `label = _(_theme_name_key(theme))` and `help_text = _("guided.greeting.theme_help", theme=_( _theme_name_key(theme)))`. Do not change `_set_theme`, `_theme_name_key`, `_render_generate_step`, `THEME_ICONS`, or `THEME_COLORS`.
- `streamlit/translations.json`: under both `en` and `zh`, add the keys using the file’s existing key representation (the same representation as `guided.greeting.theme_help`): `guided.theme.none` = `✉️ No theme` / `✉️ 无主题`; `guided.theme.none_help` = `Send the card without a theme icon` / `不带主题图标发送贺卡`.
- `streamlit/tests/test_guided_greeting.py`: rename `test_theme_buttons_exclude_general_and_selected_is_primary` to `test_theme_buttons_start_with_no_theme_selected`. Keep the existing opening helper pattern, then assert:
  ```python
  at = _open_greeting()
  assert at.session_state["guided_g_theme"] == "general"
  theme_keys = [key for key in _keys(at) if key.startswith("guided_theme_")]
  assert theme_keys == [
      "guided_theme_general",
      "guided_theme_snowflake",
      "guided_theme_fireworks",
      "guided_theme_lights",
      "guided_theme_stars",
      "guided_theme_confetti",
      "guided_theme_champagne",
      "guided_theme_hearts",
      "guided_theme_valentine",
      "guided_theme_farewell",
      "guided_theme_burn_after_read",
  ]
  by_key = {b.key: b for b in at.button if b.key and b.key.startswith("guided_theme_")}
  assert by_key["guided_theme_general"].type == "primary"
  assert by_key["guided_theme_general"].label == "✉️ No theme"
  assert by_key["guided_theme_general"].help == "Send the card without a theme icon"
  assert all(by_key[key].type == "secondary" for key in theme_keys[1:])
  assert [by_key[key].label for key in theme_keys[1:]] == <the existing ten non-general label literals from this test>
  at = by_key["guided_theme_snowflake"].click().run()
  by_key = {b.key: b for b in at.button if b.key and b.key.startswith("guided_theme_")}
  assert at.session_state["guided_g_theme"] == "snowflake"
  assert by_key["guided_theme_snowflake"].type == "primary"
  assert by_key["guided_theme_general"].type == "secondary"
  at = by_key["guided_theme_general"].click().run()
  by_key = {b.key: b for b in at.button if b.key and b.key.startswith("guided_theme_")}
  assert at.session_state["guided_g_theme"] == "general"
  assert by_key["guided_theme_general"].type == "primary"
  assert by_key["guided_theme_snowflake"].type == "secondary"
  ```
- `streamlit/tests/test_guided_greeting.py`: add `_say(language: str, call: str) -> str` using `AppTest.from_string` with `st.session_state['language'] = language`, `from i18n import get_text as _`, and `st.write(call)`, returning `at.markdown[0].value`. Add `test_no_theme_translations_in_english_and_chinese` asserting `_say("en", '_("guided.theme.none")') == "✉️ No theme"`, `_say("en", '_("guided.theme.none_help")') == "Send the card without a theme icon"`, `_say("zh", '_("guided.theme.none")') == "✉️ 无主题"`, and `_say("zh", '_("guided.theme.none_help")') == "不带主题图标发送贺卡"`.

**Definition of done:**
- [ ] `streamlit/tests/test_guided_greeting.py`, test `test_theme_buttons_start_with_no_theme_selected`: proves spec behaviours 3, 5, 7, 8, 9, and 10 with the assertions above; uses the existing AppTest helper, no background thread or file cleanup needed.
- [ ] `streamlit/tests/test_guided_greeting.py`, test `test_no_theme_translations_in_english_and_chinese`: proves spec behaviours 13 and 14 with the exact `get_text` values above; each `AppTest` is local and needs no teardown.
- [ ] The Verify command exits 0.

**Verify:**
```bash
python -m pytest streamlit/tests/test_guided_greeting.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Phase 2: No theme regression tests
<!-- phase: 2 -->
<!-- targets: streamlit/tests/test_no_theme.py -->
<!-- frozen: streamlit/tabs/guided_greeting.py, streamlit/translations.json, streamlit/tests/test_guided_greeting.py, streamlit/tests/test_letter_dear.py, streamlit/tests/test_letter_position.py, streamlit/tests/test_letter_stationery_style.py, streamlit/tests/test_theme_config.py, streamlit/tests/test_guided_message_position.py -->

**Goal:** A new `test_no_theme.py` independently proves the fresh default, No-theme tile/order/layout, Snowflake-to-No-theme reset, Send-step stamp and `th=general` URL, and both translations.

**Changes:**
- Create `streamlit/tests/test_no_theme.py` importing `AppTest`, `encode_greeting_to_url` from `greeting_formats`, `get_seasonal_demo` from `utils.demo_data`, and the existing `_open_generate_step` helper from `test_guided_greeting`. Before importing the sibling helper, make the test directory importable:
  ```python
  import sys
  from pathlib import Path
  sys.path.insert(0, str(Path(__file__).parent))
  from test_guided_greeting import _open_generate_step
  ```
- Add `_button(at: AppTest, key: str)` returning `next(button for button in at.button if button.key == key)`.
- Add `_run_init_fields() -> AppTest` that runs:
  ```python
  import streamlit as st
  from tabs import guided_greeting
  st.session_state['language'] = 'en'
  guided_greeting._init_fields()
  ```
  via `AppTest.from_string(...).run(timeout=20)`, asserts no exception, and returns the `AppTest`.
- Add `_run_theme_step(record_columns: bool = False) -> AppTest` that runs a script setting `st.session_state['language'] = 'en'`, imports `from tabs import guided_greeting`, optionally replaces `st.columns` with a recorder appending each `spec` to `calls`, calls `guided_greeting._init_fields()`, calls `guided_greeting._render_theme_step()` inside `try/finally`, restores `st.columns = real_columns`, and stores `st.session_state['_column_specs'] = calls` when recording. Assert no exception and return the `AppTest`.
- Add `_say(language: str, call: str) -> str` exactly as in Phase 1 using an isolated `AppTest.from_string` script with `from i18n import get_text as _` and `st.write(call)`.
- Add `test_fresh_guided_path_starts_with_no_theme_and_keeps_sample_fields`: call `_run_init_fields()`, set `demo = get_seasonal_demo()`, and assert `at.session_state["guided_g_theme"] == "general"`, `at.session_state["guided_g_from"] == demo.from_name`, `at.session_state["guided_g_to"] == demo.to_name`, and `at.session_state["guided_g_message"] == demo.message`.
- Add `test_no_theme_tile_is_first_with_labels_help_and_layout`: call `_run_theme_step(record_columns=True)`, assert `at.session_state["_column_specs"] == [5, 5, 5]`, assert the filtered theme key order is `["guided_theme_general", "guided_theme_snowflake", "guided_theme_fireworks", "guided_theme_lights", "guided_theme_stars", "guided_theme_confetti", "guided_theme_champagne", "guided_theme_hearts", "guided_theme_valentine", "guided_theme_farewell", "guided_theme_burn_after_read"]`, assert `_button(at, "guided_theme_general").type == "primary"`, `label == "✉️ No theme"`, `help == "Send the card without a theme icon"`, and all ten non-general theme buttons have `type == "secondary"`.
- Add `test_choosing_snowflake_then_no_theme_resets_primary`: start from `_run_theme_step()`, click `guided_theme_snowflake` via `_button(at, "guided_theme_snowflake").click().run()`, assert `at.session_state["guided_g_theme"] == "snowflake"`, Snowflake is primary, No theme is secondary; then click `guided_theme_general`, assert session state is back to `"general"`, No theme is primary, and Snowflake is secondary.
- Add `test_send_step_with_general_shows_stamp_and_url`: call `at = _open_generate_step()`, assert `at.session_state["guided_g_theme"] == "general"`, extract the stamp markup exactly as `test_send_step_auto_generates_without_generate_button_and_shows_stamp` does and assert `"✉️"` appears; call `url = encode_greeting_to_url({"from": "A", "to": "B", "message": "Hello", "theme": "general"})` and assert `"th=general"` is in `url`.
- Add `test_no_theme_translations_in_english_and_chinese`: assert `_say("en", '_("guided.theme.none")') == "✉️ No theme"`, `_say("en", '_("guided.theme.none_help")') == "Send the card without a theme icon"`, `_say("zh", '_("guided.theme.none")') == "✉️ 无主题"`, and `_say("zh", '_("guided.theme.none_help")') == "不带主题图标发送贺卡"`.

**Definition of done:**
- [ ] `streamlit/tests/test_no_theme.py`, test `test_fresh_guided_path_starts_with_no_theme_and_keeps_sample_fields`: proves spec behaviours 1 and 2; each `AppTest` is isolated, no teardown.
- [ ] `streamlit/tests/test_no_theme.py`, test `test_no_theme_tile_is_first_with_labels_help_and_layout`: proves spec behaviours 3, 4, 5, 6, 7, and the general tile part of 8; recorder restores `st.columns` in `finally`, no leaked monkeypatch.
- [ ] `streamlit/tests/test_no_theme.py`, test `test_choosing_snowflake_then_no_theme_resets_primary`: proves spec behaviours 9 and 10.
- [ ] `streamlit/tests/test_no_theme.py`, test `test_send_step_with_general_shows_stamp_and_url`: proves spec behaviours 11 and 12; uses the existing in-process AppTest helper, no files or threads left behind.
- [ ] `streamlit/tests/test_no_theme.py`, test `test_no_theme_translations_in_english_and_chinese`: proves spec behaviours 13 and 14 with exact values.
- [ ] The Verify command exits 0.

**Verify:**
```bash
python -m pytest streamlit/tests/test_no_theme.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Risks
- Changing the default guided theme from the seasonal sample to `general` could break any existing test that implicitly expects a seasonal stamp or theme. Phase 1 runs `test_guided_greeting.py`, and the final whole-suite check catches any remaining default-theme assumptions.
- AppTest element properties for button `type`, `label`, and `help` must match the repository’s existing Streamlit version. Phase 1 and Phase 2 tests fail immediately if they do not.
- The temporary `st.columns` recorder in Phase 2 must restore the real function in `finally`; otherwise later tests could see patched Streamlit internals. The Phase 2 test does this locally and the final suite would catch leakage.
- The new `test_no_theme.py` imports the existing `_open_generate_step` helper. The test inserts `streamlit/tests` on `sys.path` before that import so it does not depend on pytest import mode. Phase 2 Verify catches any import failure.
- Translation keys must be added using the same representation as existing guided translation keys. Phase 1’s label/help test and Phase 2’s exact `get_text` test catch missing or malformed keys.

## Open questions
None.

## Hand back
When every phase is built and its Verify block passes:
1. Create `sdlc/features/016-dear-letter-piece-2-no-theme/build-log.md` with one section per phase, in order. Head each
   one `## Phase <n>: <title>`, then list the files changed, the Verify command
   you ran and its result, and any deviation from this plan (or "none").
2. Commit it and push it to `feature/016-dear-letter-piece-2-no-theme`.

Commit only this plan's targets and `build-log.md`. Leave every other file alone,
including other features' documents under `sdlc/features/`, even for formatting;
verification fails on any file outside the targets.

The pipeline waits for this file. Once it has a section for every phase, it
verifies the whole branch and opens the pull request.

