<!-- sdlc stage=spec model=deepseek-v4.1-flash:cloud from=intent.md@f87d988 -->
## Summary
The shared card view keeps its existing tertiary `view_write_own_card` button, changes its displayed label to “Build your own card” through the translations file, and horizontally centres it below the card. Activating the button still clears query parameters and reruns the same page. The view-page card and background tests are updated for the new label and centred placement.

## Behaviour
1. Given a valid shared greeting with no background, when the view renders, then exactly one `qg-card` markdown card is rendered as before.
2. Given a valid shared greeting with a known background, when the view renders, then the existing background/iframe card path is rendered as before.
3. Given a valid shared greeting, when the view renders, then exactly one Streamlit button with key `view_write_own_card` is present after the card/background content in the view order.
4. Given the `view_write_own_card` button, when its rendered type is inspected, then it is `tertiary`.
5. Given English translations, when the `view_write_own_card` button renders, then its label is `Build your own card`.
6. Given `streamlit/translations.json`, when the existing `view.write_your_own_card` key is resolved for each language object currently present, then the key exists and returns a non-empty label, and for `en` it is exactly `Build your own card`.
7. Given a valid shared greeting, when the layout around `view_write_own_card` is inspected, then the button is horizontally centred beneath the card/background with equal left and right surrounding space.
8. Given the `view_write_own_card` button, when it is clicked, then all query parameters are cleared and the view reruns on the same page without an exception.
9. Given query parameters that do not decode to a valid greeting, including a missing or empty message, when the view renders, then the existing `view_page.invalid_data` error is shown and no `view_write_own_card` button is rendered.
10. Given the existing view-page card and background tests, when they run with the updated expectation, then they assert `Build your own card` for the `view_write_own_card` button and pass without network access, secrets, or manual steps.

## Interfaces
- `streamlit/tabs/view_page.py`
  - `def render() -> None`: existing signature unchanged; the valid shared-card path renders the existing `view_write_own_card` tertiary button with the translated label and centred placement.
  - `def render_funnel_view(params: dict) -> None`: existing signature unchanged; no behaviour change.
  - No new exported functions, parameters, or return types are introduced.
- `streamlit/translations.json`
  - Existing key `view.write_your_own_card` in each language object currently present. For `"en"`, the value must be exactly `"Build your own card"`.
- `streamlit/tests/test_view_page_card.py`
  - Existing `def test_write_your_own_button_is_tertiary_and_clears_query():` must be updated to expect the label `"Build your own card"` and the centred placement, while keeping assertions for `type="tertiary"`, `key="view_write_own_card"`, and `st.query_params.clear()`.
- `streamlit/tests/test_view_page_background.py`
  - Existing `def test_background_link_renders_one_letter_iframe_without_card():` must expect the label `"Build your own card"`.
  - Existing `def test_link_without_background_keeps_one_airmail_card_and_no_iframe():` must expect the label `"Build your own card"`.

## Out of scope
- Replacing the existing button with a new control or changing its interaction model.
- Changing the shared card’s content or layout beyond relabelling and centring this control.
- Changing the card builder flow, steps, or validation.
- Changing other buttons or navigation labels.
- Adding new languages or broader translation updates beyond the new label.
- Changing the funnel view.

## Open questions
- The full list of supported languages and exact non-English translations for “Build your own card” are not shown. Assumption: update the existing `view.write_your_own_card` key in every language object already present in `streamlit/translations.json`, with English exactly `Build your own card`, and do not add new language objects.
- The exact centring mechanism is not specified. Assumption: horizontal centring only, beneath the card/background, using the existing tertiary button styling and no other layout changes.
- Whether the internal translation key changes. Assumption: keep the existing `view.write_your_own_card` key and change its displayed value.
- Which tests must change. Assumption: update the named view-page card and background tests, plus any existing tests that assert the old label `Write your own card`.
