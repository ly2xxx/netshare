<!-- sdlc stage=plan model=deepseek-v4.1-flash:cloud from=intent.md,spec.md,docs/text-style.md#rules-for-every-piece,docs/text-style.md#facts-the-plan-must-not-guess,docs/text-style.md#done,docs/text-style.md#piece-2@551880f -->
## Approach
Add a pure `letter_text_style` validator, then bundle the six approved OFL font files and register them in `config.toml`, then make `display_greeting_letter` emit only non-default `--letter-*` variables and append the exact approved letter CSS to the background `<style>` block and `config.CSS_STYLES`. All behavior is covered by new phase-scoped tests in `streamlit/tests/test_letter_text_style.py`; alignment and URL code stay untouched.

## Coverage

| Done when (intent.md) | Spec behaviours | Phase |
| :-- | :-- | :-- |
| `letter_text_style` returns `(100, "clean", False, False)` for missing, unknown or invalid values, and clamps valid sizes to 80–160 (for example 200 becomes 160, 50 becomes 80; `"x"`, `1.5` and `True` become 100). | 1, 2, 3, 4, 5 | 1 |
| A background letter with size 120, classic, bold and italic has all four expected `--letter-` variables in its container style, with classic giving `'Lora', serif`; handwritten gives `'Caveat', cursive`. | 6, 7, 8 | 3 |
| A default letter has no `--letter-` in its markup, and a plain default letter still opens as exactly `<div class="letter-container">`. | 9, 10, 11 | 3 |
| Both the background stylesheet and `config.CSS_STYLES` contain the approved `.letter-to`/`.letter-from` and `.letter-body` rules, including the narrow-screen body-size rule only in the background block. | 12, 13 | 3 |
| The six approved `.woff2` files and the two license files exist under `streamlit/static/fonts/`, and `config.toml` names each font file. | 14, 15, 16 | 2 (15, 16); 3 (14) |
| The existing tests still pass. | 17, 18 | All phases; final whole suite |

## Phase 1: Validate letter text style
<!-- phase: 1 -->
<!-- targets: streamlit/qr/display.py, streamlit/tests/test_letter_text_style.py -->
<!-- frozen: streamlit/greeting_formats.py, streamlit/tabs/components.py, streamlit/tabs/guided_greeting.py, streamlit/tests/test_letter_position.py, streamlit/tests/test_letter_dear.py, streamlit/tests/test_message_position_link.py, streamlit/tests/test_guided_message_position.py, streamlit/tests/test_text_style_left_default.py, streamlit/tests/test_guided_left_default.py, streamlit/tests/test_letter_stationery_style.py, streamlit/tests/test_stationery.py, streamlit/tests/test_theme_config.py -->

**Goal:** `letter_text_style` returns only the approved size, font, bold and italic values and never mutates the greeting.

**Changes:**
- `streamlit/qr/display.py`: add immediately after `letter_position`:
```python
def letter_text_style(greeting: Dict) -> tuple[int, str, bool, bool]:
    size = greeting.get("text_size")
    if isinstance(size, int) and not isinstance(size, bool):
        size = max(80, min(160, size))
    else:
        size = 100

    font = greeting.get("text_font")
    if font not in ("clean", "classic", "handwritten"):
        font = "clean"

    bold = greeting.get("text_bold") is True
    italic = greeting.get("text_italic") is True
    return size, font, bold, italic
```
Use the existing `Dict` import; add no imports. Do not call `setdefault`, assignment, or any other mutating method on `greeting`.
- `streamlit/tests/test_letter_text_style.py`: new file. Import `pytest` and `from qr.display import letter_text_style`. Add the tests listed below. No fixtures, threads, servers, or file writes.

