<!-- sdlc stage=spec model=deepseek-v4.1-flash:cloud from=intent.md@c0af2f5 -->
## Summary
The shared greeting-card view will replace the existing “Write your own card” button with a horizontally centred “Build your own card” link directly below the card. Activating the link will open the existing card-writing flow, and the label will be supplied through the existing translation file for every supported language.

## Behaviour
1. Given a non-funnel shared card view with a valid decoded greeting, when `render()` completes, then a single call-to-action link labelled with `get_text("view.write_your_own_card")` is rendered immediately below the greeting card.
2. Given the app language is English, when the shared card view renders the call-to-action link, then its visible label is exactly `"Build your own card"`.
3. Given a non-funnel shared card view with a valid decoded greeting, when the rendered output is inspected, then no `st.button` with key `"view_write_own_card"` and no visible label `"Write your own card"` is present.
4. Given the call-to-action link is rendered below the card, when its layout position is inspected, then it is horizontally centred directly below the card.
5. Given a user activates the call-to-action link on a shared card URL, when the activation is handled, then the shared-card query parameters are cleared and the existing card-writing flow is displayed.
6. Given the query parameters are empty, when `render()` runs, then the existing invalid-data error and home button are shown and no “Build your own card” link is rendered.
7. Given the query parameters are present but do not decode to a greeting, when `render()` runs, then the existing invalid-data error and home button are shown and no “Build your own card” link is rendered.
8. Given the greeting type is `"funnel"`, when `render()` runs, then `render_funnel_view(query_params)` is used and no “Build your own card” link is added to the funnel view.
9. Given any locale object already present in `streamlit/translations.json`, when `get_text("view.write_your_own_card")` is called for that locale, then it returns a non-empty localized label for the link.
10. Given the existing automated test suite, when it is run without network access, secrets, or manual steps, then all existing tests pass.

## Interfaces
### `streamlit/tabs/view_page.py`

```python
def render() -> None
```
Changed: in the non-funnel shared card branch, replace the existing `st.button(_("view.write_your_own_card"), type="tertiary", key="view_write_own_card")` with the centred call-to-action link labelled by `_("view.write_your_own_card")`. Activating the link clears `st.query_params` and reruns into the existing card-writing flow. No new function signature is added.

```python
def render_funnel_view(params: dict) -> None
```
Unchanged.

### `streamlit/translations.json`

Existing key to change:

```json
"view.write_your_own_card": "Build your own card"
```

- `en`: exactly `"Build your own card"`.
- Every other locale object already present in `streamlit/translations.json`: same key with the approved translation of `"Build your own card"`.

No new translation key is added.

## Out of scope
- Changing the shared card’s content, layout, or visual design beyond replacing the call-to-action with a centred plain-text link.
- Changing the card builder flow, steps, or validation.
- Changing the destination beyond the existing “Write your own card” control’s destination.
- Changing other buttons or navigation labels.
- Adding new languages or broader translation updates beyond the new label.
- Adding an icon or special styling beyond horizontal centring and the app’s existing link styling.

## Open questions
- The exact non-English translations for “Build your own card” are not provided. Assumption: the translation owner supplies them under the existing key `view.write_your_own_card` for every locale already present; English is exactly `"Build your own card"`.
- The intent does not provide a new translation key name. Assumption: reuse the existing key `view.write_your_own_card` rather than inventing a new key.
- “Card builder” destination is not otherwise defined. Assumption: the link uses the same destination as the current “Write your own card” control: clear `st.query_params` and rerun into the existing card-writing flow.
- The exact mechanism for horizontal centring is not specified. Assumption: use the app’s existing link styling and an existing centred container/layout approach, with no icon.
