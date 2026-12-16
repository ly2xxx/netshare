<!-- sdlc stage=spec model=deepseek-v4.1-flash:cloud from=intent.md,docs/dear-and-no-theme.md#rules-for-every-piece,docs/dear-and-no-theme.md#facts-the-plan-must-not-guess,docs/dear-and-no-theme.md#done,docs/dear-and-no-theme.md#piece-2@1870f3e -->
## Summary
The guided greeting flow’s Occasion step will offer the existing `general` theme as “No theme” first and default to it, so senders can send a plain card without choosing an unwanted seasonal theme. The new labels and help text are translated in English and Chinese, while the existing `general` behaviour remains the plain-card output: ✉️ on the stamp and `th=general` in the generated link.

## Behaviour
1. Given a fresh guided greeting path with no `guided_g_theme` session value, when `_init_fields()` runs, then `st.session_state["guided_g_theme"]` is `"general"`.
2. Given a fresh guided greeting path, when `_init_fields()` runs, then `guided_g_from`, `guided_g_to`, and `guided_g_message` still equal the corresponding `from_name`, `to_name`, and `message` values from `get_seasonal_demo()`.
3. Given the Occasion step is rendered on a fresh guided path, when the theme buttons are inspected, then `guided_theme_general` is the first theme button and is `primary`.
4. Given the Occasion step is rendered on a fresh guided path, when the `guided_theme_general` button is inspected, then its label is `✉️ No theme` and its help is `Send the card without a theme icon`.
5. Given the Occasion step is rendered, when the theme button keys are inspected, then they are `guided_theme_general` followed by `guided_theme_snowflake`, `guided_theme_fireworks`, `guided_theme_lights`, `guided_theme_stars`, `guided_theme_confetti`, `guided_theme_champagne`, `guided_theme_hearts`, `guided_theme_valentine`, `guided_theme_farewell`, and `guided_theme_burn_after_read` in that order.
6. Given the Occasion step is rendered, when the theme button layout is inspected, then the buttons are placed in `st.columns(5)` rows, with at most five buttons per row and the remaining button on the final row.
7. Given the Occasion step is rendered on a fresh guided path, when the ten non-`general` theme buttons are inspected, then each is `secondary`.
8. Given the Occasion step is rendered, when the ten non-`general` theme buttons are inspected, then each uses its existing `_theme_name_key(theme)` label and its existing `guided.greeting.theme_help` help.
9. Given the Occasion step is displayed with `guided_g_theme == "general"`, when the user clicks `guided_theme_snowflake`, then `st.session_state["guided_g_theme"]` is `"snowflake"`, `guided_theme_snowflake` is `primary`, and `guided_theme_general` is `secondary`.
10. Given the Occasion step is displayed after Snowflake was chosen, when the user clicks `guided_theme_general`, then `st.session_state["guided_g_theme"]` is `"general"`, `guided_theme_general` is `primary`, and `guided_theme_snowflake` is `secondary`.
11. Given the Send step with `guided_g_theme == "general"`, when the stamp is rendered, then it shows `✉️`.
12. Given the Send step with `guided_g_theme == "general"`, when the greeting URL is generated, then the URL contains `th=general`.
13. Given language `en`, when `get_text` reads `guided.theme.none` and `guided.theme.none_help`, then the values are exactly `✉️ No theme` and `Send the card without a theme icon`.
14. Given language `zh`, when `get_text` reads `guided.theme.none` and `guided.theme.none_help`, then the values are exactly `✉️ 无主题` and `不带主题图标发送贺卡`.
15. Given the existing repository test suite, when it runs in `streamlit/tests/` without network access, then no existing test fails.

## Interfaces
No new public Python function signatures are added; these existing items change behaviour or are pinned by tests.

**`streamlit/tabs/guided_greeting.py`**
- `def _init_fields() -> None` — unchanged signature; `guided_g_theme` initializes to `"general"` instead of `get_seasonal_demo().theme`, while `guided_g_from`, `guided_g_to`, and `guided_g_message` still initialize from `get_seasonal_demo()`.
- `def _render_theme_step() -> None` — unchanged signature; renders `general` first using `_("guided.theme.none")` and `_("guided.theme.none_help")`, then the ten non-`general` themes in `THEME_ICONS` order, five per row.
- `def _set_theme(theme: str) -> None` — unchanged signature; used by the `guided_theme_general` button with `args=("general",)`.
- `def _theme_name_key(theme: str) -> str` — unchanged signature; not used for the `general` tile.
- `def _render_generate_step() -> None` — unchanged signature; the stamp for `general` remains `✉️` through the existing `THEME_ICONS.get(theme) or "✉️"` behaviour.

**`streamlit/translations.json`**
- Add `guided.theme.none` under both `en` and `zh`: `en` = `✉️ No theme`, `zh` = `✉️ 无主题`.
- Add `guided.theme.none_help` under both `en` and `zh`: `en` = `Send the card without a theme icon`, `zh` = `不带主题图标发送贺卡`.

**`streamlit/tests/test_guided_greeting.py`**
- Rename `def test_theme_buttons_exclude_general_and_selected_is_primary()` to `def test_theme_buttons_start_with_no_theme_selected()`; no parameters, no return value.

**`streamlit/tests/test_no_theme.py`**
- New test module covering the fresh `guided_g_theme`, the `guided_theme_general` label and help, Snowflake-then-No-theme reset, the Send-step stamp and `th=general` URL, and the `en`/`zh` translation values.

## Out of scope
- New theme names or new icon or colour definitions.
- Changes to `THEME_ICONS`, `THEME_COLORS`, `qr/generator.py`, `greeting_formats.py`, `card_html`, `stamp_html`, the stamp image, the Marketing Funnel, Batch, or Examples’ list of themes.
- Changes to the seasonal sample’s from, to, or message values.
- Changes to the other themes’ labels, help, order, or selection behaviour.
- Changes to the letter/recipient layout.
- Changes outside the guided Occasion step and the stated Send-step stamp/URL behaviour.

## Open questions
None