**Definition of done:**
- [ ] `streamlit/tests/test_letter_text_style.py`, test `test_helper_defaults_and_invalids`: proves spec behaviours 1–5 for defaults. Parametrize over `{}`, `{"text_size": "x"}`, `{"text_size": 1.5}`, `{"text_size": True}`, `{"text_font": "bogus", "text_bold": 1, "text_italic": "yes"}`; assert `letter_text_style(greeting) == (100, "clean", False, False)` and, for `{}`, assert `greeting == {}` after the call.
- [ ] `streamlit/tests/test_letter_text_style.py`, test `test_helper_clamps_sizes`: proves spec behaviour 2. Parametrize `(200, 160)`, `(50, 80)`, `(120, 120)`, `(80, 80)`, `(160, 160)`; assert the first returned value equals the clamped expected value.
- [ ] `streamlit/tests/test_letter_text_style.py`, test `test_helper_fonts`: proves spec behaviour 4. Parametrize `"clean"`, `"classic"`, `"handwritten"` and assert the second returned value equals the input; parametrize missing and `"other"` and assert `"clean"`.
- [ ] `streamlit/tests/test_letter_text_style.py`, test `test_helper_booleans`: proves spec behaviour 5. Parametrize `(True, True)`, `(False, False)`, `(1, False)`, `("true", False)`, and missing; assert the returned bold flag equals the expected `is True` value. Repeat for italic with `text_italic`.
- [ ] Observable check: `python -m pytest streamlit/tests/test_letter_text_style.py -v -k "test_helper_"` exits 0.

**Verify:**
```bash
python -m pytest streamlit/tests/test_letter_text_style.py -v -k "test_helper_"
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Phase 2: Bundle and register Lora and Caveat
<!-- phase: 2 -->
<!-- targets: streamlit/static/fonts/lora-latin-400-normal.woff2, streamlit/static/fonts/lora-latin-400-italic.woff2, streamlit/static/fonts/lora-latin-700-normal.woff2, streamlit/static/fonts/lora-latin-700-italic.woff2, streamlit/static/fonts/caveat-latin-400-normal.woff2, streamlit/static/fonts/caveat-latin-700-normal.woff2, streamlit/static/fonts/LICENSE-lora.txt, streamlit/static/fonts/LICENSE-caveat.txt, streamlit/.streamlit/config.toml, streamlit/tests/test_letter_text_style.py -->
<!-- frozen: streamlit/greeting_formats.py, streamlit/tabs/components.py, streamlit/tabs/guided_greeting.py, streamlit/static/fonts/OFL.txt, streamlit/tests/test_letter_position.py, streamlit/tests/test_letter_dear.py, streamlit/tests/test_message_position_link.py, streamlit/tests/test_guided_message_position.py, streamlit/tests/test_text_style_left_default.py, streamlit/tests/test_guided_left_default.py, streamlit/tests/test_letter_stationery_style.py, streamlit/tests/test_stationery.py, streamlit/tests/test_theme_config.py -->

**Goal:** The six approved font files, both licenses, and six matching `[[theme.fontFaces]]` entries exist with the exact names and metadata.

**Changes:**
- `streamlit/static/fonts/`: copy exact bytes from the approved packages:
  - `@fontsource/lora@5.3.1` `package/files/lora-latin-400-normal.woff2` → `streamlit/static/fonts/lora-latin-400-normal.woff2`
  - `package/files/lora-latin-400-italic.woff2` → `streamlit/static/fonts/lora-latin-400-italic.woff2`
  - `package/files/lora-latin-700-normal.woff2` → `streamlit/static/fonts/lora-latin-700-normal.woff2`
  - `package/files/lora-latin-700-italic.woff2` → `streamlit/static/fonts/lora-latin-700-italic.woff2`
  - `@fontsource/caveat@5.3.1` `package/files/caveat-latin-400-normal.woff2` → `streamlit/static/fonts/caveat-latin-400-normal.woff2`
  - `package/files/caveat-latin-700-normal.woff2` → `streamlit/static/fonts/caveat-latin-700-normal.woff2`
  - `@fontsource/lora@5.3.1` `package/LICENSE` → `streamlit/static/fonts/LICENSE-lora.txt`
  - `@fontsource/caveat@5.3.1` `package/LICENSE` → `streamlit/static/fonts/LICENSE-caveat.txt`
  Do not edit or replace existing `streamlit/static/fonts/OFL.txt`.
- `streamlit/.streamlit/config.toml`: append these six tables immediately after the existing `[[theme.fontFaces]]` tables and before `[server]`:
```toml
[[theme.fontFaces]]
family = "Lora"
url = "app/static/fonts/lora-latin-400-normal.woff2"
weight = 400
style = "normal"

