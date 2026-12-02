# Almirah — guide for Claude sessions

A digital wardrobe and daily outfit log. Public, multi-user Django app and a portfolio project.
Owner: Hrushikesh. He reviews every change and must be able to explain it in an interview.

## Read first
- `docs/brief.md` — problem, success measure (daily log in under 60 seconds), scope, milestones.
- `docs/project-record.md` — current stage, decisions, open risks. Update it when those change.
- `docs/decisions/` — why Django, why no JavaScript build step, how photos are handled.
  Don't reverse a decision without discussing it; record a new one as the next numbered file.

## Hard rules
- **User isolation:** every query goes through `Model.objects.for_user(request.user)` or
  `get_object_or_404(..., owner=request.user)`. Another user's row is a 404. Forms that take
  related items limit their queryset to the user's own rows. Add an isolation test for every
  new view in `tests/test_isolation.py`.
- **No secrets in Git:** settings come from environment variables (`.env`, gitignored).
- **Photos** go through `almirah/wardrobe/images.py` (resize, WebP, strip metadata). Never store originals.
- **Developer machine:** Windows, 8 GB RAM, Microsoft Store apps only — no Node.js, no JS build
  step, no Docker. Python tooling only.

## Workflow (his tech lead's standards)
- Branch per change, PR into `main`, never commit straight to `main`.
- Conventional Commits (`feat(wardrobe): …`, `fix: …`, `docs: …`), one change per commit,
  body explains why. End commit messages with the attribution line in use.
- Tests with every slice. Before committing, all of these must pass:
  ```
  .venv\Scripts\ruff.exe format .
  .venv\Scripts\ruff.exe check .
  .venv\Scripts\python.exe manage.py makemigrations --check --dry-run
  .venv\Scripts\pytest.exe
  ```
- UI changes: check them at phone width (375 px) in light and dark mode.
- Update `CHANGELOG.md` under `[Unreleased]`.

## Commands
- Run: `.venv\Scripts\python.exe manage.py runserver`
- Demo data: `.venv\Scripts\python.exe manage.py seed_demo` (DEBUG only; user `demo`)

## Layout
- `almirah/` project settings and URLs · `almirah/accounts/` custom user, sign-up
- `almirah/wardrobe/` items, outfit logs, photos, streak logic (`services.py`)
- `tests/` pytest, one file per area · `docs/` brief, data model, decisions, record
