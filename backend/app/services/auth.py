"""OTP sign-in (any channel: email now, SMS later) and refresh-token rotation (SOT §4 "Auth").

Channel-specific parts are only: which sender delivers the code, and which user column
(email / phone) the verified destination identifies.
"""

import logging
import math
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from sqlalchemy import func, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import Settings
from app.core.errors import AppError
from app.core.security import (
    create_access_token,
    generate_otp,
    generate_refresh_token,
    hash_otp,
    hash_refresh_token,
    mask_destination,
    otp_matches,
)
from app.db.ids import uuid7
from app.models import OtpChallenge, RefreshToken, User
from app.models.enums import OtpChannel
from app.services.otp_delivery import OtpDeliveryError, OtpSender
from app.services.roles import apply_sign_in_role

logger = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class IssuedTokens:
    access_token: str
    access_expires_in: int
    refresh_token: str
    refresh_expires_in: int


@dataclass(frozen=True, slots=True)
class SignIn:
    user: User
    tokens: IssuedTokens
    is_new_user: bool


def _now() -> datetime:
    return datetime.now(UTC)


# Request field that carries the destination, per channel (for error `details[].field`).
_FIELD = {OtpChannel.EMAIL: "email", OtpChannel.SMS: "phone"}


def _rate_limited(channel: OtpChannel, retry_after: float) -> AppError:
    seconds = max(1, math.ceil(retry_after))
    return AppError(
        429,
        "otp_rate_limited",
        "Too many code requests. Try again later.",
        [
            {
                "field": _FIELD[channel],
                "issue": "rate_limited",
                "meta": {"retry_after_seconds": seconds},
            }
        ],
        headers={"Retry-After": str(seconds)},
    )


def _for(channel: OtpChannel, destination: str) -> tuple[object, ...]:
    return (OtpChallenge.channel == channel.value, OtpChallenge.destination == destination)


async def request_otp(
    session: AsyncSession,
    settings: Settings,
    sender: OtpSender,
    channel: OtpChannel,
    destination: str,
) -> None:
    """Send a new code, enforcing per-destination cooldown and hourly cap.

    `destination` must already be normalised (lowercased email / +91 phone).
    The response never reveals whether the destination already has an account.
    """
    now = _now()
    window_start = now - timedelta(hours=1)
    recent = (
        await session.execute(
            select(
                func.count(), func.min(OtpChallenge.created_at), func.max(OtpChallenge.created_at)
            ).where(*_for(channel, destination), OtpChallenge.created_at > window_start)
        )
    ).one()
    count, oldest, latest = recent
    if latest is not None:
        since_last = (now - latest).total_seconds()
        if since_last < settings.otp_resend_cooldown_seconds:
            raise _rate_limited(channel, settings.otp_resend_cooldown_seconds - since_last)
    if count >= settings.otp_max_sends_per_hour:
        raise _rate_limited(channel, (oldest + timedelta(hours=1) - now).total_seconds())

    code = generate_otp()
    secret = settings.jwt_secret.get_secret_value()
    session.add(
        OtpChallenge(
            channel=channel.value,
            destination=destination,
            code_hash=hash_otp(secret, channel.value, destination, code),
            expires_at=now + timedelta(seconds=settings.otp_ttl_seconds),
            created_at=now,
        )
    )
    await session.commit()

    try:
        await sender.send_otp(destination, code)
    except (OtpDeliveryError, OSError) as exc:
        logger.error(
            "OTP delivery failed (%s to %s): %s",
            channel.value,
            mask_destination(channel.value, destination),
            exc,
        )
        raise AppError(
            503, "otp_delivery_failed", "Could not send the code. Try again shortly."
        ) from exc


