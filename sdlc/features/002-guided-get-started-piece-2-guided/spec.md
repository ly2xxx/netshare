<!-- sdlc stage=spec model=deepseek-v4.1-flash:cloud from=intent.md,docs/guided-get-started.md#rules-for-every-piece,docs/guided-get-started.md#facts-the-plan-must-not-guess,docs/guided-get-started.md#done,docs/guided-get-started.md#piece-2@dbb3eed -->
## Summary
The Get Started tab’s Marketing Funnel choice becomes an enabled four-step guided path: content, offer, branding, generate. The path ends with the same downloadable funnel QR and result presentation as the Marketing Funnel tab, while the existing Create and Funnel tabs keep their current look and behavior. The approved greeting review fixes are also included.

## Behaviour
1. Given the Get Started chooser, when rendered, then `guided_choose_funnel_btn` is enabled and no `guided.choose.funnel_soon` caption is rendered.
2. Given the Get Started chooser, when `guided_choose_funnel_btn` is clicked, then `guided_path` is `"funnel"`, `guided_step` is `0`, and `guided_generated` is `False`.
3. Given the funnel path is open, when a step is rendered, then the flow uses `FUNNEL_STEPS` as exactly four steps, `st.progress` shows `progress_fraction(step, len(FUNNEL_STEPS))`, and the `guided.progress` caption is above the step.
4. Given funnel step `0`, when rendered, then `guided_back_btn` is absent, `guided_next_btn` is present, and `guided_start_over_btn` is present.
5. Given funnel step `3`, when rendered, then `guided_next_btn` is absent and `guided_back_btn` is present.
6. Given a funnel step greater than `0`, when `guided_back_btn` is clicked, then `guided_step` decreases by one and `guided_generated` becomes `False`.
7. Given a funnel step less than `3`, when `guided_next_btn` is clicked, then `guided_step` increases by one and `guided_generated` becomes `False`.
8. Given any funnel step, when `guided_start_over_btn` is clicked, then every session-state key starting `guided_` is removed, non-guided keys remain, and the chooser is shown.
9. Given the funnel path is opened for the first time, when funnel fields initialize, then `guided_f_video_url`, `guided_f_landing_url`, `guided_f_offer_text`, `guided_f_promo_code`, `guided_f_urgency`, `guided_f_brand`, and `guided_f_visible` are empty strings, `guided_f_headline` is `"🎁 EXCLUSIVE OFFER"`, `guided_f_cta_text` is `"Shop Now →"`, and `guided_f_theme` is `"fireworks"`.
10. Given any funnel field is edited, when its step reruns, then the corresponding `guided_f_*` stored key is updated and the field renders from that stored value after navigation.
11. Given the content step with a non-empty video URL, when rendered, then the validation result returned by `validate_video_url` is displayed.
12. Given the content step with an empty video URL and a landing URL starting with `http://` or `https://`, when rendered, then `guided_next_btn` is enabled.
13. Given the content step with a missing, blank, or non-`http://`/`https://` landing URL, when rendered, then `guided_next_btn` is disabled and the `guided.missing_fields` warning names `landing_url`.
14. Given the offer step with any of `headline`, `offer_text`, or `cta_text` missing or blank, when rendered, then `guided_next_btn` is disabled and the `guided.missing_fields` warning names the missing required fields in `missing_funnel_fields` order, excluding `landing_url`.
15. Given the offer step with `headline`, `offer_text`, and `cta_text` non-blank, when rendered, then `guided_next_btn` is enabled and optional `promo_code` and `urgency` do not affect it.
16. Given the branding step, when rendered, then the theme selector offers exactly `fireworks`, `lights`, `confetti`, `stars`, and `champagne`, using `funnel_tab.py`’s `theme_options` labels, with `guided_f_theme` selected.
17. Given the branding step, when the user changes brand name, theme, or QR label, then `guided_f_brand`, `guided_f_theme`, and `guided_f_visible` store the new values.
18. Given the branding step, when rendered, then `guided_next_btn` is enabled because branding has no required fields.
19. Given the generate step before generation, when rendered, then the summary is shown, `guided_generate_btn` is present, and no download button is rendered.
20. Given the generate step, when `guided_generate_btn` is clicked, then `guided_generated` is `True` and `render_funnel_result` is called with funnel data built from the stored `guided_f_*` fields and `visible_message=guided_f_visible`.
21. Given generated funnel data, when the result renders, then exactly one `download_button` is available and it uses the same funnel result rendering as the Marketing Funnel tab.
22. Given `render_funnel_result` is called with sample funnel data and a visible message, when it renders, then exactly one download button is present.
23. Given the Marketing Funnel tab generates valid funnel data, when it renders the result, then it calls `render_funnel_result` and the tab’s user-visible result remains unchanged.
24. Given the guided greeting message step and a from or to name containing HTML, when the preview renders, then `from_name` and `to_name` are HTML-escaped in the preview.
25. Given the guided greeting message text area contains HTML, when its `on_change` callback runs, then `guided_g_message_input` and `guided_g_message` contain the HTML-stripped text and `guided.greeting.html_removed` is shown.
26. Given the HTML-removal warning has been shown for a message change, when the app reruns without another HTML-stripping change, then the warning is not shown again.
27. Given the guided greeting message contains no HTML, when its text area changes, then `guided.greeting.html_removed` is not shown.
28. Given the guided greeting theme step, when theme buttons render, then each button’s `help` is the translated `guided.greeting.theme_help` text for that theme.
29. Given `translations.json`, when loaded, then `en` and `zh` have identical key sets and every new guided-flow string is present under a `guided.` key in both languages.
30. Given the repository test suite, when run from the repository root with `python -m pytest -q`, then all existing tests pass and the new tests for `is_http_url`, `missing_funnel_fields`, the guided funnel walkthrough, funnel result download, greeting preview escaping, and message HTML stripping pass.

