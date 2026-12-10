"""Admin catalog, stock and order operations (SOT §4 "Admin"). Callers are verified admins.

Products and variants are never hard-deleted (orders reference them): archive a product
(`status = archived`) or deactivate a variant (`is_active = false`) instead.
"""

import uuid
from dataclasses import dataclass
from typing import Any

from sqlalchemy import func, or_, select, tuple_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import AppError
from app.models import (
    Category,
    Inventory,
    Order,
    OrderItem,
    Payment,
    Product,
    ProductImage,
    ProductVariant,
    User,
)
from app.models.enums import CancellationReason, OrderStatus, PaymentMethod, PaymentStatus
from app.services import idempotency
from app.services import orders as orders_service
from app.services.catalog import decode_cursor, encode_cursor

# ── Products ─────────────────────────────────────────────────────────────────


@dataclass(frozen=True, slots=True)
class VariantStock:
    variant: ProductVariant
    on_hand: int
    reserved: int


@dataclass(frozen=True, slots=True)
class ProductBundle:
    product: Product
    category: Category | None
    images: list[ProductImage]
    variants: list[VariantStock]


@dataclass(frozen=True, slots=True)
class ProductRow:
    product: Product
    category: Category | None
    variant_count: int
    available: int
    min_price: int | None
    currency: str


def _not_found() -> AppError:
    return AppError(404, "product_not_found", "Product not found.")


async def _category_id(session: AsyncSession, slug: str | None) -> uuid.UUID | None:
    if slug is None:
        return None
    category_id = await session.scalar(select(Category.id).where(Category.slug == slug))
    if category_id is None:
        raise AppError(
            422,
            "category_not_found",
            "Unknown category.",
            [{"field": "category_slug", "issue": "not_found"}],
        )
    return category_id


def _conflict(exc: IntegrityError) -> AppError:
    text = str(exc.orig)
    if "uq_products_slug" in text:
        return AppError(
            409,
            "slug_taken",
            "Another product already uses this slug.",
            [{"field": "slug", "issue": "taken"}],
        )
    if "uq_product_variants_sku" in text:
        return AppError(
            409,
            "sku_taken",
            "Another variant already uses this SKU.",
            [{"field": "sku", "issue": "taken"}],
        )
    return AppError(
        422,
        "constraint_violation",
        "The values break a store rule.",
        [{"field": None, "issue": "constraint", "meta": {"detail": text[:200]}}],
    )


async def get_product(session: AsyncSession, product_id: uuid.UUID) -> ProductBundle:
    product = await session.scalar(
        select(Product)
        .where(Product.id == product_id, Product.deleted_at.is_(None))
        .execution_options(populate_existing=True)
    )
    if product is None:
        raise _not_found()
    category = await session.get(Category, product.category_id) if product.category_id else None
    images = list(
        await session.scalars(
            select(ProductImage)
            .where(ProductImage.product_id == product.id)
            .order_by(ProductImage.position)
        )
    )
    rows = await session.execute(
        select(
            ProductVariant,
            func.coalesce(Inventory.on_hand, 0),
            func.coalesce(Inventory.reserved, 0),
        )
        .outerjoin(Inventory, Inventory.variant_id == ProductVariant.id)
        .where(ProductVariant.product_id == product.id, ProductVariant.deleted_at.is_(None))
        .order_by(ProductVariant.price_amount, ProductVariant.sku)
        .execution_options(populate_existing=True)
    )
    variants = [VariantStock(v, on_hand, reserved) for v, on_hand, reserved in rows]
    return ProductBundle(product, category, images, variants)


async def list_products(
    session: AsyncSession,
    limit: int,
    cursor: str | None,
    q: str | None = None,
    status: str | None = None,
) -> tuple[list[ProductRow], str | None]:
    """All products (any status, not deleted), newest first. Raises InvalidCursorError."""
    available = func.greatest(
        func.coalesce(Inventory.on_hand, 0) - func.coalesce(Inventory.reserved, 0), 0
    )
    stats = (
        select(
            ProductVariant.product_id,
            func.count(ProductVariant.id).label("n"),
            func.coalesce(func.sum(available).filter(ProductVariant.is_active.is_(True)), 0).label(
                "available"
            ),
            func.min(ProductVariant.price_amount).label("min_price"),
            func.min(ProductVariant.currency).label("currency"),
        )
        .outerjoin(Inventory, Inventory.variant_id == ProductVariant.id)
        .where(ProductVariant.deleted_at.is_(None))
        .group_by(ProductVariant.product_id)
        .subquery()
    )
    query = (
        select(Product, Category, stats.c.n, stats.c.available, stats.c.min_price, stats.c.currency)
        .outerjoin(Category, Category.id == Product.category_id)
        .outerjoin(stats, stats.c.product_id == Product.id)
        .where(Product.deleted_at.is_(None))
    )
    if status:
        query = query.where(Product.status == status)
    if q:
        pattern = "%" + q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
        query = query.where(
            or_(Product.title.ilike(pattern, escape="\\"), Product.slug.ilike(pattern, escape="\\"))
        )
    if cursor:
        created_at, product_id = decode_cursor(cursor)
        query = query.where(tuple_(Product.created_at, Product.id) < tuple_(created_at, product_id))
    rows = (
        await session.execute(
            query.order_by(Product.created_at.desc(), Product.id.desc()).limit(limit + 1)
        )
    ).all()
    page, has_more = rows[:limit], len(rows) > limit
    out = [
        ProductRow(p, c, n or 0, int(avail or 0), min_price, currency or "INR")
        for p, c, n, avail, min_price, currency in page
    ]
    next_cursor = encode_cursor(page[-1][0].created_at, page[-1][0].id) if has_more else None
    return out, next_cursor


