"""Signed-in user's cart (SOT §3 carts, §4 "Cart"). No stock is reserved here.

Prices are always live from the catalog; `added_price_amount` only drives the
"price changed" flag. Totals include only lines whose status is "ok".
"""

import uuid
from dataclasses import dataclass
from typing import Literal

from sqlalchemy import and_, delete, func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import Settings
from app.core.errors import AppError
from app.db.ids import uuid7
from app.models import Cart, CartItem, Inventory, Product, ProductImage, ProductVariant
from app.models.enums import CartStatus
from app.services.catalog import AVAILABLE_QUANTITY, VISIBLE_PRODUCT
from app.services.gst import (
    delivery_charge,
    effective_gst_rate_bps,
    included_gst,
    shipping_gst_rate_bps,
)

LineStatus = Literal["ok", "insufficient_stock", "out_of_stock", "unavailable"]

_SELLABLE = and_(
    ProductVariant.is_active.is_(True), ProductVariant.deleted_at.is_(None), VISIBLE_PRODUCT
)


@dataclass(frozen=True, slots=True)
class CartLine:
    variant_id: uuid.UUID
    product_id: uuid.UUID
    product_slug: str
    product_title: str
    variant_name: str
    sku: str
    options: dict[str, object]
    quantity: int
    unit_price_amount: int
    added_price_amount: int
    hsn_code: str | None
    gst_rate_bps: int
    line_total_amount: int
    gst_included_amount: int
    available_quantity: int
    max_quantity: int
    status: LineStatus
    image: ProductImage | None = None


@dataclass(frozen=True, slots=True)
class CartView:
    lines: list[CartLine]
    currency: str
    subtotal_amount: int
    delivery_amount: int
    total_amount: int
    gst_included_amount: int
    amount_to_free_delivery: int
    can_checkout: bool


async def _active_cart_id(session: AsyncSession, user_id: uuid.UUID) -> uuid.UUID | None:
    return await session.scalar(
        select(Cart.id).where(Cart.user_id == user_id, Cart.status == CartStatus.ACTIVE.value)
    )


async def _get_or_create_cart_id(session: AsyncSession, user_id: uuid.UUID) -> uuid.UUID:
    await session.execute(
        insert(Cart)
        .values(id=uuid7(), user_id=user_id)
        .on_conflict_do_nothing(
            index_elements=[Cart.user_id], index_where=Cart.status == CartStatus.ACTIVE.value
        )
    )
    cart_id = await _active_cart_id(session, user_id)
    assert cart_id is not None  # the partial unique index guarantees exactly one
    return cart_id


def _line_status(sellable: bool, quantity: int, available: int) -> LineStatus:
    if not sellable:
        return "unavailable"
    if available <= 0:
        return "out_of_stock"
    if quantity > available:
        return "insufficient_stock"
    return "ok"


