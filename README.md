# Almirah

A digital wardrobe and daily outfit log: photograph your clothes once, then log what you wear in under a minute a day.

> **Status:** in development — private alpha (v0.0.1). See the [brief](docs/brief.md) for scope and milestones.

## Why
Most people don't know what they own, what they actually wear, or what's clean. Almirah keeps a
private closet for each user and a daily log of outfits, so the data can answer "what haven't I worn?"
and "what should I wear today?".

## Tech stack
Python 3.13 · Django 5.2 LTS · Pillow · SQLite (development) · plain CSS · pytest · ruff · GitHub Actions

## Setup (Windows)
```powershell
git clone https://github.com/<your-username>/almirah.git
cd almirah
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt -r requirements-dev.txt
copy .env.example .env   # then set DJANGO_SECRET_KEY
python manage.py migrate
python manage.py seed_demo   # optional: demo account with sample clothes and logs
python manage.py runserver
```
Open http://127.0.0.1:8000 and sign up, or log in as `demo` (the password is in
`almirah/wardrobe/management/commands/seed_demo.py`, local use only).

## Tests
```powershell
ruff check .
pytest
```

## Project structure
```
almirah/            Django project: settings, URLs
  accounts/         custom user, sign-up
  wardrobe/         closet items, photos, outfit logs
  templates/        HTML templates
  static/           CSS, JS
tests/              pytest tests, one file per area
docs/               brief, data model, decision records
```

## Decisions
See [docs/decisions](docs/decisions/) for why Django, why no JavaScript build step, and how photos are handled.

## Licence
[MIT](LICENSE)
