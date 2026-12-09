import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import BigInteger, CheckConstraint, ForeignKey, String, UniqueConstraint, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import (
    Base,
    TimestampMixin,
    UUIDPrimaryKeyMixin,
    currency_check,
    currency_column,
    enum_check,
)
from app.models.enums import OrderStatus

# Created by migration 0001: 'ORD-' || IST year || '-' || zero-padded (min 6) global sequence.
ORDER_NUMBER_DEFAULT = text("next_order_number()")


class Order(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Prices are GST-inclusive: total = subtotal + shipping; tax_amount is the GST included."""

    __tablename__ = "orders"
    __table_args__ = (
        enum_check("status", OrderStatus),
        currency_check(),
        UniqueConstraint("user_id", "idempotency_key"),
        CheckConstraint(
            "subtotal_amount >= 0 AND tax_amount >= 0 AND shipping_amount >= 0",
            name="amounts_non_negative",
        ),
        CheckConstraint("tax_amount <= subtotal_amount", name="tax_within_subtotal"),
        CheckConstraint("total_amount = subtotal_amount + shipping_amount", name="total_matches"),
    )

    number: Mapped[str] = mapped_column(
        String(32), unique=True, server_default=ORDER_NUMBER_DEFAULT
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"), index=True
    )
    status: Mapped[str] = mapped_column(
        String(30),
        default=OrderStatus.PENDING_PAYMENT,
        server_default=OrderStatus.PENDING_PAYMENT.value,
    )
    subtotal_amount: Mapped[int] = mapped_column(BigInteger)  # sum of GST-inclusive lines
    tax_amount: Mapped[int] = mapped_column(BigInteger)  # GST included in subtotal
    shipping_amount: Mapped[int] = mapped_column(BigInteger, default=0, server_default="0")
    total_amount: Mapped[int] = mapped_column(BigInteger)
    currency: Mapped[str] = currency_column()
    shipping_address: Mapped[dict[str, Any]]
    billing_address: Mapped[dict[str, Any] | None]
    idempotency_key: Mapped[str] = mapped_column(String(255))
    reservation_expires_at: Mapped[datetime | None]

    items: Mapped[list["OrderItem"]] = relationship(
        back_populates="order", lazy="raise", cascade="all, delete-orphan"
    )


class OrderItem(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Snapshot of what was bought; immutable after creation."""

    __tablename__ = "order_items"
    __table_args__ = (
        CheckConstraint("quantity > 0", name="quantity_positive"),
        CheckConstraint("unit_price_amount >= 0", name="unit_price_non_negative"),
        CheckConstraint(
            "line_total_amount = unit_price_amount * quantity", name="line_total_matches"
        ),
        CheckConstraint("gst_rate_bps BETWEEN 0 AND 10000", name="gst_rate_bps_range"),
        CheckConstraint("tax_amount BETWEEN 0 AND line_total_amount", name="tax_within_line"),
    )

    order_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("orders.id", ondelete="CASCADE"), index=True
    )
    variant_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("product_variants.id", ondelete="RESTRICT"), index=True
    )
    sku: Mapped[str] = mapped_column(String(64))
    title: Mapped[str] = mapped_column(String(500))  # product title + variant name
    unit_price_amount: Mapped[int] = mapped_column(BigInteger)  # paise, GST-inclusive
    quantity: Mapped[int]
    line_total_amount: Mapped[int] = mapped_column(BigInteger)
    gst_rate_bps: Mapped[int]
    tax_amount: Mapped[int] = mapped_column(BigInteger)  # GST included in line_total

    order: Mapped[Order] = relationship(back_populates="items", lazy="raise")
