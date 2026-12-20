<!-- sdlc stage=intent model=deepseek-v4.1-flash:cloud from=idea@de041e5 -->
# Intent: Centred "Build your own card" Link on Shared Cards

**Owner:** @ly2xxx · **Status:** proposed (approving the review gate approves it)

## Problem
People who open a shared greeting card see a "Write your own card" button below the card. The button is easy to miss and its wording does not clearly invite them to build their own card, so the path from receiving a card to creating one can be overlooked. This reduces the chance that a recipient engages with the card builder.

## Outcome
In the shared card view, a centred "Build your own card" link appears just below the card and replaces the existing "Write your own card" button. Activating the link opens the card builder. The label is provided through the translation file for the languages the app supports. This most likely belongs in `streamlit/tabs/view_page.py`, with label text in `streamlit/translations.json`.

## Done when
- The shared card view shows a horizontally centred "Build your own card" link just below the card.
- The "Write your own card" button is no longer present on the shared card view.
- Activating the new link opens the card builder.
- The new link label is available in the supported translations.
- The existing tests still pass.

## Not in scope
- Changing the shared card's content, layout, or visual design beyond replacing the call-to-action.
- Changing the card builder flow, steps, or validation.
- Changing other buttons or navigation labels.
- Adding new languages or broader translation updates beyond the new label.

## Open questions
- What exactly counts as the card builder? Assumed the new link uses the same destination as the current "Write your own card" control and lands in the existing card-writing flow.
- How should the label read in non-English languages? Assumed translations for "Build your own card" will be added consistently with the existing supported languages.
- Should the link have any icon or special styling? Assumed it is a plain text link with the app's existing link styling and no icon.