async def verify_otp(
    session: AsyncSession, settings: Settings, channel: OtpChannel, destination: str, code: str
) -> SignIn:
    """Check the latest unused code; on success sign in (creating the user on first login)."""
    now = _now()
    challenge = await session.scalar(
        select(OtpChallenge)
        .where(*_for(channel, destination), OtpChallenge.consumed_at.is_(None))
        .order_by(OtpChallenge.created_at.desc())
        .limit(1)
        .with_for_update()
    )
    if challenge is None or challenge.expires_at <= now:
        raise AppError(400, "otp_expired", "The code has expired. Request a new one.")
    if challenge.attempts >= settings.otp_max_attempts:
        raise AppError(429, "otp_attempts_exceeded", "Too many wrong codes. Request a new one.")

    secret = settings.jwt_secret.get_secret_value()
    if not otp_matches(secret, channel.value, destination, code, challenge.code_hash):
        challenge.attempts += 1
        remaining = settings.otp_max_attempts - challenge.attempts
        await session.commit()
        raise AppError(
            400,
            "otp_invalid",
            "The code is incorrect.",
            [{"field": "code", "issue": "invalid", "meta": {"attempts_remaining": remaining}}],
        )

    challenge.consumed_at = now
    # The verified destination identifies the user: users.email or users.phone.
    if channel is OtpChannel.EMAIL:
        identity, verified_at = User.email, User.email_verified_at
    else:
        identity, verified_at = User.phone, User.phone_verified_at
    inserted_id = await session.scalar(
        insert(User)
        .values({User.id: uuid7(), identity: destination, verified_at: now})
        .on_conflict_do_nothing(index_elements=[identity])
        .returning(User.id)
    )
    user = await session.scalar(select(User).where(identity == destination))
    if user is None:  # pragma: no cover - the upsert above guarantees a row
        raise AppError(500, "internal_error", "An unexpected error occurred.")
    if not user.is_active:
        await session.commit()  # keep the code consumed
        raise AppError(403, "account_disabled", "This account is disabled.")
    if channel is OtpChannel.EMAIL and user.email_verified_at is None:
        user.email_verified_at = now
    elif channel is OtpChannel.SMS and user.phone_verified_at is None:
        user.phone_verified_at = now

    await apply_sign_in_role(session, settings, user, created=inserted_id is not None)
    tokens = await _issue_tokens(session, settings, user.id, family_id=uuid7(), now=now)
    await session.commit()
    return SignIn(user=user, tokens=tokens, is_new_user=inserted_id is not None)


async def _issue_tokens(
    session: AsyncSession,
    settings: Settings,
    user_id: uuid.UUID,
    *,
    family_id: uuid.UUID,
    now: datetime,
    replaces: RefreshToken | None = None,
) -> IssuedTokens:
    refresh = generate_refresh_token()
    refresh_ttl = timedelta(days=settings.refresh_token_ttl_days)
    row = RefreshToken(
        id=uuid7(),
        user_id=user_id,
        family_id=family_id,
        token_hash=hash_refresh_token(refresh),
        expires_at=now + refresh_ttl,
    )
    session.add(row)
    if replaces is not None:
        await session.flush()  # INSERT the new row before the old one references it (FK)
        replaces.revoked_at = now
        replaces.replaced_by_id = row.id
    access = create_access_token(
        settings.jwt_secret.get_secret_value(), user_id, settings.access_token_ttl_seconds
    )
    return IssuedTokens(
        access_token=access,
        access_expires_in=settings.access_token_ttl_seconds,
        refresh_token=refresh,
        refresh_expires_in=int(refresh_ttl.total_seconds()),
    )


async def _revoke_family(session: AsyncSession, family_id: uuid.UUID, now: datetime) -> None:
    await session.execute(
        update(RefreshToken)
        .where(RefreshToken.family_id == family_id, RefreshToken.revoked_at.is_(None))
        .values(revoked_at=now)
    )


async def refresh_tokens(session: AsyncSession, settings: Settings, token: str) -> IssuedTokens:
    """Rotate: the presented token is revoked and replaced. Reusing a revoked token is treated
    as theft and revokes the whole family (every device session from that sign-in)."""
    now = _now()
    row = await session.scalar(
        select(RefreshToken)
        .where(RefreshToken.token_hash == hash_refresh_token(token))
        .with_for_update()
    )
    if row is None:
        raise AppError(401, "invalid_refresh_token", "Sign in again.")
    if row.revoked_at is not None:
        await _revoke_family(session, row.family_id, now)
        await session.commit()
        logger.warning("Refresh token reuse detected (family %s)", row.family_id)
        raise AppError(401, "refresh_token_reused", "Sign in again.")
    if row.expires_at <= now:
        raise AppError(401, "refresh_token_expired", "Sign in again.")

    user = await session.get(User, row.user_id)
    if user is None or not user.is_active:
        await _revoke_family(session, row.family_id, now)
        await session.commit()
        raise AppError(403, "account_disabled", "This account is disabled.")

    tokens = await _issue_tokens(
        session, settings, user.id, family_id=row.family_id, now=now, replaces=row
    )
    await session.commit()
    return tokens


async def logout(session: AsyncSession, token: str) -> None:
    """Revoke the token's whole family. Unknown tokens are ignored (idempotent)."""
    family_id = await session.scalar(
        select(RefreshToken.family_id).where(RefreshToken.token_hash == hash_refresh_token(token))
    )
    if family_id is not None:
        await _revoke_family(session, family_id, _now())
        await session.commit()
