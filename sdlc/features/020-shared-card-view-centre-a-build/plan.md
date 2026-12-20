<!-- sdlc stage=plan model=deepseek-v4.1-flash:cloud from=intent.md,spec.md@2a56e51 -->
## Approach
Change only the existing translation value and the non-funnel shared-card call to action: keep `render()` and `render_funnel_view()` signatures, replace the tertiary button with one centred HTML anchor whose empty query URL clears the shared-card parameters, and prove it with monkeypatched Streamlit tests plus the existing view-page tests.

## Coverage
| Done when (intent.md) | Spec behaviours | Phase |
| :-- | :-- | :-- |
| The shared card view shows a horizontally centred "Build your own card" link just below the card. | 1, 4, 6, 7, 8 | Phase 2 |
| The "Write your own card" button is no longer present on the shared card view. | 3 | Phase 2 |
| Activating the new link opens the card builder. | 5 | Phase 2 |
| The new link label is available in the supported translations. | 9 | Phase 1 |
| The existing tests still pass. | 10 | Phase 2 |

## Phase 1: Update the call-to-action translation
<!-- phase: 1 -->
<!-- targets: streamlit/translations.json, streamlit/tests/test_build_card_translation.py -->
<!-- frozen: streamlit/tests/test_text_style_translations.py -->

**Goal:** Every existing locale object returns a non-empty `view.write_your_own_card` label, with English exactly `"Build your own card"`.

**Changes:**
- `streamlit/translations.json`: for every top-level locale object already present, replace the existing `"view.write_your_own_card"` value. Do not add a new translation key or a new locale. Keep the file valid UTF-8 JSON and leave all other keys unchanged. Use exactly:
  - `en`: `"Build your own card"`
  - `de`: `"Erstelle deine eigene Karte"`
  - `fr`: `"Créez votre propre carte"`
  - `es`: `"Crea tu propia tarjeta"`
  - `it`: `"Crea la tua cartolina"`
  - `pt`: `"Crie o seu próprio cartão"`
  - `nl`: `"Maak je eigen kaart"`
  - `pl`: `"Stwórz własną kartkę"`
  - `ru`: `"Создайте свою открытку"`
  - `ja`: `"自分のカードを作成"`
  - `ko`: `"나만의 카드 만들기"`
  - `zh`: `"制作你自己的贺卡"`
  - Any other existing locale object: set the same key to `"Build your own card"` as a non-empty English fallback, and name that locale in the phase PR description for translation-owner follow-up.
- Do not change `i18n.py`; `get_text("view.write_your_own_card")` continues to resolve through the existing translation file.

**Definition of done:**
- [ ] `streamlit/tests/test_build_card_translation.py`, test `test_build_card_translation_present_for_all_locales`: load `streamlit/translations.json` with `Path(__file__).resolve().parents[1] / "translations.json"` and `json.loads(path.read_text(encoding="utf-8"))`; assert `data["en"]["view.write_your_own_card"] == "Build your own card"`; build `locales = [key for key, value in data.items() if isinstance(value, dict) and not key.startswith("_")]`; assert `locales` is non-empty; for every locale assert `isinstance(data[locale].get("view.write_your_own_card"), str)` and `data[locale]["view.write_your_own_card"].strip()` is non-empty. No fixtures, threads, servers, or teardown are needed.
- [ ] Any other observable check: none beyond the test above.

**Verify:**
```bash
python -m pytest streamlit/tests/test_build_card_translation.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Phase 2: Render the centred build-your-own-card link
<!-- phase: 2 -->
<!-- targets: streamlit/tabs/view_page.py, streamlit/tests/test_view_page_build_link.py -->
<!-- frozen: streamlit/tests/test_view_page_card.py, streamlit/tests/test_view_page_background.py, streamlit/tests/test_link_safety.py -->

**Goal:** A valid non-funnel shared card renders exactly one centred `"Build your own card"` anchor immediately below the card, with no `view_write_own_card` button; invalid and funnel views do not render the anchor.

**Changes:**
- `streamlit/tabs/view_page.py`: in `render()`, leave the invalid-greeting branch and `render_funnel_view()` unchanged. Replace exactly this block:
```python
    # A quiet way to write one back
    if st.button(_("view.write_your_own_card"), type="tertiary", key="view_write_own_card"):
        st.query_params.clear()
        st.rerun()
```
with:
```python
    # A quiet way to build one back. The empty query string clears the shared
    # card parameters and reloads into the existing card-writing flow.
    st.markdown(
        '<div style="text-align: center; margin-top: 0.5rem;">'
        f'<a href="?">{escape_text(_("view.write_your_own_card"))}</a>'
        '</div>',
        unsafe_allow_html=True,
    )
