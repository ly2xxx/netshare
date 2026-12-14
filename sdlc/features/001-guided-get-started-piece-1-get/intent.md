<!-- sdlc stage=intent model=deepseek-v4.1-flash:cloud from=idea,docs/guided-get-started.md#rules-for-every-piece,docs/guided-get-started.md#facts-the-plan-must-not-guess,docs/guided-get-started.md#piece-1@d3db5e3 -->
# Intent: Guided Get Started Greeting Flow

**Owner:** @ly2xxx · **Status:** proposed (approving the review gate approves it)

## Problem
New visitors who want to make a greeting currently see a demo sample with a disabled download, not a clear guided path to a finished, downloadable QR. This makes the first tab less useful for learning the product and leaves visitors unsure what to do next. The Get Started experience should reduce that friction by walking them from a starting choice through a short greeting flow.

## Outcome
The first tab becomes a Get Started entry point where a visitor can choose the guided greeting path and complete a four-step greeting flow: theme, background, message, and generate. The flow keeps its own guided state, supports progress, Back/Next/Start over and required-field validation, and ends with a downloadable QR together with a greeting preview. The work lives in `streamlit/tabs/demo_tab.py`, with the greeting flow in `streamlit/tabs/guided_greeting.py` and reusable wizard state/navigation helpers in `streamlit/utils/wizard.py`; the Create and Funnel tabs keep their existing look and behaviour.

## Done when
- The first tab is labelled “🚀 Get Started” in English and “🚀 开始使用” in Chinese, keeps the `"demo"` tab key, and shows a chooser with a guided greeting option plus a disabled funnel option with its coming-soon caption.
- Choosing the greeting option opens the four-step flow (theme, background, message, generate) with progress, Back and Next, a missing-required-fields warning, and Start over.
- The message step previews the greeting, strips HTML from text with a warning, and disables Next while From, To, or Message is empty; the generate step produces one downloadable QR and shows the greeting letter preview.
- Guided state is confined to `guided_` keys, Start over clears only those keys, and helper tests cover step clamping, progress, HTML stripping, missing-field detection, and reset preserving unrelated keys.
- All new user-facing strings are present as matching `guided.*` translation keys in English and Chinese.
- The existing tests still pass.

## Not in scope
- Custom video URLs as greeting backgrounds.
- Animated QR codes.
- Batch mode.
- URL prefill (`?from=`, `?landing_url=`) for the guided flow.
- Removing the old `demo_tab.*` translation keys.
- Changes to `utils/demo_data.py`.
- Changing the look or behaviour of the Create and Funnel tabs beyond moving existing code into a function they then call.

## Open questions
None.

## Design
Written from these approved sections, which the spec and plan stages read word for word:
- `docs/guided-get-started.md#rules-for-every-piece`
- `docs/guided-get-started.md#facts-the-plan-must-not-guess`
- `docs/guided-get-started.md#piece-1`

