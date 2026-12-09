import uuid
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Header, Query, Request
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_session
from app.config import Settings, get_settings
from app.core.errors import AppError
from app.models import Order, OrderItem, Payment, User
from app.schemas.catalog import Money
from app.schemas.errors import ErrorResponse
from app.schemas.order import (
    IDEMPOTENCY_KEY_PATTERN,
    GstBreakdown,
    OrderGst,
    OrderItemOut,
    OrderList,
    OrderOut,
    OrderSummaryOut,
    PaymentSessionOut,
    PaymentSummaryOut,
    PlaceOrder,
    ShippingAddressOut,
)
from app.services import catalog as catalog_service
from app.services import orders as orders_service
from app.services import payments as payments_service
from app.services.payment_providers import (
    PaymentProvider,
    RazorpayProvider,
    get_payment_provider,
)

router = APIRouter(prefix="/orders", tags=["orders"])

REPLAYED_HEADER = "Idempotent-Replayed"


_AUTH_ERRORS: dict[int | str, dict[str, Any]] = {
    401: {"model": ErrorResponse, "description": "`unauthenticated` or `token_expired`."},
    403: {"model": ErrorResponse, "description": "`account_disabled`."},
}
_REPLAY_HEADERS = {
    "headers": {
        REPLAYED_HEADER: {
            "description": "`true` on a replayed response.",
            "schema": {"type": "string"},
        }
    }
}

IdempotencyKeyHeader = Annotated[
    str,
    Header(
        alias="Idempotency-Key",
        pattern=IDEMPOTENCY_KEY_PATTERN,
        description="A UUID generated once per user action; reuse it on retries.",
    ),
]


def _provider(settings: Annotated[Settings, Depends(get_settings)]) -> PaymentProvider:
    return get_payment_provider(settings)


def _respond(
    result: orders_service.PlacementResult | payments_service.PaymentResult,
) -> JSONResponse:
    headers = {REPLAYED_HEADER: "true"} if result.replayed else {}
    return JSONResponse(result.body, status_code=result.status_code, headers=headers)


def _render(order: Order, items: list[OrderItem], payment: Payment | None) -> dict[str, Any]:
    def money(amount: int) -> Money:
        return Money(amount=amount, currency=order.currency)

    def gst(total: int, cgst: int, sgst: int, igst: int) -> dict[str, Money]:
        return {
            "total": money(total),
            "cgst": money(cgst),
            "sgst": money(sgst),
            "igst": money(igst),
        }

    out = OrderOut(
        id=order.id,
        number=order.number,
        status=order.status,  # type: ignore[arg-type]
        payment_method=order.payment_method,  # type: ignore[arg-type]
        items=[
            OrderItemOut(
                variant_id=item.variant_id,
                sku=item.sku,
                title=item.title,
                hsn_code=item.hsn_code,
                unit_price=money(item.unit_price_amount),
                quantity=item.quantity,
                line_total=money(item.line_total_amount),
                gst_rate_bps=item.gst_rate_bps,
                gst=GstBreakdown(
                    **gst(item.tax_amount, item.cgst_amount, item.sgst_amount, item.igst_amount)
                ),
            )
            for item in items
        ],
        subtotal=money(order.subtotal_amount),
        delivery_charge=money(order.shipping_amount),
        total=money(order.total_amount),
        gst=OrderGst(
            **gst(order.tax_amount, order.cgst_amount, order.sgst_amount, order.igst_amount),
            supply_type=(
                "intra_state"
                if order.place_of_supply_state_code == order.seller_state_code
                else "inter_state"
            ),
            seller_state_code=order.seller_state_code,
            place_of_supply_state_code=order.place_of_supply_state_code,
            delivery_gst_rate_bps=order.shipping_gst_rate_bps,
            delivery_gst=money(order.shipping_tax_amount),
        ),
        shipping_address=ShippingAddressOut(**order.shipping_address),
        payment_expires_at=order.reservation_expires_at,
        created_at=order.created_at,
        payment=(
            PaymentSummaryOut(
                id=payment.id,
                provider=payment.provider,  # type: ignore[arg-type]
                status=payment.status,  # type: ignore[arg-type]
                amount=money(payment.amount),
            )
            if payment is not None
            else None
        ),
        cancellation_reason=order.cancellation_reason,  # type: ignore[arg-type]
        cancelled_at=order.cancelled_at,
        refund_due=(
            order.status == "cancelled" and payment is not None and payment.status == "succeeded"
        ),
    )
    return out.model_dump(mode="json")


