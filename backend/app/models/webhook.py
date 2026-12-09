from datetime import datetime
from typing import Any

from sqlalchemy import CheckConstraint, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin, enum_check
from app.models.enums import WebhookEventStatus


class WebhookEvent(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Inbound provider events; (provider, provider_event_id) dedupes retries."""

    __tablename__ = "webhook_events"
    __table_args__ = (
        enum_check("status", WebhookEventStatus),
        UniqueConstraint("provider", "provider_event_id"),
        CheckConstraint("attempts >= 0", name="attempts_non_negative"),
    )

    provider: Mapped[str] = mapped_column(String(32))
    provider_event_id: Mapped[str] = mapped_column(String(255))
    event_type: Mapped[str] = mapped_column(String(100))
    payload: Mapped[dict[str, Any]]  # raw body, stored before processing
    signature_verified: Mapped[bool]
    status: Mapped[str] = mapped_column(
        String(20),
        default=WebhookEventStatus.RECEIVED,
        server_default=WebhookEventStatus.RECEIVED.value,
    )
    attempts: Mapped[int] = mapped_column(default=0, server_default="0")
    processed_at: Mapped[datetime | None]
    last_error: Mapped[str | None] = mapped_column(Text)
