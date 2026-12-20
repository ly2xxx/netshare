<!-- sdlc stage=plan model=deepseek-v4.1-flash:cloud from=intent.md,spec.md@2be87d2 -->
## Approach
Make the smallest change by replacing the existing `view.write_your_own_card` translation value with `Build your own card`, placing the existing tertiary `view_write_own_card` button inside equal-width columns with a full-width centre column, and updating the named view-page tests to assert the new label, one-button placement, centre source structure, click-clearing behaviour, and translation coverage.

## Coverage
| Done when (intent.md) | Spec behaviours | Phase |
| :-- | :-- | :-- |
| The shared card view shows the existing link-style (tertiary) button below the card with the label "Build your own card". | 1, 2, 3, 4, 5 | 1 |
| The button is horizontally centred under the card. | 7 | 1 |
| Activating the button clears the query parameters and reruns on the same page. | 8 | 1 |
| The "Build your own card" label is available in the supported translations. | 6 | 1 |
| The view-page card and background tests are updated for the new label and behaviour. | 10 | 1 |
| The existing tests still pass. | 9, 10 | 1 |

## Phase 1: Relabel and centre the shared-card CTA
<!-- phase: 1 -->
<!-- targets: streamlit/tabs/view_page.py, streamlit/translations.json, streamlit/tests/test_view_page_card.py, streamlit/tests/test_view_page_background.py -->
<!-- frozen: streamlit/tests/conftest.py -->

**Goal:** A reviewer can see the valid shared-card view renders one centred tertiary `view_write_own_card` button labelled “Build your own card” from translations, and clicking it clears query parameters and reruns.

**Changes:**
- `streamlit/tabs/view_page.py`: keep `def render() -> None` and `def render_funnel_view(params: dict) -> None` unchanged. In `render()`, replace the existing standalone `st.button(...)` block after the card/background branch with exactly:
  ```python
  # A quiet way to write one back, centred beneath the card
  _left, center, _right = st.columns([1, 1, 1])
  with center:
      if st.button(
          _("view.write_your_own_card"),
          type="tertiary",
          key="view_write_own_card",
          use_container_width=True,
      ):
          st.query_params.clear()
          st.rerun()
  ```
  Do not add imports, exported functions, parameters, or return values. Do not change the invalid-data early return or `render_funnel_view`.
- `streamlit/translations.json`: in every top-level language object already present whose value is a JSON object, replace the value of `"view.write_your_own_card"` with `"Build your own card"`. Do not add or remove language objects or keys. For `"en"`, the resulting value must be exactly `"Build your own card"`.
- `streamlit/tests/test_view_page_card.py`: add `import json`; add `TRANSLATIONS = Path(__file__).resolve().parents[1] / "translations.json"` beside `VIEW_SOURCE`. Update `test_write_your_own_button_is_tertiary_and_clears_query` to assert the new label, one button, and the centre structure with `re.search(r"st\.columns\(\[1,\s*1,\s*1\]\)", source)`, `re.search(r"with\s+center:\s*\n\s*if\s+st\.button\(", source)`, and `"use_container_width=True" in source`. Add `test_view_write_own_card_label_is_in_supported_translations` that loads `TRANSLATIONS`, skips non-dict and underscore-prefixed top-level entries, asserts `"view.write_your_own_card" in strings` and `strings["view.write_your_own_card"].strip()` for every remaining language, then asserts `translations["en"]["view.write_your_own_card"] == "Build your own card"`.
- `streamlit/tests/test_view_page_background.py`: update both existing label expectations to `"Build your own card"`. Add `assert len(at.button) == 1` in both valid-view tests. Extend `test_missing_message_shows_invalid_data_error_without_background` with `assert len(at.button) == 1` and `assert at.button[0].label == _("common.buttons.go_home")` to prove the invalid path renders no `view_write_own_card` button. All tests keep using the existing in-process `AppTest.from_function` helpers; no servers, background threads, or cleanup fixtures are added.

