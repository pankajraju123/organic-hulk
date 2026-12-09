from typing import Annotated

from fastapi import APIRouter, Depends
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncEngine

from app.api.deps import get_engine, get_redis
from app.config import Settings, get_settings
from app.core.errors import AppError
from app.schemas.errors import ErrorResponse
from app.schemas.health import HealthChecks, HealthResponse
from app.services.health import run_checks

router = APIRouter(tags=["health"])


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Check API, PostgreSQL and Redis connectivity",
    responses={
        503: {
            "model": ErrorResponse,
            "description": "A dependency is unreachable. `code`: `service_unavailable`; "
            "`details[].field` names the failing dependency.",
        }
    },
)
async def health(
    engine: Annotated[AsyncEngine, Depends(get_engine)],
    redis: Annotated[Redis, Depends(get_redis)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> HealthResponse:
    results = await run_checks(engine, redis, settings.health_check_timeout_seconds)
    failed = [name for name, ok in results.items() if not ok]
    if failed:
        raise AppError(
            503,
            "service_unavailable",
            "One or more dependencies are unavailable.",
            [{"field": name, "issue": "unreachable"} for name in failed],
        )
    return HealthResponse(status="ok", checks=HealthChecks(postgres="ok", redis="ok"))
