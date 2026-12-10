from typing import Annotated, Any

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_session
from app.config import Settings, get_settings
from app.models import User
from app.models.enums import OtpChannel
from app.schemas.auth import (
    EmailOtpRequest,
    EmailOtpVerify,
    OtpRequested,
    RefreshRequest,
    SignInResponse,
    TokenPair,
    UserProfile,
)
from app.schemas.errors import ErrorResponse
from app.services import auth as auth_service
from app.services.email import get_email_sender
from app.services.otp_delivery import OtpSender

router = APIRouter(tags=["auth"])


def _err(description: str) -> dict[str, Any]:
    return {"model": ErrorResponse, "description": description}


def _profile(user: User) -> UserProfile:
    return UserProfile(
        id=user.id,
        email=user.email,
        phone=user.phone,
        full_name=user.full_name,
        role=user.role,  # type: ignore[arg-type]  # DB CHECK limits the values
    )


def _sign_in_response(result: auth_service.SignIn) -> SignInResponse:
    t = result.tokens
    return SignInResponse(
        access_token=t.access_token,
        expires_in=t.access_expires_in,
        refresh_token=t.refresh_token,
        refresh_expires_in=t.refresh_expires_in,
        token_type="bearer",
        user=_profile(result.user),
        is_new_user=result.is_new_user,
    )


# Email OTP (live). SMS OTP will add /auth/otp/sms/request and /verify with the same shape.


@router.post(
    "/auth/otp/email/request",
    status_code=status.HTTP_202_ACCEPTED,
    response_model=OtpRequested,
    summary="Email a 6-digit sign-in code (sign-up and sign-in are the same flow)",
    responses={
        422: _err("`validation_error` (e.g. not an email address)."),
        429: _err("`otp_rate_limited`; see `Retry-After` and `details[0].meta`."),
        503: _err("`otp_delivery_failed`."),
    },
)
async def request_email_otp(
    body: EmailOtpRequest,
    session: Annotated[AsyncSession, Depends(get_session)],
    settings: Annotated[Settings, Depends(get_settings)],
    sender: Annotated[OtpSender, Depends(get_email_sender)],
) -> OtpRequested:
    await auth_service.request_otp(session, settings, sender, OtpChannel.EMAIL, body.email)
    return OtpRequested(
        expires_in_seconds=settings.otp_ttl_seconds,
        resend_after_seconds=settings.otp_resend_cooldown_seconds,
    )


@router.post(
    "/auth/otp/email/verify",
    response_model=SignInResponse,
    summary="Verify the emailed code; creates the account on first sign-in",
    responses={
        400: _err("`otp_invalid` (with `attempts_remaining`) or `otp_expired`."),
        403: _err("`account_disabled`."),
        422: _err("`validation_error`."),
        429: _err("`otp_attempts_exceeded`."),
    },
)
async def verify_email_otp(
    body: EmailOtpVerify,
    session: Annotated[AsyncSession, Depends(get_session)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> SignInResponse:
    result = await auth_service.verify_otp(
        session, settings, OtpChannel.EMAIL, body.email, body.code
    )
    return _sign_in_response(result)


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
        token_type="bearer",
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
