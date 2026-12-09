"""Dependency connectivity checks. No HTTP concerns here (SOT §5.4)."""

import asyncio
import logging
from collections.abc import Awaitable

from redis.asyncio import Redis
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

logger = logging.getLogger(__name__)


async def check_postgres(engine: AsyncEngine) -> None:
    async with engine.connect() as conn:
        await conn.execute(text("SELECT 1"))


async def check_redis(client: Redis) -> None:
    if not await client.ping():
        raise ConnectionError("Redis PING returned a falsy reply")


async def _guard(name: str, check: Awaitable[None], timeout_seconds: float) -> bool:
    try:
        async with asyncio.timeout(timeout_seconds):
            await check
        return True
    except Exception as exc:  # any failure means "unavailable"; details go to logs only
        logger.warning("Health check '%s' failed: %s: %s", name, type(exc).__name__, exc)
        return False


async def run_checks(engine: AsyncEngine, redis: Redis, timeout_seconds: float) -> dict[str, bool]:
    """Run all checks concurrently; returns {name: ok}."""
    postgres_ok, redis_ok = await asyncio.gather(
        _guard("postgres", check_postgres(engine), timeout_seconds),
        _guard("redis", check_redis(redis), timeout_seconds),
    )
    return {"postgres": postgres_ok, "redis": redis_ok}
