import uuid
from typing import Any

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    ForeignKey,
    Index,
    String,
    UniqueConstraint,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import (
    Base,
    TimestampMixin,
    UUIDPrimaryKeyMixin,
    currency_check,
    currency_column,
    enum_check,
)
from app.models.enums import PaymentProvider, PaymentStatus


class Payment(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """One row per payment attempt.

    razorpay/simulated: status changes only via verified webhooks.
    cod: succeeded when cash is collected.
    """

    __tablename__ = "payments"
    __table_args__ = (
        enum_check("status", PaymentStatus),
        enum_check("provider", PaymentProvider),
        currency_check(),
        UniqueConstraint("provider", "provider_payment_id"),
        UniqueConstraint("provider", "provider_order_id"),
        CheckConstraint("amount > 0", name="amount_positive"),
        # At most one open attempt per order; settled attempts stay as history.
        Index(
            "uq_payments_open_order_id",
            "order_id",
            unique=True,
            postgresql_where=text("status IN ('requires_action', 'processing')"),
        ),
    )

    order_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("orders.id", ondelete="RESTRICT"), index=True
    )
    provider: Mapped[str] = mapped_column(String(32))
    provider_order_id: Mapped[str | None] = mapped_column(String(255))  # Razorpay order_…
    provider_payment_id: Mapped[str | None] = mapped_column(String(255))  # Razorpay pay_…
    status: Mapped[str] = mapped_column(
        String(30),
        default=PaymentStatus.PROCESSING,
        server_default=PaymentStatus.PROCESSING.value,
    )
    amount: Mapped[int] = mapped_column(BigInteger)  # paise; equals order total at creation
    currency: Mapped[str] = currency_column()
    raw_last_event: Mapped[dict[str, Any] | None]