[[theme.fontFaces]]
family = "Lora"
url = "app/static/fonts/lora-latin-400-italic.woff2"
weight = 400
style = "italic"

[[theme.fontFaces]]
family = "Lora"
url = "app/static/fonts/lora-latin-700-normal.woff2"
weight = 700
style = "normal"

[[theme.fontFaces]]
family = "Lora"
url = "app/static/fonts/lora-latin-700-italic.woff2"
weight = 700
style = "italic"

[[theme.fontFaces]]
family = "Caveat"
url = "app/static/fonts/caveat-latin-400-normal.woff2"
weight = 400
style = "normal"

[[theme.fontFaces]]
family = "Caveat"
url = "app/static/fonts/caveat-latin-700-normal.woff2"
weight = 700
style = "normal"
```
- `streamlit/tests/test_letter_text_style.py`: add `import tomllib`, `from pathlib import Path`, and the two tests below. Reuse the already-added `pytest` import.

**Definition of done:**
- [ ] `streamlit/tests/test_letter_text_style.py`, test `test_fonts_exist`: proves spec behaviour 15. Define `EXPECTED_FONT_FILES = ["lora-latin-400-normal.woff2", "lora-latin-400-italic.woff2", "lora-latin-700-normal.woff2", "lora-latin-700-italic.woff2", "caveat-latin-400-normal.woff2", "caveat-latin-700-normal.woff2", "LICENSE-lora.txt", "LICENSE-caveat.txt"]` and parametrize over it. Resolve `Path(__file__).resolve().parents[1] / "static" / "fonts" / filename`, assert `is_file()` and `stat().st_size > 0`.
- [ ] `streamlit/tests/test_letter_text_style.py`, test `test_config_toml_names_each_font_file`: proves spec behaviour 16. Define `EXPECTED_FONT_FACES` with the six `(url, family, weight, style)` values from the TOML above. Parse `Path(__file__).resolve().parents[1] / ".streamlit" / "config.toml"` with `tomllib.loads(path.read_text(encoding="utf-8"))`, build `declared = {(face["url"], face["family"], face["weight"], face["style"]) for face in data["theme"]["fontFaces"]}`, and assert every expected tuple is in `declared`.
- [ ] Observable check: `python -m pytest streamlit/tests/test_letter_text_style.py -v -k "test_fonts_"` exits 0.

**Verify:**
```bash
python -m pytest streamlit/tests/test_letter_text_style.py -v -k "test_fonts_"
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Phase 3: Render and style the letter
<!-- phase: 3 -->
<!-- targets: streamlit/qr/display.py, streamlit/config.py, streamlit/tests/test_letter_text_style.py -->
<!-- frozen: streamlit/greeting_formats.py, streamlit/tabs/components.py, streamlit/tabs/guided_greeting.py, streamlit/tests/test_letter_position.py, streamlit/tests/test_letter_dear.py, streamlit/tests/test_message_position_link.py, streamlit/tests/test_guided_message_position.py, streamlit/tests/test_text_style_left_default.py, streamlit/tests/test_guided_left_default.py, streamlit/tests/test_letter_stationery_style.py, streamlit/tests/test_stationery.py, streamlit/tests/test_theme_config.py -->

**Goal:** Non-default letter styling reaches the container only as ordered `--letter-*` variables, default markup stays byte-identical at the container open tag, and both stylesheets carry the exact approved rules.

