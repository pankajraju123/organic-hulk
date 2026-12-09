from typing import Annotated, Any

from fastapi import APIRouter, Depends, Header
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_session
from app.config import Settings, get_settings
from app.models import Order, OrderItem, User
from app.schemas.catalog import Money
from app.schemas.errors import ErrorResponse
from app.schemas.order import (
    IDEMPOTENCY_KEY_PATTERN,
    GstBreakdown,
    OrderGst,
    OrderItemOut,
    OrderOut,
    PlaceOrder,
    ShippingAddressOut,
)
from app.services import orders as orders_service

router = APIRouter(prefix="/orders", tags=["orders"])

REPLAYED_HEADER = "Idempotent-Replayed"


def _render(order: Order, items: list[OrderItem]) -> dict[str, Any]:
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
        201: {
            "headers": {
                REPLAYED_HEADER: {
                    "description": "`true` on a replayed response.",
                    "schema": {"type": "string"},
                }
            }
        },
        401: {"model": ErrorResponse, "description": "`unauthenticated` or `token_expired`."},
        403: {"model": ErrorResponse, "description": "`account_disabled`."},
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
    idempotency_key: Annotated[
        str,
        Header(
            alias="Idempotency-Key",
            pattern=IDEMPOTENCY_KEY_PATTERN,
            description="A UUID generated once per checkout attempt; reuse it on retries.",
        ),
    ],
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
    headers = {REPLAYED_HEADER: "true"} if result.replayed else {}
    return JSONResponse(result.body, status_code=result.status_code, headers=headers)