async def get_cart(session: AsyncSession, settings: Settings, user_id: uuid.UUID) -> CartView:
    cart_id = await _active_cart_id(session, user_id)
    rows = []
    if cart_id is not None:
        rows = (
            await session.execute(
                select(
                    CartItem,
                    ProductVariant,
                    Product,
                    AVAILABLE_QUANTITY.label("available"),
                    _SELLABLE.label("sellable"),
                )
                .join(ProductVariant, ProductVariant.id == CartItem.variant_id)
                .join(Product, Product.id == ProductVariant.product_id)
                .outerjoin(Inventory, Inventory.variant_id == ProductVariant.id)
                .where(CartItem.cart_id == cart_id)
                .order_by(CartItem.created_at, CartItem.id)
            )
        ).all()

    product_ids = {product.id for _, _, product, _, _ in rows}
    images = {
        img.product_id: img
        for img in (
            await session.scalars(
                select(ProductImage)
                .where(ProductImage.product_id.in_(product_ids))
                .order_by(ProductImage.product_id, ProductImage.position)
                .distinct(ProductImage.product_id)
            )
            if product_ids
            else []
        )
    }

    lines: list[CartLine] = []
    for item, variant, product, available, sellable in rows:
        rate = effective_gst_rate_bps(
            variant.price_amount,
            product.gst_rate_bps,
            product.gst_slab_threshold_amount,
            product.gst_rate_above_slab_bps,
        )
        line_total = variant.price_amount * item.quantity
        lines.append(
            CartLine(
                variant_id=variant.id,
                product_id=product.id,
                product_slug=product.slug,
                product_title=product.title,
                variant_name=variant.name,
                sku=variant.sku,
                options=variant.options,
                quantity=item.quantity,
                unit_price_amount=variant.price_amount,
                added_price_amount=item.added_price_amount,
                hsn_code=product.hsn_code,
                gst_rate_bps=rate,
                line_total_amount=line_total,
                gst_included_amount=included_gst(line_total, rate),
                available_quantity=available,
                max_quantity=min(settings.max_quantity_per_item, available) if sellable else 0,
                status=_line_status(bool(sellable), item.quantity, available),
                image=images.get(product.id),
            )
        )

    ok = [line for line in lines if line.status == "ok"]
    subtotal = sum(line.line_total_amount for line in ok)
    threshold = settings.free_delivery_threshold_amount
    delivery = delivery_charge(subtotal, threshold, settings.delivery_charge_amount) if ok else 0
    shipping_rate = shipping_gst_rate_bps([(ln.line_total_amount, ln.gst_rate_bps) for ln in ok])
    gst = sum(line.gst_included_amount for line in ok) + included_gst(delivery, shipping_rate)
    return CartView(
        lines=lines,
        currency=settings.default_currency,
        subtotal_amount=subtotal,
        delivery_amount=delivery,
        total_amount=subtotal + delivery,
        gst_included_amount=gst,
        amount_to_free_delivery=max(threshold - subtotal, 0),
        can_checkout=bool(lines) and len(ok) == len(lines),
    )


async def set_item_quantity(
    session: AsyncSession,
    settings: Settings,
    user_id: uuid.UUID,
    variant_id: uuid.UUID,
    quantity: int,
) -> None:
    """Set (not add) the quantity of a sellable variant. Idempotent; safe to retry."""
    limit = settings.max_quantity_per_item
    if quantity > limit:
        raise AppError(
            422,
            "quantity_limit_exceeded",
            f"You can buy at most {limit} of each item.",
            [{"field": "quantity", "issue": "too_large", "meta": {"max_quantity": limit}}],
        )

    found = (
        await session.execute(
            select(ProductVariant.price_amount, AVAILABLE_QUANTITY.label("available"))
            .join(Product, Product.id == ProductVariant.product_id)
            .outerjoin(Inventory, Inventory.variant_id == ProductVariant.id)
            .where(ProductVariant.id == variant_id, _SELLABLE)
        )
    ).one_or_none()
    if found is None:
        raise AppError(404, "variant_not_found", "This item is not available.")
    price, available = found
    if quantity > available:
        raise AppError(
            409,
            "insufficient_stock",
            f"Only {available} left in stock." if available else "Out of stock.",
            [
                {
                    "field": "quantity",
                    "issue": "exceeds_available",
                    "meta": {"available": available},
                }
            ],
        )

    cart_id = await _get_or_create_cart_id(session, user_id)
    stmt = insert(CartItem).values(
        id=uuid7(),
        cart_id=cart_id,
        variant_id=variant_id,
        quantity=quantity,
        added_price_amount=price,
    )
    await session.execute(
        stmt.on_conflict_do_update(
            index_elements=[CartItem.cart_id, CartItem.variant_id],
            set_={"quantity": stmt.excluded.quantity, "updated_at": func.now()},
        )
    )
    await session.commit()


async def remove_item(session: AsyncSession, user_id: uuid.UUID, variant_id: uuid.UUID) -> None:
    """Remove a line. Removing something not in the cart is a no-op (idempotent)."""
    cart_id = await _active_cart_id(session, user_id)
    if cart_id is not None:
        await session.execute(
            delete(CartItem).where(CartItem.cart_id == cart_id, CartItem.variant_id == variant_id)
        )
        await session.commit()
