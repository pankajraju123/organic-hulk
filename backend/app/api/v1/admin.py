"""Admin API (SOT §4 "Admin"): catalog, stock and order management. Admins only."""

import uuid
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_session, require_admin
from app.api.v1.catalog import image_out
from app.api.v1.orders import REPLAYED_HEADER, IdempotencyKeyHeader
from app.api.v1.orders import _render as render_order
from app.core.errors import AppError
from app.models import User
from app.schemas.admin import (
    AdminCustomer,
    AdminOrder,
    AdminOrderActionIn,
    AdminOrderList,
    AdminOrderSummary,
    AdminProduct,
    AdminProductCreate,
    AdminProductList,
    AdminProductSummary,
    AdminProductUpdate,
    AdminVariant,
    AdminVariantCreate,
    AdminVariantUpdate,
    StockUpdate,
)
from app.schemas.catalog import CategoryRef, Money, ProductSpec
from app.schemas.errors import ErrorResponse
from app.schemas.order import OrderOut
from app.services import admin as admin_service
from app.services import catalog as catalog_service

router = APIRouter(prefix="/admin", tags=["admin"], dependencies=[Depends(require_admin)])

Admin = Annotated[User, Depends(require_admin)]
Session = Annotated[AsyncSession, Depends(get_session)]

_AUTH: dict[int | str, dict[str, Any]] = {
    401: {"model": ErrorResponse, "description": "`unauthenticated` or `token_expired`."},
    403: {"model": ErrorResponse, "description": "`admin_required` (signed in, not an admin)."},
    422: {"model": ErrorResponse, "description": "`validation_error`."},
}
_PRODUCT_ERRORS: dict[int | str, dict[str, Any]] = {
    **_AUTH,
    404: {"model": ErrorResponse, "description": "`product_not_found` / `variant_not_found`."},
    409: {"model": ErrorResponse, "description": "`slug_taken` / `sku_taken`."},
    422: {
        "model": ErrorResponse,
        "description": "`validation_error`, `category_not_found` or `constraint_violation`.",
    },
}


def _invalid_cursor(exc: Exception) -> AppError:
    return AppError(
        422,
        "invalid_cursor",
        "The pagination cursor is invalid.",
        [{"field": "cursor", "issue": "invalid"}],
    )


def _product_out(b: admin_service.ProductBundle, request: Request) -> AdminProduct:
    p = b.product
    return AdminProduct(
        id=p.id,
        slug=p.slug,
        title=p.title,
        description=p.description,
        status=p.status,  # type: ignore[arg-type]
        hsn_code=p.hsn_code,
        gst_rate_bps=p.gst_rate_bps,
        gst_slab_threshold_amount=p.gst_slab_threshold_amount,
        gst_rate_above_slab_bps=p.gst_rate_above_slab_bps,
        category=CategoryRef(slug=b.category.slug, name=b.category.name) if b.category else None,
        short_note=p.short_note,
        unit_label=p.unit_label,
        badges=p.badges,  # type: ignore[arg-type]
        tags=p.tags,
        specs=[ProductSpec(label=str(s["label"]), value=str(s["value"])) for s in p.specs],
        featured_rank=p.featured_rank,
        images=[image_out(img, request) for img in b.images],
        variants=[
            AdminVariant(
                id=vs.variant.id,
                sku=vs.variant.sku,
                name=vs.variant.name,
                options=vs.variant.options,
                price=Money(amount=vs.variant.price_amount, currency=vs.variant.currency),
                is_active=vs.variant.is_active,
                on_hand=vs.on_hand,
                reserved=vs.reserved,
                available=max(vs.on_hand - vs.reserved, 0),
            )
            for vs in b.variants
        ],
        created_at=p.created_at,
        updated_at=p.updated_at,
    )


