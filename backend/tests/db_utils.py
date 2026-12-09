"""Helpers for tests that need a real (throwaway) PostgreSQL database."""

import asyncio
import uuid
from collections.abc import AsyncIterator, Coroutine, Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

import asyncpg
import pytest
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from app.api.deps import get_session
from app.main import app
from tests.conftest import REAL_DATABASE_URL

BACKEND_DIR = Path(__file__).resolve().parents[1]


def plain_dsn(sqlalchemy_url: str) -> str:
    """postgresql+asyncpg://... -> postgresql://... for asyncpg.connect."""
    url = make_url(sqlalchemy_url).set(drivername="postgresql")
    return url.render_as_string(hide_password=False)


def run[T](coro: Coroutine[Any, Any, T]) -> T:
    return asyncio.run(coro)


async def fetch(dsn: str, sql: str, *args: object) -> list[asyncpg.Record]:
    conn = await asyncpg.connect(dsn)
    try:
        return await conn.fetch(sql, *args)
    finally:
        await conn.close()


async def execute(dsn: str, sql: str, *args: object) -> None:
    conn = await asyncpg.connect(dsn)
    try:
        await conn.execute(sql, *args)
    finally:
        await conn.close()


def alembic_config(sqlalchemy_url: str) -> Config:
    cfg = Config(str(BACKEND_DIR / "alembic.ini"))
    cfg.set_main_option("sqlalchemy.url", sqlalchemy_url.replace("%", "%%"))
    cfg.attributes["configure_logger"] = False
    return cfg


@contextmanager
def throwaway_database(prefix: str) -> Iterator[str]:
    """Create an empty database on the local server; yield its SQLAlchemy URL; drop it."""
    if not REAL_DATABASE_URL:
        pytest.skip("No DATABASE_URL configured; start docker compose and create .env")

    name = f"{prefix}_{uuid.uuid4().hex[:12]}"
    admin_dsn = plain_dsn(REAL_DATABASE_URL)
    url = make_url(REAL_DATABASE_URL).set(database=name).render_as_string(hide_password=False)
    run(execute(admin_dsn, f'CREATE DATABASE "{name}"'))
    try:
        yield url
    finally:
        run(execute(admin_dsn, f'DROP DATABASE IF EXISTS "{name}" WITH (FORCE)'))


@contextmanager
def api_client(sqlalchemy_url: str) -> Iterator[TestClient]:
    """TestClient whose DB session points at the given (throwaway) database."""
    # NullPool: each TestClient request runs in its own event loop, so never reuse connections.
    engine = create_async_engine(sqlalchemy_url, poolclass=NullPool)
    maker = async_sessionmaker(engine, expire_on_commit=False)

    async def session_override() -> AsyncIterator[AsyncSession]:
        async with maker() as session:
            yield session

    app.dependency_overrides[get_session] = session_override
    try:
        yield TestClient(app)
    finally:
        app.dependency_overrides.clear()
        run(engine.dispose())
