import uuid
from datetime import datetime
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
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import (
    Base,
    TimestampMixin,
    UUIDPrimaryKeyMixin,
    currency_check,
    currency_column,
    enum_check,
)
from app.models.enums import CancellationReason, OrderStatus, PaymentMethod

# Created by migration 0001: 'ORD-' || IST year || '-' || zero-padded (min 6) global sequence.
ORDER_NUMBER_DEFAULT = text("next_order_number()")


class Order(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Prices are GST-inclusive: total = subtotal + shipping; tax_amount is the GST included.

    tax_amount = sum of line taxes + shipping_tax_amount, split into CGST+SGST (intra-state)
    or IGST (inter-state) by comparing place_of_supply_state_code with seller_state_code.
    """

    __tablename__ = "orders"
    __table_args__ = (
        enum_check("status", OrderStatus),
        enum_check("payment_method", PaymentMethod),
        currency_check(),
        UniqueConstraint("user_id", "idempotency_key"),
        CheckConstraint(
            "subtotal_amount >= 0 AND tax_amount >= 0 AND shipping_amount >= 0",
            name="amounts_non_negative",
        ),
        CheckConstraint("tax_amount <= subtotal_amount + shipping_amount", name="tax_within_total"),
        CheckConstraint(
            "shipping_tax_amount BETWEEN 0 AND shipping_amount", name="shipping_tax_within_shipping"
        ),
        CheckConstraint(
            "shipping_gst_rate_bps BETWEEN 0 AND 10000", name="shipping_gst_rate_bps_range"
        ),
        CheckConstraint(
            "cgst_amount >= 0 AND sgst_amount >= 0 AND igst_amount >= 0",
            name="gst_split_non_negative",
        ),
        CheckConstraint(
            "cgst_amount + sgst_amount + igst_amount = tax_amount", name="gst_split_matches"
        ),
        CheckConstraint(
            "(place_of_supply_state_code = seller_state_code AND igst_amount = 0)"
            " OR (place_of_supply_state_code <> seller_state_code"
            " AND cgst_amount = 0 AND sgst_amount = 0)",
            name="gst_split_matches_supply_type",
        ),
        CheckConstraint(
            "place_of_supply_state_code ~ '^[0-9]{2}$' AND seller_state_code ~ '^[0-9]{2}$'",
            name="gst_state_codes_format",
        ),
        CheckConstraint("total_amount = subtotal_amount + shipping_amount", name="total_matches"),
        enum_check("cancellation_reason", CancellationReason),
        CheckConstraint(
            "(cancelled_at IS NULL) = (cancellation_reason IS NULL)", name="cancellation_complete"
        ),
        CheckConstraint(
            "status <> 'cancelled' OR cancelled_at IS NOT NULL", name="cancelled_has_reason"
        ),
        # The expiry sweep scans only unpaid online orders.
        Index(
            "ix_orders_pending_payment_expiry",
            "reservation_expires_at",
            postgresql_where=text("status = 'pending_payment'"),
        ),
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
    payment_method: Mapped[str] = mapped_column(String(10))  # online (Razorpay) | cod
    subtotal_amount: Mapped[int] = mapped_column(BigInteger)  # sum of GST-inclusive lines
    shipping_amount: Mapped[int] = mapped_column(BigInteger, default=0, server_default="0")
    total_amount: Mapped[int] = mapped_column(BigInteger)
    tax_amount: Mapped[int] = mapped_column(BigInteger)  # all GST included in the total
    shipping_tax_amount: Mapped[int] = mapped_column(BigInteger, default=0, server_default="0")
    shipping_gst_rate_bps: Mapped[int] = mapped_column(default=0, server_default="0")
    cgst_amount: Mapped[int] = mapped_column(BigInteger, default=0, server_default="0")
    sgst_amount: Mapped[int] = mapped_column(BigInteger, default=0, server_default="0")
    igst_amount: Mapped[int] = mapped_column(BigInteger, default=0, server_default="0")
    seller_state_code: Mapped[str] = mapped_column(String(2))  # GST state code, snapshot
    place_of_supply_state_code: Mapped[str] = mapped_column(String(2))  # delivery state
    currency: Mapped[str] = currency_column()
    shipping_address: Mapped[dict[str, Any]]
    billing_address: Mapped[dict[str, Any] | None]
    idempotency_key: Mapped[str] = mapped_column(String(255))
    reservation_expires_at: Mapped[datetime | None]
    cancellation_reason: Mapped[str | None] = mapped_column(String(20))
    cancelled_at: Mapped[datetime | None]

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
        CheckConstraint(
            "cgst_amount >= 0 AND sgst_amount >= 0 AND igst_amount >= 0",
            name="gst_split_non_negative",
        ),
        CheckConstraint(
            "cgst_amount + sgst_amount + igst_amount = tax_amount", name="gst_split_matches"
        ),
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
    hsn_code: Mapped[str | None] = mapped_column(String(8))  # snapshot for the tax invoice
    gst_rate_bps: Mapped[int]  # effective rate after any price slab
    tax_amount: Mapped[int] = mapped_column(BigInteger)  # GST included in line_total
    cgst_amount: Mapped[int] = mapped_column(BigInteger, default=0, server_default="0")
    sgst_amount: Mapped[int] = mapped_column(BigInteger, default=0, server_default="0")
    igst_amount: Mapped[int] = mapped_column(BigInteger, default=0, server_default="0")

    order: Mapped[Order] = relationship(back_populates="items", lazy="raise")
