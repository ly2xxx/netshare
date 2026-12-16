<!-- sdlc stage=intent model=deepseek-v4.1-flash:cloud from=idea,docs/text-style.md#rules-for-every-piece,docs/text-style.md#facts-the-plan-must-not-guess,docs/text-style.md#done,docs/text-style.md#piece-2@1979c87 -->
# Intent: Letter size and style

**Owner:** @ly2xxx · **Status:** proposed (approving the review gate approves it)

## Problem
People sending a greeting can choose the words and the card, but the letter itself always draws those words at one fixed size and font. A sender who wants a short note to feel larger, a classic or handwritten tone, or bold/italic emphasis cannot express it, so the letter can read flatter than the greeting they composed.

## Outcome
A greeting can ask for the letter's words to be drawn at a size from 80 to 160 and in a clean, classic or handwritten font, with bold and italic as separate choices. The letter rendering in `streamlit/qr/display.py` honors valid values, clamps sizes into range, ignores unknown fonts, and keeps today's look for missing, invalid or default values. The six approved Lora and Caveat font files and their licenses are bundled, both the background stylesheet and `config.CSS_STYLES` size and style only `.letter-to`, `.letter-body` and `.letter-from`, and a default letter's markup and link are unchanged.

## Done when
- `letter_text_style` returns `(100, "clean", False, False)` for missing, unknown or invalid values, and clamps valid sizes to 80–160 (for example 200 becomes 160, 50 becomes 80; `"x"`, `1.5` and `True` become 100).
- A background letter with size 120, classic, bold and italic has all four expected `--letter-` variables in its container style, with classic giving `'Lora', serif`; handwritten gives `'Caveat', cursive`.
- A default letter has no `--letter-` in its markup, and a plain default letter still opens as exactly `<div class="letter-container">`.
- Both the background stylesheet and `config.CSS_STYLES` contain the approved `.letter-to`/`.letter-from` and `.letter-body` rules, including the narrow-screen body-size rule only in the background block.
- The six approved `.woff2` files and the two license files exist under `streamlit/static/fonts/`, and `config.toml` names each font file.
- The existing tests still pass.

## Not in scope
`card_html`, `stamp_html`, the stamp image, the Marketing Funnel, Batch, `qr/generator.py`, and the position slider's behavior. The date footer, stamp and plain recipient card never change. No new colour, and no fonts outside the six approved files. The letter's existing alignment behavior and the default card's markup and link stay as they are.

## Open questions
- The approved design does not name new Send-step controls or link parameters for size, font, bold or italic. Assumption: this piece makes the letter honor values already present in a greeting; adding sender controls or their URL encoding is a separate change.

## Design
Written from these approved sections, which the spec and plan stages read word for word:
- `docs/text-style.md#rules-for-every-piece`
- `docs/text-style.md#facts-the-plan-must-not-guess`
- `docs/text-style.md#done`
- `docs/text-style.md#piece-2`

