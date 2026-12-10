# Backend (FastAPI)

Rules and contracts live in [`../docs/source-of-truth.md`](../docs/source-of-truth.md).

## Setup (Ubuntu 24.04, Python 3.12)

```bash
# from repo root: start PostgreSQL 16 + Redis 7 (localhost only)
cp .env.example .env          # then replace every "change-me"
docker compose up -d

# from backend/
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

Settings are read from environment variables or the repo-root `.env` (see `app/config.py`).

### Sign-in emails (email OTP)

Locally, `EMAIL_PROVIDER` defaults to `console`: the 6-digit code is printed in the server log
(`DEV EMAIL OTP for p***@example.com: 123456`). To send real mail, set in `.env`:

```bash
EMAIL_PROVIDER=smtp
EMAIL_FROM="Your Store <no-reply@yourdomain.com>"
SMTP_HOST=smtp.gmail.com        # or smtp.zoho.in, smtp-relay.brevo.com, email-smtp.<region>.amazonaws.com
SMTP_PORT=587
SMTP_SECURITY=starttls          # ssl for port 465
SMTP_USERNAME=you@yourdomain.com
SMTP_PASSWORD=app-password      # an app password / SMTP key, never your login password
BRAND_NAME="Your Store"
```

Staging/production refuse to start with `EMAIL_PROVIDER=console` or the placeholder `JWT_SECRET`.

## Run

Run from `backend/` with the project venv. A system-wide `uvicorn` (`/usr/bin/uvicorn`) has no
FastAPI installed, so its worker dies and port 8000 refuses connections.

```bash
cd backend
.venv/bin/alembic upgrade head                                   # once per new migration
.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
curl -s localhost:8000/api/v1/health    # 200 {"status":"ok",...} or 503 error envelope
```

Sample catalog for local development (safe to re-run; matches by slug and never touches stock):

```bash
.venv/bin/python -m app.seed
```

## Admins

Locally, the **first account created while no admin exists becomes admin** (sign in once on the
website or app). Other ways (the account must exist first):

```bash
.venv/bin/python -m app.admin list
.venv/bin/python -m app.admin grant you@example.com
.venv/bin/python -m app.admin revoke someone@example.com   # the last admin can't be revoked
```

Or set `ADMIN_EMAILS=["you@example.com"]` in `.env` (applied at the next sign-in). On staging and
production the first-user rule is off unless `ADMIN_BOOTSTRAP_FIRST_USER=true`. Admins manage
products, stock and orders at `/admin` on the website.

## Product photos

The admin panel doesn't upload photos yet; they are managed from the command line. Files go to
`media/products/` and are served by the API at `/media/…`.

```bash
.venv/bin/python -m app.media list a2-desi-cow-ghee
.venv/bin/python -m app.media add  a2-desi-cow-ghee ~/Pictures/ghee.jpg --alt "Jar of A2 ghee" --primary
.venv/bin/python -m app.media remove a2-desi-cow-ghee 1      # position from `list`
```

- JPEG, PNG or WebP only (checked by content), ≤ 10 MB, ≤ 8000 px. SVG uploads are refused.
- Good photos: square or 4:5, about 1600 px, plain light background.
- `--primary` puts the photo first (it becomes the card image); remove the sample illustration
  afterwards with `remove <slug> 1`.
- The sample illustrations (`sample-*.svg`) are drawn by `scripts/make_sample_media.py`.

Interactive docs: http://127.0.0.1:8000/api/v1/docs (not `/docs`, which is 404).
Spec: http://127.0.0.1:8000/api/v1/openapi.json

## Database migrations (Alembic)

```bash
alembic upgrade head                                     # apply all migrations
alembic downgrade -1                                     # roll back one
alembic revision --autogenerate -m "short description"   # then REVIEW the file by hand
alembic check                                            # fails if models and migrations differ
```

Migrations are append-only. Never edit a merged migration; add a new one.

## Test & lint

```bash
pytest          # unit tests + migration round-trip (needs `docker compose up -d`)
pytest -m "not db"   # unit tests only, no database needed
ruff check . && ruff format --check .
```

`tests/test_migrations.py` creates a throwaway `migration_test_*` database on the local
PostgreSQL. It runs `upgrade head`, `alembic check` and `downgrade base` there, then drops it,
so your dev database is never touched.

## OpenAPI snapshot (`backend/openapi.json`)

The committed snapshot is the API contract that the web and mobile clients are generated from.

```bash
python -m scripts.export_openapi          # regenerate after any route/schema change
python -m scripts.export_openapi --check  # CI: exits 1 if the snapshot is stale
```

Commit the regenerated `openapi.json` in the same change as the API edit.
