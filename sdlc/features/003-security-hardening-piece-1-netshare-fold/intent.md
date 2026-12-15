<!-- sdlc stage=intent model=deepseek-v4.1-flash:cloud from=idea,docs/security-hardening.md#rules-for-every-piece,docs/security-hardening.md#facts-the-plan-must-not-guess,docs/security-hardening.md#piece-1@bf8d6b4 -->
# Intent: Security Hardening Piece 1: NetShare Folder Management and Paths

**Owner:** @ly2xxx · **Status:** proposed (approving the review gate approves it)

## Problem
NetShare exposes folder management—listing the host’s filesystem and adding or removing shared folders—to any device that can reach the local server. That lets other devices on the same network inspect and change what the host shares, instead of leaving those actions to the host computer. The current path checking also allows crafted paths or symlinks to read files outside a shared folder, so the tool can leak data it was never meant to share.

## Outcome
Only requests from the host computer can list the host filesystem or add/remove shared folders. Other devices on the network can still browse and download shared folders, but they do not see management controls or host full paths. Every path is resolved to its real location and refused unless it is the shared folder itself or below it, including symlinks that lead outside. This belongs in NetShare’s Flask app and management template, with new root-level NetShare security tests and updated pytest test discovery.

## Done when
- A request for a file inside a shared folder returns 200; traversal attempts and symlinks that resolve outside the shared folder return 403.
- From a non-host address, filesystem browsing, adding a folder, and removing a folder return 403 and leave the shared-folder list unchanged.
- The NetShare index still loads for non-host devices but contains no folder-management controls and no host full paths; visitors still see folder names and can browse/download them.
- From the host loopback forms and the host LAN address, filesystem browsing and adding a folder succeed, and the index contains folder-management controls.
- Running `python -m pytest -q` from the repository root discovers both the Streamlit tests and the new `tests/test_netshare_security.py` tests; those tests cover inside-folder access, traversal, symlink escape, non-host denial, and host allowance.
- The existing tests still pass.

## Not in scope
- Login or accounts, HTTPS, or changing the rate limiter.
- The `GET /api/folders` listing.
- The Create and Funnel tabs’ own previews, and the other QA findings: breadcrumbs, template escaping in `browse.html`/`index.html` JavaScript, fallback config, and linkify punctuation.
- Adding a linter, moving/renaming/restructuring code, or changing existing routes, URL parameters, or function signatures.

## Open questions
None.

## Design
Written from these approved sections, which the spec and plan stages read word for word:
- `docs/security-hardening.md#rules-for-every-piece`
- `docs/security-hardening.md#facts-the-plan-must-not-guess`
- `docs/security-hardening.md#piece-1`