**Changes:**
- `streamlit/qr/display.py`: add two module-level constants after the existing imports:
```python
_LETTER_FONT_FACES = """
@font-face {
    font-family: 'Lora';
    src: url('app/static/fonts/lora-latin-400-normal.woff2') format('woff2');
    font-weight: 400;
    font-style: normal;
}
@font-face {
    font-family: 'Lora';
    src: url('app/static/fonts/lora-latin-400-italic.woff2') format('woff2');
    font-weight: 400;
    font-style: italic;
}
@font-face {
    font-family: 'Lora';
    src: url('app/static/fonts/lora-latin-700-normal.woff2') format('woff2');
    font-weight: 700;
    font-style: normal;
}
@font-face {
    font-family: 'Lora';
    src: url('app/static/fonts/lora-latin-700-italic.woff2') format('woff2');
    font-weight: 700;
    font-style: italic;
}
@font-face {
    font-family: 'Caveat';
    src: url('app/static/fonts/caveat-latin-400-normal.woff2') format('woff2');
    font-weight: 400;
    font-style: normal;
}
@font-face {
    font-family: 'Caveat';
    src: url('app/static/fonts/caveat-latin-700-normal.woff2') format('woff2');
    font-weight: 700;
    font-style: normal;
}
"""

_LETTER_STYLE_CSS = """
.letter-to, .letter-from { font-family: var(--letter-font, 'Bricolage Grotesque', sans-serif); font-size: calc(1.1em * var(--letter-scale, 1)); font-weight: var(--letter-weight, 600); font-style: var(--letter-style, normal); }
.letter-body { font-family: var(--letter-font, 'Atkinson Hyperlegible Next', sans-serif); font-size: calc(1.25em * var(--letter-scale, 1)); font-weight: var(--letter-weight, 400); font-style: var(--letter-style, normal); }
@media (max-width: 420px) { .letter-body { font-size: calc(1.05em * var(--letter-scale, 1)); } }
"""
```
In the background `<style>` block inside `display_greeting_letter`, concatenate `_LETTER_FONT_FACES` immediately after the existing `@font-face` declarations and `_LETTER_STYLE_CSS` immediately before the closing `</style>`. If the existing block is a plain literal, use `+` concatenation; do not put CSS braces into an f-string.
- `streamlit/qr/display.py`: inside `display_greeting_letter`, keep the existing signature and alignment code unchanged, then compute:
```python
size, font_name, bold, italic = letter_text_style(greeting)
letter_decls: list[str] = []
if size != 100:
    letter_decls.append(f"--letter-scale: {size / 100:g};")
if font_name == "classic":
    letter_decls.append("--letter-font: 'Lora', serif;")
elif font_name == "handwritten":
    letter_decls.append("--letter-font: 'Caveat', cursive;")
if bold:
    letter_decls.append("--letter-weight: 700;")
if italic:
    letter_decls.append("--letter-style: italic;")
letter_style = " ".join(letter_decls)
```
For the background container, keep the existing background inline style exactly as-is when `letter_style` is empty. When `letter_style` is non-empty, ensure the existing declarations end with `;` and append `letter_style` with exactly one separating space. For the plain container, emit exactly `<div class="letter-container">` when `letter_style` is empty; otherwise emit `<div class="letter-container" style="{letter_style}">`. Do not change the `.letter-to` or `.letter-body` `text-align` output.
- `streamlit/config.py`: immediately before the final `</style>` in `CSS_STYLES`, append exactly these two rules and nothing else:
```css
.letter-to, .letter-from { font-family: var(--letter-font, 'Bricolage Grotesque', sans-serif); font-size: calc(1.1em * var(--letter-scale, 1)); font-weight: var(--letter-weight, 600); font-style: var(--letter-style, normal); }
.letter-body { font-family: var(--letter-font, 'Atkinson Hyperlegible Next', sans-serif); font-size: calc(1.25em * var(--letter-scale, 1)); font-weight: var(--letter-weight, 400); font-style: var(--letter-style, normal); }
```
Do not add the `@media (max-width: 420px)` rule to `CSS_STYLES`.
- `streamlit/tests/test_letter_text_style.py`: add `import re`, `import qr.display as display`, `from config import CSS_STYLES`, and `from greeting_formats import encode_greeting_to_url`. Add the fixture and tests listed below.

