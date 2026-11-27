# 2. No JavaScript build step; plain CSS and small vanilla JS

Date: 2026-11-27
Status: accepted

## Context
No Node.js on the development laptop. The app must still feel quick on a phone: the success
measure is a daily log in under 60 seconds.

## Decision
Server-rendered Django templates, one hand-written CSS file, and small vanilla JavaScript only
where it removes taps. The "tap the items you wore" picker is plain checkboxes styled as tiles,
so it works even with JavaScript off. HTMX was considered and deferred until a page needs
partial updates.

## Options considered
- **HTMX** (one script file): partial page updates without a build. Not needed yet; adding a
  dependency before a page needs it is premature.
- **Tailwind**: needs a build step (Node, or a standalone binary) to be production-ready.
- **Plain CSS + vanilla JS**: zero dependencies, works everywhere. Chosen.

## Consequences
Fewer moving parts and nothing to compile. Revisit HTMX when the calendar or laundry toggles
need in-place updates (v0.0.2).
