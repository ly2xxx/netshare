<!-- sdlc stage=plan model=deepseek-v4.1-flash:cloud from=intent.md,spec.md,docs/recipient-and-stamp.md#rules-for-every-piece,docs/recipient-and-stamp.md#facts-the-plan-must-not-guess,docs/recipient-and-stamp.md#piece-1@73f2838 -->
## Approach
Make the smallest recipient-side change: in `streamlit/tabs/view_page.py`, branch on `greeting.get("background")` and call the existing `qr.display.display_greeting_letter(greeting)` when a background is present, otherwise keep the current `card_html` markdown path unchanged, then keep the existing `view_write_own_card` button after either path. Add one focused `AppTest` module for the background, no-background, escaping, unknown-background, and invalid-data cases, leaving `streamlit/tests/test_view_page_card.py` frozen and unchanged.

## Coverage

| Done when (intent.md) | Spec behaviours | Phase |
| :-- | :-- | :-- |
| A greeting link with `f=A&t=B&m=Hello&th=snowflake&bg=Christmas-Animation1.gif` shows one background frame whose content includes `with-background`, `B` and `Hello`, shows no `qg-card`, and still shows the `view_write_own_card` button. | 1–6 | 1 |
| The same link without `bg` still shows one `qg-card` and no background frame. | 7–9 | 1 |
| A message containing HTML, such as `m=<i>X</i>`, with a background is shown as escaped text in the background view, with no raw HTML. | 10–11 | 1 |
| A background that is not a known background or web link, such as `bg=../../etc/passwd`, draws no background and raises no exception. | 12–13; 14 (missing-message fallback also draws no background iframe) | 1 |
| `tests/test_view_page_card.py` continues to pass unchanged. | 15 | 1 |
| The existing tests still pass. | 16 | 1 |

## Phase 1: Recipient background view
<!-- phase: 1 -->
<!-- targets: streamlit/tabs/view_page.py, streamlit/tests/test_view_page_background.py -->
<!-- frozen: streamlit/tests/test_view_page_card.py -->

**Goal:** A greeting link with a non-empty `bg` renders `display_greeting_letter` in one iframe and still shows the write-own-card button, while a link without `bg` keeps the single airmail card and no iframe.

**Changes:**
- `streamlit/tabs/view_page.py`: add the module-level import `from qr.display import display_greeting_letter` after `from utils.stationery import card_html`.
- `streamlit/tabs/view_page.py`: in `def render() -> None`, after the existing `if not greeting:` early-return block, replace the current unconditional `theme` / `emoji` / `st.markdown(card_html(...), unsafe_allow_html=True)` block with:
  ```python
  if greeting.get("background"):
      display_greeting_letter(greeting)
  else:
      theme = greeting.get("theme") or "general"
      emoji = THEME_ICONS.get(theme) or "✉️"
      st.markdown(
          card_html(
              greeting.get("from") or "",
              greeting.get("to") or "",
              greeting.get("message") or "",
              emoji,
          ),
          unsafe_allow_html=True,
      )
  ```
  Keep the existing `view_write_own_card` button block after this `if`/`else` unchanged. Do not wrap `display_greeting_letter` in a new `try`/`except`; the existing function handles unknown backgrounds. Do not change `render_funnel_view(params: dict) -> None`.
- `streamlit/tests/test_view_page_background.py`: create with `from streamlit.testing.v1 import AppTest` and `from i18n import get_text as _`. Define:
  - `_view_app()`: `from tabs import view_page` then `view_page.render()`.
  - `_run(**params)`: build `at = AppTest.from_function(_view_app)`, set each query param with `at.query_params[key] = value`, call `at.run(timeout=30)`, assert `not at.exception`, and return `at`.
  - `_cards(at)`: return `[m.value for m in at.markdown if 'class="qg-card"' in m.value]`.
  - `_srcdocs(at)`: return `[iframe.proto.srcdoc or "" for iframe in at.get("iframe")]`.
  No files, network, threads, mocks, or teardown are needed; each test owns its local `AppTest`.