**Definition of done:**
- [ ] `streamlit/tests/test_letter_text_style.py`, fixture `captured_markup(monkeypatch)`: append a list, monkeypatch `display.st.markdown` to `lambda html, **kwargs: calls.append(html)`, return the list. Monkeypatch teardown restores `st.markdown`; no files or processes are created.
- [ ] `streamlit/tests/test_letter_text_style.py`, test `test_render_background_all_variables`: proves spec behaviour 6. Render `{"from": "A", "to": "B", "message": "Hi", "background": "https://example.com/bg.jpg", "text_size": 120, "text_font": "classic", "text_bold": True, "text_italic": True}`. Join captured markup, extract the `style` attribute from the `<div class="letter-container with-background"...>` tag with `re.search(r'<div class="letter-container with-background"[^>]*style="([^"]*)"', markup).group(1)`. Assert all of `"--letter-scale: 1.2;"`, `"--letter-font: 'Lora', serif;"`, `"--letter-weight: 700;"`, `"--letter-style: italic;"` are present and their indexes are in that order.
- [ ] `streamlit/tests/test_letter_text_style.py`, test `test_render_handwritten_font`: proves spec behaviour 7. Render the same background greeting with `"text_font": "handwritten"` and no size/bold/italic keys; extract the background container style; assert `"--letter-font: 'Caveat', cursive;"` is present.
- [ ] `streamlit/tests/test_letter_text_style.py`, test `test_render_classic_only`: proves spec behaviour 8. Render a background greeting with only `"text_font": "classic"` non-default; extract the container style; assert `"--letter-font: 'Lora', serif;"` is present and `"--letter-scale"`, `"--letter-weight"`, and `"--letter-style"` are absent.
- [ ] `streamlit/tests/test_letter_text_style.py`, test `test_render_default_plain_markup`: proves spec behaviour 9. Render `{"from": "A", "to": "B", "message": "Hi", "theme": "general"}`. Assert `"--letter-"` is absent from the joined markup, `'<div class="letter-container">'` is present, and `'<div class="letter-container" style='` is absent.
- [ ] `streamlit/tests/test_letter_text_style.py`, test `test_render_default_background_no_vars`: proves spec behaviour 10. Render a background greeting with no style keys; extract the background container style; assert `"--letter-"` is absent.
- [ ] `streamlit/tests/test_letter_text_style.py`, test `test_render_alignment_unchanged`: proves spec behaviour 17. For `align` in `("left", "center", "right")`, render a background greeting with `"text_align": align`; assert the joined markup contains at least two occurrences of `f'style="text-align: {align}"'`. Then render a plain greeting with `"text_align": "right"` and assert `'style="text-align: left"'` appears in the plain markup.
- [ ] `streamlit/tests/test_letter_text_style.py`, test `test_background_stylesheet_has_font_faces_and_letter_rules`: proves spec behaviours 12, 13, and 14 for the background block. Render any background greeting; join markup. Assert the exact `.letter-to, .letter-from { ... }` rule, exact `.letter-body { ... }` rule, and exact `@media (max-width: 420px) { .letter-body { font-size: calc(1.05em * var(--letter-scale, 1)); } }` are present. Assert each new rule’s index is greater than the index of the old `.letter-from, .letter-to {` / `.letter-body {` rule. For each `(url, family, weight, style)` in `EXPECTED_FONT_FACES`, assert `f"font-family: '{family}';"`, the filename from `url`, and the matching weight/style appear in the markup.
- [ ] `streamlit/tests/test_letter_text_style.py`, test `test_config_css_has_letter_rules_without_narrow_media`: proves spec behaviours 12 and 13 for `CSS_STYLES`. Assert the exact `.letter-to, .letter-from { ... }` and `.letter-body { ... }` rules from the Changes block are present, both indexes are greater than the old `.letter-from, .letter-to {` and `.letter-body {` rule indexes, and `"@media (max-width: 420px)"` is absent from `CSS_STYLES`.
- [ ] `streamlit/tests/test_letter_text_style.py`, test `test_default_url_has_no_style_params`: proves spec behaviour 11. Call `encode_greeting_to_url({"from": "A", "to": "B", "message": "Hi", "theme": "general"}, base_url="https://example.com/")` and assert the result equals `"https://example.com/?tab=view&f=A&t=B&th=general&m=Hi"`.
- [ ] Observable check: `python -m pytest streamlit/tests/test_letter_text_style.py -v -k "test_render_ or test_background_stylesheet or test_config_css or test_default_url"` exits 0.

