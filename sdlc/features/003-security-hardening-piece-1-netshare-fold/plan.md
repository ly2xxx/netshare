<!-- sdlc stage=plan model=deepseek-v4.1-flash:cloud from=intent.md,spec.md,docs/security-hardening.md#rules-for-every-piece,docs/security-hardening.md#facts-the-plan-must-not-guess,docs/security-hardening.md#piece-1@3f36ab5 -->
## Approach
Change `is_safe_path` in place to compare `os.path.realpath` values with `os.path.commonpath`, returning `False` on `ValueError` and keeping the existing `MAX_PATH_DEPTH` guard. Add `is_host_request()` and `host_only`, apply `@host_only` under `@rate_limit` to the three management routes, pass `can_manage` to `index.html`, and wrap the management UI and host full paths in `{% if can_manage %}`. Add root-level NetShare security tests and update `pytest.ini` so root `tests/` and `streamlit/tests/` are both discovered.

## Coverage

| Done when (intent.md) | Spec behaviours | Phase |
| :-- | :-- | :-- |
| A request for a file inside a shared folder returns 200; traversal attempts and symlinks that resolve outside the shared folder return 403. | 7, 8, 9, 10, 11, 12, 13, 14 | 1 |
| From a non-host address, filesystem browsing, adding a folder, and removing a folder return 403 and leave the shared-folder list unchanged. | 3, 4, 5 | 2 |
| The NetShare index still loads for non-host devices but contains no folder-management controls and no host full paths; visitors still see folder names and can browse/download them. | 15; browse/download covered by 7 | 2 |
| From the host loopback forms and the host LAN address, filesystem browsing and adding a folder succeed, and the index contains folder-management controls. | 1, 2, 6, 16, 17, 18 | 2 |
| Running `python -m pytest -q` from the repository root discovers both the Streamlit tests and the new `tests/test_netshare_security.py` tests; those tests cover inside-folder access, traversal, symlink escape, non-host denial, and host allowance. | 19; coverage of 7-18 | 3 |
| The existing tests still pass. | 19 (whole-suite run) | 3 |

