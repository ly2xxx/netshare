# Build log: 005-security-hardening-piece-3-blocked-uploa

## Phase 1: Refuse blocked uploads

Status: done. Files changed: `netshare/app.py`, `tests/test_netshare_security.py`.

`upload_file` now refuses a filename that `is_allowed_file` rejects (`SecurityConfig.BLOCKED_EXTENSIONS`, any letter case), logging a warning and returning 403 `{"success": false, "message": "File type not allowed"}` before anything is written. The three planned tests were added: `.exe` and `.BAT` uploads are refused with no file, and a `.txt` upload is saved.

Commands and results:
- `python3 ../.github/actions/sdlc-stage/sdlc_stage.py verify --test-command 'python -m pytest -q' --feature 005-security-hardening-piece-3-blocked-uploa --phase 1`: exit 0, Result PASSED; Verify `python -m pytest tests/test_netshare_security.py -v`: 25 passed.
- The upload tests against `main`'s `app.py`: 2 failed (both blocked types), 1 passed (`.txt`). The tests catch the bug.

Deviations:
- The plan places the check after `filename = secure_filename(file.filename)`. `upload_file` has no `secure_filename`; it sanitises with `os.path.basename(file.filename)` and then refuses empty and dot-file names. The check goes right after that block, still before any path is built or file written.

## Phase 2: Pin the animated QR script

Status: done. Files changed: `streamlit/qr/display.py`, `streamlit/tests/test_link_safety.py`.

`qr/display.py` has the module constants `QR_CODE_JS_URL` and `QR_CODE_JS_SRI`. The `<script type="module">` tag in `display_animated_qr` uses them and adds `integrity` and `crossorigin="anonymous"`, keeping its `onerror` handler. `test_animated_qr_pins_script_with_integrity_and_crossorigin` checks the rendered tag.

Commands and results:
- `python3 ../.github/actions/sdlc-stage/sdlc_stage.py verify --test-command 'python -m pytest -q' --feature 005-security-hardening-piece-3-blocked-uploa --phase 2 --full`: exit 0, Result PASSED. Whole suite: 91 passed, 2 warnings (the existing `datetime.utcnow` deprecation). Phase 1 Verify: 25 passed; phase 2 Verify: 21 passed.
- The new test against `main`'s `display.py`: 1 failed. The test catches the missing SRI.
- The hash is `sha384` of `dist/qr-code.js` (2,095 bytes) from the npm tarball of `@bitjson/qr-code@1.0.2`; unpkg isn't reachable from the sandbox, so a browser check that the animated QR still loads is on the epic's closing checklist.

Deviations: none.
