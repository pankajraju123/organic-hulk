import uuid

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
from app.models.enums import CartStatus


class Cart(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Guest carts have only cart_token; signed-in carts have user_id. No stock is reserved."""

    __tablename__ = "carts"
    __table_args__ = (
        enum_check("status", CartStatus),
        currency_check(),
        CheckConstraint("user_id IS NOT NULL OR cart_token IS NOT NULL", name="has_owner"),
        Index(
            "uq_carts_active_user_id",
            "user_id",
            unique=True,
            postgresql_where=text("status = 'active'"),
        ),
    )

    user_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"))
    cart_token: Mapped[str | None] = mapped_column(String(64), unique=True)
    status: Mapped[str] = mapped_column(
        String(20), default=CartStatus.ACTIVE, server_default=CartStatus.ACTIVE.value
    )
    currency: Mapped[str] = currency_column()

    items: Mapped[list["CartItem"]] = relationship(
        back_populates="cart", lazy="raise", cascade="all, delete-orphan"
    )


class CartItem(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "cart_items"
    __table_args__ = (
        UniqueConstraint("cart_id", "variant_id"),
        CheckConstraint("quantity > 0", name="quantity_positive"),
        CheckConstraint("quantity <= 10", name="quantity_within_limit"),  # setting max is <= 10
        CheckConstraint("added_price_amount >= 0", name="added_price_non_negative"),
    )

    cart_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("carts.id", ondelete="CASCADE"))
    variant_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("product_variants.id", ondelete="RESTRICT"), index=True
    )
    quantity: Mapped[int]
    # Unit price when first added; only used to flag "price changed". Totals use live prices.
    added_price_amount: Mapped[int] = mapped_column(BigInteger)

    cart: Mapped[Cart] = relationship(back_populates="items", lazy="raise")
