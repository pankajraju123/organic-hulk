import uuid
from typing import Any

from sqlalchemy import BigInteger, CheckConstraint, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import (
    Base,
    TimestampMixin,
    UUIDPrimaryKeyMixin,
    currency_check,
    currency_column,
    enum_check,
)
from app.models.enums import PaymentStatus


class Payment(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """One row per payment attempt. Status changes only via verified webhooks."""

    __tablename__ = "payments"
    __table_args__ = (
        enum_check("status", PaymentStatus),
        currency_check(),
        UniqueConstraint("provider", "provider_payment_id"),
        CheckConstraint("amount > 0", name="amount_positive"),
    )

    order_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("orders.id", ondelete="RESTRICT"), index=True
    )
    provider: Mapped[str] = mapped_column(String(32))
    provider_payment_id: Mapped[str | None] = mapped_column(String(255))
    status: Mapped[str] = mapped_column(
        String(30),
        default=PaymentStatus.PROCESSING,
        server_default=PaymentStatus.PROCESSING.value,
    )
    amount: Mapped[int] = mapped_column(BigInteger)  # paise; equals order total at creation
    currency: Mapped[str] = currency_column()
    raw_last_event: Mapped[dict[str, Any] | None]
