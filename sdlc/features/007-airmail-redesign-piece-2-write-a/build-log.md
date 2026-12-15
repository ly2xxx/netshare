# Build log: 007-airmail-redesign-piece-2-write-a

## Phase 1: Stationery HTML and QR Builder

Status: passed. Files changed: `streamlit/utils/stationery.py` (new), `streamlit/tests/test_stationery.py` (new), `streamlit/tabs/components.py`, `streamlit/tests/test_greeting_qr_builder.py` (new).

`utils/stationery.py` holds `stepper_html`, `card_html` and `stamp_html`, with no streamlit import. They produce the design's markup and escape every value through `utils.safe_html.escape_text`: the label sits outside `.n`, the postmark is a sibling of `.qg-stamp` inside `.qg-stampwrap`, and `.val` holds the emoji and "For <to>". `components.build_greeting_qr(...) -> (url, png_bytes, stats)` takes over the greeting, URL, stats and QR construction from `render_qr_generation_flow`, which now calls it and keeps its own display code.

Commands:
- `sdlc_stage.py verify --test-command 'python -m pytest -q' --feature 007-airmail-redesign-piece-2-write-a --phase 1`: **PASSED** (exit 0); Verify block: 6 passed.

Deviations: the plan says the stats dict has keys exactly `{"byte_size", "recommended_qr_version", "fits_in_qr"}`, but `get_greeting_stats` also returns `char_count`. The test asserts those three keys are present instead of exact equality. `get_greeting_stats` was not changed.
