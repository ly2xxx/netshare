# Build log: 020-shared-card-view-centre-a-build

## Phase 1: Relabel and centre the shared-card CTA

Status: passed. Files changed: `streamlit/tabs/view_page.py`, `streamlit/translations.json`, `streamlit/tests/test_view_page_card.py`, `streamlit/tests/test_view_page_background.py`.

The shared-card view keeps its tertiary `view_write_own_card` button, now in the middle of three equal columns with `use_container_width=True`, so the label sits centred under the card; clicking still clears the query and reruns on the same page. `view.write_your_own_card` is `"Build your own card"` in both language objects (`en`, `zh`), as the plan says; the tests are updated to the new label, one button, the centred layout, and no CTA on the invalid-data path.

Commands:
- `sdlc_stage.py verify --feature 020-shared-card-view-centre-a-build --phase 1 --full` → passed first time: whole suite (`python -m pytest -q`: 307 passed) and the phase's Verify block (`test_view_page_card.py`, `test_view_page_background.py`: 10 passed).
- Browser check (Playwright, local `streamlit run app.py`, a shared card with a background): at 412px wide the label is centred (145px / 146px either side) and at 1200px it is centred in the middle column; clicking it lands on `/` with the five main tabs, in the same tab.

Deviations:
- none. `translations.json` was edited in place (only the two values), so its formatting is unchanged.

Notes for review:
- The Chinese label is now the English "Build your own card" (was "写一张你自己的贺卡"), because the plan sets every language to the English label. A translated `zh` value can replace it without code changes.
- The card frame of a card with a background is a fixed 600px high (`qr/display.py`), so on a phone the link sits below some empty space; that is shared with Send and Scan and outside this plan.