def _fields(body: AdminProductCreate | AdminProductUpdate) -> dict[str, Any]:
    data = body.model_dump(exclude_unset=isinstance(body, AdminProductUpdate))
    for name in ("badges", "tags", "specs"):  # null on create = none
        if name in data and data[name] is None and isinstance(body, AdminProductCreate):
            data[name] = []
    if data.get("specs") is not None:
        data["specs"] = [{"label": s["label"], "value": s["value"]} for s in data["specs"]]
    return data


# ── Products ─────────────────────────────────────────────────────────────────


@router.get(
    "/products",
    response_model=AdminProductList,
    summary="All products (any status)",
    responses={
        **_AUTH,
        422: {"model": ErrorResponse, "description": "`validation_error` or `invalid_cursor`."},
    },
)
async def list_products(
    session: Session,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    cursor: Annotated[str | None, Query(max_length=512)] = None,
    q: Annotated[str | None, Query(min_length=1, max_length=100)] = None,
    status: Annotated[str | None, Query(pattern="^(draft|active|archived)$")] = None,
) -> AdminProductList:
    try:
        rows, next_cursor = await admin_service.list_products(session, limit, cursor, q, status)
    except catalog_service.InvalidCursorError as exc:
        raise _invalid_cursor(exc) from exc
    return AdminProductList(
        data=[
            AdminProductSummary(
                id=r.product.id,
                slug=r.product.slug,
                title=r.product.title,
                status=r.product.status,  # type: ignore[arg-type]
                category=(
                    CategoryRef(slug=r.category.slug, name=r.category.name) if r.category else None
                ),
                variant_count=r.variant_count,
                available=r.available,
                min_price=(
                    Money(amount=r.min_price, currency=r.currency)
                    if r.min_price is not None
                    else None
                ),
                updated_at=r.product.updated_at,
            )
            for r in rows
        ],
        next_cursor=next_cursor,
    )


@router.post(
    "/products",
    status_code=201,
    response_model=AdminProduct,
    summary="Create a product (add variants next)",
    responses=_PRODUCT_ERRORS,
)
async def create_product(
    body: AdminProductCreate, request: Request, session: Session
) -> AdminProduct:
    return _product_out(await admin_service.create_product(session, _fields(body)), request)


@router.get(
    "/products/{product_id}",
    response_model=AdminProduct,
    summary="One product with variants and stock",
    responses=_PRODUCT_ERRORS,
)
async def get_product(product_id: uuid.UUID, request: Request, session: Session) -> AdminProduct:
    return _product_out(await admin_service.get_product(session, product_id), request)


@router.patch(
    "/products/{product_id}",
    response_model=AdminProduct,
    summary="Update product fields (partial)",
    responses=_PRODUCT_ERRORS,
)
async def update_product(
    product_id: uuid.UUID, body: AdminProductUpdate, request: Request, session: Session
) -> AdminProduct:
    bundle = await admin_service.update_product(session, product_id, _fields(body))
    return _product_out(bundle, request)


@router.post(
    "/products/{product_id}/variants",
    status_code=201,
    response_model=AdminProduct,
    summary="Add a variant (pack size) with its starting stock",
    responses=_PRODUCT_ERRORS,
)
async def create_variant(
    product_id: uuid.UUID, body: AdminVariantCreate, request: Request, session: Session
) -> AdminProduct:
    fields = body.model_dump()
    fields["options"] = fields["options"] or {}
    bundle = await admin_service.create_variant(session, product_id, fields)
    return _product_out(bundle, request)


@router.patch(
    "/variants/{variant_id}",
    response_model=AdminProduct,
    summary="Update a variant (name, options, price, active)",
    responses=_PRODUCT_ERRORS,
)
async def update_variant(
    variant_id: uuid.UUID, body: AdminVariantUpdate, request: Request, session: Session
) -> AdminProduct:
    bundle = await admin_service.update_variant(
        session, variant_id, body.model_dump(exclude_unset=True)
    )
    return _product_out(bundle, request)