## Phase 1: Real-path containment and browse traversal tests
<!-- phase: 1 -->
<!-- targets: netshare/app.py, tests/test_netshare_security.py -->
<!-- frozen: streamlit/tests/** -->

**Goal:** The app refuses any browse path whose real target is outside the shared folder, while normal files inside still download.

**Changes:**
- `netshare/app.py`: in `def is_safe_path(base_path, target_path):`, keep the existing `SecurityConfig.MAX_PATH_DEPTH` check unchanged. Replace the containment comparison with:
  - `base_real = os.path.realpath(base_path)`
  - `target_real = os.path.realpath(target_path)`
  - `try: return os.path.commonpath([base_real, target_real]) == base_real`
  - `except ValueError: return False`
  - Keep the signature and return type `bool`; do not change any route, URL parameter, or other function.
- `tests/test_netshare_security.py`: create this root-level file. Do not create `tests/__init__.py` or `tests/conftest.py`.
  - Import `logging`, `os`, `pytest`, and `from netshare import app as netshare_app`.
  - Add a fixture named `netshare_env(monkeypatch, tmp_path)` that:
    - creates `tmp_path/share` and `tmp_path/share2`; writes `share/ok.txt` with `"ok.txt contents"` and `share2/secret.txt` with `"secret contents"`;
    - sets `netshare_app.config.shared_folders = [str(share)]`;
    - monkeypatches `netshare_app.save_folders_to_file` to `lambda: True`;
    - monkeypatches `netshare_app.get_local_ip` to `lambda: "192.168.1.10"`;
    - sets `netshare_app.app.config["TESTING"] = True` via `monkeypatch.setitem`;
    - calls `netshare_app.rate_limit_storage.clear()`;
    - yields `(client, share, share2, tmp_path)` where `client` comes from `with netshare_app.app.test_client() as client:`;
    - clears `netshare_app.rate_limit_storage` again after the `yield`.
  - Add the tests listed in Definition of done.

**Definition of done:**
- [ ] `tests/test_netshare_security.py`, `test_is_safe_path_allows_base_and_child`: asserts `netshare_app.is_safe_path(str(share), str(share)) is True` and `netshare_app.is_safe_path(str(share), str(share / "ok.txt")) is True`; proves spec behaviours 11.
- [ ] `tests/test_netshare_security.py`, `test_is_safe_path_rejects_outside_and_traversal`: asserts `is_safe_path(str(share), str(share2 / "secret.txt")) is False` and `is_safe_path(str(share), str(share / ".." / "share2" / "secret.txt")) is False`; proves spec behaviour 12.
- [ ] `tests/test_netshare_security.py`, `test_is_safe_path_returns_false_on_commonpath_value_error`: uses `monkeypatch.setattr(netshare_app.os.path, "commonpath", raiser)` where `raiser(paths)` raises `ValueError("different drives")`, then asserts `is_safe_path(str(share), str(share / "ok.txt")) is False`; proves spec behaviour 13.
- [ ] `tests/test_netshare_security.py`, `test_is_safe_path_rejects_path_deeper_than_max_depth`: builds a string target under `share` with `netshare_app.SecurityConfig.MAX_PATH_DEPTH + 2` path components without creating those directories, asserts `is_safe_path(str(share), target) is False`; proves spec behaviour 14.
- [ ] `tests/test_netshare_security.py`, `test_browse_inside_shared_folder_returns_file`: `client.get("/browse/0/ok.txt", environ_base={"REMOTE_ADDR": "192.168.1.50"})` returns `200` and `b"ok.txt contents" in response.data`; proves spec behaviour 7.
- [ ] `tests/test_netshare_security.py`, `test_browse_traversal_returns_403`: asserts `/browse/0/..%2fshare2/secret.txt` and `/browse/0/../share2/secret.txt` both return `403` when requested from `192.168.1.50`; proves spec behaviours 8 and 9.
- [ ] `tests/test_netshare_security.py`, `test_browse_symlink_escape_returns_403`: calls `os.symlink(str(share2), str(share / "out"), target_is_directory=True)` inside `try/except OSError` and calls `pytest.skip("symlink not supported")` on `OSError`; then asserts `/browse/0/out/secret.txt` from `192.168.1.50` returns `403`; proves spec behaviour 10. Cleanup is `tmp_path` teardown.
- [ ] Observable check: `python -m pytest tests/test_netshare_security.py -v` exits 0.

**Verify:**
```bash
python -m pytest tests/test_netshare_security.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Phase 2: Host-only management and hidden management UI
<!-- phase: 2 -->
<!-- targets: netshare/app.py, netshare/templates/index.html, tests/test_netshare_security.py -->
<!-- frozen: streamlit/tests/**, pytest.ini -->

**Goal:** File-system browsing and add/remove shared-folder routes work only from the host, and non-host index pages contain no management controls or host full paths.

**Changes:**
- `netshare/app.py`:
  - Add `from functools import wraps` if it is not already imported.
  - Add `def is_host_request() -> bool:`:
    - read `remote_addr = request.remote_addr`;
    - return `False` when `remote_addr` is missing/empty;
    - return `remote_addr in ("127.0.0.1", "::1", "::ffff:127.0.0.1", get_local_ip())`.
  - Add `def host_only(f):` returning a `@wraps(f)` decorated function:
    - when `is_host_request()` is false, call `app.logger.warning("Blocked folder management request from non-host address: %s", request.remote_addr)` and return `jsonify({"success": False, "message": "Folder management is only allowed from the host computer"}), 403`;
    - otherwise return `f(*args, **kwargs)`.
  - Keep every existing route signature unchanged. On `api_browse_filesystem`, `api_add_folder`, and `api_remove_folder(folder_index)`, keep `@app.route(...)` then `@rate_limit`, and add `@host_only` directly under `@rate_limit`.
  - In `index()`, add `can_manage=is_host_request()` to the existing `render_template("index.html", ...)` keyword arguments; preserve all other context keys.
- `netshare/templates/index.html`:
  - Wrap the entire `<div class="folder-management"> ... </div>` block in `{% if can_manage %} ... {% endif %}`.
  - Wrap the `Remove` button inside each folder link in `{% if can_manage %} ... {% endif %}`.
  - Wrap the `<div id="folderBrowserModal" ...> ... </div>` dialog in `{% if can_manage %} ... {% endif %}`.
  - Wrap the rendering of `{{ folder.full_path }}` in `{% if can_manage %} ... {% endif %}`.
  - Leave folder-name rendering and browse links available to all visitors.
- `tests/test_netshare_security.py`: extend the existing file with the host/non-host and index tests listed in Definition of done. Use the existing `netshare_env` fixture; use `environ_base={"REMOTE_ADDR": ...}` on test-client calls and `caplog.at_level(logging.WARNING, logger=netshare_app.app.logger.name)` for warning assertions.

**Definition of done:**
- [ ] `tests/test_netshare_security.py`, `test_is_host_request_true_for_loopback_and_local_ip`: for each of `127.0.0.1`, `::1`, `::ffff:127.0.0.1`, `192.168.1.10`, enter `netshare_app.app.test_request_context(environ_base={"REMOTE_ADDR": remote_addr})` and assert `netshare_app.is_host_request() is True`; proves spec behaviour 1.
- [ ] `tests/test_netshare_security.py`, `test_is_host_request_false_for_other_missing_empty`: with `monkeypatch.setattr(netshare_app, "request", SimpleNamespace(remote_addr=remote_addr))` for `192.168.1.50`, `""`, and `None`, assert `netshare_app.is_host_request() is False`; proves spec behaviour 2.
- [ ] `tests/test_netshare_security.py`, `test_host_only_decorator_allows_host_and_denies_non_host`: define a local `view` function, wrap it with `netshare_app.host_only`, and inside `test_request_context(environ_base={"REMOTE_ADDR": "127.0.0.1"})` assert it returns `"normal"`; then in a `192.168.1.50` context assert it returns a response with status `403`, exact JSON `{"success": False, "message": "Folder management is only allowed from the host computer"}`, and a caplog warning containing `"192.168.1.50"`; proves spec behaviour 6 and the shared denial response.
- [ ] `tests/test_netshare_security.py`, `test_non_host_management_routes_return_403_and_leave_folders`: with `REMOTE_ADDR=192.168.1.50`, issue `GET /api/browse-filesystem` with `query_string={"path": str(tmp_path)}`, `POST /api/folders` with `json={"path": str(tmp_path / "new")}` after creating that directory, and `DELETE /api/folders/0`. For each response assert `status_code == 403`, exact JSON `{"success": False, "message": "Folder management is only allowed from the host computer"}`, a caplog warning containing `"192.168.1.50"`, and `netshare_app.config.shared_folders == [str(share)]`; clear `caplog` between requests; proves spec behaviours 3, 4, and 5.
- [ ] `tests/test_netshare_security.py`, `test_non_host_index_hides_management_and_full_paths`: `client.get("/", environ_base={"REMOTE_ADDR": "192.168.1.50"})` returns `200`, contains `share.name.encode()`, does not contain `b"folder-management"`, and does not contain `str(tmp_path).encode()`; proves spec behaviour 15.
- [ ] `tests/test_netshare_security.py`, `test_host_can_browse_and_add_folder`: parameterized over `"127.0.0.1"` and `"192.168.1.10"`; for each address assert `GET /api/browse-filesystem` with `query_string={"path": str(tmp_path)}` returns `200`, and `POST /api/folders` with `json={"path": str(tmp_path / "new")}` after creating `tmp_path/new` returns `200`; proves spec behaviours 17 and 18.
- [ ] `tests/test_netshare_security.py`, `test_host_index_contains_management_controls`: parameterized over `"127.0.0.1"` and `"192.168.1.10"`; `client.get("/", environ_base={"REMOTE_ADDR": remote_addr})` returns `200` and contains `b"folder-management"`; proves spec behaviour 16.
- [ ] Observable check: `python -m pytest tests/test_netshare_security.py -v` exits 0.

**Verify:**
```bash
python -m pytest tests/test_netshare_security.py -v
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Phase 3: Root pytest discovery and full-suite proof
<!-- phase: 3 -->
<!-- targets: pytest.ini, tests/test_netshare_security.py -->
<!-- frozen: netshare/app.py, netshare/templates/index.html, streamlit/tests/** -->

**Goal:** `python -m pytest -q` from the repository root discovers both Streamlit tests and the root NetShare security tests.

**Changes:**
- `pytest.ini`: change the exact line `testpaths = streamlit/tests` to `testpaths = streamlit/tests tests`.
- `tests/test_netshare_security.py`: add `from pathlib import Path` if needed and add `test_pytest_ini_testpaths_include_streamlit_and_root_tests`:
  - resolve the repository root as `Path(__file__).resolve().parents[1]`;
  - read `pytest.ini` with `encoding="utf-8"`;
  - assert the text contains `"testpaths = streamlit/tests tests"`.

**Definition of done:**
- [ ] `tests/test_netshare_security.py`, `test_pytest_ini_testpaths_include_streamlit_and_root_tests`: reads the root `pytest.ini` and asserts the two test paths are configured; no fixtures or teardown needed.
- [ ] Observable check: `python -m pytest -q` from the repository root exits 0 and collects both `streamlit/tests` and `tests/test_netshare_security.py`; this also proves the existing Streamlit tests still pass.

**Verify:**
```bash
python -m pytest tests/test_netshare_security.py -v
python -m pytest -q
```

**Attempt budget:** 3 failed attempts, then stop and revise this plan instead of retrying.

## Risks
- `os.path.commonpath` behavior differs on Windows drive letters; Phase 1 explicitly returns `False` on `ValueError` and tests it.
- Symlink creation may need privileges on Windows; Phase 1 skips only the symlink test on `OSError` as required.
- Host detection depends on `get_local_ip()` matching the LAN address; Phase 2 monkeypatches it to `"192.168.1.10"` and tests both loopback and LAN.
- A missed management element or full path in `index.html` could leak to non-host visitors; Phase 2 checks for absence of `folder-management` and `tmp_path` text.
- Rate limiting could interfere with multiple test-client calls; every fixture clears `rate_limit_storage` before and after use.
- Root and Streamlit test files have no `__init__.py`; Phase 3 changes discovery only after file names already differ, then runs the whole suite.

## Open questions
None.

## Hand back
When every phase is built and its Verify block passes:
1. Create `sdlc/features/003-security-hardening-piece-1-netshare-fold/build-log.md` with one section per phase, in order. Head each
   one `## Phase <n>: <title>`, then list the files changed, the Verify command
   you ran and its result, and any deviation from this plan (or "none").
2. Commit it and push it to `feature/003-security-hardening-piece-1-netshare-fold`.

Commit only this plan's targets and `build-log.md`. Leave every other file alone,
including other features' documents under `sdlc/features/`, even for formatting;
verification fails on any file outside the targets.

The pipeline waits for this file. Once it has a section for every phase, it
verifies the whole branch and opens the pull request.

