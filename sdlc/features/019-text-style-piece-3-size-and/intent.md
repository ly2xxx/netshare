<!-- sdlc stage=intent model=deepseek-v4.1-flash:cloud from=idea,docs/text-style.md#rules-for-every-piece,docs/text-style.md#facts-the-plan-must-not-guess,docs/text-style.md#done,docs/text-style.md#piece-3@0ecada2 -->
# Intent: Text Style: Size and Style Controls

**Owner:** @ly2xxx · **Status:** proposed (approving the review gate approves it)

## Problem
People sending greeting letters currently cannot choose how large the words are or whether they look clean, classic, or handwritten. Every letter therefore uses the same word styling, reducing the personal touch and making longer messages harder to read for some recipients.

## Outcome
Senders can set text size, text style, bold, and italic on the Send step, see the letter change, and have the recipient see the same settings. These settings affect only the three word elements `.letter-to`, `.letter-body`, and `.letter-from`; defaults leave the existing card markup and link unchanged, and the date footer, stamp, and plain recipient card never change.

## Done when
- The Send step shows text size, text style, and emphasis controls for every card, after the all-sides checkbox and before the position controls.
- A greeting link round-trips non-default text size, font, bold, and italic settings, while defaults add no `ws`, `wf`, `wb`, or `wi` parameter; size is clamped to 80–160, style is accepted only as `c` or `h`, bold and italic only as `1`, and invalid values leave no key.
- Choosing 120, Classic, and Bold on the Send step puts `ws=120`, `wf=c`, and `wb=1` in the shown URL and applies `--letter-scale: 1.2`, `'Lora', serif`, and `--letter-weight: 700` to the letter markup.
- The new English and Chinese labels for text size, text style, clean, classic, handwritten, emphasis, bold, and italic exist under the requested translation keys.
- The new link and Send-step tests pass, and `greeting_formats.py` does not import `qr.display`.
- The existing tests still pass.

## Not in scope
- Changes to `card_html`, `stamp_html`, the stamp image, the Marketing Funnel, Batch, `qr/generator.py`, or the position slider's behaviour.

## Open questions
None

## Design
Written from these approved sections, which the spec and plan stages read word for word:
- `docs/text-style.md#rules-for-every-piece`
- `docs/text-style.md#facts-the-plan-must-not-guess`
- `docs/text-style.md#done`
- `docs/text-style.md#piece-3`

