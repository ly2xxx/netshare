# Security Hardening: status

Design: [`docs/security-hardening.md`](../../docs/security-hardening.md) · Base branch: `main` · State: complete

Source: QA baseline 2026-12-15, `main` at `863b870`, 46/100. Expected: 64 after
pieces 1-2 (the four high findings), 71 after piece 3 (all six).

| Piece | Feature | Issue | Pull request | Status |
| :-- | :-- | :-- | :-- | :-- |
| 1: Lock down NetShare's folder management and paths | `003-security-hardening-piece-1-netshare-fold` | #28 | #32 | merged |
| 2: Make greeting and funnel links safe to open | `004-security-hardening-piece-2-safe-greeting` | #34 | #38 | merged |
| 3: Refuse blocked uploads and pin the QR script | `005-security-hardening-piece-3-blocked-uploa` | #40 | #43 | merged |

Status is one of: `planned`, `building` (the run has started), `in review` (the
pipeline's pull request is open), `merged`.

Merging: the user asked Claude to merge each pull request once its checks are green.

## Next

Nothing: all three pieces are merged. Run the closing checklist below, then a new QA run on `main`.

## Deviations and follow-ups

- Design: the SRI hash was computed from the npm tarball, because unpkg isn't reachable
  from the build sandbox. unpkg serves the same tarball, but a person should confirm
  the animated QR still loads in a browser after piece 3. The loader lazy-loads more
  chunks from the same versioned path, which SRI can't cover.
- Piece 1: the `.folder-management` CSS rules in `index.html` are wrapped in
  `{% if can_manage %}` too, because the plan's test asserts the text is absent for
  visitors. `is_safe_path` returns False on a path mismatch and then runs the
  existing depth check. Ollama (advisory): `is_host_request()` calls
  `get_local_ip()` even for loopback addresses, and over-quota visitors get 429
  before 403 (the planned decorator order). Neither changes behaviour.
- Closing checklist (piece 1): on the host machine, open NetShare in the
  auto-opened browser and confirm Manage Shared Folders shows; from a phone, confirm
  it doesn't and that folders still browse and download.
- Piece 2: two planned tests used URLs that never reach the code under test
  (`https://video.example/a?x=1&y=2` is not a video to `convert_to_embed_url`;
  `https://cdn.example/bg.jpg?x=1&y=2` is `other_url`, no iframe). The tests use
  `.../a.mp4?x=1&y=2` and an Instagram reel link instead. Kept the funnel defaults
  ("Special Offer", "Learn More") and `is_web_url` classification. Added a traversal
  test with the real `../greeting.png`. Ollama (advisory): the letter's direct-video
  `src` escaping has no test of its own.
- Closing checklist (piece 2): open a greeting link and a funnel link in a browser and
  check they still look right, including a funnel with a direct `.mp4` video and a
  CTA link.
- Piece 3: the upload check sits after `os.path.basename(...)` and the empty/dot-file
  check (the plan named `secure_filename`, which `upload_file` doesn't use). Ollama
  (advisory): the SRI hash was not checked against what unpkg serves; the blocked-upload
  test checks only the blocked name is absent.
- Closing: on `main` at `8f14b2e`, `python -m pytest -q`: 91 passed. The Security
  Guidance hook reports nothing on `netshare/app.py`, `streamlit/qr/display.py`,
  `streamlit/tabs/view_page.py` or `streamlit/utils/safe_html.py`.

## Closing checklist

1. In a browser, open the Create tab's animated QR and confirm the QR draws (not the
   "animation failed" message). If it fails, the SRI hash doesn't match what unpkg
   serves: check the browser console for an integrity error.
2. On the host computer, open NetShare in the browser it opens: Manage Shared Folders
   shows. From a phone on the same WiFi: it doesn't, and folders still browse and
   download; an upload of a `.exe` is refused.
3. Open a greeting link and a funnel link (with an `.mp4` video and a CTA link) in a
   browser and check they still look right.
4. Run `/sdlc-github:sdlc-github-qa netshare` on `main` to measure the new baseline
   (expected 71 if nothing else changed).
