<!-- sdlc stage=spec model=deepseek-v4.1-flash:cloud from=intent.md,docs/security-hardening.md#rules-for-every-piece,docs/security-hardening.md#facts-the-plan-must-not-guess,docs/security-hardening.md#done,docs/security-hardening.md#piece-3@d7e57e6 -->
## Summary
NetShare now refuses uploads whose sanitised filename fails the existing `is_allowed_file` policy, returning a 403 JSON response and writing nothing. The animated QR markup now pins the exact `@bitjson/qr-code@1.0.2` script with SRI and `crossorigin="anonymous"`, while preserving module loading and the `onerror` handler. Automated tests cover refused uploads, allowed uploads, and the QR script attributes.

## Behaviour
1. Given a NetShare shared folder at URL index `0`, when a Flask test client uploads a file named `evil.exe` to `/upload/0`, then the response status is `403` and the JSON body is `{"success": false, "message": "File type not allowed"}`.
2. Given a NetShare shared folder at URL index `0`, when a Flask test client uploads a file named `run.BAT` to `/upload/0`, then the response status is `403` and the JSON body is `{"success": false, "message": "File type not allowed"}`.
3. Given a blocked upload request for `evil.exe` or `run.BAT`, when the response is returned, then a WARNING-level record is emitted on the NetShare Flask app logger.
4. Given a blocked upload request for `evil.exe` or `run.BAT`, when the request completes, then no file with that name exists inside the shared folder.
5. Given a NetShare shared folder at URL index `0`, when a Flask test client uploads `notes.txt` with known contents to `/upload/0`, then the response status is `200` and `notes.txt` exists inside the shared folder with those contents.
6. Given `display_animated_qr` is called with `data="https://example.com"` and default arguments, when the rendered iframe’s `srcdoc` is inspected, then the script tag’s `src` is `https://unpkg.com/@bitjson/qr-code@1.0.2/dist/qr-code.js`.
7. Given the same rendered animated QR, when its `srcdoc` is inspected, then the script tag has `type="module"`.
8. Given the same rendered animated QR, when its `srcdoc` is inspected, then the script tag has `integrity="sha384-6tFGWieLoO/I0wZXrK9oVlzTYKsiMA4skHQ/G5qKQIPquxlRT8PHvBJrgUaF9PDO"`.
9. Given the same rendered animated QR, when its `srcdoc` is inspected, then the script tag has `crossorigin="anonymous"`.
10. Given the same rendered animated QR, when its `srcdoc` is inspected, then the script tag has an `onerror` attribute.
11. Given the repository at the changed revision, when `python -m pytest -q` is run from the repository root without network access, then the suite passes, including tests for refused `.exe`/`.BAT` uploads, an allowed `.txt` upload, and the animated QR script attributes.

## Interfaces
- In `netshare/app.py`, `upload_file(folder_index, subpath='')` keeps its existing name, parameters and Flask response return type; no new parameter or return type is added.
- In `streamlit/qr/display.py`, add module-level constant `QR_CODE_JS_URL: str` with value `"https://unpkg.com/@bitjson/qr-code@1.0.2/dist/qr-code.js"`.
- In `streamlit/qr/display.py`, add module-level constant `QR_CODE_JS_SRI: str` with value `"sha384-6tFGWieLoO/I0wZXrK9oVlzTYKsiMA4skHQ/G5qKQIPquxlRT8PHvBJrgUaF9PDO"`.
- In `streamlit/qr/display.py`, `display_animated_qr` keeps its existing name, parameters and return type; no new parameter or return type is added.

## Out of scope
- No content inspection, malware scanning, MIME sniffing, new configuration, or changes to `is_allowed_file` or the blocked-extension list.
- No QR script upgrade, URL change, SRI recomputation, or change to the existing `type="module"` / `onerror` behaviour beyond adding the specified attributes.
- No login or accounts, HTTPS, or rate-limiter changes.
- No changes to the `GET /api/folders` listing.
- No changes to the Create and Funnel tabs’ own previews.
- No other QA findings: breadcrumbs, template escaping in `browse.html`/`index.html` JavaScript, fallback config, or linkify punctuation.
- No linter and no route, URL parameter or function-signature restructuring.

## Open questions
None. The intent’s open questions are resolved by its stated assumptions: blocked uploads use only the existing `is_allowed_file` filename-extension policy with no malware scanning or new configuration, and the QR script keeps the exact `@bitjson/qr-code@1.0.2` URL and SRI hash.
