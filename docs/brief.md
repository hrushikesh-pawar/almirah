# Almirah — Project Brief

Date: 2026-11-27 · Status: approved (Stage 0)

## Problem
I don't know what I own, what I actually wear, or what is clean — so I repeat outfits and buy things I don't need.

## Users
- Me first (daily logging from my phone).
- Then any member of the public, each with a private wardrobe.
- Recruiters and clients reading the repository.

## Success measure
I log my outfit every day for 30 days, and each log takes **under 60 seconds** on my phone.

## MVP (v0.1.0)
- Accounts (sign up, log in, log out), each user's data private to them.
- Closet: clothing items with a photo, category, colour, pattern, brand, price, purchase date,
  fabric, seasons, formality, size and fit notes.
- Daily outfit log: items worn, occasion, weather, rating (1–5), notes.
- Laundry status (clean / worn / in wash).
- Calendar history of what I wore.
- Installable on a phone home screen (PWA).

## Milestones
| Version | Target | Scope |
|---|---|---|
| v0.0.1 private alpha | 2026-12-07 | Accounts, closet with photos, daily log — start the 30-day clock |
| v0.0.2 | 2026-12-18 | Laundry status, calendar view, automatic weather |
| v0.1.0 public | 2026-12-31 | PWA install, hardening, deployed with a live link |
| v0.2.0 | 2027-01 | Wear stats, saved combos, rule-based outfit suggestions |

## Non-goals (v0.1)
AI suggestions, social/sharing features, Play Store release, offline logging.

## Risks
- Free hosting and photo storage limits change — verify on deploy day.
- Exam weeks in the MCS semester.
- Personal photos stored online — privacy (strip photo metadata, per-user isolation, tested).
- Developer laptop allows Microsoft Store apps only — no Node.js; Python-only toolchain.

## Done date
v0.1.0 by 2026-12-31.
