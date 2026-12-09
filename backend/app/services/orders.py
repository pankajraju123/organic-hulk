"""Order placement from the signed-in user's cart (SOT §3 orders, §4 "Orders").

One transaction: claim the Idempotency-Key, lock the cart and the inventory rows (in
variant_id order, so concurrent checkouts can't deadlock), re-price the cart from live
data, validate it, then write the order, its line snapshots and the stock change.
No external calls happen here; the online payment is started separately
(`app/services/payments.py`).

Also: the order state transitions that move stock (SOT §3 inventory + state machine):
customer cancel, unpaid expiry, and the helpers the payment webhook uses.
"""

import uuid
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Any

from sqlalchemy import func, select, tuple_, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import aliased

from app.config import Settings
from app.core.errors import AppError
from app.core.india import GST_STATES
from app.db.ids import uuid7
from app.models import Cart, CartItem, Inventory, Order, OrderItem, Payment
from app.models.enums import (
    CancellationReason,
    CartStatus,
    OrderStatus,
    PaymentMethod,
    PaymentProvider,
    PaymentStatus,
)
from app.services import cart as cart_service
from app.services import idempotency
from app.services.addresses import get_address
from app.services.catalog import decode_cursor, encode_cursor
from app.services.gst import included_gst, shipping_gst_rate_bps, split_gst

ORDERS_PATH = "/api/v1/orders"


@dataclass(frozen=True, slots=True)
class PlaceOrderInput:
    address_id: uuid.UUID
    payment_method: str
    expected_total_amount: int
    expected_currency: str


@dataclass(frozen=True, slots=True)
class PlacementResult:
    status_code: int
    body: dict[str, Any]
    replayed: bool


Render = Callable[[Order, list[OrderItem], Payment | None], dict[str, Any]]

OPEN_PAYMENT_STATUSES = (PaymentStatus.REQUIRES_ACTION.value, PaymentStatus.PROCESSING.value)


def _issue(index: int, line: cart_service.CartLine, issue: str, max_qty: int) -> dict[str, Any]:
    return {
        "field": f"items[{index}]",
        "issue": issue,
        "meta": {
            "variant_id": str(line.variant_id),
            "quantity": line.quantity,
            "available": line.available_quantity,
            "max_quantity": max_qty,
        },
    }


def _validate_lines(view: cart_service.CartView, max_qty: int) -> None:
    if not view.lines:
        raise AppError(409, "cart_empty", "Your cart is empty.")
    issues = []
    for index, line in enumerate(view.lines):
        if line.status != "ok":
            issues.append(_issue(index, line, line.status, max_qty))
        elif line.quantity > max_qty:
            issues.append(_issue(index, line, "quantity_limit_exceeded", max_qty))
    if issues:
        raise AppError(
            409,
            "cart_not_ready",
            "Some items in your cart need attention before you can place the order.",
            issues,
        )


def _check_expected_total(view: cart_service.CartView, data: PlaceOrderInput) -> None:
    if data.expected_currency != view.currency:
        raise AppError(
            422,
            "validation_error",
            "Request validation failed.",
            [
                {
                    "field": "expected_total.currency",
                    "issue": "currency_mismatch",
                    "meta": {"expected": view.currency},
                }
            ],
        )
    if data.expected_total_amount == view.total_amount:
        return
    details: list[dict[str, Any]] = [
        {
            "field": f"items[{i}].unit_price",
            "issue": "price_changed",
            "meta": {
                "variant_id": str(ln.variant_id),
                "previous_amount": ln.added_price_amount,
                "amount": ln.unit_price_amount,
            },
        }
        for i, ln in enumerate(view.lines)
        if ln.unit_price_amount != ln.added_price_amount
    ]
    details.append(
        {
            "field": "expected_total",
            "issue": "total_changed",
            "meta": {"expected_amount": data.expected_total_amount, "amount": view.total_amount},
        }
    )
    raise AppError(
        409, "price_changed", "Prices have changed. Please review your cart and try again.", details
    )


async def _lock_cart(session: AsyncSession, user_id: uuid.UUID) -> uuid.UUID | None:
    cart_id = await session.scalar(
        select(Cart.id)
        .where(Cart.user_id == user_id, Cart.status == CartStatus.ACTIVE.value)
        .with_for_update()
    )
    if cart_id is not None:
        variant_ids = select(CartItem.variant_id).where(CartItem.cart_id == cart_id)
        await session.execute(
            select(Inventory.id)
            .where(Inventory.variant_id.in_(variant_ids))
            .order_by(Inventory.variant_id)
            .with_for_update()
        )
    return cart_id


