# Security Hardening

The QA baseline of 2026-12-15 (`main` at `863b870`, score 46/100) found six security
problems. In NetShare (the Flask file server in `netshare/`), anyone on the same WiFi
can share and download the host's whole disk, or step out of a shared folder. In the
QR Greeting app (`streamlit/`), anyone can craft a greeting or funnel link that runs
script for whoever scans it, or that reads media files from the server. This epic
closes all six. It is built in 3 pieces, one SDLC feature each, in order. Each piece
builds on the code the earlier ones merged: extend those files, never redesign them.

## Rules for every piece

- **Fix in place**: change the functions named in the piece, in the files they live
  in. Don't move, rename or restructure other code, and keep every route, URL
  parameter and function signature that exists today.
- **NetShare (`netshare/app.py`, `netshare/templates/`)**: folder management (listing
  the host's filesystem, adding and removing shared folders) is for the host computer
  only. A request is from the host when `request.remote_addr` is `127.0.0.1`, `::1`,
  `::ffff:127.0.0.1` or the value of `get_local_ip()` (the browser `start_server`
  opens uses the LAN address). Browsing and downloading shared folders stays open to
  every device on the network, as today.
- **Paths**: a path is inside a shared folder only when its real path (symlinks
  resolved) is the folder's real path or below it. Symlinks that lead out of a shared
  folder are refused.
- **QR Greeting (`streamlit/`)**: every value that comes from a link or a scanned QR
  code is escaped before it goes into HTML (`st.markdown(..., unsafe_allow_html=True)`
  or `components.html`). Link targets taken from such values are used only when they
  are http(s) URLs. Text the author sees only in their own previews is out of scope.
- **Tests**: pytest, run from the repository root with `python -m pytest -q`. NetShare
  tests go in a new `tests/` folder at the root; Streamlit tests go in
  `streamlit/tests/` (copy `test_guided_greeting.py`'s AppTest style). No network, no
  real home-folder or system paths, and no file written outside pytest's `tmp_path`.
- **Never in scope**: login or accounts, HTTPS, changing the rate limiter, the
  `GET /api/folders` listing, the Create and Funnel tabs' own previews, the other QA
  findings (breadcrumbs, template escaping in `browse.html`/`index.html` JavaScript,
  fallback config, linkify punctuation), and adding a linter.

## Facts the plan must not guess

Read from the code on 2026-12-15 (`main` at `863b870`). Use these exactly.

- `pytest.ini` has `testpaths = streamlit/tests`. Piece 1 changes it to
  `testpaths = streamlit/tests tests`. Neither test folder has an `__init__.py`, so
  test file names must differ between them (use `test_netshare_*.py` in `tests/`),
  and `tests/` gets no `conftest.py` (put fixtures in the test file).
- The CI installs `uv pip install -e . -r streamlit/requirements.txt`, so
  `from netshare import app as netshare_app` works in tests (Flask 3.1.3,
  Werkzeug 3.1.9, Streamlit 1.68.0).
- `netshare/app.py` module globals the tests must control (use `monkeypatch`):
  `config.shared_folders` (list of absolute paths; the URL index is the list index),
  `save_folders_to_file` (writes `netshare/shared_folders.json`: replace with
  `lambda: True`), `get_local_ip` (replace with `lambda: "192.168.1.10"`), and
  `rate_limit_storage` (a `defaultdict(list)` keyed by IP, 100 requests a minute:
  `.clear()` it in the fixture).
- Flask test client, verified here: `client = netshare_app.app.test_client()`;
  `client.get("/api/browse-filesystem", environ_base={"REMOTE_ADDR": "192.168.1.50"})`
  makes `request.remote_addr` `"192.168.1.50"`; without `environ_base` it is
  `"127.0.0.1"`.
- Routes in `netshare/app.py`: `GET /` (`index`, renders `index.html`),
  `GET /browse/<int:folder_index>[/<path:subpath>]` (`browse`; a file is sent with
  `send_from_directory`, 403 when `is_safe_path` fails),
  `POST /upload/<int:folder_index>[/<path:subpath>]` (`upload_file`, form field
  `file`, JSON `{"success", "message", ...}`), `GET /api/browse-filesystem?path=`
  (`api_browse_filesystem`), `POST /api/folders` with JSON `{"path": ...}`
  (`api_add_folder`), `DELETE /api/folders/<int:folder_index>`
  (`api_remove_folder`). Each is decorated `@app.route(...)` then `@rate_limit`.
- `is_safe_path(base_path, target_path)` returns a bool and also enforces
  `SecurityConfig.MAX_PATH_DEPTH`; `is_allowed_file(filename)` returns False for
  `SecurityConfig.BLOCKED_EXTENSIONS` (`.exe`, `.bat`, `.cmd`, `.sh`, `.ps1`, ...).
- Verified exploit: with `config.shared_folders = [<tmp>/share]`,
  `GET /browse/0/..%2fshare2/secret.txt` returns 200 and the contents of
  `<tmp>/share2/secret.txt`.
- `netshare/templates/index.html`: the management UI is the
  `<div class="folder-management">` block, the `Remove` button inside each folder
  link, and the `<div id="folderBrowserModal" ...>` dialog.
- `streamlit/tabs/view_page.py`: `render()` reads `dict(st.query_params)`; with
  `t=funnel` it calls `render_funnel_view(params)`, which reads `fh` (headline), `m`
  (offer, one item per line; lines starting `✓`, `•` or `-` are benefits), `fc` (CTA
  text), `fu` (CTA URL), `fp` (promo code), `fg` (urgency), `bg` (video URL), `f`
  (brand) and renders one `components.html(funnel_html, ...)`. Otherwise it calls
  `decode_greeting_from_url` (`streamlit/greeting_formats.py`: keys `from`, `to`,
  `message`, `theme`, `created`, and `background` from `bg`), then
  `get_random_greeting_style(message, from_name, theme_emoji)` and
  `_("view_page.from", name=from_name)`, both into `st.markdown(...,
  unsafe_allow_html=True)`.
- `streamlit/qr/display.py`: `display_greeting_letter(greeting)` is called by
  `scan_tab.py` (with link and QR data), `create_tab.py` and `guided_greeting.py`
  (with raw, unescaped author input, so escaping belongs inside it). It uses
  `components.html` when there is a background, else `st.markdown`. A local background
  is looked up as `keep/<name>` then `gif/<name>` with no check.
  `utils.file_utils.get_all_available_backgrounds()` returns
  `(sorted_names, {name: "keep"|"gif"})`; `gif/Christmas-Animation1.gif` exists.
- `utils.url_utils.linkify_urls(text)` wraps `https?://[^\s<>'"\)]+` in `<a href=...>`.
  Escape the message with `html.escape(text, quote=False)` before calling it, so
  quotes stay `"` and end a URL as they do today.
- `utils.wizard.is_http_url(url)` is True for `http://`/`https://` in any letter case.
- AppTest, verified here (use a function defined in the test file, not `exec`):
  `at = AppTest.from_function(_app)`; `at.query_params["fh"] = "<b>Hi</b>"`;
  `at.run(timeout=30)`; the funnel's HTML is `at.get("iframe")[0].proto.srcdoc`;
  markdown text is `" ".join(m.value for m in at.markdown)`. Today both contain the
  raw `<b>Hi</b>` / `<i>X</i>` and `javascript:alert(1)`.
- `display_animated_qr(data, ...)` in `qr/display.py` loads
  `https://unpkg.com/@bitjson/qr-code@1.0.2/dist/qr-code.js` with a `<script
  type="module" ... onerror=...>` tag. That file's SRI hash, computed from the npm
  tarball of `@bitjson/qr-code@1.0.2` (`dist/qr-code.js`, 2,095 bytes), is
  `sha384-6tFGWieLoO/I0wZXrK9oVlzTYKsiMA4skHQ/G5qKQIPquxlRT8PHvBJrgUaF9PDO`.

## Done

- **Piece 1** (#32): `netshare/app.py` has `is_host_request()` and the `host_only`
  decorator (403 JSON `{"success": false, "message": "Folder management is only
  allowed from the host computer"}`), under `@rate_limit` on `api_browse_filesystem`,
  `api_add_folder` and `api_remove_folder`. `is_safe_path` compares real paths with
  `os.path.commonpath`. `index()` passes `can_manage`; `index.html` hides the
  management block, its CSS, Remove buttons, the folder dialog and full paths
  without it. `pytest.ini` has `testpaths = streamlit/tests tests`.
- `tests/test_netshare_security.py` holds the fixture `netshare_env(monkeypatch,
  tmp_path)`, which yields `(client, share, share2, tmp_path)` with
  `config.shared_folders = [str(share)]`, `share/ok.txt` and `share2/secret.txt`.
  Add NetShare tests there and use it. Whole suite: 67 passed.
- **Piece 2** (#38): `streamlit/utils/safe_html.py` has `escape_text(value,
  quote=True)` and `safe_link(url)`. `view_page.render()` and `render_funnel_view()`
  escape every link value; the CTA `href` is `safe_link(...)`. `display_greeting_letter`
  escapes names, message (`quote=False`, then `linkify_urls`) and web-background
  `href`/`src`, and uses a local background only from
  `get_all_available_backgrounds()[0]`. Tests: `streamlit/tests/test_link_safety.py`
  (helpers `_run(app, **query_params)` and `_srcdoc(at)`; AppTest app functions
  import inside their body). Whole suite: 87 passed.
- **Piece 3** (#43): `upload_file` returns 403 `{"success": false, "message": "File
  type not allowed"}` for names `is_allowed_file` rejects, before writing.
  `qr/display.py` has `QR_CODE_JS_URL` and `QR_CODE_JS_SRI`; the animated QR's script
  tag carries `integrity` and `crossorigin="anonymous"`. Whole suite: 91 passed.

## Piece 1: Lock down NetShare's folder management and paths

Only the host computer can see its filesystem and change what is shared, and nobody
can step out of a shared folder.

- `is_safe_path(base_path, target_path)`: compare `os.path.realpath` of both; return
  False unless `os.path.commonpath([base, target]) == base` (a `ValueError`, e.g.
  different Windows drives, is False). Keep the `MAX_PATH_DEPTH` check.
- New `is_host_request() -> bool` and decorator `host_only(f)` in `netshare/app.py`.
  `host_only` returns `jsonify({"success": False, "message": "Folder management is
  only allowed from the host computer"}), 403` and logs a warning with
  `request.remote_addr` when `is_host_request()` is False. Apply it under
  `@rate_limit` on `api_browse_filesystem`, `api_add_folder` and `api_remove_folder`.
- `index()` passes `can_manage=is_host_request()` to `index.html`, which wraps the
  three management parts (see Facts) and `folder.full_path` in
  `{% if can_manage %}`. Visitors still see folder names and can browse them.
- `pytest.ini`: `testpaths = streamlit/tests tests`.
- Tests in `tests/test_netshare_security.py`, with a fixture that builds
  `tmp_path/share` (holding `ok.txt`), `tmp_path/share2/secret.txt` and the
  monkeypatches from the Facts:
  - `/browse/0/ok.txt` is 200; `/browse/0/..%2fshare2/secret.txt` and
    `/browse/0/../share2/secret.txt` are 403;
  - a symlink `share/out -> share2` (skip the test when `os.symlink` raises
    `OSError`): `/browse/0/out/secret.txt` is 403;
  - from `192.168.1.50`: `GET /api/browse-filesystem`, `POST /api/folders` and
    `DELETE /api/folders/0` are 403 and `config.shared_folders` is unchanged; `GET /`
    is 200 and has no `folder-management` and no `tmp_path` text;
  - from `127.0.0.1` and from `192.168.1.10`: `GET /api/browse-filesystem?path=<tmp_path>`
    is 200, `POST /api/folders` with `tmp_path/new` (created first) is 200, and
    `GET /` contains `folder-management`.

## Piece 2: Make greeting and funnel links safe to open

A greeting or funnel link shows its text as text, links only to web pages, and uses
only the app's own backgrounds.

- New `streamlit/utils/safe_html.py`, no streamlit import:
  `escape_text(value, quote=True) -> str` (`""` for None, else
  `html.escape(str(value), quote=quote)`), and `safe_link(url) -> str` (the escaped,
  stripped URL when `utils.wizard.is_http_url(url)`, else `"#"`).
- `view_page.render()`: escape `message` and `from_name` once, before
  `get_random_greeting_style` and `_("view_page.from", name=...)`.
- `render_funnel_view(params)`: escape `headline`, `cta_text`, `promo_code`,
  `urgency`, `brand_name` and every offer and benefit line (before the `<br>` join);
  `href` is `safe_link(cta_url)`; the direct-video `embed_url` is escaped in `src`.
- `display_greeting_letter(greeting)`: escape `to` and `from`; the body is
  `linkify_urls(escape_text(message, quote=False))`. A local `background` is used only
  when it is in `get_all_available_backgrounds()[0]`; any other local name means no
  background. Web backgrounds put into `href`/`src` (Instagram button, direct video)
  are escaped.
- Tests in `streamlit/tests/test_link_safety.py`:
  - `escape_text` and `safe_link` cases: `<b>`, quotes, None, `javascript:alert(1)`,
    `JAVASCRIPT:`, `data:`, `Https://ok.example/?a=1&b=2`;
  - greeting view with `m=<i>X</i>`, `f=<b>Y</b>`: markdown has `&lt;i&gt;X` and
    `&lt;b&gt;Y`, and neither raw tag;
  - funnel view with `t=funnel`, `fh=<b>Hi</b>`, `m=- <img src=x onerror=1>`,
    `fu=javascript:alert(1)`: the srcdoc has `&lt;b&gt;Hi`, no `<img src=x`, no
    `javascript:`, and `href="#"`; with `fu=https://shop.example` it has
    `href="https://shop.example"`;
  - `display_greeting_letter` (AppTest calling it with a dict): `background` `"../app.py"`
    renders no iframe and no exception; `"Christmas-Animation1.gif"` renders one
    iframe; a message `"<script>x</script> https://a.example"` shows `&lt;script&gt;`
    and still links `https://a.example`.

## Piece 3: Refuse blocked uploads and pin the QR script

Visitors can't upload file types that NetShare refuses to serve, and the animated QR
loads only the exact script it was built against.

- `upload_file`: right after the filename is sanitised, if
  `not is_allowed_file(filename)`, return `jsonify({"success": False, "message":
  "File type not allowed"}), 403` and log a warning. Nothing is written.
- `qr/display.py`: module constants `QR_CODE_JS_URL` (the unpkg URL in the Facts)
  and `QR_CODE_JS_SRI` (the hash in the Facts); the tag in `display_animated_qr` uses
  them and adds `integrity="{QR_CODE_JS_SRI}" crossorigin="anonymous"`, keeping
  `type="module"` and the `onerror` handler.
- Tests: in `tests/test_netshare_security.py`, uploading `evil.exe` and `run.BAT` to
  `/upload/0` is 403 with no file created, and `notes.txt` is 200 and saved. In
  `streamlit/tests/test_link_safety.py`, an AppTest calling
  `display_animated_qr("https://example.com")` has an iframe whose srcdoc contains
  `integrity="sha384-6tFGWieLoO/I0wZXrK9oVlzTYKsiMA4skHQ/G5qKQIPquxlRT8PHvBJrgUaF9PDO"`
  and `crossorigin="anonymous"`.
