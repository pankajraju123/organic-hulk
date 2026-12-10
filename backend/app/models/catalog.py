import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    ForeignKey,
    String,
    Text,
    UniqueConstraint,
    text,
    true,
)
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import (
    Base,
    TimestampMixin,
    UUIDPrimaryKeyMixin,
    currency_check,
    currency_column,
    enum_check,
)
from app.models.enums import ProductBadge, ProductStatus

SLUG_CHECK = "slug ~ '^[a-z0-9]+(-[a-z0-9]+)*$'"
_BADGES = ", ".join(f"'{b}'" for b in ProductBadge)


class Category(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Single-level storefront category (e.g. Grains & Rice). Products may have none."""

    __tablename__ = "categories"
    __table_args__ = (
        CheckConstraint(SLUG_CHECK, name="slug_format"),
        CheckConstraint("btrim(name) <> ''", name="name_not_blank"),
        CheckConstraint("position >= 0", name="position_non_negative"),
    )

    slug: Mapped[str] = mapped_column(String(80), unique=True)
    name: Mapped[str] = mapped_column(String(80))
    description: Mapped[str | None] = mapped_column(String(300))
    position: Mapped[int] = mapped_column(default=0, server_default="0")  # display order
    is_active: Mapped[bool] = mapped_column(default=True, server_default=true())


class Product(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "products"
    __table_args__ = (
        enum_check("status", ProductStatus),
        CheckConstraint("gst_rate_bps BETWEEN 0 AND 10000", name="gst_rate_bps_range"),
        CheckConstraint("hsn_code ~ '^[0-9]{4,8}$'", name="hsn_code_format"),
        CheckConstraint(
            "gst_rate_above_slab_bps BETWEEN 0 AND 10000", name="gst_rate_above_slab_bps_range"
        ),
        CheckConstraint("gst_slab_threshold_amount > 0", name="gst_slab_threshold_positive"),
        CheckConstraint(
            "(gst_slab_threshold_amount IS NULL) = (gst_rate_above_slab_bps IS NULL)",
            name="gst_slab_both_or_neither",
        ),
        CheckConstraint(f"badges <@ ARRAY[{_BADGES}]::varchar[]", name="badges_allowed"),
        CheckConstraint("cardinality(tags) <= 12", name="tags_max_12"),
        CheckConstraint("jsonb_typeof(specs) = 'array'", name="specs_is_array"),
        CheckConstraint("btrim(unit_label) <> ''", name="unit_label_not_blank"),
        CheckConstraint("featured_rank >= 0", name="featured_rank_non_negative"),
    )

    slug: Mapped[str] = mapped_column(String(200), unique=True)
    title: Mapped[str] = mapped_column(String(300))
    description: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(
        String(20), default=ProductStatus.DRAFT, server_default=ProductStatus.DRAFT.value
    )
    hsn_code: Mapped[str | None] = mapped_column(String(8))
    gst_rate_bps: Mapped[int]  # GST rate in basis points: 1800 = 18%. Prices include GST.
    # Optional price-based slab (e.g. apparel: 5% up to ₹2,500/piece taxable value, else 18%).
    # Unit taxable value (at gst_rate_bps) above the threshold -> gst_rate_above_slab_bps.
    gst_slab_threshold_amount: Mapped[int | None] = mapped_column(BigInteger)  # paise, per unit
    gst_rate_above_slab_bps: Mapped[int | None]
    deleted_at: Mapped[datetime | None]

    # Storefront merchandising (SOT §3 products). All optional / defaulted.
    category_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("categories.id", ondelete="RESTRICT"), index=True
    )
    short_note: Mapped[str | None] = mapped_column(String(160))  # one line under the title
    unit_label: Mapped[str] = mapped_column(  # price suffix: "₹189 / pack"
        String(20), default="pack", server_default="pack"
    )
    badges: Mapped[list[str]] = mapped_column(
        ARRAY(String(20)), default=list, server_default=text("'{}'")
    )
    tags: Mapped[list[str]] = mapped_column(  # e.g. "Unpolished", "Gluten-free"
        ARRAY(String(40)), default=list, server_default=text("'{}'")
    )
    specs: Mapped[list[dict[str, str]]] = mapped_column(  # [{"label", "value"}] spec table rows
        JSONB, default=list, server_default=text("'[]'")
    )
    featured_rank: Mapped[int] = mapped_column(default=0, server_default="0")  # higher first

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


class ProductImage(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Product photos, in display order. `url` is https://… or an API-served /media/… path;
    width/height let clients reserve space (no layout shift)."""

    __tablename__ = "product_images"
    __table_args__ = (
        UniqueConstraint("product_id", "position"),
        CheckConstraint("url ~ '^(https://|/media/)'", name="url_format"),
        CheckConstraint("width > 0 AND height > 0", name="dimensions_positive"),
        CheckConstraint("position >= 0", name="position_non_negative"),
    )

    product_id: Mapped[uuid.UUID] = mapped_column(  # indexed via the unique constraint
        ForeignKey("products.id", ondelete="CASCADE")
    )
    url: Mapped[str] = mapped_column(String(500))
    alt: Mapped[str] = mapped_column(String(200))
    width: Mapped[int]
    height: Mapped[int]
    position: Mapped[int] = mapped_column(default=0, server_default="0")
