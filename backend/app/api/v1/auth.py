from typing import Annotated, Any

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_session
from app.config import Settings, get_settings
from app.models import User
from app.schemas.auth import (
    OtpRequest,
    OtpRequested,
    OtpVerify,
    RefreshRequest,
    SignInResponse,
    TokenPair,
    UserProfile,
)
from app.schemas.errors import ErrorResponse
from app.services import auth as auth_service
from app.services.sms import SmsSender, get_sms_sender

router = APIRouter(tags=["auth"])


def _err(description: str) -> dict[str, Any]:
    return {"model": ErrorResponse, "description": description}


def _profile(user: User) -> UserProfile:
    return UserProfile(id=user.id, phone=user.phone, full_name=user.full_name, email=user.email)


@router.post(
    "/auth/otp/request",
    status_code=status.HTTP_202_ACCEPTED,
    response_model=OtpRequested,
    summary="Send a 6-digit sign-in code by SMS (sign-up and sign-in are the same flow)",
    responses={
        422: _err("`validation_error` (e.g. not an Indian mobile number)."),
        429: _err("`otp_rate_limited`; see `Retry-After` and `details[0].meta`."),
        503: _err("`sms_unavailable`."),
    },
)
async def request_otp(
    body: OtpRequest,
    session: Annotated[AsyncSession, Depends(get_session)],
    settings: Annotated[Settings, Depends(get_settings)],
    sms: Annotated[SmsSender, Depends(get_sms_sender)],
) -> OtpRequested:
    await auth_service.request_otp(session, settings, sms, body.phone)
    return OtpRequested(
        expires_in_seconds=settings.otp_ttl_seconds,
        resend_after_seconds=settings.otp_resend_cooldown_seconds,
    )


@router.post(
    "/auth/otp/verify",
    response_model=SignInResponse,
    summary="Verify the code; creates the account on first sign-in",
    responses={
        400: _err("`otp_invalid` (with `attempts_remaining`) or `otp_expired`."),
        403: _err("`account_disabled`."),
        422: _err("`validation_error`."),
        429: _err("`otp_attempts_exceeded`."),
    },
)
async def verify_otp(
    body: OtpVerify,
    session: Annotated[AsyncSession, Depends(get_session)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> SignInResponse:
    result = await auth_service.verify_otp(session, settings, body.phone, body.code)
    t = result.tokens
    return SignInResponse(
        access_token=t.access_token,
        expires_in=t.access_expires_in,
        refresh_token=t.refresh_token,
        refresh_expires_in=t.refresh_expires_in,
        user=_profile(result.user),
        is_new_user=result.is_new_user,
    )


@router.post(
    "/auth/refresh",
    response_model=TokenPair,
    summary="Rotate the refresh token and get a new access token",
    responses={
        401: _err("`invalid_refresh_token`, `refresh_token_expired` or `refresh_token_reused`."),
        403: _err("`account_disabled`."),
        422: _err("`validation_error`."),
    },
)
async def refresh(
    body: RefreshRequest,
    session: Annotated[AsyncSession, Depends(get_session)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> TokenPair:
    t = await auth_service.refresh_tokens(session, settings, body.refresh_token)
    return TokenPair(
        access_token=t.access_token,
        expires_in=t.access_expires_in,
        refresh_token=t.refresh_token,
        refresh_expires_in=t.refresh_expires_in,
    )


@router.post(
    "/auth/logout",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    summary="Revoke this sign-in's refresh tokens (idempotent)",
    responses={422: _err("`validation_error`.")},
)
async def logout(
    body: RefreshRequest,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> Response:
    await auth_service.logout(session, body.refresh_token)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get(
    "/me",
    response_model=UserProfile,
    summary="The signed-in user's profile",
    responses={
        401: _err("`unauthenticated` or `token_expired`."),
        403: _err("`account_disabled`."),
    },
)
async def me(user: Annotated[User, Depends(get_current_user)]) -> UserProfile:
    return _profile(user)
