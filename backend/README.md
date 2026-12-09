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

## Run

```bash
uvicorn app.main:app --reload
curl -s localhost:8000/api/v1/health    # 200 {"status":"ok",...} or 503 error envelope
```

Interactive docs: http://localhost:8000/api/v1/docs

## Test & lint

```bash
pytest          # no running DB/Redis needed; includes the OpenAPI snapshot check
ruff check .
```

## OpenAPI snapshot (`backend/openapi.json`)

The committed snapshot is the API contract that the web and mobile clients are generated from.

```bash
python -m scripts.export_openapi          # regenerate after any route/schema change
python -m scripts.export_openapi --check  # CI: exits 1 if the snapshot is stale
```

Commit the regenerated `openapi.json` in the same change as the API edit.
