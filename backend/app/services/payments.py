"""Online payments (SOT §3 "payments", §4 "Payments"): start an attempt, settle via webhook.

Order status changes only through a **verified, deduplicated** webhook, never through a
client callback. The simulated provider's checkout page delivers its events through the
very same `handle_webhook` path.

Lock order everywhere: order row → payment row → inventory rows (variant_id order).
"""

import uuid
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any, Literal

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import AppError
from app.db.ids import uuid7
from app.models import Order, Payment, WebhookEvent
from app.models.enums import (
    CancellationReason,
    OrderStatus,
    PaymentMethod,
    PaymentStatus,
    WebhookEventStatus,
)
from app.services import idempotency
from app.services import orders as orders_service
from app.services.payment_providers import PaymentEvent, PaymentProvider, SimulatedProvider

RenderPayment = Callable[[Order, Payment], dict[str, Any]]
WebhookResult = Literal["processed", "ignored", "duplicate"]


@dataclass(frozen=True, slots=True)
class PaymentResult:
    status_code: int
    body: dict[str, Any]
    replayed: bool


def _check_payable(order: Order, now: datetime) -> None:
    if order.payment_method != PaymentMethod.ONLINE or order.status != OrderStatus.PENDING_PAYMENT:
        raise AppError(
            409,
            "order_not_payable",
            "This order is not waiting for an online payment.",
            [{"field": None, "issue": "status", "meta": {"status": order.status}}],
        )
    if order.reservation_expires_at is None or order.reservation_expires_at <= now:
        raise AppError(
            409,
            "payment_window_expired",
            "The time to pay for this order has run out. Please order again.",
        )


async def _open_attempt(session: AsyncSession, order_id: uuid.UUID) -> Payment | None:
    return await session.scalar(
        select(Payment)
        .where(
            Payment.order_id == order_id,
            Payment.status.in_(orders_service.OPEN_PAYMENT_STATUSES),
        )
        .execution_options(populate_existing=True)
    )


async def start_payment(
    session: AsyncSession,
    provider: PaymentProvider,
    user_id: uuid.UUID,
    order_id: uuid.UUID,
    idempotency_key: str,
    render: RenderPayment,
) -> PaymentResult:
    """Return the order's open attempt, creating the gateway order first if there is none.

    The gateway call happens with no transaction open (SOT §5.5). If two requests race,
    the second finds the first one's attempt and its gateway order goes unused (harmless).
    """
    path = f"{orders_service.ORDERS_PATH}/{order_id}/payments"
    body_hash = idempotency.request_hash({})
    now = datetime.now(UTC)
    stored = await idempotency.stored_response(
        session, user_id, idempotency_key, "POST", path, body_hash
    )
    if stored is not None:
        return PaymentResult(stored.status_code, stored.body, replayed=True)

    order = await session.scalar(
        select(Order).where(Order.id == order_id, Order.user_id == user_id)
    )
    if order is None:
        raise orders_service.order_not_found()
    _check_payable(order, now)
    new_order = None
    if await _open_attempt(session, order_id) is None:
        amount, currency, receipt = order.total_amount, order.currency, order.number
        await session.rollback()  # no transaction or lock while calling the gateway
        new_order = await provider.create_order(amount=amount, currency=currency, receipt=receipt)

    stored = await idempotency.claim(session, user_id, idempotency_key, "POST", path, body_hash)
    if stored is not None:
        return PaymentResult(stored.status_code, stored.body, replayed=True)
    order = await orders_service.lock_order(session, order_id)
    _check_payable(order, now)
    attempt = await _open_attempt(session, order_id)
    if attempt is None:
        if new_order is None:  # an attempt existed a moment ago and has just settled
            raise AppError(409, "order_not_payable", "This order's payment just changed.")
        attempt = Payment(
            id=uuid7(),
            order_id=order.id,
            provider=provider.name,
            provider_order_id=new_order.provider_order_id,
            status=PaymentStatus.REQUIRES_ACTION.value,
            amount=order.total_amount,
            currency=order.currency,
        )
        session.add(attempt)
        await session.flush()
        await session.refresh(attempt, ["created_at"])
    body = render(order, attempt)
    await idempotency.complete(session, user_id, idempotency_key, 200, body)
    await session.commit()
    return PaymentResult(200, body, replayed=False)


# ── Webhooks ─────────────────────────────────────────────────────────────────


