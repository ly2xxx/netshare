<!-- sdlc stage=plan model=deepseek-v4.1-flash:cloud from=intent.md,spec.md,docs/security-hardening.md#rules-for-every-piece,docs/security-hardening.md#facts-the-plan-must-not-guess,docs/security-hardening.md#done,docs/security-hardening.md#piece-3@a0ee8c9 -->
## Approach
Phase 1 adds one filename-policy guard at the top of `upload_file`, before any write, returning the required 403 JSON and warning, and proves it with NetShare test-client tests for blocked `.exe`/`.BAT` and allowed `.txt`. Phase 2 adds the two QR script constants and adds `integrity`/`crossorigin` to the existing module script tag, proved by an AppTest assertion on the rendered iframe `srcdoc`.

## Coverage

| Done when (intent.md) | Spec behaviours | Phase |
| :-- | :-- | :-- |
| Uploading `.exe` or `.BAT` files to a shared folder is refused with a 403 JSON response `{"success": false, "message": "File type not allowed"}`, logs a warning, and creates no file. | 1, 2, 3, 4 | Phase 1 |
| Uploading an allowed file such as `notes.txt` still succeeds with 200 and is saved. | 5 | Phase 1 |
| The animated QR script tag uses the pinned `@bitjson/qr-code@1.0.2` URL and includes `integrity="sha384-6tFGWieLoO/I0wZXrK9oVlzTYKsiMA4skHQ/G5qKQIPquxlRT8PHvBJrgUaF9PDO"` and `crossorigin="anonymous"`, while keeping `type="module"` and its `onerror` handler. | 6, 7, 8, 9, 10 | Phase 2 |
| Automated tests cover refused and allowed NetShare uploads, and an animated QR page asserting the pinned script attributes. | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11 | Phases 1, 2 |
| The existing tests still pass. | 11 | Phases 1, 2 |

## Phase 1: Refuse blocked uploads

