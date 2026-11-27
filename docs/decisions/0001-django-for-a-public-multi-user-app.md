# 1. Django for a public multi-user app

Date: 2026-11-27
Status: accepted

## Context
Almirah is public: strangers sign up and each must see only their own wardrobe. The developer
laptop allows Microsoft Store apps only, so Node.js (and any JavaScript build step) is unavailable.
Python 3.13 is installed.

## Decision
Django 5.2 LTS, server-rendered templates, a custom user model from the first migration.

## Options considered
- **Django**: built-in authentication, password hashing, CSRF protection, admin, ORM and migrations.
  Less to build by hand, and security defaults are battle-tested. Heavier than a micro-framework.
- **FastAPI**: modern and fast, but auth, sessions, CSRF, admin and migrations are all extra
  libraries or hand-written code. Hand-written auth is the most common way a public app is breached.
- **React + Supabase**: strong mobile UX, but needs Node.js — not installable on this machine.
- **Streamlit**: quick, but no real multi-user accounts or phone-friendly custom UI.

## Consequences
- Accounts cost about an hour instead of days, so multi-user is built from day one
  (retrofitting it later means migrating every table).
- Custom `User` model now, because Django cannot easily swap the user model after the first migration.
- 5.2 is an LTS release with security support into 2028 — suits a long-lived app.
