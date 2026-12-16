<!-- sdlc stage=plan model=deepseek-v4.1-flash:cloud from=intent.md,spec.md,docs/dear-and-no-theme.md#rules-for-every-piece,docs/dear-and-no-theme.md#facts-the-plan-must-not-guess,docs/dear-and-no-theme.md#piece-1@1c8a8d7 -->
## Approach
Add the two translation strings and the new position help first, then replace the shared To/From header in `display_greeting_letter` with the localized `letter-to` Dear line and the right-aligned `letter-from` sign-off, preserving the existing body, spacers, footer, icon, escaping, fonts, colours and CSS.

## Coverage

| Done when (intent.md) | Spec behaviours | Phase |
| :-- | :-- | :-- |
| A background letter with recipient “Andreas” and sender “Linda” shows “Dear Andreas,” above the message and “Linda” right-aligned below it, with no To, From or header block, and the order is top spacer, greeting, body, sign-off, bottom spacer. | 1, 2, 10 | Phase 2 |
| Right alignment applies to the greeting line, and a name such as `<b>A</b>` appears escaped. | 3, 6, 7 | Phase 2 |
| An empty recipient or sender omits that greeting or sign-off line. | 4, 5, 15, 16 | Phase 2 |
| A plain letter shows “Dear Andreas,” before the body and “Linda” after it, with no “To:” line. | 8, 9 | Phase 2 |
| In Chinese, `display.dear` with the name “李” gives `亲爱的李：`, and the position help reads “0 puts the letter at the top. 100 puts it just above the date.” / “0 在最上方，100 在日期上方。” | 11, 12, 13, 14 | Phase 1 |
| The existing tests still pass. | 17 | Phase 2 |

## Phase 1: Translations and position help
<!-- phase: 1 -->
<!-- targets: streamlit/translations.json, streamlit/tests/test_guided_message_position.py, streamlit/tests/test_letter_dear.py -->
<!-- frozen: streamlit/qr/display.py, streamlit/config.py, streamlit/tests/test_letter_stationery_style.py, streamlit/tests/test_letter_position.py -->

**Goal:** Translations expose `display.dear` in English and Chinese, and the position help uses the new top/date wording with its existing test updated and passing.

**Changes:**
- `streamlit/translations.json`: add `display.dear` under both language maps with exact values `"Dear {name},"` for `en` and `"亲爱的{name}："` for `zh`. Change `guided.flow.position.help` to exact values `"0 puts the letter at the top. 100 puts it just above the date."` for `en` and `"0 在最上方，100 在日期上方。"` for `zh`. Leave `display.to_label` and `display.from_label` in place.
- `streamlit/tests/test_guided_message_position.py`: in `test_position_translations_exist_in_english_and_chinese`, change only the expected `guided.flow.position.help` tuple to `("0 puts the letter at the top. 100 puts it just above the date.", "0 在最上方，100 在日期上方。")`.
- `streamlit/tests/test_letter_dear.py`: create the new test module with `from streamlit.testing.v1 import AppTest`; add helper `def _run_i18n(script: str) -> str` that runs `at = AppTest.from_string(script).run(timeout=20)`, asserts `not at.exception`, and returns `at.markdown[0].value`. Add `test_display_dear_translations` and `test_position_help_translations` as described below.

**Definition of done:**
- [ ] `streamlit/tests/test_letter_dear.py`, test `test_display_dear_translations`: proves spec behaviours 11 and 12. Run one `AppTest.from_string` script with `st.session_state["language"] = "en"` and `st.write(_("display.dear", name="Andreas"))`, asserting exact `Dear Andreas,`; run a second fresh `AppTest` with `st.session_state["language"] = "zh"` and `st.write(_("display.dear", name="李"))`, asserting exact `亲爱的李：`. No teardown is needed because each `AppTest` is in-process.
- [ ] `streamlit/tests/test_letter_dear.py`, test `test_position_help_translations`: proves spec behaviours 13 and 14. Use the same fresh-`AppTest` pattern with `st.write(_("guided.flow.position.help"))` for `en` and `zh`, asserting the two exact help strings from the intent. No teardown is needed.
- [ ] `streamlit/tests/test_guided_message_position.py::test_position_translations_exist_in_english_and_chinese`: proves the JSON values were updated and that `display.to_label` / `display.from_label` were not removed by this phase.
- [ ] `streamlit/translations.json` contains `display.dear` and the updated `guided.flow.position.help` for both languages.