async def place_order(
    session: AsyncSession,
    settings: Settings,
    user_id: uuid.UUID,
    idempotency_key: str,
    request_body: dict[str, Any],
    data: PlaceOrderInput,
    render: Render,
) -> PlacementResult:
    seller_state = settings.seller_state_code
    if seller_state is None:  # SOT §3 GST: never place an order without the seller state
        raise AppError(503, "checkout_unavailable", "Checkout is not available right now.")

    stored = await idempotency.claim(
        session,
        user_id,
        idempotency_key,
        "POST",
        ORDERS_PATH,
        idempotency.request_hash(request_body),
    )
    if stored is not None:
        return PlacementResult(stored.status_code, stored.body, replayed=True)

    used = await session.scalar(
        select(Order.id).where(Order.user_id == user_id, Order.idempotency_key == idempotency_key)
    )
    if used is not None:  # its stored response was cleaned up after 24h
        raise AppError(
            422,
            "idempotency_key_mismatch",
            "This Idempotency-Key was already used for an earlier order.",
        )

    address = await get_address(session, user_id, data.address_id)
    cart_id = await _lock_cart(session, user_id)
    view = await cart_service.get_cart(session, settings, user_id)
    _validate_lines(view, settings.max_quantity_per_item)
    _check_expected_total(view, data)

    is_cod = data.payment_method == PaymentMethod.COD
    if is_cod and view.total_amount > settings.cod_max_order_amount:
        raise AppError(
            422,
            "cod_limit_exceeded",
            "Cash on Delivery is not available for this order amount. Please pay online.",
            [
                {
                    "field": "payment_method",
                    "issue": "cod_limit_exceeded",
                    "meta": {
                        "max_amount": settings.cod_max_order_amount,
                        "amount": view.total_amount,
                    },
                }
            ],
        )

    place_of_supply = address.state_code
    order = Order(
        id=uuid7(),
        user_id=user_id,
        status=(OrderStatus.CONFIRMED if is_cod else OrderStatus.PENDING_PAYMENT).value,
        payment_method=data.payment_method,
        subtotal_amount=view.subtotal_amount,
        shipping_amount=view.delivery_amount,
        total_amount=view.total_amount,
        currency=view.currency,
        seller_state_code=seller_state,
        place_of_supply_state_code=place_of_supply,
        shipping_address={
            "full_name": address.full_name,
            "phone": address.phone,
            "line1": address.line1,
            "line2": address.line2,
            "landmark": address.landmark,
            "city": address.city,
            "state_code": address.state_code,
            "state_name": GST_STATES[address.state_code],
            "pincode": address.pincode,
        },
        idempotency_key=idempotency_key,
        reservation_expires_at=(
            None if is_cod else datetime.now(UTC) + timedelta(minutes=settings.payment_hold_minutes)
        ),
    )

    items: list[OrderItem] = []
    cgst = sgst = igst = 0
    for line in view.lines:
        split = split_gst(line.gst_included_amount, seller_state, place_of_supply)
        cgst, sgst, igst = (
            cgst + split.cgst_amount,
            sgst + split.sgst_amount,
            igst + split.igst_amount,
        )
        items.append(
            OrderItem(
                id=uuid7(),
                order_id=order.id,
                variant_id=line.variant_id,
                sku=line.sku,
                title=f"{line.product_title} - {line.variant_name}",
                unit_price_amount=line.unit_price_amount,
                quantity=line.quantity,
                line_total_amount=line.line_total_amount,
                hsn_code=line.hsn_code,
                gst_rate_bps=line.gst_rate_bps,
                tax_amount=line.gst_included_amount,
                cgst_amount=split.cgst_amount,
                sgst_amount=split.sgst_amount,
                igst_amount=split.igst_amount,
            )
        )

    ship_rate = shipping_gst_rate_bps(
        [(ln.line_total_amount, ln.gst_rate_bps) for ln in view.lines]
    )
    ship_tax = included_gst(view.delivery_amount, ship_rate)
    ship_split = split_gst(ship_tax, seller_state, place_of_supply)
    order.shipping_gst_rate_bps = ship_rate
    order.shipping_tax_amount = ship_tax
    order.tax_amount = sum(item.tax_amount for item in items) + ship_tax
    order.cgst_amount = cgst + ship_split.cgst_amount
    order.sgst_amount = sgst + ship_split.sgst_amount
    order.igst_amount = igst + ship_split.igst_amount

    session.add(order)
    await session.flush()  # the order row must exist before its items and payment
    session.add_all(items)
    payment = None
    if is_cod:
        payment = Payment(
            id=uuid7(),
            order_id=order.id,
            provider=PaymentProvider.COD.value,
            status=PaymentStatus.PROCESSING.value,
            amount=order.total_amount,
            currency=order.currency,
        )
        session.add(payment)

    # COD commits stock now; online holds it until the payment succeeds or the hold expires.
    for line in view.lines:
        column = Inventory.on_hand if is_cod else Inventory.reserved
        delta = -line.quantity if is_cod else line.quantity
        await session.execute(
            update(Inventory)
            .where(Inventory.variant_id == line.variant_id)
            .values({column: column + delta})
        )
    await session.execute(
        update(Cart).where(Cart.id == cart_id).values(status=CartStatus.CONVERTED.value)
    )

    await session.flush()
    await session.refresh(order, ["number", "created_at"])
    body = render(order, items, payment)
    await idempotency.complete(session, user_id, idempotency_key, 201, body)
    await session.commit()
    return PlacementResult(201, body, replayed=False)