**Definition of done:**
- [ ] `streamlit/tests/test_view_page_card.py`, test `test_write_your_own_button_is_tertiary_and_clears_query`: proves spec 3, 4, 5, 7, 8. It reads `VIEW_SOURCE`, asserts `type="tertiary"`, `key="view_write_own_card"`, `st.query_params.clear()`, the equal `[1, 1, 1]` columns regex, `with center:` around the `st.button(` call, and `use_container_width=True`; then runs `_run(f="A", t="B", m="Hello")`, asserts `len(at.button) == 1`, `button.label == "Build your own card"`, `button.proto.type == "tertiary"`, clicks it, and asserts `at.query_params.get("f")` and `at.query_params.get("m")` are `None` or `[]`.
- [ ] `streamlit/tests/test_view_page_card.py`, test `test_view_write_own_card_label_is_in_supported_translations`: proves spec 6 by loading `streamlit/translations.json`, asserting the key exists and is non-empty for each top-level language object, and asserting the English value is exactly `Build your own card`. Uses JSON parsing only; no teardown required.
- [ ] `streamlit/tests/test_view_page_background.py`, test `test_background_link_renders_one_letter_iframe_without_card`: proves spec 2 and 5 for the background path by keeping the existing iframe/card assertions and changing the `view_write_own_card` label to `"Build your own card"` plus `assert len(at.button) == 1`.
- [ ] `streamlit/tests/test_view_page_background.py`, test `test_link_without_background_keeps_one_airmail_card_and_no_iframe`: proves spec 1 and 5 for the no-background path by keeping the existing one-card/no-iframe assertions and changing the label to `"Build your own card"` plus `assert len(at.button) == 1`.
- [ ] `streamlit/tests/test_view_page_background.py`, test `test_missing_message_shows_invalid_data_error_without_background`: proves spec 9 by keeping the `view_page.invalid_data` assertion and adding `assert len(at.button) == 1` plus `assert at.button[0].label == _("common.buttons.go_home")`, proving no `view_write_own_card` button is rendered.
- [ ] Any other observable check: `python -m pytest streamlit/tests/test_view_page_card.py streamlit/tests/test_view_page_background.py -v` exits 0.

**Verify:**
```bash
python -m pytest streamlit/tests/test_view_page_card.py streamlit/tests/test_view_page_background.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Risks
- Wrapping the button in `st.columns` could break AppTest lookup or alter the rendered button width. The existing `key="view_write_own_card"` is preserved, and `test_write_your_own_button_is_tertiary_and_clears_query` catches lookup, type, label, and click failures.
- Adding `use_container_width=True` changes the button to fill the centre column. The equal `[1, 1, 1]` columns and the source assertions catch an accidentally asymmetric layout.
- `translations.json` may contain top-level metadata or a language object missing the key. The translation test filters non-dict/underscore top-level entries and fails if any real language object lacks a non-empty value.
- Changing the shared label could break another existing test outside the two named files. The final whole-suite verification catches this; the phase assumes only the named card/background tests assert the old label.

## Open questions
- Exact non-English wording for “Build your own card” is not supplied. Assumption: set every existing language object’s `view.write_your_own_card` value to the English label `Build your own card` rather than invent translations.
- No other existing test file in the supplied facts asserts the old label. Assumption: only `streamlit/tests/test_view_page_card.py` and `streamlit/tests/test_view_page_background.py` need updating in this phase.

## Hand back
When every phase is built and its Verify block passes:
1. Create `sdlc/features/020-shared-card-view-centre-a-build/build-log.md` with one section per phase, in order. Head each
   one `## Phase <n>: <title>`, then list the files changed, the Verify command
   you ran and its result, and any deviation from this plan (or "none").
2. Commit it and push it to `feature/020-shared-card-view-centre-a-build`.

Commit only this plan's targets and `build-log.md`. Leave every other file alone,
including other features' documents under `sdlc/features/`, even for formatting;
verification fails on any file outside the targets.

The pipeline waits for this file. Once it has a section for every phase, it
verifies the whole branch and opens the pull request.

