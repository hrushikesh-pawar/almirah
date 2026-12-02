# Project Record: Almirah

## Brief
See [brief.md](brief.md).
- Success measure: log an outfit every day for 30 days, each log under 60 seconds on a phone.
- Target date: v0.1.0 public by 2026-12-31.

## Stack and constraints
- Language / libraries: Python 3.13, Django 5.2 LTS, Pillow, python-dotenv; pytest, pytest-django, ruff.
- Tools: VS Code, Git, venv; GitHub Actions CI. Hosting chosen at Stage 5.
- Machine limits: Windows, 8 GB RAM, Microsoft Store apps only — no Node.js.
- Repo link: https://github.com/hrushikesh-pawar/almirah

## Stage
3 — Build (v0.0.1 alpha on branch `feat/alpha`, awaiting PR review).

## Standards checklist
| Item | Status | Note |
|---|---|---|
| README to standard (runs from clean clone) | ✅ | Clean-clone check still to run in Codespaces |
| .gitignore covers venv, caches, data, .env | ✅ | Plus db.sqlite3, media/ |
| .env.example, no secrets in history | ✅ | Settings refuse to start without a key when DEBUG is off |
| Dependencies pinned | ✅ | requirements.txt / requirements-dev.txt |
| Code in a package, config outside code | ✅ | `almirah/` package; env vars for secrets |
| Conventional Commit messages | ✅ | |
| Branch + PR workflow | ⏳ | Branch pushed to GitHub; PR to be opened |
| Tests for core logic | ✅ | 64 tests: photos, isolation, logs, streak, garments, migration |
| Ruff clean | ✅ | lint + format |
| CI (lint + tests) green | ⏳ | Workflow written; first run on push |
| Licence | ✅ | MIT |
| Results labelled honestly | n/a | |

## Decision log
| Date | Decision | Why | Alternatives |
|---|---|---|---|
| 2026-11-27 | Django 5.2 LTS | Built-in auth/CSRF/admin for a public multi-user app; LTS to 2028 | FastAPI, React+Supabase (needs Node) |
| 2026-11-27 | No JS build step; HTMX deferred | No Node on laptop; no page needs partial updates yet | HTMX now, Tailwind |
| 2026-11-27 | Re-encode photos to 1000px WebP | Storage, speed, strips GPS metadata | Store originals, client-side resize |
| 2026-11-27 | Multi-user from day one | Django auth costs ~1 hour; retrofitting costs a migration of every table | Single-user alpha |
| 2026-11-27 | Core scope, staged releases | Start the 30-day logging clock early | All features in v0.1; tiny single-user v0.1 |
| 2026-11-30 | Garment type drives role and tradition; formality one scale; fit, condition, care added | Stylist review: outfit rules and audits need them (ADR 0004) | Separate role + type fields; tradition as user field |
| 2026-11-30 | CLAUDE.md in repo | Every Claude session starts with the project rules | Rely on each session reading docs/ |

## Milestones
| Version | Scope | Due | Status |
|---|---|---|---|
| v0.0.1 | Accounts, closet with photos, daily log | 2026-12-07 | Built, in review |
| v0.0.2 | Laundry, calendar, auto weather | 2026-12-18 | Not started |
| v0.1.0 | PWA, hardening, deploy | 2026-12-31 | Not started |
| v0.2.0 | Stats, combos, suggestions | 2027-01 | Not started |

## Review history
| Date | What was reviewed | Score /10 | Verdict | Main issues |
|---|---|---|---|---|

## Open risks
| Date | Risk / skipped standard | Why accepted | Fix by |
|---|---|---|---|
| 2026-11-27 | App isn't reachable from the phone until deployed | Alpha built first; deploy planned for v0.1.0 | Decide: early deploy vs. same-Wi-Fi access |
| 2026-11-27 | No password-reset email (no mail provider yet) | Needs a provider and a domain | v0.1.0 |
| 2026-11-27 | Single time zone (Asia/Kolkata) for "today" | Fine for the first user | Per-user time zone before public launch |
| 2026-11-27 | Photo URLs are unguessable but not access-controlled | UUID names; acceptable for alpha | Signed URLs at deploy (Stage 4) |
| 2026-11-27 | iPhone HEIC uploads untested | Safari usually converts to JPEG on upload | Test on a real iPhone before v0.1.0 |
