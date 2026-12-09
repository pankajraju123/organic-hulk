from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_session
from app.core.errors import AppError
from app.schemas.catalog import (
    GstSlab,
    Money,
    ProductDetail,
    ProductGst,
    ProductList,
    ProductListItem,
    VariantDetail,
)
from app.schemas.errors import ErrorResponse
from app.services import catalog as catalog_service
from app.services.gst import effective_gst_rate_bps, included_gst

router = APIRouter(prefix="/products", tags=["catalog"])

SLUG_PATTERN = r"^[a-z0-9]+(?:-[a-z0-9]+)*$"


@router.get(
    "",
    response_model=ProductList,
    summary="List visible products (newest first, cursor-paginated)",
    responses={
        422: {
            "model": ErrorResponse,
            "description": "`validation_error` (bad `limit`) or `invalid_cursor`.",
        }
    },
)
async def list_products(
    session: Annotated[AsyncSession, Depends(get_session)],
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    cursor: Annotated[str | None, Query(max_length=512)] = None,
) -> ProductList:
    try:
        items, next_cursor = await catalog_service.list_products(session, limit, cursor)
    except catalog_service.InvalidCursorError as exc:
        raise AppError(
            422,
            "invalid_cursor",
            "The pagination cursor is invalid.",
            [{"field": "cursor", "issue": "invalid"}],
        ) from exc
    return ProductList(
        data=[
            ProductListItem(
                id=p.id,
                slug=p.slug,
                title=p.title,
                min_price=Money(amount=p.min_price_amount, currency=p.currency),
                max_price=Money(amount=p.max_price_amount, currency=p.currency),
                in_stock=p.in_stock,
            )
            for p in items
        ],
        next_cursor=next_cursor,
    )


@router.get(
    "/{slug}",
    response_model=ProductDetail,
    summary="Product detail with sellable variants, GST and available stock",
    responses={
        404: {"model": ErrorResponse, "description": "`product_not_found`."},
        422: {"model": ErrorResponse, "description": "`validation_error` (malformed slug)."},
    },
)
async def get_product(
    session: Annotated[AsyncSession, Depends(get_session)],
    slug: Annotated[str, Path(max_length=200, pattern=SLUG_PATTERN)],
) -> ProductDetail:
    found = await catalog_service.get_product(session, slug)
    if found is None:
        raise AppError(404, "product_not_found", "Product not found.")

    product = found.product
    slab = None
    if (
        product.gst_slab_threshold_amount is not None
        and product.gst_rate_above_slab_bps is not None
    ):
        slab = GstSlab(
            threshold=Money(
                amount=product.gst_slab_threshold_amount,
                currency=found.variants[0].variant.currency,
            ),
            rate_above_bps=product.gst_rate_above_slab_bps,
        )

    variants = []
    for item in found.variants:
        v = item.variant
        rate = effective_gst_rate_bps(
            v.price_amount,
            product.gst_rate_bps,
            product.gst_slab_threshold_amount,
            product.gst_rate_above_slab_bps,
        )
        variants.append(
            VariantDetail(
                id=v.id,
                sku=v.sku,
                name=v.name,
                options=v.options,
                price=Money(amount=v.price_amount, currency=v.currency),
                gst_rate_bps=rate,
                gst_included=Money(amount=included_gst(v.price_amount, rate), currency=v.currency),
                available_quantity=item.available_quantity,
                in_stock=item.available_quantity > 0,
            )
        )

    return ProductDetail(
        id=product.id,
        slug=product.slug,
        title=product.title,
        description=product.description,
        gst=ProductGst(hsn_code=product.hsn_code, rate_bps=product.gst_rate_bps, slab=slab),
        in_stock=any(v.in_stock for v in variants),
        variants=variants,
    )
