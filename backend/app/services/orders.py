"""Order placement from the signed-in user's cart (SOT §3 orders, §4 "Orders").

One transaction: claim the Idempotency-Key, lock the cart and the inventory rows (in
variant_id order, so concurrent checkouts can't deadlock), re-price the cart from live
data, validate it, then write the order, its line snapshots and the stock change.
No external calls happen here; the online payment is started separately (Checkout Step 2).
"""

import uuid
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Any

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import Settings
from app.core.errors import AppError
from app.core.india import GST_STATES
from app.db.ids import uuid7
from app.models import Cart, CartItem, Inventory, Order, OrderItem, Payment
from app.models.enums import (
    CartStatus,
    OrderStatus,
    PaymentMethod,
    PaymentProvider,
    PaymentStatus,
)
from app.services import cart as cart_service
from app.services import idempotency
from app.services.addresses import get_address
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


Render = Callable[[Order, list[OrderItem]], dict[str, Any]]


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
    if is_cod:
        session.add(
            Payment(
                id=uuid7(),
                order_id=order.id,
                provider=PaymentProvider.COD.value,
                status=PaymentStatus.PROCESSING.value,
                amount=order.total_amount,
                currency=order.currency,
            )
        )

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
    body = render(order, items)
    await idempotency.complete(session, user_id, idempotency_key, 201, body)
    await session.commit()
    return PlacementResult(201, body, replayed=False)