async def create_product(session: AsyncSession, fields: dict[str, Any]) -> ProductBundle:
    fields = dict(fields)
    category_id = await _category_id(session, fields.pop("category_slug", None))
    product = Product(category_id=category_id, **fields)
    session.add(product)
    try:
        await session.commit()
    except IntegrityError as exc:
        await session.rollback()
        raise _conflict(exc) from exc
    return await get_product(session, product.id)


async def update_product(
    session: AsyncSession, product_id: uuid.UUID, changes: dict[str, Any]
) -> ProductBundle:
    product = await session.scalar(
        select(Product).where(Product.id == product_id, Product.deleted_at.is_(None))
    )
    if product is None:
        raise _not_found()
    changes = dict(changes)
    if "category_slug" in changes:
        product.category_id = await _category_id(session, changes.pop("category_slug"))
    for name, value in changes.items():
        setattr(product, name, value)
    try:
        await session.commit()
    except IntegrityError as exc:
        await session.rollback()
        raise _conflict(exc) from exc
    return await get_product(session, product_id)


async def create_variant(
    session: AsyncSession, product_id: uuid.UUID, fields: dict[str, Any]
) -> ProductBundle:
    exists = await session.scalar(
        select(Product.id).where(Product.id == product_id, Product.deleted_at.is_(None))
    )
    if exists is None:
        raise _not_found()
    fields = dict(fields)
    on_hand = fields.pop("on_hand")
    variant = ProductVariant(product_id=product_id, **fields)
    session.add(variant)
    try:
        await session.flush()
        session.add(Inventory(variant_id=variant.id, on_hand=on_hand))
        await session.commit()
    except IntegrityError as exc:
        await session.rollback()
        raise _conflict(exc) from exc
    return await get_product(session, product_id)


async def _variant(session: AsyncSession, variant_id: uuid.UUID) -> ProductVariant:
    variant = await session.scalar(
        select(ProductVariant).where(
            ProductVariant.id == variant_id, ProductVariant.deleted_at.is_(None)
        )
    )
    if variant is None:
        raise AppError(404, "variant_not_found", "Variant not found.")
    return variant


async def update_variant(
    session: AsyncSession, variant_id: uuid.UUID, changes: dict[str, Any]
) -> ProductBundle:
    variant = await _variant(session, variant_id)
    for name, value in changes.items():
        setattr(variant, name, value)
    await session.commit()
    return await get_product(session, variant.product_id)


async def set_stock(session: AsyncSession, variant_id: uuid.UUID, on_hand: int) -> ProductBundle:
    """Set the units on hand. Never below what unpaid online orders hold (`reserved`)."""
    variant = await _variant(session, variant_id)
    inventory = await session.scalar(
        select(Inventory).where(Inventory.variant_id == variant_id).with_for_update()
    )
    if inventory is None:
        inventory = Inventory(variant_id=variant_id, on_hand=0, reserved=0)
        session.add(inventory)
    if on_hand < inventory.reserved:
        raise AppError(
            409,
            "stock_below_reserved",
            f"{inventory.reserved} units are held by unpaid orders; stock can't go below that.",
            [
                {
                    "field": "on_hand",
                    "issue": "below_reserved",
                    "meta": {"reserved": inventory.reserved},
                }
            ],
        )
    inventory.on_hand = on_hand
    await session.commit()
    return await get_product(session, variant.product_id)


# ── Orders ───────────────────────────────────────────────────────────────────


def allowed_actions(order: Order) -> list[str]:
    actions = []
    if order.status in (OrderStatus.PAID, OrderStatus.CONFIRMED):
        actions.append("fulfill")
    if order.status in orders_service.CANCELLABLE:
        actions.append("cancel")
    if order.status == OrderStatus.CONFIRMED and order.payment_method == PaymentMethod.COD:
        actions.append("delivery_failed")
    return actions


