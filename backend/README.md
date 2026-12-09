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

```bash
uvicorn app.main:app --reload
curl -s localhost:8000/api/v1/health    # 200 {"status":"ok",...} or 503 error envelope
```

Interactive docs: http://localhost:8000/api/v1/docs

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