**Verify:**
```bash
python -m pytest streamlit/tests/test_guided_message_position.py::test_position_translations_exist_in_english_and_chinese streamlit/tests/test_letter_dear.py::test_display_dear_translations streamlit/tests/test_letter_dear.py::test_position_help_translations -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Phase 2: Dear line and sign-off in the shared letter
<!-- phase: 2 -->
<!-- targets: streamlit/qr/display.py, streamlit/config.py, streamlit/tests/test_letter_dear.py -->
<!-- frozen: streamlit/translations.json, streamlit/tests/test_guided_message_position.py, streamlit/tests/test_letter_stationery_style.py, streamlit/tests/test_letter_position.py -->

**Goal:** Both background and plain letters render the localized Dear line and right-aligned sign-off in the specified order, with no To/From header, while the existing stationery and position tests still pass.

**Changes:**
- `streamlit/qr/display.py`: keep `def letter_position(greeting: Dict) -> tuple[int, str]` unchanged. In `def display_greeting_letter(greeting: Dict) -> None`, keep `to_name = escape_text(greeting.get('to', 'Friend'))` and `from_name = escape_text(greeting.get('from', 'Me'))`; keep `align = letter_position(greeting)[1]`; keep the existing `message_html` and exact `body_html = f'<div class="letter-body" style="text-align: {align}">{message_html}</div>'`. Remove the `.letter-header` div construction from both branches, but keep every existing CSS rule, including the inline `.letter-header { margin-bottom: 12px; }` rule. Build `dear = _('display.dear', name=to_name) if to_name else ''`; build `letter_to_bg = f'<div class="letter-to" style="text-align: {align}">{dear}</div>' if dear else ''`; build `letter_to_plain = f'<div class="letter-to" style="text-align: left">{dear}</div>' if dear else ''`; build `letter_from = f'<div class="letter-from" style="text-align: right">{from_name}</div>' if from_name else ''`. In the background `srcdoc`, use order `{top_space}{letter_to_bg}{body_html}{letter_from}{bottom_space}{footer}{icon_html}`. In the plain `st.markdown` markup, remove the header block, insert `letter_to_plain` immediately after the opening `<div class="letter-container">`, leave the existing body markup, insert `letter_from` immediately after the body, and leave the existing icon then footer markup in that order. Inside the background iframe `<style>` block, add the exact line `.letter-container.with-background .letter-to, .letter-container.with-background .letter-from { z-index: 2; }` after the existing `.letter-container.with-background .letter-body { ... z-index: 2; }` rule.
- `streamlit/config.py`: in `CSS_STYLES: str`, add the exact line `.letter-container.with-background .letter-to, .letter-container.with-background .letter-from { z-index: 2; }`; keep all existing `.letter-header` rules and all other CSS unchanged.
- `streamlit/tests/test_letter_dear.py`: extend the module with `import re`, `import config`, and the following helpers: `def _run_display(greeting: dict) -> AppTest` builds a script `from qr.display import display_greeting_letter\ndisplay_greeting_letter({greeting!r})\n`, runs `AppTest.from_string(script).run(timeout=20)`, asserts `not at.exception`, and returns `at`; `def _background_srcdoc(greeting: dict) -> str` returns `_run_display(greeting).get("iframe")[0].proto.srcdoc`; `def _plain_markup(greeting: dict) -> str` returns `"\n".join(m.value for m in _run_display(greeting).markdown)`. Add the tests below.

**Definition of done:**
- [ ] `streamlit/tests/test_letter_dear.py`, test `test_background_letter_has_dear_signoff_and_no_header`: proves spec behaviours 1, 2 and 10. Use greeting `{"to": "Andreas", "from": "Linda", "message": "Hello", "theme": "snowflake", "background": "seeberger.jpg", "created": "2026-12-15"}`. Assert the srcdoc contains `<div class="letter-to" style="text-align: center">Dear Andreas,</div>` and `<div class="letter-from" style="text-align: right">Linda</div>`; assert `"To:" not in srcdoc`, `"From:" not in srcdoc`, and `'class="letter-header"' not in srcdoc`; assert the inline rule `.letter-container.with-background .letter-to, .letter-container.with-background .letter-from { z-index: 2; }` is present. Assert order using `srcdoc.index()`: top spacer `<div class="letter-space" style="flex-grow: 0"></div>` < greeting div < body div `<div class="letter-body" style="text-align: center">Hello</div>` < sign-off div < bottom spacer `<div class="letter-space" style="flex-grow: 100"></div>` < `<div class="letter-footer"` < `❄️`. No teardown is needed because `AppTest` is in-process and fresh per test.
- [ ] `streamlit/tests/test_letter_dear.py`, test `test_background_letter_right_aligns_greeting`: proves spec behaviour 3. Use the same background greeting plus `"text_align": "right"` and assert the exact greeting div `<div class="letter-to" style="text-align: right">Dear Andreas,</div>` is present. No teardown is needed.
- [ ] `streamlit/tests/test_letter_dear.py`, test `test_background_letter_omits_empty_to_or_from`: proves spec behaviours 4 and 5. Run one background greeting with `"to": ""` and `"from": "Linda"` and assert `'class="letter-to"' not in srcdoc` while `<div class="letter-from" style="text-align: right">Linda</div>` is present. Run a second background greeting with `"to": "Andreas"` and `"from": ""` and assert the greeting div is present while `'class="letter-from"' not in srcdoc`. No teardown is needed.
- [ ] `streamlit/tests/test_letter_dear.py`, test `test_background_letter_missing_names_default_to_friend_and_me`: proves spec behaviours 15 and 16. Use a background greeting with no `to` or `from` keys and assert `<div class="letter-to" style="text-align: center">Dear Friend,</div>` and `<div class="letter-from" style="text-align: right">Me</div>` are present. No teardown is needed.
- [ ] `streamlit/tests/test_letter_dear.py`, test `test_background_letter_escapes_names`: proves spec behaviours 6 and 7. Use `"to": "<b>A</b>"` and `"from": "<b>A</b>"`; assert the srcdoc contains `<div class="letter-to" style="text-align: center">Dear &lt;b&gt;A&lt;/b&gt;,</div>` and `<div class="letter-from" style="text-align: right">&lt;b&gt;A&lt;/b&gt;</div>`; assert the raw string `"<b>A</b>"` is absent. No teardown is needed.
- [ ] `streamlit/tests/test_letter_dear.py`, test `test_plain_letter_has_dear_and_signoff_without_header`: proves spec behaviours 8 and 9. Use a no-background greeting with `"to": "Andreas"`, `"from": "Linda"`, `"message": "Hello"`, `"theme": "snowflake"`, `"created": "2026-12-15"`. Assert the collected markdown contains `<div class="letter-to" style="text-align: left">Dear Andreas,</div>` and `<div class="letter-from" style="text-align: right">Linda</div>`; assert `"To:" not in markup`, `"From:" not in markup`, and `'class="letter-header"' not in markup`. Assert order using `markup.index()`: greeting div < `letter-body` < sign-off div < `❄️` < `letter-footer`. No teardown is needed.
- [ ] `streamlit/tests/test_letter_dear.py`, test `test_config_css_has_letter_name_layering_and_keeps_header_rules`: proves spec behaviour 10. Assert `config.CSS_STYLES` contains the exact rule `.letter-container.with-background .letter-to, .letter-container.with-background .letter-from { z-index: 2; }`; use `re.search` to assert the existing `.letter-header` block still contains `margin-bottom: 30px;`, `border-bottom: 2px solid var(--rule);`, and `padding-bottom: 10px;`.
- [ ] Existing frozen tests `streamlit/tests/test_letter_stationery_style.py`, `streamlit/tests/test_letter_position.py`, and `streamlit/tests/test_guided_message_position.py` pass unchanged, proving spec behaviour 17 and that the removal of the header markup did not remove the preserved CSS or break the letter position behaviour.

**Verify:**
```bash
python -m pytest streamlit/tests/test_letter_dear.py streamlit/tests/test_letter_stationery_style.py streamlit/tests/test_letter_position.py streamlit/tests/test_guided_message_position.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Risks
- Removing the header markup while keeping `.letter-header` CSS could break tests that still expect the CSS rule or exact body ordering; Phase 2 runs `test_letter_stationery_style.py` and `test_letter_position.py` to catch this.
- Using the escaped `to_name` inside `_("display.dear", name=to_name)` could accidentally introduce raw HTML; Phase 2’s escaping test catches raw `<b>A</b>`.
- Empty-string names must omit the line while missing keys still default to `Friend` / `Me`; Phase 2 tests both cases separately.
- Updating `guided.flow.position.help` will break the existing assertion if the expected tuple is not updated; Phase 1 updates and runs that exact test.
- Adding the new z-index rule only to `config.CSS_STYLES` would not affect the background iframe; Phase 2 adds the same exact rule to the inline background CSS and asserts it in the background `srcdoc` test.

## Open questions
None.

## Hand back
When every phase is built and its Verify block passes:
1. Create `sdlc/features/015-dear-letter-piece-1-dear-and/build-log.md` with one section per phase, in order. Head each
   one `## Phase <n>: <title>`, then list the files changed, the Verify command
   you ran and its result, and any deviation from this plan (or "none").
2. Commit it and push it to `feature/015-dear-letter-piece-1-dear-and`.

Commit only this plan's targets and `build-log.md`. Leave every other file alone,
including other features' documents under `sdlc/features/`, even for formatting;
verification fails on any file outside the targets.

The pipeline waits for this file. Once it has a section for every phase, it
verifies the whole branch and opens the pull request.