**Verify:**
```bash
python -m pytest streamlit/tests/test_letter_text_style.py -v -k "test_render_ or test_background_stylesheet or test_config_css or test_default_url"
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Risks
- CSS cascade: if the new letter rules are inserted before the old `.letter-from, .letter-to` / `.letter-body` rules, the old fixed font sizes win. Phase 3’s index assertions in `test_background_stylesheet_has_font_faces_and_letter_rules` and `test_config_css_has_letter_rules_without_narrow_media` catch this.
- Default markup drift: a stray style attribute, whitespace, or `--letter-` variable on a default plain letter breaks existing recipients. Phase 3’s `test_render_default_plain_markup` and `test_render_default_background_no_vars` catch this; existing alignment tests are frozen.
- Container variable order or missing declarations: the spec requires scale, font, weight, style order. Phase 3’s `test_render_background_all_variables` and `test_render_classic_only` catch this.
- Font asset or config mismatch: a misspelled file, missing license, or wrong `family`/`weight`/`style` breaks plain-letter font loading. Phase 2’s `test_fonts_exist` and `test_config_toml_names_each_font_file` catch this; Phase 3 also checks the background `@font-face` filenames.
- Existing tests that pin theme font faces or old stationery CSS may fail if the new TOML/CSS is inserted incorrectly. Phase 2 and Phase 3 leave those test files frozen; the final whole suite catches any regression.
- URL drift: accidentally adding style parameters to links would change default QR payloads. Phase 3’s `test_default_url_has_no_style_params` catches the default path, and `streamlit/greeting_formats.py` is frozen.
- `CSS_STYLES` is `%`-formatted; a literal `%` in the new CSS would raise at import. The approved rules above contain no `%`; Phase 3 imports `CSS_STYLES` directly.

## Open questions
None beyond the intent’s stated assumption: this piece only makes `display_greeting_letter` honor style values already present in a greeting dict. Send-step controls and URL encoding/decoding for size, font, bold, or italic are a separate change, and `greeting_formats.py` is left unchanged. The six `.woff2` files and two licenses are copied from the exact `@fontsource/lora@5.3.1` and `@fontsource/caveat@5.3.1` package files named in the approved design.

## Hand back
When every phase is built and its Verify block passes:
1. Create `sdlc/features/018-text-style-piece-2-size-and/build-log.md` with one section per phase, in order. Head each
   one `## Phase <n>: <title>`, then list the files changed, the Verify command
   you ran and its result, and any deviation from this plan (or "none").
2. Commit it and push it to `feature/018-text-style-piece-2-size-and`.

Commit only this plan's targets and `build-log.md`. Leave every other file alone,
including other features' documents under `sdlc/features/`, even for formatting;
verification fails on any file outside the targets.

The pipeline waits for this file. Once it has a section for every phase, it
verifies the whole branch and opens the pull request.

