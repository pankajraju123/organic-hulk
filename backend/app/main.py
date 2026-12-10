import asyncio
import contextlib
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.api.v1 import api_router
from app.config import Settings, get_settings
from app.core.errors import register_exception_handlers
from app.core.request_id import request_id_middleware
from app.workers.expiry import sweep_forever


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    app.state.engine = create_async_engine(str(settings.database_url), pool_pre_ping=True)
    app.state.sessionmaker = async_sessionmaker(app.state.engine, expire_on_commit=False)
    app.state.redis = Redis.from_url(
        str(settings.redis_url), socket_connect_timeout=2, socket_timeout=2
    )
    sweeper = None
    if settings.order_expiry_sweep_seconds:
        sweeper = asyncio.create_task(
            sweep_forever(app.state.sessionmaker, settings.order_expiry_sweep_seconds)
        )
    try:
        yield
    finally:
        if sweeper is not None:
            sweeper.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await sweeper
        await app.state.redis.aclose()
        await app.state.engine.dispose()


MEDIA_DIR = Path(__file__).resolve().parents[1] / "media"  # product photos, served at /media

DEV_WEB_ORIGINS = ["http://localhost:3000", "http://127.0.0.1:3000"]


def cors_origins(settings: Settings) -> list[str]:
    if settings.cors_allow_origins:
        return settings.cors_allow_origins
    return DEV_WEB_ORIGINS if settings.environment in ("local", "test") else []


def create_app() -> FastAPI:
    app = FastAPI(
        title="Product Selling API",
        version="0.1.0",
        lifespan=lifespan,
        openapi_url="/api/v1/openapi.json",
        docs_url="/api/v1/docs",
        redoc_url=None,
    )
    app.middleware("http")(request_id_middleware)
    # The web app talks to the API server-side (BFF), so browsers rarely need this; it lets
    # local tools on :3000 call the API directly. No cookies cross origins (Bearer only).
    app.add_middleware(
        CORSMiddleware,
        allow_origins=cors_origins(get_settings()),
        allow_credentials=False,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
        allow_headers=["Authorization", "Content-Type", "Idempotency-Key", "X-Request-ID"],
        expose_headers=["X-Request-ID", "Idempotent-Replayed", "Retry-After"],
        max_age=600,
    )
    register_exception_handlers(app)
    app.include_router(api_router)
    app.mount("/media", StaticFiles(directory=MEDIA_DIR, check_dir=False), name="media")
    return app


app = create_app()