```
- Do not add imports: `escape_text` and `_` are already imported in `streamlit/tabs/view_page.py`. Do not use `st.link_button`, `st.button`, an icon, or custom anchor colour/text-decoration. `href="?"` navigates to the same app with an empty query string, which is the browser equivalent of clearing `st.query_params` and rerunning into the default card-writing flow.

**Definition of done:**
- [ ] `streamlit/tests/test_view_page_build_link.py`, test `test_valid_greeting_renders_one_centred_build_link_and_no_write_button`: add a local `FakeStreamlit` with `query_params` dict, `calls` list, `button_result = False`, and methods `error(message)`, `write(message)`, `button(label, **kwargs)`, `markdown(body, **kwargs)`, `rerun()` that append `(method_name, payload, kwargs)` to `calls`; `button` returns `button_result`. Monkeypatch `view_page.st` to a fake with query params `{"d": "payload"}`, `view_page._` to `lambda key: english[key]` where `english` is loaded from `streamlit/translations.json`’s `"en"` object, `view_page.decode_greeting_from_url` to return `{"from": "A", "to": "B", "message": "Hello", "theme": "general"}`, and `view_page.card_html` to return `"<card>"`. Call `view_page.render()`. Assert exactly one `markdown` call contains `href="?"`, contains `text-align: center`, contains `>Build your own card</a>`, and has `kwargs == {"unsafe_allow_html": True}`. Assert the `markdown` call with body `"<card>"` occurs before the link `markdown` call. Assert no `button` call has `kwargs.get("key") == "view_write_own_card"` and no `button` call has label `"Write your own card"`.
- [ ] `streamlit/tests/test_view_page_build_link.py`, test `test_background_greeting_renders_link_after_card`: monkeypatch `view_page.decode_greeting_from_url` to return `{"from": "A", "to": "B", "message": "Hello", "background": "https://example.com/bg.gif"}` and `view_page.display_greeting_letter` to append a call record. Call `view_page.render()`. Assert the `display_greeting_letter` record occurs before the single link `markdown` call and that the link still has `href="?"` and `text-align: center`.
- [ ] `streamlit/tests/test_view_page_build_link.py`, test `test_invalid_or_empty_query_shows_error_and_no_build_link`: parameterize over `{}` and `{"d": "not-a-greeting"}` with `view_page.decode_greeting_from_url` monkeypatched to return `None`. Call `view_page.render()`. Assert `st.error` was called with the `"view_page.invalid_data"` English value, `st.write` with `"view_page.scan_prompt"`, and a `button` with `"common.buttons.go_home"`. Assert no `markdown` body contains `Build your own card` and no markdown body contains `href="?"`.
- [ ] `streamlit/tests/test_view_page_build_link.py`, test `test_funnel_view_does_not_render_build_link`: monkeypatch `view_page.st` to a fake with query params `{"t": "funnel", "x": "1"}`, monkeypatch `view_page.render_funnel_view` to append its `params` argument to a list. Call `view_page.render()`. Assert the list equals `[{"t": "funnel", "x": "1"}]` and the fake has no `markdown` or `button` calls.
- [ ] Any other observable check: run the Verify block below; it includes the new test plus the existing `test_view_page_card.py`, `test_view_page_background.py`, and `test_link_safety.py` files unchanged.

**Verify:**
```bash
python -m pytest streamlit/tests/test_view_page_build_link.py streamlit/tests/test_view_page_card.py streamlit/tests/test_view_page_background.py streamlit/tests/test_link_safety.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Risks
- A locale object exists that is not in the Phase 1 table and Phase 1 does not add the fallback value: the Phase 1 translation test fails on the missing or empty key.
- The translation file has a locale key with a non-dict value or a `_comment` top-level key: the Phase 1 test filters only dict values and ignores `_` keys, so malformed locale structure would fail the English assertion or the locale loop.
- An existing view-page test asserts the old `view_write_own_card` button: the Phase 2 Verify block fails and this plan must be revised rather than changing frozen tests.
- The centred `div` is sanitized or stripped by Streamlit: the Phase 2 link test fails because `text-align: center` is absent from the rendered markdown call.
- `href="?"` does not return to the existing card-writing flow in the running app: the Phase 2 test still proves an empty-query anchor, but final verification cannot prove browser navigation; this is covered by the assumption under Open questions.
- The link label is not HTML-escaped before insertion: Phase 2 passes for English, but a translated label containing `&`, `<`, or `"` could produce invalid markup; the implementation must keep `escape_text(...)` around the translation value.

## Open questions
- Exact approved non-English translations were not supplied. Assumption: use the plan’s table values under the existing `view.write_your_own_card` key, and use English `"Build your own card"` as a non-empty fallback for any other existing locale; a translation owner can replace those strings without code changes.
- The card-builder destination is not defined beyond the current control. Assumption: `href="?"` clears the shared-card query parameters and returns to the same default app flow that the old `st.query_params.clear(); st.rerun()` reached.
- The exact centring mechanism is not specified. Assumption: a `text-align: center` wrapper around a plain `<a>` with no custom anchor styling satisfies the existing-link-styling and no-icon requirements.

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

