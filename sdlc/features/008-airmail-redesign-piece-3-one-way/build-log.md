# Build log: 008-airmail-redesign-piece-3-one-way

## Phase 1: Retire Create Tab and Keep Legacy Links Working

Status: passed. Files changed: `streamlit/utils/navigation.py`, `streamlit/app.py`, `streamlit/tabs/create_tab.py` (deleted), `streamlit/tabs/guided_greeting.py`, `streamlit/tests/test_navigation.py`, `streamlit/tests/test_create_tab_retirement.py` (new).

`ALL_TABS` loses `"create"`. Numeric `_tab`/`tab` values index the new `LEGACY_TAB_ORDER`, the old list, so `?_tab=2` still opens Scan. `"create"`, by name or as index 1, maps to `"demo"`. `initial_tab` opens `"demo"` for a link carrying `from` or `message` before it falls back to the remembered tab. A remembered value now goes through the same resolver as `_tab` and `tab`; before, it was resolved the same way inline. `app.py` no longer imports or renders `create_tab`, and `tabs/create_tab.py` is deleted.

Commands:
- `sdlc_stage.py verify ... --phase 1`: **PASSED** (exit 0); Verify block: 9 passed.
- Whole suite: 122 passed, 1 failed. The failure is `test_guided_greeting.py::test_get_started_labels_and_tab_key`, which still expects `"create"` in `visible_tabs(False)`. That file is frozen in this phase, so phase 2 (which targets it) updates the assertion.

Deviations:
- The plan describes `_render_theme_step(emoji: str)`, but the function took no arguments. The unused `emoji` was the loop variable unpacked from `THEME_ICONS.items()`. The loop now iterates over theme keys only, and a comment no longer says "emoji", so the test can also check the source.
- `test_legacy_integer_indexes` also checks `{"_tab": "1"}` → `"demo"`, and `test_from_or_message_opens_demo_before_remembered` checks a list value and a blank `from`.
