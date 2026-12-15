<!-- sdlc stage=spec model=deepseek-v4.1-flash:cloud from=intent.md,docs/security-hardening.md#rules-for-every-piece,docs/security-hardening.md#facts-the-plan-must-not-guess,docs/security-hardening.md#piece-1@915cd72 -->
## Summary
NetShare will allow filesystem browsing and shared-folder add/remove only from the host computer, and it will resolve real paths before allowing browse access so traversal and symlink escapes return 403. Non-host visitors keep browsing and downloading shared folders and folder names, but no longer see folder-management controls or host full paths. This adds root-level NetShare security tests and updates pytest discovery so both Streamlit and NetShare tests run from the repository root.

## Behaviour
1. Given `request.remote_addr` is `127.0.0.1`, `::1`, `::ffff:127.0.0.1`, or the value returned by `get_local_ip()`, when `is_host_request()` is called, then it returns `True`.
2. Given `request.remote_addr` is any other value, including missing or empty, when `is_host_request()` is called, then it returns `False`.
3. Given a non-host `request.remote_addr`, when `GET /api/browse-filesystem` is requested, then the response is 403 with JSON body `{"success": false, "message": "Folder management is only allowed from the host computer"}`, a warning containing `request.remote_addr` is logged, and `config.shared_folders` is unchanged.
4. Given a non-host `request.remote_addr`, when `POST /api/folders` is requested with a valid `{"path": ...}` body, then the response is 403 with the same JSON body, a warning containing `request.remote_addr` is logged, and `config.shared_folders` is unchanged.
5. Given a non-host `request.remote_addr`, when `DELETE /api/folders/0` is requested, then the response is 403 with the same JSON body, a warning containing `request.remote_addr` is logged, and `config.shared_folders` is unchanged.
6. Given a host `request.remote_addr`, when a route decorated with `@host_only` is requested, then the wrapped route returns its normal response.
7. Given a shared folder containing `ok.txt`, when `GET /browse/0/ok.txt` is requested from any address, then the response is 200 and contains `ok.txt` contents.
8. Given the same shared folder, when `GET /browse/0/..%2fshare2/secret.txt` is requested, then the response is 403.
9. Given the same shared folder, when `GET /browse/0/../share2/secret.txt` is requested, then the response is 403.
10. Given a symlink `share/out -> share2`, when `GET /browse/0/out/secret.txt` is requested, then the response is 403; if `os.symlink` raises `OSError`, the symlink test is skipped.
11. Given `is_safe_path(base_path, target_path)` where the real path of `target_path` is `base_path` itself or below it, when called, then it returns `True`.
12. Given `is_safe_path(base_path, target_path)` where the real path of `target_path` is outside the real path of `base_path`, including traversal or a symlink leading outside, when called, then it returns `False`.
13. Given `os.path.commonpath` raises `ValueError` while comparing the real paths, when `is_safe_path(base_path, target_path)` is called, then it returns `False`.
14. Given a target path whose depth exceeds `SecurityConfig.MAX_PATH_DEPTH`, when `is_safe_path(base_path, target_path)` is called, then it returns `False` even if the real path is inside `base_path`.
15. Given a non-host request and a shared folder at `tmp_path/share`, when `GET /` is requested, then the response is 200, contains the shared folder’s display name, does not contain `folder-management`, and does not contain the `tmp_path` full-path text.
16. Given a host request from `127.0.0.1` or from the value returned by `get_local_ip()`, when `GET /` is requested, then the response contains `folder-management`.
17. Given a host request from `127.0.0.1` or from the value returned by `get_local_ip()`, when `GET /api/browse-filesystem?path=<tmp_path>` is requested, then the response is 200.
18. Given a host request from `127.0.0.1` or from the value returned by `get_local_ip()`, when `POST /api/folders` is requested with `{"path": "<tmp_path>/new"}` after `<tmp_path>/new` is created, then the response is 200.
19. Given the repository root, when `python -m pytest -q` is run, then both `streamlit/tests` and `tests/test_netshare_security.py` are discovered and all tests pass.

## Interfaces
**`netshare/app.py`**
- `def is_safe_path(base_path, target_path)` — existing signature unchanged; returns `bool`. Change the implementation to compare `os.path.realpath(base_path)` and `os.path.realpath(target_path)` and return `False` unless `os.path.commonpath([base, target]) == base`; a `ValueError` returns `False`; keep the `SecurityConfig.MAX_PATH_DEPTH` check.
- `def is_host_request() -> bool` — new. Returns `True` only when `request.remote_addr` is `127.0.0.1`, `::1`, `::ffff:127.0.0.1`, or `get_local_ip()`; otherwise `False`.
- `def host_only(f)` — new decorator. Returns the decorated view callable. When `is_host_request()` is `False`, returns `jsonify({"success": False, "message": "Folder management is only allowed from the host computer"}), 403` and logs a warning with `request.remote_addr`; when `True`, returns the wrapped view’s result.
- `def index()` — existing signature unchanged. Passes `can_manage=is_host_request()` into the `index.html` render context.
- `def api_browse_filesystem()`, `def api_add_folder()`, `def api_remove_folder(folder_index)` — existing signatures unchanged. Keep `@app.route(...)` then `@rate_limit`; add `@host_only` under `@rate_limit` on each of these three routes.

**`netshare/templates/index.html`**
- New template variable `can_manage: bool`.
- Wrap the `<div class="folder-management">` block, the `Remove` button inside each folder link, and the `<div id="folderBrowserModal" ...>` dialog in `{% if can_manage %}`.
- Wrap `folder.full_path` in `{% if can_manage %}`.

**`pytest.ini`**
- Change `testpaths = streamlit/tests` to `testpaths = streamlit/tests tests`.

**`tests/test_netshare_security.py`**
- New root-level test file; do not add `tests/__init__.py` or `tests/conftest.py`; put fixtures in the test file.
- Use `netshare_app.app.test_client()` and set `request.remote_addr` with `environ_base={"REMOTE_ADDR": ...}`.
- The fixture must build `tmp_path/share/ok.txt` and `tmp_path/share2/secret.txt`, set `config.shared_folders` so index `0` is the absolute path of `tmp_path/share`, replace `save_folders_to_file` with `lambda: True`, monkeypatch `get_local_ip` to `lambda: "192.168.1.10"`, and clear `rate_limit_storage`; it must not use network, secrets, real home/system paths, or write outside `tmp_path`.
- Tests must cover inside-folder access, traversal, symlink escape, non-host denial, and host allowance; the symlink test must skip when `os.symlink` raises `OSError`.

## Out of scope
- Login or accounts, HTTPS, and changing the rate limiter.
- The `GET /api/folders` listing.
- Create and Funnel tabs’ own previews; breadcrumbs; template escaping in `browse.html`/`index.html` JavaScript; fallback config; linkify punctuation.
- Streamlit greeting/QR escaping, QR display SRI changes, and other security-hardening pieces outside NetShare folder management and paths.
- Adding a linter, moving/renaming/restructuring code, or changing existing routes, URL parameters, or function signatures.
- Changing non-host browse/download access except for path-safety refusals, and adding new management UI features or routes.

## Open questions
None.
