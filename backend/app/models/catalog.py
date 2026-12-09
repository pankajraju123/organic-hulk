import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import BigInteger, CheckConstraint, ForeignKey, String, Text, text, true
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import (
    Base,
    TimestampMixin,
    UUIDPrimaryKeyMixin,
    currency_check,
    currency_column,
    enum_check,
)
from app.models.enums import ProductStatus


class Product(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "products"
    __table_args__ = (
        enum_check("status", ProductStatus),
        CheckConstraint("gst_rate_bps BETWEEN 0 AND 10000", name="gst_rate_bps_range"),
        CheckConstraint("hsn_code ~ '^[0-9]{4,8}$'", name="hsn_code_format"),
    )

    slug: Mapped[str] = mapped_column(String(200), unique=True)
    title: Mapped[str] = mapped_column(String(300))
    description: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(
        String(20), default=ProductStatus.DRAFT, server_default=ProductStatus.DRAFT.value
    )
    hsn_code: Mapped[str | None] = mapped_column(String(8))
    gst_rate_bps: Mapped[int]  # GST rate in basis points: 1800 = 18%. Prices include GST.
    deleted_at: Mapped[datetime | None]

    variants: Mapped[list["ProductVariant"]] = relationship(back_populates="product", lazy="raise")


class ProductVariant(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "product_variants"
    __table_args__ = (
        CheckConstraint("price_amount >= 0", name="price_amount_non_negative"),
        currency_check(),
    )

    product_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("products.id", ondelete="RESTRICT"), index=True
    )
    sku: Mapped[str] = mapped_column(String(64), unique=True)
    name: Mapped[str] = mapped_column(String(200))
    options: Mapped[dict[str, Any]] = mapped_column(default=dict, server_default=text("'{}'"))
    price_amount: Mapped[int] = mapped_column(BigInteger)  # paise, GST-inclusive
    currency: Mapped[str] = currency_column()
    is_active: Mapped[bool] = mapped_column(default=True, server_default=true())
    deleted_at: Mapped[datetime | None]

    product: Mapped[Product] = relationship(back_populates="variants", lazy="raise")
