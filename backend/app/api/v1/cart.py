import uuid
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_session
from app.api.v1.catalog import image_out
from app.config import Settings, get_settings
from app.models import User
from app.schemas.cart import CartItemOut, CartOut, CartSummary, SetQuantity
from app.schemas.catalog import Money
from app.schemas.errors import ErrorResponse
from app.services import cart as cart_service

router = APIRouter(prefix="/cart", tags=["cart"])

_AUTH_ERRORS: dict[int | str, dict[str, Any]] = {
    401: {"model": ErrorResponse, "description": "`unauthenticated` or `token_expired`."},
    403: {"model": ErrorResponse, "description": "`account_disabled`."},
}


def _to_out(view: cart_service.CartView, settings: Settings, request: Request) -> CartOut:
    def money(amount: int) -> Money:
        return Money(amount=amount, currency=view.currency)

    items = [
        CartItemOut(
            variant_id=ln.variant_id,
            product_id=ln.product_id,
            product_slug=ln.product_slug,
            product_title=ln.product_title,
            variant_name=ln.variant_name,
            sku=ln.sku,
            options=ln.options,
            quantity=ln.quantity,
            unit_price=money(ln.unit_price_amount),
            added_unit_price=money(ln.added_price_amount),
            price_changed=ln.unit_price_amount != ln.added_price_amount,
            line_total=money(ln.line_total_amount),
            gst_included=money(ln.gst_included_amount),
            available_quantity=ln.available_quantity,
            max_quantity=ln.max_quantity,
            status=ln.status,
            image=image_out(ln.image, request) if ln.image else None,
        )
        for ln in view.lines
    ]
    has_ok = any(ln.status == "ok" for ln in view.lines)
    return CartOut(
        items=items,
        item_count=sum(ln.quantity for ln in view.lines),
        max_quantity_per_item=settings.max_quantity_per_item,
        can_checkout=view.can_checkout,
        delivery=("charged" if view.delivery_amount else "free") if has_ok else "none",
        summary=CartSummary(
            subtotal=money(view.subtotal_amount),
            delivery_charge=money(view.delivery_amount),
            total=money(view.total_amount),
            gst_included=money(view.gst_included_amount),
            free_delivery_threshold=money(settings.free_delivery_threshold_amount),
            amount_to_free_delivery=money(view.amount_to_free_delivery),
        ),
    )


@router.get("", response_model=CartOut, summary="The signed-in user's cart", responses=_AUTH_ERRORS)
async def get_cart(
    user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
    settings: Annotated[Settings, Depends(get_settings)],
    request: Request,
) -> CartOut:
    return _to_out(await cart_service.get_cart(session, settings, user.id), settings, request)


@router.put(
    "/items/{variant_id}",
    response_model=CartOut,
    summary="Set an item's quantity (adds it if missing). Idempotent.",
    responses={
        **_AUTH_ERRORS,
        404: {"model": ErrorResponse, "description": "`variant_not_found`."},
        409: {"model": ErrorResponse, "description": "`insufficient_stock` (`meta.available`)."},
        422: {
            "model": ErrorResponse,
            "description": "`validation_error` or `quantity_limit_exceeded` (`meta.max_quantity`).",
        },
    },
)
async def set_item(
    variant_id: uuid.UUID,
    body: SetQuantity,
    user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
    settings: Annotated[Settings, Depends(get_settings)],
    request: Request,
) -> CartOut:
    await cart_service.set_item_quantity(session, settings, user.id, variant_id, body.quantity)
    return _to_out(await cart_service.get_cart(session, settings, user.id), settings, request)


@router.delete(
    "/items/{variant_id}",
    response_model=CartOut,
    summary="Remove an item (no-op if absent). Idempotent.",
    responses={
        **_AUTH_ERRORS,
        422: {"model": ErrorResponse, "description": "`validation_error` (bad variant id)."},
    },
)
async def remove_item(
    variant_id: uuid.UUID,
    user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
    settings: Annotated[Settings, Depends(get_settings)],
    request: Request,
) -> CartOut:
    await cart_service.remove_item(session, user.id, variant_id)
    return _to_out(await cart_service.get_cart(session, settings, user.id), settings, request)