async def handle_webhook(
    session: AsyncSession,
    provider: PaymentProvider,
    raw_body: bytes,
    headers: Mapping[str, str],
) -> WebhookResult:
    """Verify → store (dedupe on provider + event id) → apply → commit, in one transaction.

    An invalid signature raises 400 and stores nothing. A redelivered event id is a no-op.
    Processing is also idempotent by payment state, so a replayed body under a new event id
    changes nothing either.
    """
    event = provider.parse_webhook(raw_body, headers)
    event_row_id = await session.scalar(
        insert(WebhookEvent)
        .values(
            id=uuid7(),
            provider=provider.name,
            provider_event_id=event.event_id,
            event_type=event.event_type,
            payload=event.payload,
            signature_verified=True,
        )
        .on_conflict_do_nothing(
            index_elements=[WebhookEvent.provider, WebhookEvent.provider_event_id]
        )
        .returning(WebhookEvent.id)
    )
    if event_row_id is None:
        await session.rollback()
        return "duplicate"

    status, note = await _apply(session, provider.name, event)
    row = await session.get(WebhookEvent, event_row_id)
    assert row is not None
    row.status = status.value
    row.attempts = 1
    row.processed_at = datetime.now(UTC)
    row.last_error = note
    await session.commit()
    return "processed" if status == WebhookEventStatus.PROCESSED else "ignored"


async def _apply(
    session: AsyncSession, provider_name: str, event: PaymentEvent
) -> tuple[WebhookEventStatus, str | None]:
    if event.outcome == "ignored":
        return WebhookEventStatus.IGNORED, f"unhandled event type {event.event_type}"
    order_id = await session.scalar(
        select(Payment.order_id).where(
            Payment.provider == provider_name,
            Payment.provider_order_id == event.provider_order_id,
        )
    )
    if order_id is None:
        return WebhookEventStatus.IGNORED, "unknown provider order"

    order = await orders_service.lock_order(session, order_id)
    payment = await session.scalar(
        select(Payment)
        .where(
            Payment.provider == provider_name,
            Payment.provider_order_id == event.provider_order_id,
        )
        .with_for_update()
        .execution_options(populate_existing=True)
    )
    assert payment is not None

    if event.outcome == "succeeded":
        if (event.amount, event.currency) != (payment.amount, payment.currency):
            return WebhookEventStatus.FAILED, "amount or currency does not match the payment"
        if payment.status == PaymentStatus.SUCCEEDED:
            return WebhookEventStatus.IGNORED, "payment already succeeded"
        payment.status = PaymentStatus.SUCCEEDED.value
        payment.provider_payment_id = event.provider_payment_id
        payment.raw_last_event = event.payload
        return WebhookEventStatus.PROCESSED, await _settle_success(session, order)

    if payment.status not in orders_service.OPEN_PAYMENT_STATUSES:
        return WebhookEventStatus.IGNORED, f"payment already {payment.status}"
    payment.status = PaymentStatus.FAILED.value
    payment.provider_payment_id = payment.provider_payment_id or event.provider_payment_id
    payment.raw_last_event = event.payload
    if order.status == OrderStatus.PENDING_PAYMENT:
        await orders_service.cancel_locked_order(session, order, CancellationReason.PAYMENT_FAILED)
    return WebhookEventStatus.PROCESSED, None


async def _settle_success(session: AsyncSession, order: Order) -> str | None:
    if order.status == OrderStatus.PENDING_PAYMENT:
        await orders_service.commit_held_stock(session, order)
        order.status = OrderStatus.PAID.value
        return None
    revivable = order.status == OrderStatus.CANCELLED and order.cancellation_reason in (
        CancellationReason.PAYMENT_FAILED,
        CancellationReason.PAYMENT_EXPIRED,
    )
    if revivable and await orders_service.try_recommit_stock(session, order):
        order.status = OrderStatus.PAID.value
        order.cancellation_reason = None
        order.cancelled_at = None
        return "late payment: order revived"
    return f"payment succeeded on a {order.status} order: refund due"


# ── Simulated checkout (local/test only) ─────────────────────────────────────


@dataclass(frozen=True, slots=True)
class SimulatedCheckout:
    order_number: str
    order_status: str
    amount: int
    currency: str
    payment_status: str
    expires_at: datetime | None


async def _simulated_payment(session: AsyncSession, provider_order_id: str) -> Payment:
    payment = await session.scalar(
        select(Payment).where(
            Payment.provider == SimulatedProvider.name,
            Payment.provider_order_id == provider_order_id,
        )
    )
    if payment is None:
        raise AppError(404, "payment_not_found", "Payment not found.")
    return payment


async def simulated_checkout(session: AsyncSession, provider_order_id: str) -> SimulatedCheckout:
    payment = await _simulated_payment(session, provider_order_id)
    order = await session.get(Order, payment.order_id)
    assert order is not None
    return SimulatedCheckout(
        order_number=order.number,
        order_status=order.status,
        amount=payment.amount,
        currency=payment.currency,
        payment_status=payment.status,
        expires_at=order.reservation_expires_at,
    )


async def simulate_action(
    session: AsyncSession,
    provider: SimulatedProvider,
    provider_order_id: str,
    action: Literal["succeed", "fail", "cancel"],
) -> WebhookResult:
    """The customer pressed a button on the simulated page: emit the signed webhook the
    gateway would send, and deliver it through the normal webhook handler."""
    payment = await _simulated_payment(session, provider_order_id)
    raw, headers = provider.build_event(provider_order_id, payment.amount, payment.currency, action)
    await session.rollback()
    return await handle_webhook(session, provider, raw, headers)
