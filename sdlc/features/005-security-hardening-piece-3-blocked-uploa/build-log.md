# Build log: 005-security-hardening-piece-3-blocked-uploa

## Phase 1: Refuse blocked uploads

Status: done. Files changed: `netshare/app.py`, `tests/test_netshare_security.py`.

`upload_file` now refuses a filename that `is_allowed_file` rejects (`SecurityConfig.BLOCKED_EXTENSIONS`, any letter case), logging a warning and returning 403 `{"success": false, "message": "File type not allowed"}` before anything is written. The three planned tests were added: `.exe` and `.BAT` uploads are refused with no file, and a `.txt` upload is saved.

Commands and results:
- `python3 ../.github/actions/sdlc-stage/sdlc_stage.py verify --test-command 'python -m pytest -q' --feature 005-security-hardening-piece-3-blocked-uploa --phase 1`: exit 0, Result PASSED; Verify `python -m pytest tests/test_netshare_security.py -v`: 25 passed.
- The upload tests against `main`'s `app.py`: 2 failed (both blocked types), 1 passed (`.txt`). The tests catch the bug.

Deviations:
- The plan places the check after `filename = secure_filename(file.filename)`. `upload_file` has no `secure_filename`; it sanitises with `os.path.basename(file.filename)` and then refuses empty and dot-file names. The check goes right after that block, still before any path is built or file written.
