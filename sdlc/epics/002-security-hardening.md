# Security Hardening: status

Design: [`docs/security-hardening.md`](../../docs/security-hardening.md) · Base branch: `main` · State: in progress

Source: QA baseline 2026-12-15, `main` at `863b870`, 46/100. Expected: 64 after
pieces 1-2 (the four high findings), 71 after piece 3 (all six).

| Piece | Feature | Issue | Pull request | Status |
| :-- | :-- | :-- | :-- | :-- |
| 1: Lock down NetShare's folder management and paths | | | | planned |
| 2: Make greeting and funnel links safe to open | | | | planned |
| 3: Refuse blocked uploads and pin the QR script | | | | planned |

Status is one of: `planned`, `building` (the run has started), `in review` (the
pipeline's pull request is open), `merged`.

Merging: the user asked Claude to merge each pull request once its checks are green.

## Next

Start piece 1 once the design pull request is merged.

## Deviations and follow-ups

- Design: the SRI hash was computed from the npm tarball, because unpkg isn't reachable
  from the build sandbox. unpkg serves the same tarball, but a person should confirm
  the animated QR still loads in a browser after piece 3. The loader lazy-loads more
  chunks from the same versioned path, which SRI can't cover.
