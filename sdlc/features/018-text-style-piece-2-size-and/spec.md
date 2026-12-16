<!-- sdlc stage=spec model=deepseek-v4.1-flash:cloud from=intent.md,docs/text-style.md#rules-for-every-piece,docs/text-style.md#facts-the-plan-must-not-guess,docs/text-style.md#done,docs/text-style.md#piece-2@34063ce -->
## Summary

Greeting letters can now ask for word size 80–160, a clean, classic, or handwritten font, and independent bold and italic using values already present in the greeting. `display_greeting_letter` validates and clamps those values, emits scoped CSS variables only for non-defaults, and bundles the approved Lora/Caveat fonts while default letters keep their current markup and link.

## Behaviour

1. Given `greeting` is empty or missing `text_size`, `text_font`, `text_bold`, and `text_italic`, when `letter_text_style` is called, then it returns `(100, "clean", False, False)`.
2. Given `text_size` is a non-bool integer, when `letter_text_style` is called, then it returns that integer clamped to 80–160 (`200`→160, `50`→80, `120`→120, `80`→80, `160`→160).
3. Given `text_size` is `"x"`, `1.5`, or `True`, when `letter_text_style` is called, then it returns `100`.
4. Given `text_font` is `"clean"`, `"classic"`, or `"handwritten"`, when `letter_text_style` is called, then it returns that value; given it is missing or any other value, then it returns `"clean"`.
5. Given `text_bold` or `text_italic` is exactly `True`, when `letter_text_style` is called, then the corresponding returned flag is `True`; given the value is missing or anything other than `True`, then the flag is `False`.
6. Given a background greeting with `text_size` 120, `text_font` `"classic"`, `text_bold` `True`, and `text_italic` `True`, when `display_greeting_letter` renders, then the container inline style contains `--letter-scale: 1.2;`, `--letter-font: 'Lora', serif;`, `--letter-weight: 700;`, and `--letter-style: italic;` in that order.
7. Given a background greeting with `text_font` `"handwritten"`, when `display_greeting_letter` renders, then the container inline style contains `--letter-font: 'Caveat', cursive;`.
8. Given a greeting with only `text_font` `"classic"` non-default and size, bold, and italic at defaults, when `display_greeting_letter` renders, then the container inline style contains `--letter-font: 'Lora', serif;` and no `--letter-scale`, `--letter-weight`, or `--letter-style`.
9. Given a plain letter with missing or default text-style values, when `display_greeting_letter` renders, then its markup contains no `--letter-` and it opens with exactly `<div class="letter-container">`.
10. Given a background letter with missing or default text-style values, when `display_greeting_letter` renders, then its container inline style contains no `--letter-` declaration.
11. Given a greeting with missing or default text-style values, when `encode_greeting_to_url` is called, then the URL contains no new size, font, bold, or italic parameter and is otherwise the same as the current encoding.
12. Given the generated background `<style>` block and `config.CSS_STYLES`, when each is read as text, then both contain `.letter-to, .letter-from { font-family: var(--letter-font, 'Bricolage Grotesque', sans-serif); font-size: calc(1.1em * var(--letter-scale, 1)); font-weight: var(--letter-weight, 600); font-style: var(--letter-style, normal); }` and `.letter-body { font-family: var(--letter-font, 'Atkinson Hyperlegible Next', sans-serif); font-size: calc(1.25em * var(--letter-scale, 1)); font-weight: var(--letter-weight, 400); font-style: var(--letter-style, normal); }`.
13. Given the generated background `<style>` block, when read as text, then it contains `@media (max-width: 420px) { .letter-body { font-size: calc(1.05em * var(--letter-scale, 1)); } }` and `config.CSS_STYLES` does not contain that narrow-screen rule.
14. Given the generated background `<style>` block, when read as text, then it declares `@font-face` rules for family `Lora` from the four Lora `.woff2` filenames in Interfaces and family `Caveat` from the two Caveat `.woff2` filenames in Interfaces.
15. Given `streamlit/static/fonts/`, when listed, then it contains `lora-latin-400-normal.woff2`, `lora-latin-400-italic.woff2`, `lora-latin-700-normal.woff2`, `lora-latin-700-italic.woff2`, `caveat-latin-400-normal.woff2`, `caveat-latin-700-normal.woff2`, `LICENSE-lora.txt`, and `LICENSE-caveat.txt`.
16. Given `streamlit/.streamlit/config.toml`, when parsed, then it has one `[[theme.fontFaces]]` table for each of the six `.woff2` filenames, with `family` `Lora` for the four Lora files and `Caveat` for the two Caveat files, `url = "app/static/fonts/<file>"`, and weight/style matching the filename.
17. Given a letter with `text_align` `"left"`, `"center"`, or `"right"`, when `display_greeting_letter` renders, then the existing alignment output is unchanged: the background `.letter-to` and `.letter-body` carry `text-align` set to that value, and the plain `.letter-to` carries `text-align: left`.
18. Given the existing automated test suite, when run without network access, secrets, or manual steps, then it passes.

## Interfaces

- `streamlit/qr/display.py`
  - Add `def letter_text_style(greeting: Dict) -> tuple[int, str, bool, bool]`. It reads `text_size`, `text_font`, `text_bold`, and `text_italic` from `greeting`; it does not add keys to the greeting.
  - Keep `def display_greeting_letter(greeting: Dict) -> None` unchanged in signature; its rendered container may include `--letter-*` inline variables, and its background `<style>` block gains the approved font-face and letter CSS rules.
- `streamlit/config.py`
  - Append the approved `.letter-to, .letter-from`, `.letter-body`, and background-only narrow-screen `.letter-body` rules to the existing `CSS_STYLES`.
- `streamlit/.streamlit/config.toml`
  - Add one `[[theme.fontFaces]]` table for each of the six `.woff2` files, with `family` `Lora` or `Caveat`, `url = "app/static/fonts/<file>"`, and weight/style matching the filename.
- `streamlit/static/fonts/`
  - Add `lora-latin-400-normal.woff2`, `lora-latin-400-italic.woff2`, `lora-latin-700-normal.woff2`, `lora-latin-700-italic.woff2`, `caveat-latin-400-normal.woff2`, `caveat-latin-700-normal.woff2`, `LICENSE-lora.txt`, and `LICENSE-caveat.txt`.

## Out of scope

- `card_html`, `stamp_html`, the stamp image, the date footer, and the plain recipient card.
- The Marketing Funnel, Batch, `qr/generator.py`, and the position slider’s behaviour.
- New colours, fonts outside the six approved `.woff2` files, or CSS selectors beyond `.letter-to`, `.letter-body`, and `.letter-from`.
- The letter’s existing alignment behaviour and the default card’s markup and link.
- Send-step controls and URL encoding/decoding/query parameters for size, font, bold, or italic.
- Signature changes to `create_holiday_greeting`, `build_greeting_qr`, `encode_greeting_to_url`, or `decode_greeting_from_url` to add these style values.

## Open questions

- The intent does not name Send-step controls or link parameters for size, font, bold, or italic. Assumption: this change only makes `display_greeting_letter` honor values already present in a greeting dict; adding sender controls and URL encoding/decoding for those values is a separate change.
