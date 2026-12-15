<!-- sdlc stage=intent model=deepseek-v4.1-flash:cloud from=idea,docs/security-hardening.md#rules-for-every-piece,docs/security-hardening.md#facts-the-plan-must-not-guess,docs/security-hardening.md#done,docs/security-hardening.md#piece-3@e7cbb94 -->
# Intent: Blocked uploads and pinned QR script

**Owner:** @ly2xxx · **Status:** proposed (approving the review gate approves it)

## Problem
NetShare currently accepts uploads of file types it would refuse to serve, leaving potentially harmful files on the host computer. Separately, the animated QR feature loads third-party JavaScript from a CDN without integrity verification, so a changed or compromised script could run in visitors’ browsers. Both weaken the security posture of the sharing flow.

## Outcome
Uploads whose file type NetShare refuses to serve are rejected before anything is written, while allowed uploads continue to work. The animated QR loads only the exact pinned script it was built against, with integrity and cross-origin attributes present, in `netshare/app.py` and `streamlit/qr/display.py`.

## Done when
- Uploading `.exe` or `.BAT` files to a shared folder is refused with a 403 JSON response `{"success": false, "message": "File type not allowed"}`, logs a warning, and creates no file.
- Uploading an allowed file such as `notes.txt` still succeeds with 200 and is saved.
- The animated QR script tag uses the pinned `@bitjson/qr-code@1.0.2` URL and includes `integrity="sha384-6tFGWieLoO/I0wZXrK9oVlzTYKsiMA4skHQ/G5qKQIPquxlRT8PHvBJrgUaF9PDO"` and `crossorigin="anonymous"`, while keeping `type="module"` and its `onerror` handler.
- Automated tests cover refused and allowed NetShare uploads, and an animated QR page asserting the pinned script attributes.
- The existing tests still pass.

## Not in scope
- Login or accounts, HTTPS, or changing the rate limiter.
- The `GET /api/folders` listing.
- The Create and Funnel tabs’ own previews.
- Other QA findings: breadcrumbs, template escaping in `browse.html`/`index.html` JavaScript, fallback config, and linkify punctuation.
- Adding a linter.

## Open questions
- Does “blocked uploads” mean content inspection or the existing filename-extension policy? Assumption: it uses the existing `is_allowed_file` policy only, with no malware scanning or new configuration.
- Should pinning the QR script upgrade or change its URL? Assumption: keep the exact `@bitjson/qr-code@1.0.2` URL and SRI hash from the approved design.

## Design
Written from these approved sections, which the spec and plan stages read word for word:
- `docs/security-hardening.md#rules-for-every-piece`
- `docs/security-hardening.md#facts-the-plan-must-not-guess`
- `docs/security-hardening.md#done`
- `docs/security-hardening.md#piece-3`

