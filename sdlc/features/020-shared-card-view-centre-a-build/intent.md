<!-- sdlc stage=intent model=deepseek-v4.1-flash:cloud from=idea,intent.md@3d1bba6 -->
# Intent: Centred "Build your own card" Button on Shared Cards

**Owner:** @ly2xxx · **Status:** proposed (approving the review gate approves it)

## Problem
People who open a shared greeting card see a "Write your own card" button below the card. The button is easy to miss and its wording does not clearly invite them to build their own card, so the path from receiving a card to creating one can be overlooked. This reduces the chance that a recipient engages with the card builder.

## Outcome
In the shared card view, the existing link-style (tertiary) button below the card remains, is relabelled "Build your own card", and is horizontally centred. Activating it still clears the query parameters and reruns the view on the same page. The label is available through the translation file for the languages the app supports. This most likely belongs in `streamlit/tabs/view_page.py`, with label text in `streamlit/translations.json`.

## Done when
- The shared card view shows the existing link-style (tertiary) button below the card with the label "Build your own card".
- The button is horizontally centred under the card.
- Activating the button clears the query parameters and reruns on the same page.
- The "Build your own card" label is available in the supported translations.
- The view-page card and background tests are updated for the new label and behaviour.
- The existing tests still pass.

## Not in scope
- Replacing the existing button with a new control or changing its interaction model.
- Changing the shared card's content or layout beyond relabelling and centring this control.
- Changing the card builder flow, steps, or validation.
- Changing other buttons or navigation labels.
- Adding new languages or broader translation updates beyond the new label.

## Open questions
- What does "centred" cover? Assumed horizontal centring beneath the card only, with the existing button styling.
- Should the internal translation key change? Assumed the existing key may remain while the displayed label changes to "Build your own card".
- Which tests must change? Assumed the listed card and background view-page tests are updated, plus any other existing tests affected by the label change.
- What changed from the previous intent? Revised to keep the existing tertiary button rather than replace it with a link, to relabel and centre it, and to keep clearing query parameters and rerunning on the same page.

## Read with this
The idea names these files. Follow them where they are more exact than this intent.
- `streamlit/tests/test_view_page_background.py`
- `streamlit/tests/test_view_page_card.py`