@router.post(
    "",
    status_code=201,
    response_model=OrderOut,
    summary="Place an order from the cart (COD or online). Requires Idempotency-Key.",
    description=(
        "Re-prices the cart from live data, checks stock and the COD limit, computes GST "
        "(CGST+SGST or IGST by the delivery state) and snapshots everything on the order. "
        "COD orders are `confirmed` and stock is committed; online orders are "
        "`pending_payment` and stock is held until `payment_expires_at`. The cart is emptied. "
        "Retrying with the same key and body replays the first response "
        f"(with `{REPLAYED_HEADER}: true`)."
    ),
    responses={
        201: _REPLAY_HEADERS,
        **_AUTH_ERRORS,
        404: {"model": ErrorResponse, "description": "`address_not_found`."},
        409: {
            "model": ErrorResponse,
            "description": (
                "`cart_empty`; `cart_not_ready` (`details[].issue` = `out_of_stock`, "
                "`insufficient_stock`, `unavailable` or `quantity_limit_exceeded`); "
                "`price_changed` (live total differs from `expected_total`); "
                "`idempotency_in_progress`."
            ),
        },
        422: {
            "model": ErrorResponse,
            "description": (
                "`validation_error` (incl. a missing or malformed `Idempotency-Key`), "
                "`cod_limit_exceeded` (`meta.max_amount`) or `idempotency_key_mismatch`."
            ),
        },
        503: {
            "model": ErrorResponse,
            "description": "`checkout_unavailable` (seller GST state not configured).",
        },
    },
)
async def place_order(
    body: PlaceOrder,
    idempotency_key: IdempotencyKeyHeader,
    user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> JSONResponse:
    result = await orders_service.place_order(
        session,
        settings,
        user.id,
        idempotency_key,
        body.model_dump(mode="json"),
        orders_service.PlaceOrderInput(
            address_id=body.address_id,
            payment_method=body.payment_method,
            expected_total_amount=body.expected_total.amount,
            expected_currency=body.expected_total.currency,
        ),
        _render,
    )
    return _respond(result)


@router.get(
    "",
    response_model=OrderList,
    summary="The signed-in user's orders, newest first (cursor-paginated)",
    responses={
        **_AUTH_ERRORS,
        422: {
            "model": ErrorResponse,
            "description": "`validation_error` (bad `limit`) or `invalid_cursor`.",
        },
    },
)
async def list_orders(
    user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    cursor: Annotated[str | None, Query(max_length=512)] = None,
) -> OrderList:
    try:
        rows, next_cursor = await orders_service.list_orders(session, user.id, limit, cursor)
    except catalog_service.InvalidCursorError as exc:
        raise AppError(
            422,
            "invalid_cursor",
            "The pagination cursor is invalid.",
            [{"field": "cursor", "issue": "invalid"}],
        ) from exc
    return OrderList(
        data=[
            OrderSummaryOut(
                id=row.order.id,
                number=row.order.number,
                status=row.order.status,  # type: ignore[arg-type]
                payment_method=row.order.payment_method,  # type: ignore[arg-type]
                total=Money(amount=row.order.total_amount, currency=row.order.currency),
                item_count=row.item_count,
                first_item_title=row.first_item_title,
                payment_expires_at=row.order.reservation_expires_at,
                created_at=row.order.created_at,
            )
            for row in rows
        ],
        next_cursor=next_cursor,
    )


@router.get(
    "/{order_id}",
    response_model=OrderOut,
    summary="One of the signed-in user's orders",
    responses={
        **_AUTH_ERRORS,
        404: {"model": ErrorResponse, "description": "`order_not_found`."},
        422: {"model": ErrorResponse, "description": "`validation_error` (bad order id)."},
    },
)
async def get_order(
    order_id: uuid.UUID,
    user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> JSONResponse:
    order, items, payment = await orders_service.get_order(session, user.id, order_id)
    return JSONResponse(_render(order, items, payment))


@router.post(
    "/{order_id}/cancel",
    response_model=OrderOut,
    summary="Cancel an order before payment or dispatch. Requires Idempotency-Key.",
    description=(
        "`pending_payment` (online): the held stock is released. `confirmed` (COD): the stock "
        "is put back. Open payment attempts are marked failed. Cancelling an already "
        "cancelled order returns it unchanged. Paid or later orders: `409`."
    ),
    responses={
        200: _REPLAY_HEADERS,
        **_AUTH_ERRORS,
        404: {"model": ErrorResponse, "description": "`order_not_found`."},
        409: {
            "model": ErrorResponse,
            "description": "`order_not_cancellable` (`meta.status`) or `idempotency_in_progress`.",
        },
        422: {
            "model": ErrorResponse,
            "description": "`validation_error` or `idempotency_key_mismatch`.",
        },
    },
)
async def cancel_order(
    order_id: uuid.UUID,
    idempotency_key: IdempotencyKeyHeader,
    user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> JSONResponse:
    return _respond(
        await orders_service.cancel_order(session, user.id, order_id, idempotency_key, _render)
    )


@router.post(
    "/{order_id}/payments",
    response_model=PaymentSessionOut,
    summary="Start (or resume) the online payment for a pending order. Requires Idempotency-Key.",
    description=(
        "Creates the gateway order on first call and returns how to open checkout: "
        "`checkout_url` for the simulated provider (local/test), `razorpay_key_id` + "
        "`provider_order_id` for Razorpay. While an attempt is open, it is returned again. "
        "The order becomes `paid` (or `cancelled`) only via the gateway's verified webhook."
    ),
    responses={
        200: _REPLAY_HEADERS,
        **_AUTH_ERRORS,
        404: {"model": ErrorResponse, "description": "`order_not_found`."},
        409: {
            "model": ErrorResponse,
            "description": (
                "`order_not_payable` (COD, already paid or cancelled), "
                "`payment_window_expired` or `idempotency_in_progress`."
            ),
        },
        422: {
            "model": ErrorResponse,
            "description": "`validation_error` or `idempotency_key_mismatch`.",
        },
        502: {"model": ErrorResponse, "description": "`payment_provider_error`."},
    },
)
async def start_payment(
    order_id: uuid.UUID,
    request: Request,
    idempotency_key: IdempotencyKeyHeader,
    user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
    provider: Annotated[PaymentProvider, Depends(_provider)],
) -> JSONResponse:
    def render(order: Order, payment: Payment) -> dict[str, Any]:
        simulated = payment.provider == "simulated"
        assert order.reservation_expires_at is not None and payment.provider_order_id
        return PaymentSessionOut(
            payment_id=payment.id,
            order_id=order.id,
            order_number=order.number,
            provider=payment.provider,  # type: ignore[arg-type]
            provider_order_id=payment.provider_order_id,
            status=payment.status,  # type: ignore[arg-type]
            amount=Money(amount=payment.amount, currency=payment.currency),
            expires_at=order.reservation_expires_at,
            checkout_url=(
                str(
                    request.url_for(
                        "simulated_checkout_page", provider_order_id=payment.provider_order_id
                    )
                )
                if simulated
                else None
            ),
            razorpay_key_id=provider.key_id if isinstance(provider, RazorpayProvider) else None,
        ).model_dump(mode="json")

    return _respond(
        await payments_service.start_payment(
            session, provider, user.id, order_id, idempotency_key, render
        )
    )
