import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin, enum_check
from app.models.enums import IdempotencyStatus


class IdempotencyKey(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Stored Idempotency-Key requests (SOT §4), scoped per user, kept 24h."""

    __tablename__ = "idempotency_keys"
    __table_args__ = (
        UniqueConstraint("user_id", "key"),
        enum_check("status", IdempotencyStatus),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    key: Mapped[str] = mapped_column(String(255))
    request_method: Mapped[str] = mapped_column(String(10))
    request_path: Mapped[str] = mapped_column(String(500))
    request_hash: Mapped[str] = mapped_column(String(64))  # sha256 hex of the request body
    status: Mapped[str] = mapped_column(
        String(20),
        default=IdempotencyStatus.IN_PROGRESS,
        server_default=IdempotencyStatus.IN_PROGRESS.value,
    )
    response_status: Mapped[int | None]
    response_body: Mapped[dict[str, Any] | None]
    expires_at: Mapped[datetime] = mapped_column(index=True)
