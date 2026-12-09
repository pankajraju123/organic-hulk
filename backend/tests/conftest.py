import os
from pathlib import Path

from dotenv import dotenv_values

# Real local PostgreSQL for DB tests (captured before the dummy override below).
# Priority: TEST_DATABASE_URL, DATABASE_URL env var, then the repo-root .env.
REAL_DATABASE_URL: str | None = (
    os.environ.get("TEST_DATABASE_URL")
    or os.environ.get("DATABASE_URL")
    or dotenv_values(Path(__file__).resolve().parents[2] / ".env").get("DATABASE_URL")
)

# Dummy values so Settings() validates. Unit tests never connect to these.
os.environ.setdefault("DATABASE_URL", "postgresql+asyncpg://test:test@127.0.0.1:5432/test")
os.environ.setdefault("REDIS_URL", "redis://127.0.0.1:6379/0")
os.environ.setdefault("ENVIRONMENT", "test")
os.environ.setdefault("JWT_SECRET", "test-secret-" + "x" * 40)

from collections.abc import Iterator  # noqa: E402

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.api.deps import get_engine, get_redis  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture
def client() -> Iterator[TestClient]:
    # No lifespan (no `with`), so no real connections; checks are monkeypatched per test.
    app.dependency_overrides[get_engine] = lambda: object()
    app.dependency_overrides[get_redis] = lambda: object()
    yield TestClient(app, raise_server_exceptions=False)
    app.dependency_overrides.clear()
