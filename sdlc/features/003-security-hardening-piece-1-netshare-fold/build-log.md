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