@router.put(
    "/variants/{variant_id}/stock",
    response_model=AdminProduct,
    summary="Set units on hand (idempotent)",
    responses={
        **_PRODUCT_ERRORS,
        409: {"model": ErrorResponse, "description": "`stock_below_reserved`."},
    },
)
async def set_stock(
    variant_id: uuid.UUID, body: StockUpdate, request: Request, session: Session
) -> AdminProduct:
    return _product_out(await admin_service.set_stock(session, variant_id, body.on_hand), request)


# ── Orders ───────────────────────────────────────────────────────────────────


def _admin_order(
    order_body: dict[str, Any], email: str | None, user_id: uuid.UUID, actions: list[str]
) -> dict[str, Any]:
    return AdminOrder(
        order=OrderOut.model_validate(order_body, strict=False),
        customer=AdminCustomer(id=user_id, email=email),
        allowed_actions=actions,  # type: ignore[arg-type]
    ).model_dump(mode="json")


@router.get(
    "/orders",
    response_model=AdminOrderList,
    summary="All orders, newest first",
    responses={
        **_AUTH,
        422: {"model": ErrorResponse, "description": "`validation_error` or `invalid_cursor`."},
    },
)
async def list_orders(
    session: Session,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    cursor: Annotated[str | None, Query(max_length=512)] = None,
    status: Annotated[
        str | None,
        Query(
            pattern="^(pending_payment|confirmed|paid|fulfilled|cancelled|refunded|partially_refunded)$"
        ),
    ] = None,
) -> AdminOrderList:
    try:
        rows, next_cursor = await admin_service.list_orders(session, limit, cursor, status)
    except catalog_service.InvalidCursorError as exc:
        raise _invalid_cursor(exc) from exc
    return AdminOrderList(
        data=[
            AdminOrderSummary(
                id=r.order.id,
                number=r.order.number,
                status=r.order.status,
                payment_method=r.order.payment_method,  # type: ignore[arg-type]
                payment_status=r.payment_status,
                total=Money(amount=r.order.total_amount, currency=r.order.currency),
                item_count=r.item_count,
                customer_email=r.customer_email,
                created_at=r.order.created_at,
            )
            for r in rows
        ],
        next_cursor=next_cursor,
    )


@router.get(
    "/orders/{order_id}",
    response_model=AdminOrder,
    summary="One order with customer and allowed actions",
    responses={**_AUTH, 404: {"model": ErrorResponse, "description": "`order_not_found`."}},
)
async def get_order(order_id: uuid.UUID, session: Session) -> JSONResponse:
    order, items, payment, user = await admin_service.get_order(session, order_id)
    body = render_order(order, items, payment)
    return JSONResponse(
        _admin_order(body, user.email, user.id, admin_service.allowed_actions(order))
    )


@router.post(
    "/orders/{order_id}/actions",
    response_model=AdminOrder,
    summary="Fulfil, cancel or mark a COD order undelivered. Requires Idempotency-Key.",
    responses={
        **_AUTH,
        404: {"model": ErrorResponse, "description": "`order_not_found`."},
        409: {
            "model": ErrorResponse,
            "description": "`order_action_not_allowed` (`meta.allowed`) or "
            "`idempotency_in_progress`.",
        },
        422: {
            "model": ErrorResponse,
            "description": "`validation_error` or `idempotency_key_mismatch`.",
        },
    },
)
async def order_action(
    order_id: uuid.UUID,
    body: AdminOrderActionIn,
    idempotency_key: IdempotencyKeyHeader,
    admin: Admin,
    session: Session,
) -> JSONResponse:
    result = await admin_service.order_action(
        session, admin.id, order_id, body.action, idempotency_key, render_order
    )
    order, _, _, user = await admin_service.get_order(session, order_id)
    headers = {REPLAYED_HEADER: "true"} if result.replayed else {}
    return JSONResponse(
        _admin_order(result.body, user.email, user.id, admin_service.allowed_actions(order)),
        status_code=result.status_code,
        headers=headers,
    )