## Interfaces
- `streamlit/utils/wizard.py`:
  ```python
  FUNNEL_STEPS = ["content", "offer", "branding", "generate"]

  def is_http_url(url: str) -> bool
  def missing_funnel_fields(fields: Mapping[str, Any]) -> List[str]
  ```
  `missing_funnel_fields` checks `"landing_url"`, `"headline"`, `"offer_text"`, and `"cta_text"` in that order; a `landing_url` that fails `is_http_url` counts as missing. Existing wizard helpers keep their signatures and remain Streamlit-free.

- `streamlit/tabs/funnel_tab.py`:
  ```python
  def render_funnel_result(funnel_data: Dict, visible_message: str) -> None
  ```
  The existing `render()` calls this function for the result section after generation.

- `streamlit/tabs/guided_funnel.py`:
  ```python
  def render_step(step: int) -> None
  ```
  Stores and reads these session-state keys:
  `guided_f_video_url`, `guided_f_landing_url`, `guided_f_headline`, `guided_f_offer_text`, `guided_f_cta_text`, `guided_f_promo_code`, `guided_f_urgency`, `guided_f_brand`, `guided_f_theme`, `guided_f_visible`.
  Each field widget uses key `<stored key>_input`, starts with `value=` the stored value, and writes its returned value back to the stored key.
  The generate button key is `guided_generate_btn`.

- `streamlit/tabs/demo_tab.py`:
  `render() -> None` keeps its signature and tab key `"demo"`. On the chooser it enables `guided_choose_funnel_btn`; on the funnel path it renders `guided_funnel.render_step(step)` using `FUNNEL_STEPS` as the total and the existing navigation keys `guided_back_btn`, `guided_next_btn`, and `guided_start_over_btn`. Navigation buttons change state through `on_click` callbacks; no `st.rerun()` is used.

- `streamlit/tabs/guided_greeting.py`:
  Existing signatures stay unchanged:
  ```python
  def _render_greeting_card_preview(from_name: str, to_name: str, message: str, theme: str) -> None
  ```
  It escapes `from_name` and `to_name` with `html.escape`. The `guided_g_message_input` text area gains `on_change` behavior that strips HTML from the widget value itself and uses session key `guided_g_html_removed` to show `guided.greeting.html_removed` once. Theme button help uses `_("guided.greeting.theme_help", theme=...)`.

- `streamlit/translations.json`:
  Add new guided-flow user-facing strings under `guided.` in both `en` and `zh`; named keys include `guided.greeting.html_removed` and `guided.greeting.theme_help`.

## Out of scope
- Custom video URLs as greeting backgrounds.
- Animated QR codes.
- Batch mode.
- URL prefill for the guided flow (`?from=`, `?landing_url=`).
- Removing the old `demo_tab.*` translation keys.
- Changes to `utils/demo_data.py`.
- Changing the Create or Funnel tabs beyond moving existing result-rendering code into `render_funnel_result`.

## Open questions
None.