# ── Stock-moving transitions (callers hold the order row lock) ──────────────────


def order_not_found() -> AppError:
    return AppError(404, "order_not_found", "Order not found.")


async def lock_order(session: AsyncSession, order_id: uuid.UUID) -> Order:
    """SELECT ... FOR UPDATE, refreshing any stale copy in the session."""
    order = await session.scalar(
        select(Order)
        .where(Order.id == order_id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )
    assert order is not None
    return order


async def order_items(session: AsyncSession, order_id: uuid.UUID) -> list[OrderItem]:
    rows = await session.scalars(
        select(OrderItem).where(OrderItem.order_id == order_id).order_by(OrderItem.id)
    )
    return list(rows)


async def latest_payment(session: AsyncSession, order_id: uuid.UUID) -> Payment | None:
    return await session.scalar(
        select(Payment)
        .where(Payment.order_id == order_id)
        .order_by(Payment.created_at.desc(), Payment.id.desc())
        .limit(1)
        .execution_options(populate_existing=True)
    )


async def _move_stock(
    session: AsyncSession, order_id: uuid.UUID, on_hand_sign: int, reserved_sign: int
) -> None:
    """Apply sign × quantity per line. Inventory rows are locked in variant_id order."""
    items = await order_items(session, order_id)
    quantities: dict[uuid.UUID, int] = {}
    for item in items:
        quantities[item.variant_id] = quantities.get(item.variant_id, 0) + item.quantity
    for variant_id in sorted(quantities):
        qty = quantities[variant_id]
        await session.execute(
            update(Inventory)
            .where(Inventory.variant_id == variant_id)
            .values(
                on_hand=Inventory.on_hand + on_hand_sign * qty,
                reserved=Inventory.reserved + reserved_sign * qty,
            )
        )


async def commit_held_stock(session: AsyncSession, order: Order) -> None:
    """Online payment succeeded: the held units leave the warehouse."""
    await _move_stock(session, order.id, on_hand_sign=-1, reserved_sign=-1)


async def try_recommit_stock(session: AsyncSession, order: Order) -> bool:
    """A payment succeeded after its order was cancelled for non-payment (stock already
    released). Take the stock again if every line is still available; else leave it."""
    items = await order_items(session, order.id)
    needed: dict[uuid.UUID, int] = {}
    for item in items:
        needed[item.variant_id] = needed.get(item.variant_id, 0) + item.quantity
    rows = (
        await session.execute(
            select(Inventory.variant_id, Inventory.on_hand - Inventory.reserved)
            .where(Inventory.variant_id.in_(needed))
            .order_by(Inventory.variant_id)
            .with_for_update()
        )
    ).all()
    available = dict(rows)  # type: ignore[arg-type]
    if any(available.get(variant, 0) < qty for variant, qty in needed.items()):
        return False
    await _move_stock(session, order.id, on_hand_sign=-1, reserved_sign=0)
    return True


async def fail_open_payments(session: AsyncSession, order_id: uuid.UUID) -> None:
    await session.execute(
        update(Payment)
        .where(Payment.order_id == order_id, Payment.status.in_(OPEN_PAYMENT_STATUSES))
        .values(status=PaymentStatus.FAILED.value, updated_at=func.now())
    )


async def cancel_locked_order(
    session: AsyncSession, order: Order, reason: CancellationReason
) -> None:
    """pending_payment: release the hold. confirmed (COD): put the stock back.
    Open payment attempts are marked failed. Caller checks the status is cancellable."""
    if order.status == OrderStatus.PENDING_PAYMENT:
        await _move_stock(session, order.id, on_hand_sign=0, reserved_sign=-1)
    elif order.status == OrderStatus.CONFIRMED:
        await _move_stock(session, order.id, on_hand_sign=1, reserved_sign=0)
    else:  # pragma: no cover - guarded by callers
        raise AssertionError(f"cannot cancel an order in status {order.status}")
    await fail_open_payments(session, order.id)
    order.status = OrderStatus.CANCELLED.value
    order.cancellation_reason = reason.value
    order.cancelled_at = datetime.now(UTC)


# ── Customer cancel ──────────────────────────────────────────────────────────

CANCELLABLE = (OrderStatus.PENDING_PAYMENT.value, OrderStatus.CONFIRMED.value)


async def cancel_order(
    session: AsyncSession,
    user_id: uuid.UUID,
    order_id: uuid.UUID,
    idempotency_key: str,
    render: Render,
) -> PlacementResult:
    """Cancel before payment (online) or before dispatch (COD). Cancelling an already
    cancelled order returns it unchanged. Paid orders need a refund (not built yet)."""
    stored = await idempotency.claim(
        session,
        user_id,
        idempotency_key,
        "POST",
        f"{ORDERS_PATH}/{order_id}/cancel",
        idempotency.request_hash({}),
    )
    if stored is not None:
        return PlacementResult(stored.status_code, stored.body, replayed=True)

    owner = await session.scalar(select(Order.user_id).where(Order.id == order_id))
    if owner != user_id:
        raise order_not_found()
    order = await lock_order(session, order_id)
    if order.status in CANCELLABLE:
        await cancel_locked_order(session, order, CancellationReason.CUSTOMER)
        await session.flush()
    elif order.status != OrderStatus.CANCELLED:
        raise AppError(
            409,
            "order_not_cancellable",
            "This order can no longer be cancelled."
            if order.status != OrderStatus.PAID
            else "Paid orders can't be cancelled here yet; refunds are not available.",
            [{"field": None, "issue": "status", "meta": {"status": order.status}}],
        )

    body = render(
        order, await order_items(session, order.id), await latest_payment(session, order.id)
    )
    await idempotency.complete(session, user_id, idempotency_key, 200, body)
    await session.commit()
    return PlacementResult(200, body, replayed=False)


# ── Unpaid expiry ────────────────────────────────────────────────────────────

EXPIRY_BATCH = 100


async def expire_unpaid_orders(session: AsyncSession, now: datetime | None = None) -> int:
    """Cancel up to EXPIRY_BATCH unpaid online orders past their hold and release the stock.

    SKIP LOCKED: safe with several API processes sweeping at once, and never waits on an
    order a webhook is settling right now. Returns how many were cancelled.
    """
    now = now or datetime.now(UTC)
    orders = list(
        await session.scalars(
            select(Order)
            .where(
                Order.status == OrderStatus.PENDING_PAYMENT.value,
                Order.reservation_expires_at <= now,
            )
            .order_by(Order.reservation_expires_at, Order.id)
            .limit(EXPIRY_BATCH)
            .with_for_update(skip_locked=True)
            .execution_options(populate_existing=True)
        )
    )
    for order in orders:
        await cancel_locked_order(session, order, CancellationReason.PAYMENT_EXPIRED)
    await session.commit()
    return len(orders)


# ── History ──────────────────────────────────────────────────────────────────


@dataclass(frozen=True, slots=True)
class OrderSummary:
    order: Order
    item_count: int
    first_item_title: str


async def list_orders(
    session: AsyncSession, user_id: uuid.UUID, limit: int, cursor: str | None
) -> tuple[list[OrderSummary], str | None]:
    """Newest first, keyset on (created_at, id). Raises catalog.InvalidCursorError."""
    query = select(Order).where(Order.user_id == user_id)
    if cursor is not None:
        created_at, order_id = decode_cursor(cursor)
        query = query.where(tuple_(Order.created_at, Order.id) < tuple_(created_at, order_id))
    rows = list(
        await session.scalars(
            query.order_by(Order.created_at.desc(), Order.id.desc()).limit(limit + 1)
        )
    )
    page, has_more = rows[:limit], len(rows) > limit
    counts: dict[uuid.UUID, tuple[int, str]] = {}
    if page:
        first = aliased(OrderItem)
        first_title = (
            select(first.title)
            .where(first.order_id == Order.id)
            .order_by(first.id)
            .limit(1)
            .correlate(Order)
            .scalar_subquery()
        )
        stats = await session.execute(
            select(Order.id, func.sum(OrderItem.quantity), first_title)
            .join(OrderItem, OrderItem.order_id == Order.id)
            .where(Order.id.in_([o.id for o in page]))
            .group_by(Order.id)
        )
        counts = {order_id: (int(qty), title) for order_id, qty, title in stats}
    summaries = [OrderSummary(o, *counts[o.id]) for o in page]
    next_cursor = encode_cursor(page[-1].created_at, page[-1].id) if has_more else None
    return summaries, next_cursor


async def get_order(
    session: AsyncSession, user_id: uuid.UUID, order_id: uuid.UUID
) -> tuple[Order, list[OrderItem], Payment | None]:
    order = await session.scalar(
        select(Order).where(Order.id == order_id, Order.user_id == user_id)
    )
    if order is None:  # another user's order looks exactly like a missing one
        raise order_not_found()
    return order, await order_items(session, order.id), await latest_payment(session, order.id)
