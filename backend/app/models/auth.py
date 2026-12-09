import uuid
from datetime import datetime

from sqlalchemy import CheckConstraint, ForeignKey, Index, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin
from app.models.user import PHONE_E164_INDIA


class OtpChallenge(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """One SMS code sent to a phone. Only the HMAC of the code is stored."""

    __tablename__ = "otp_challenges"
    __table_args__ = (
        CheckConstraint(f"phone ~ '{PHONE_E164_INDIA}'", name="phone_e164_india"),
        CheckConstraint("attempts >= 0", name="attempts_non_negative"),
        Index("ix_otp_challenges_phone_created_at", "phone", "created_at"),
    )

    phone: Mapped[str] = mapped_column(String(13))
    code_hash: Mapped[str] = mapped_column(String(64))
    expires_at: Mapped[datetime]
    attempts: Mapped[int] = mapped_column(default=0, server_default="0")
    consumed_at: Mapped[datetime | None]


class RefreshToken(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Opaque, rotated refresh tokens (sha256 stored). family_id links one sign-in's chain."""

    __tablename__ = "refresh_tokens"

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    family_id: Mapped[uuid.UUID] = mapped_column(index=True)
    token_hash: Mapped[str] = mapped_column(String(64), unique=True)
    expires_at: Mapped[datetime]
    revoked_at: Mapped[datetime | None]
    replaced_by_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("refresh_tokens.id", ondelete="SET NULL")
    )