**Definition of done:**
- [ ] `streamlit/tests/test_view_page_background.py`, test `test_background_link_renders_one_letter_iframe_without_card`: call `_run(f="A", t="B", m="Hello", th="snowflake", bg="Christmas-Animation1.gif")`; assert `len(at.get("iframe")) == 1`; set `srcdoc = at.get("iframe")[0].proto.srcdoc`; assert `"with-background" in srcdoc`, `"B" in srcdoc`, and `"Hello" in srcdoc`; assert `_cards(at) == []`; assert `at.button(key="view_write_own_card").label == "Write your own card"`. This proves spec behaviours 1–6.
- [ ] `streamlit/tests/test_view_page_background.py`, test `test_link_without_background_keeps_one_airmail_card_and_no_iframe`: call `_run(f="A", t="B", m="Hello", th="snowflake")`; assert `len(_cards(at)) == 1`, `len(at.get("iframe")) == 0`, `not any("with-background" in src for src in _srcdocs(at))`, and `at.button(key="view_write_own_card").label == "Write your own card"`. This proves spec behaviours 7–9.
- [ ] `streamlit/tests/test_view_page_background.py`, test `test_background_view_escapes_message_html_once`: call `_run(f="A", t="B", m="<i>X</i>", th="snowflake", bg="Christmas-Animation1.gif")`; set `srcdoc = _srcdocs(at)[0]`; assert `"&lt;i&gt;X" in srcdoc` and `"<i>X" not in srcdoc`. This proves spec behaviours 10–11.
- [ ] `streamlit/tests/test_view_page_background.py`, test `test_unknown_background_draws_no_background_and_does_not_raise`: call `_run(f="A", t="B", m="Hello", th="snowflake", bg="../../etc/passwd")`; `_run` asserts no exception; assert `not any("with-background" in src for src in _srcdocs(at))` and `not any("with-background" in m.value for m in at.markdown)`. This proves spec behaviours 12–13.
- [ ] `streamlit/tests/test_view_page_background.py`, test `test_missing_message_shows_invalid_data_error_without_background`: call `_run(f="A", t="B", th="snowflake", bg="Christmas-Animation1.gif")` with no `m`; assert `len(at.error) == 1`, `_("view_page.invalid_data") in at.error[0].value`, and `not any("with-background" in src for src in _srcdocs(at))`. This proves spec behaviour 14.
- [ ] `streamlit/tests/test_view_page_card.py` remains byte-for-byte unchanged and still passes in the Verify command.
- [ ] `python -m pytest streamlit/tests/test_view_page_background.py streamlit/tests/test_view_page_card.py -v` exits 0. The final pipeline whole-suite command `python -m pytest -q` exits 0 after this phase, proving spec behaviours 15–16.

**Verify:**
```bash
python -m pytest streamlit/tests/test_view_page_background.py streamlit/tests/test_view_page_card.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Risks
- The module-level `from qr.display import display_greeting_letter` could reveal an import cycle; Phase 1’s test import and first test fail immediately if so.
- `display_greeting_letter` could raise on an unknown background if its validation differs from the documented facts; `test_unknown_background_draws_no_background_and_does_not_raise` catches that.
- The background renderer could double-escape the message or leave raw HTML; `test_background_view_escapes_message_html_once` catches both.
- The no-background branch could accidentally call `display_greeting_letter` or drop the airmail card; `test_link_without_background_keeps_one_airmail_card_and_no_iframe` and the frozen `test_view_page_card.py` catch that.
- The `AppTest` iframe API could differ from `at.get("iframe")[0].proto.srcdoc`; the new iframe assertions fail and the plan should be revised only if the real API differs.
- Other existing tests could regress despite this small change; the final `python -m pytest -q` run catches that.

## Open questions
None.

## Hand back
When every phase is built and its Verify block passes:
1. Create `sdlc/features/011-recipient-card-piece-1-recipient-sees/build-log.md` with one section per phase, in order. Head each
   one `## Phase <n>: <title>`, then list the files changed, the Verify command
   you ran and its result, and any deviation from this plan (or "none").
2. Commit it and push it to `feature/011-recipient-card-piece-1-recipient-sees`.

Commit only this plan's targets and `build-log.md`. Leave every other file alone,
including other features' documents under `sdlc/features/`, even for formatting;
verification fails on any file outside the targets.

The pipeline waits for this file. Once it has a section for every phase, it
verifies the whole branch and opens the pull request.

