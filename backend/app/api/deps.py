"""Shared FastAPI dependencies. Overridable in tests via app.dependency_overrides."""

from collections.abc import AsyncIterator
from typing import Annotated

import jwt
from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession

from app.config import Settings, get_settings
from app.core.errors import AppError
from app.core.security import decode_access_token
from app.models import User
from app.models.enums import UserRole

# auto_error=False: we raise our own 401 envelope instead of FastAPI's default 403.
_bearer = HTTPBearer(auto_error=False, description="Access token from /auth/otp/verify.")


def get_engine(request: Request) -> AsyncEngine:
    return request.app.state.engine


def get_redis(request: Request) -> Redis:
    return request.app.state.redis


async def get_session(request: Request) -> AsyncIterator[AsyncSession]:
    async with request.app.state.sessionmaker() as session:
        yield session


async def get_current_user(
    session: Annotated[AsyncSession, Depends(get_session)],
    settings: Annotated[Settings, Depends(get_settings)],
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
) -> User:
    """Resolve the Bearer access token to an active user, or 401/403 in the SOT envelope."""
    if credentials is None:
        raise _unauthenticated("Missing bearer token.")
    try:
        user_id = decode_access_token(
            settings.jwt_secret.get_secret_value(), credentials.credentials
        )
    except jwt.ExpiredSignatureError as exc:
        raise _unauthenticated("Access token expired.", code="token_expired") from exc
    except jwt.InvalidTokenError as exc:
        raise _unauthenticated("Invalid access token.") from exc

    user = await session.get(User, user_id)
    if user is None:
        raise _unauthenticated("Invalid access token.")
    if not user.is_active:
        raise AppError(403, "account_disabled", "This account is disabled.")
    return user


async def require_admin(user: Annotated[User, Depends(get_current_user)]) -> User:
    """Admin-only routes: 401 without a valid token, 403 `admin_required` for customers."""
    if user.role != UserRole.ADMIN:
        raise AppError(403, "admin_required", "This area is for store admins only.")
    return user


def _unauthenticated(message: str, code: str = "unauthenticated") -> AppError:
    return AppError(401, code, message, headers={"WWW-Authenticate": "Bearer"})
