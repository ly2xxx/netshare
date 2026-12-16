<!-- sdlc stage=spec model=deepseek-v4.1-flash:cloud from=intent.md,docs/dear-and-no-theme.md#rules-for-every-piece,docs/dear-and-no-theme.md#facts-the-plan-must-not-guess,docs/dear-and-no-theme.md#piece-1@185cfda -->
## Summary
This piece changes the shared greeting-letter renderer so both background and plain letters open with a localized “Dear {recipient},” line when a recipient name is present, and close with the sender’s name right-aligned when present. The old To/From header is removed, the position help text is updated, and existing stationery, escaping, colours, fonts and layout behavior remain.

## Behaviour
1. Given a background greeting with `to` set to `Andreas`, `from` set to `Linda`, and a message, when `display_greeting_letter` renders it, then the iframe `srcdoc` contains `Dear Andreas,` in a `letter-to` div and `Linda` in a right-aligned `letter-from` div, with no `To:`, no `From:`, and no `letter-header` div.
2. Given the same background greeting, when rendered, then the `srcdoc` order is top spacer, `Dear Andreas,`, `letter-body`, `Linda`, bottom spacer, footer, icon.
3. Given a background greeting with decoded `text_align` equal to `right`, when rendered, then the `letter-to` greeting div has `style="text-align: right"`.
4. Given a background greeting with `to` equal to an empty string, when rendered, then no `letter-to` div is present.
5. Given a background greeting with `from` equal to an empty string, when rendered, then no `letter-from` div is present.
6. Given a background greeting with `to` equal to `<b>A</b>`, when rendered, then the `letter-to` div contains escaped `&lt;b&gt;A&lt;/b&gt;` and does not contain a raw `<b>A</b>` element.
7. Given a background greeting with `from` equal to `<b>A</b>`, when rendered, then the `letter-from` div contains escaped `&lt;b&gt;A&lt;/b&gt;` and does not contain a raw `<b>A</b>` element.
8. Given a plain letter greeting with no background, `to` set to `Andreas`, and `from` set to `Linda`, when `display_greeting_letter` renders it, then the markdown output has `Dear Andreas,` before the `letter-body`, `Linda` after the `letter-body`, and no `To:`, no `From:`, and no `letter-header` div.
9. Given the same plain letter greeting, when rendered, then the greeting line has `text-align: left`, the sign-off has `text-align: right`, and the order is greeting, body, sign-off, icon, footer.
10. Given `streamlit/config.py` after the change, when `CSS_STYLES` is read, then it contains `.letter-container.with-background .letter-to, .letter-container.with-background .letter-from { z-index: 2; }` and still contains the existing `.letter-header` CSS rules.
11. Given `st.session_state["language"]` is `en`, when `display.dear` is formatted with `name="Andreas"`, then the text is `Dear Andreas,`.
12. Given `st.session_state["language"]` is `zh`, when `display.dear` is formatted with `name="李"`, then the text is `亲爱的李：`.
13. Given `st.session_state["language"]` is `en`, when `_('guided.flow.position.help')` is read, then the text is `0 puts the letter at the top. 100 puts it just above the date.`
14. Given `st.session_state["language"]` is `zh`, when `_('guided.flow.position.help')` is read, then the text is `0 在最上方，100 在日期上方。`
15. Given a background greeting omits the `to` key, when rendered, then the `letter-to` line contains `Dear Friend,`.
16. Given a background greeting omits the `from` key, when rendered, then the `letter-from` line contains `Me`.
17. Given the changed code and updated help-text expectation, when pytest runs offline in `streamlit/tests/`, then `test_letter_stationery_style.py`, `test_letter_position.py`, `test_guided_message_position.py`, and the new `test_letter_dear.py` pass.

## Interfaces
- `streamlit/qr/display.py`
  - `def display_greeting_letter(greeting: Dict) -> None` — signature unchanged; behavior changes to omit `.letter-header`, render the localized greeting line when `to_name` is non-empty, render the right-aligned sign-off when `from_name` is non-empty, and preserve the defined background and plain branch ordering.
  - `def letter_position(greeting: Dict) -> tuple[int, str]` — signature and return type unchanged; its alignment value supplies the background greeting line’s `text-align`.
- `streamlit/config.py`
  - `CSS_STYLES: str` — add the exact rule `.letter-container.with-background .letter-to, .letter-container.with-background .letter-from { z-index: 2; }`; keep existing `.letter-header` rules in place.
- `streamlit/translations.json`
  - Add `display.dear` with `en`: `Dear {name},` and `zh`: `亲爱的{name}：`.
  - Change `guided.flow.position.help` with `en`: `0 puts the letter at the top. 100 puts it just above the date.` and `zh`: `0 在最上方，100 在日期上方。`.
  - Leave unused keys such as `display.to_label` and `display.from_label` in place.
- `streamlit/tests/test_guided_message_position.py`
  - Update the expected `guided.flow.position.help` tuple in `test_position_translations_exist_in_english_and_chinese` to the new English and Chinese text.
- `streamlit/tests/test_letter_dear.py`
  - New test module; no production signature changes. It must cover the background `srcdoc`, plain `markdown`, escaping, empty values, ordering and Chinese `display.dear` behavior.

## Out of scope
- Theme and “no theme” behavior from piece 2, including changing `general`, `THEME_ICONS`, or the guided theme buttons.
- `card_html`, `stamp_html`, the stamp image, and stamp-generation behavior.
- The Marketing Funnel, Batch, `qr/generator.py`, `greeting_formats.py`, and Examples’ list of themes.
- Removing the now-unused `.letter-header` CSS rules or unused `display.to_label` / `display.from_label` translation keys.
- New colours, fonts, stationery, animations, or view-specific letter rendering.
- Changing Send, Scan, recipient page, or Examples views to render letters outside `qr.display.display_greeting_letter`.

## Open questions
The design specifies omitting a line only when `to_name` / `from_name` are empty, while the existing code defaults missing `to` / `from` keys to `Friend` / `Me`. Assumption: those existing missing-key defaults remain, so only empty-string values omit a line and absent keys render `Friend` / `Me`.