<!-- phase: 1 -->
<!-- targets: netshare/app.py, tests/test_netshare_security.py -->
<!-- frozen: streamlit/qr/display.py, streamlit/tests/** -->

**Goal:** A NetShare upload of a blocked extension returns the required 403 JSON and creates no file, while an allowed `.txt` upload still saves.

**Changes:**
- `netshare/app.py`: in `upload_file(folder_index, subpath='')`, immediately after the existing sanitised filename assignment (`filename = secure_filename(file.filename)`) and before any `os.path.join`, `open`, `save`, `shutil`, or other write operation, insert:
  ```python
  if not is_allowed_file(filename):
      app.logger.warning("Blocked upload of disallowed file type: %s", filename)
      return jsonify({"success": False, "message": "File type not allowed"}), 403
  ```
  Do not change the `upload_file` signature, route decorators, or allowed-upload path.
- `tests/test_netshare_security.py`: add `import io` after `import logging`, then append these tests using the existing `netshare_env` fixture:
  ```python
  @pytest.mark.parametrize("filename", ["evil.exe", "run.BAT"])
  def test_upload_refuses_blocked_file_type(netshare_env, caplog, filename):
      client, share, _, _ = netshare_env
      caplog.clear()
      with caplog.at_level(logging.WARNING, logger=netshare_app.app.logger.name):
          response = client.post(
              "/upload/0",
              data={"file": (io.BytesIO(b"blocked contents"), filename)},
              content_type="multipart/form-data",
          )
      assert response.status_code == 403
      assert response.get_json() == {"success": False, "message": "File type not allowed"}
      assert filename in caplog.text
      assert not (share / filename).exists()


  def test_upload_accepts_allowed_text_file(netshare_env):
      client, share, _, _ = netshare_env
      response = client.post(
          "/upload/0",
          data={"file": (io.BytesIO(b"notes contents"), "notes.txt")},
          content_type="multipart/form-data",
      )
      assert response.status_code == 200
      assert (share / "notes.txt").read_bytes() == b"notes contents"
  ```
  The `netshare_env` fixture provides the Flask test client, `config.shared_folders = [str(share)]`, fake `save_folders_to_file`, fake `get_local_ip`, and clears `rate_limit_storage` before and after the test.

**Definition of done:**
- [ ] `tests/test_netshare_security.py`, tests `test_upload_refuses_blocked_file_type[evil.exe]` and `test_upload_refuses_blocked_file_type[run.BAT]`: use Flask test client `POST /upload/0` with multipart field `file`, assert status `403`, exact JSON body `{"success": False, "message": "File type not allowed"}`, assert a WARNING record on `netshare_app.app.logger.name` contains the filename, and assert no file with that name exists in the fixture shared folder. The `netshare_env` fixture clears rate-limit state and the test client context; `tmp_path` cleanup is automatic.
- [ ] `tests/test_netshare_security.py`, test `test_upload_accepts_allowed_text_file`: use Flask test client `POST /upload/0` with multipart field `file` named `notes.txt` and known bytes, assert status `200`, and assert `share / "notes.txt"` contains exactly those bytes.
- [ ] Any other observable check: running `python -m pytest tests/test_netshare_security.py -v` exits 0.

**Verify:**
```bash
python -m pytest tests/test_netshare_security.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Phase 2: Pin the animated QR script

<!-- phase: 2 -->
<!-- targets: streamlit/qr/display.py, streamlit/tests/test_link_safety.py -->
<!-- frozen: netshare/app.py, tests/** -->

**Goal:** The rendered animated QR iframe loads the exact pinned module script with the required SRI and cross-origin attributes while preserving `onerror`.

**Changes:**
- `streamlit/qr/display.py`: add these module-level constants after the imports:
  ```python
  QR_CODE_JS_URL: str = "https://unpkg.com/@bitjson/qr-code@1.0.2/dist/qr-code.js"
  QR_CODE_JS_SRI: str = "sha384-6tFGWieLoO/I0wZXrK9oVlzTYKsiMA4skHQ/G5qKQIPquxlRT8PHvBJrgUaF9PDO"
  ```
- `streamlit/qr/display.py`: in `display_animated_qr(data: str, theme: str = "general", animation: str = "MaterializeIn", module_color: str = "#1f77b4", position_ring_color: str = "#ff7f0e", ...) -> None`, keep the existing signature and body, but replace the literal QR script source in the existing HTML f-string with `{QR_CODE_JS_URL}` and add `integrity="{QR_CODE_JS_SRI}" crossorigin="anonymous"` to the same existing `<script type="module" ... onerror=...>` tag. The rendered opening tag must contain all of:
  - `type="module"`
  - `src="https://unpkg.com/@bitjson/qr-code@1.0.2/dist/qr-code.js"`
  - `integrity="sha384-6tFGWieLoO/I0wZXrK9oVlzTYKsiMA4skHQ/G5qKQIPquxlRT8PHvBJrgUaF9PDO"`
  - `crossorigin="anonymous"`
  - the existing `onerror` attribute/value, unchanged.
- `streamlit/tests/test_link_safety.py`: add `import re` after `import pytest`, then append:
  ```python
  def _app_animated_qr():
      from qr.display import display_animated_qr
      display_animated_qr("https://example.com")


  def test_animated_qr_pins_script_with_integrity_and_crossorigin():
      at = _run(_app_animated_qr)
      srcdoc = _srcdoc(at)
      script_tags = re.findall(r"<script\b[^>]*>", srcdoc)
      tag = next(tag for tag in script_tags if "qr-code.js" in tag)
      assert 'src="https://unpkg.com/@bitjson/qr-code@1.0.2/dist/qr-code.js"' in tag
      assert 'type="module"' in tag
      assert 'integrity="sha384-6tFGWieLoO/I0wZXrK9oVlzTYKsiMA4skHQ/G5qKQIPquxlRT8PHvBJrgUaF9PDO"' in tag
      assert 'crossorigin="anonymous"' in tag
      assert "onerror=" in tag
  ```
  The existing `_run` and `_srcdoc` helpers are used unchanged; `AppTest` renders in-process and no server or network is started.

**Definition of done:**
- [ ] `streamlit/tests/test_link_safety.py`, test `test_animated_qr_pins_script_with_integrity_and_crossorigin`: calls `display_animated_qr("https://example.com")` through `AppTest.from_function`, inspects the first iframe `srcdoc`, selects the `<script>` tag containing `qr-code.js`, and asserts the pinned URL, `type="module"`, exact SRI hash, `crossorigin="anonymous"`, and presence of `onerror=`. No teardown is needed; `AppTest`, `tmp_path`, and Streamlit test resources are in-process.
- [ ] Any other observable check: running `python -m pytest streamlit/tests/test_link_safety.py -v` exits 0 without network access.

**Verify:**
```bash
python -m pytest streamlit/tests/test_link_safety.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Risks
- Blocked upload guard inserted too late could leave a partial file: Phase 1’s `test_upload_refuses_blocked_file_type` asserts the file path does not exist after the 403.
- The allowed upload path could be accidentally blocked by a too-broad extension check: Phase 1’s `test_upload_accepts_allowed_text_file` proves `notes.txt` still saves.
- The warning might not reach the app logger or might omit the filename: Phase 1’s `caplog` assertion uses `netshare_app.app.logger.name` and checks the filename.
- QR script attributes could be omitted, malformed, or attached to the wrong element: Phase 2’s test parses the rendered script tag itself and checks all required attributes.
- Existing Streamlit tests could be affected by the new import or HTML change: Phase 2 runs the full `streamlit/tests/test_link_safety.py` file, and final verification runs the whole suite.

## Open questions
None.

## Hand back
When every phase is built and its Verify block passes:
1. Create `sdlc/features/005-security-hardening-piece-3-blocked-uploa/build-log.md` with one section per phase, in order. Head each
   one `## Phase <n>: <title>`, then list the files changed, the Verify command
   you ran and its result, and any deviation from this plan (or "none").
2. Commit it and push it to `feature/005-security-hardening-piece-3-blocked-uploa`.

Commit only this plan's targets and `build-log.md`. Leave every other file alone,
including other features' documents under `sdlc/features/`, even for formatting;
verification fails on any file outside the targets.

The pipeline waits for this file. Once it has a section for every phase, it
verifies the whole branch and opens the pull request.

