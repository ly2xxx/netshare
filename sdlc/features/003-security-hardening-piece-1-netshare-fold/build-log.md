# Build log: 003-security-hardening-piece-1-netshare-fold

## Phase 1: Real-path containment and browse traversal tests

Status: done. Files changed: `netshare/app.py`, `tests/test_netshare_security.py`.

`is_safe_path` now compares the real paths (symlinks resolved) of the shared folder and the target with `os.path.commonpath`, returns False on `ValueError`, and keeps the `MAX_PATH_DEPTH` check. The new root test file has the `netshare_env` fixture (tmp_path share and share2, monkeypatched folders, save, local IP and rate limit) and the seven tests the Definition of done lists.

Commands and results:
- `python3 ../.github/actions/sdlc-stage/sdlc_stage.py verify --test-command 'python -m pytest -q' --feature 003-security-hardening-piece-1-netshare-fold --phase 1`: exit 0; Verify `python -m pytest tests/test_netshare_security.py -v`: 7 passed.
- The same test file against `main`'s `app.py` (copied to a scratch package): 4 failed (outside/traversal, commonpath ValueError, browse traversal, symlink escape), 3 passed. The tests catch the bug.

Deviations:
- The plan writes the containment check as `try: return commonpath(...) == base_real`. Returning there would skip the depth check the plan also says to keep, so the code returns False when the paths differ and then runs the existing depth check. Behaviour is the plan's (spec behaviours 11-14 all tested).
- `netshare_env` sets `config.shared_folders` with `monkeypatch.setattr` so it is restored after each test.

## Phase 2: Host-only management and hidden management UI

Status: done. Files changed: `netshare/app.py`, `netshare/templates/index.html`, `tests/test_netshare_security.py`.

`is_host_request()` accepts `127.0.0.1`, `::1`, `::ffff:127.0.0.1` and `get_local_ip()`. `host_only` logs a warning with the address and returns the 403 JSON for anyone else, and sits under `@rate_limit` on the filesystem-browse, add-folder and remove-folder routes. `index()` passes `can_manage`, and `index.html` shows the management block, Remove buttons, folder browser dialog and full paths only when it is true. The tests listed in the Definition of done were added (21 tests in the file now).

Commands and results:
- `python3 ../.github/actions/sdlc-stage/sdlc_stage.py verify --test-command 'python -m pytest -q' --feature 003-security-hardening-piece-1-netshare-fold --phase 2`: exit 0, Result PASSED; Verify `python -m pytest tests/test_netshare_security.py -v`: 21 passed.

Deviations:
- `index.html` also has `.folder-management` CSS rules (the main rule, its `h3` rule, and the narrow-screen rule). They are wrapped in `{% if can_manage %}` too, because the planned test asserts that `folder-management` does not appear anywhere in a visitor's page. These rules style only the hidden block, so visitors see no difference.

## Phase 3: Root pytest discovery and full-suite proof

Status: done. Files changed: `pytest.ini`, `tests/test_netshare_security.py`.

`pytest.ini` now has `testpaths = streamlit/tests tests`, so `python -m pytest -q` from the root collects both the Streamlit tests and the NetShare security tests. `test_pytest_ini_testpaths_include_streamlit_and_root_tests` pins that setting.

Commands and results:
- `python3 ../.github/actions/sdlc-stage/sdlc_stage.py verify --test-command 'python -m pytest -q' --feature 003-security-hardening-piece-1-netshare-fold --phase 3 --full`: exit 0, Result PASSED. Whole suite: 67 passed (45 Streamlit + 22 NetShare), 1 warning (the existing `datetime.utcnow` deprecation in `streamlit/greeting_formats.py`). The Verify blocks of phases 1, 2 and 3 all passed (22 passed each).

Deviations: none.