@dataclass(frozen=True, slots=True)
class OrderRow:
    order: Order
    customer_email: str | None
    item_count: int
    payment_status: str | None


async def list_orders(
    session: AsyncSession, limit: int, cursor: str | None, status: str | None = None
) -> tuple[list[OrderRow], str | None]:
    """All orders, newest first; optional status filter. Raises InvalidCursorError."""
    query = select(Order, User.email).join(User, User.id == Order.user_id)
    if status:
        query = query.where(Order.status == status)
    if cursor:
        created_at, order_id = decode_cursor(cursor)
        query = query.where(tuple_(Order.created_at, Order.id) < tuple_(created_at, order_id))
    rows = (
        await session.execute(
            query.order_by(Order.created_at.desc(), Order.id.desc()).limit(limit + 1)
        )
    ).all()
    page, has_more = rows[:limit], len(rows) > limit
    ids = [o.id for o, _ in page]
    counts: dict[uuid.UUID, int] = {}
    payments: dict[uuid.UUID, str] = {}
    if ids:
        count_rows = await session.execute(
            select(OrderItem.order_id, func.sum(OrderItem.quantity))
            .where(OrderItem.order_id.in_(ids))
            .group_by(OrderItem.order_id)
        )
        counts = {order_id: int(n) for order_id, n in count_rows}
        latest = await session.execute(
            select(Payment.order_id, Payment.status)
            .where(Payment.order_id.in_(ids))
            .order_by(Payment.order_id, Payment.created_at.desc(), Payment.id.desc())
            .distinct(Payment.order_id)
        )
        payments = {order_id: status for order_id, status in latest}
    out = [OrderRow(o, email, counts.get(o.id, 0), payments.get(o.id)) for o, email in page]
    next_cursor = encode_cursor(page[-1][0].created_at, page[-1][0].id) if has_more else None
    return out, next_cursor


async def get_order(
    session: AsyncSession, order_id: uuid.UUID
) -> tuple[Order, list[OrderItem], Payment | None, User]:
    order = await session.scalar(
        select(Order).where(Order.id == order_id).execution_options(populate_existing=True)
    )
    if order is None:
        raise orders_service.order_not_found()
    user = await session.get(User, order.user_id)
    assert user is not None
    return (
        order,
        await orders_service.order_items(session, order.id),
        await orders_service.latest_payment(session, order.id),
        user,
    )


async def order_action(
    session: AsyncSession,
    admin_id: uuid.UUID,
    order_id: uuid.UUID,
    action: str,
    idempotency_key: str,
    render: orders_service.Render,
) -> orders_service.PlacementResult:
    """fulfill / cancel / delivery_failed under the order row lock (SOT §3 state machine)."""
    stored = await idempotency.claim(
        session,
        admin_id,
        idempotency_key,
        "POST",
        f"/api/v1/admin/orders/{order_id}/actions",
        idempotency.request_hash({"action": action}),
    )
    if stored is not None:
        return orders_service.PlacementResult(stored.status_code, stored.body, replayed=True)
    if await session.scalar(select(Order.id).where(Order.id == order_id)) is None:
        raise orders_service.order_not_found()
    order = await orders_service.lock_order(session, order_id)
    allowed = allowed_actions(order)
    if action not in allowed:
        raise AppError(
            409,
            "order_action_not_allowed",
            f"Can't {action.replace('_', ' ')} an order that is {order.status.replace('_', ' ')}.",
            [
                {
                    "field": "action",
                    "issue": "not_allowed",
                    "meta": {"status": order.status, "allowed": allowed},
                }
            ],
        )
    if action == "fulfill":
        if order.payment_method == PaymentMethod.COD:
            cod = await session.scalar(
                select(Payment)
                .where(
                    Payment.order_id == order.id,
                    Payment.status.in_(orders_service.OPEN_PAYMENT_STATUSES),
                )
                .with_for_update()
            )
            if cod is not None:
                cod.status = PaymentStatus.SUCCEEDED.value  # cash collected on delivery
        order.status = OrderStatus.FULFILLED.value
    elif action == "cancel":
        await orders_service.cancel_locked_order(session, order, CancellationReason.SELLER)
    else:
        await orders_service.cancel_locked_order(session, order, CancellationReason.DELIVERY_FAILED)
    await session.flush()
    body = render(
        order,
        await orders_service.order_items(session, order.id),
        await orders_service.latest_payment(session, order.id),
    )
    await idempotency.complete(session, admin_id, idempotency_key, 200, body)
    await session.commit()
    return orders_service.PlacementResult(200, body, replayed=False)
