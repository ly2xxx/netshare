<!-- sdlc stage=intent model=deepseek-v4.1-flash:cloud from=idea,docs/guided-get-started.md#rules-for-every-piece,docs/guided-get-started.md#facts-the-plan-must-not-guess,docs/guided-get-started.md#done,docs/guided-get-started.md#piece-2@9f379a5 -->
# Intent: Guided Marketing Funnel in Get Started

**Owner:** @ly2xxx · **Status:** proposed (approving the review gate approves it)

## Problem
Visitors in Get Started who want a marketing funnel QR currently see a disabled “coming soon” path and must discover the separate Marketing Funnel tab on their own. That breaks the guided first-run experience and adds friction between a visitor’s idea and a campaign-ready QR. The cost is drop-off for the exact users the guided flow is meant to help.

## Outcome
A visitor can choose Marketing Funnel in Get Started and complete four guided steps: content, offer, branding, generate. The flow ends with the same downloadable funnel QR and result presentation as the Marketing Funnel tab, while the existing Create and Funnel tabs keep their current look and behavior.

## Done when
- The Get Started tab’s Marketing Funnel choice is enabled and starts a four-step funnel path: content, offer, branding, generate.
- The content step requires a landing page URL, treats a URL without `http://` or `https://` as missing, and shows validation for an optional video URL; the offer step requires headline, offer description, and CTA text, with promo code and urgency optional; Next is disabled with a warning naming missing fields.
- The branding step offers the Marketing Funnel tab’s five themes, and the generate step shows a summary then exactly one downloadable funnel QR using the same result rendering as the Marketing Funnel tab.
- Back, Next, and Start over follow the guided-flow rules, and Start over clears every guided funnel value.
- The guided greeting review fixes are included: displayed names are HTML-escaped, HTML removed from the message leaves clean text in the input and shows the warning once, and theme help uses the translated theme text; automated tests cover the funnel helpers, guided funnel walkthrough, funnel result download, and greeting fixes.
- The existing tests still pass.

## Not in scope
- Custom video URLs as greeting backgrounds.
- Animated QR codes.
- Batch mode.
- URL prefill for the guided flow (`?from=`, `?landing_url=`).
- Removing the old `demo_tab.*` translation keys.
- Changes to `utils/demo_data.py`.
- Changing the Create or Funnel tabs beyond moving existing result-rendering code into a reusable function.

## Open questions
None.

## Design
Written from these approved sections, which the spec and plan stages read word for word:
- `docs/guided-get-started.md#rules-for-every-piece`
- `docs/guided-get-started.md#facts-the-plan-must-not-guess`
- `docs/guided-get-started.md#done`
- `docs/guided-get-started.md#piece-2`

