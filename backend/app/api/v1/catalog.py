from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_session
from app.core.errors import AppError
from app.models import Category, ProductImage
from app.schemas.catalog import (
    CategoryList,
    CategoryOut,
    CategoryRef,
    DefaultVariant,
    GstSlab,
    Money,
    ProductDetail,
    ProductGst,
    ProductImageOut,
    ProductList,
    ProductListItem,
    ProductSpec,
    RelatedProducts,
    VariantDetail,
)
from app.schemas.errors import ErrorResponse
from app.services import catalog as catalog_service
from app.services.gst import effective_gst_rate_bps, included_gst

router = APIRouter(prefix="/products", tags=["catalog"])
categories_router = APIRouter(prefix="/categories", tags=["catalog"])

SLUG_PATTERN = r"^[a-z0-9]+(?:-[a-z0-9]+)*$"


def _category(category: Category | None) -> CategoryRef | None:
    return CategoryRef(slug=category.slug, name=category.name) if category else None


def image_out(image: ProductImage, request: Request) -> ProductImageOut:
    """/media/… paths are served by this API; make them absolute for every client."""
    url = image.url
    if url.startswith("/media/"):
        url = str(request.base_url).rstrip("/") + url
    return ProductImageOut(url=url, alt=image.alt, width=image.width, height=image.height)


def _list_item(p: catalog_service.ProductSummary, request: Request) -> ProductListItem:
    v = p.default_variant
    return ProductListItem(
        id=p.id,
        slug=p.slug,
        title=p.title,
        min_price=Money(amount=p.min_price_amount, currency=p.currency),
        max_price=Money(amount=p.max_price_amount, currency=p.currency),
        in_stock=p.in_stock,
        category=_category(p.category),
        image=image_out(p.image, request) if p.image else None,
        badges=p.badges,  # type: ignore[arg-type]  # DB CHECK limits the values
        short_note=p.short_note,
        unit_label=p.unit_label,
        variant_count=p.variant_count,
        default_variant=DefaultVariant(
            id=v.id,
            name=v.name,
            price=Money(amount=v.price_amount, currency=v.currency),
            available_quantity=p.default_variant_available,
            in_stock=p.default_variant_available > 0,
        ),
    )


def _invalid_cursor(exc: Exception) -> AppError:
    return AppError(
        422,
        "invalid_cursor",
        "The pagination cursor is invalid.",
        [{"field": "cursor", "issue": "invalid"}],
    )


@categories_router.get(
    "",
    response_model=CategoryList,
    summary="Storefront categories in display order, with visible product counts",
)
async def list_categories(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> CategoryList:
    rows = await catalog_service.list_categories(session)
    return CategoryList(
        data=[
            CategoryOut(
                slug=r.category.slug,
                name=r.category.name,
                description=r.category.description,
                product_count=r.product_count,
            )
            for r in rows
        ]
    )


@router.get(
    "",
    response_model=ProductList,
    summary="List visible products: search, category filter, sort, cursor pagination",
    description=(
        "`sort`: `newest` (default), `featured`, `price_asc`, `price_desc` (by the lowest "
        "variant price). `q` matches title, short note, tags and category name "
        "(case-insensitive substring). A cursor is only valid with the same `sort`."
    ),
    responses={
        422: {
            "model": ErrorResponse,
            "description": "`validation_error` (bad `limit`, `sort`, `category` or `q`) or "
            "`invalid_cursor`.",
        }
    },
)
async def list_products(
    request: Request,
    session: Annotated[AsyncSession, Depends(get_session)],
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    cursor: Annotated[str | None, Query(max_length=512)] = None,
    sort: catalog_service.Sort = "newest",
    category: Annotated[str | None, Query(max_length=80, pattern=SLUG_PATTERN)] = None,
    q: Annotated[str | None, Query(min_length=1, max_length=100)] = None,
) -> ProductList:
    query = " ".join(q.split()) if q else None
    try:
        items, next_cursor = await catalog_service.list_products(
            session, limit, cursor, sort=sort, category=category, q=query
        )
    except catalog_service.InvalidCursorError as exc:
        raise _invalid_cursor(exc) from exc
    return ProductList(data=[_list_item(p, request) for p in items], next_cursor=next_cursor)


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
    request: Request,
    session: Annotated[AsyncSession, Depends(get_session)],
    slug: Annotated[str, Path(max_length=200, pattern=SLUG_PATTERN)],
) -> ProductDetail:
    found = await catalog_service.get_product(session, slug)
    if found is None:
        raise AppError(404, "product_not_found", "Product not found.")

    product = found.product
    category, images = await catalog_service.product_extras(session, product)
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
        category=_category(category),
        images=[image_out(img, request) for img in images],
        badges=product.badges,  # type: ignore[arg-type]  # DB CHECK limits the values
        tags=product.tags,
        short_note=product.short_note,
        unit_label=product.unit_label,
        specs=[ProductSpec(label=str(s["label"]), value=str(s["value"])) for s in product.specs],
    )


@router.get(
    "/{slug}/related",
    response_model=RelatedProducts,
    summary="Products to show with this one: same category first, then featured",
    responses={
        404: {"model": ErrorResponse, "description": "`product_not_found`."},
        422: {"model": ErrorResponse, "description": "`validation_error`."},
    },
)
async def related_products(
    request: Request,
    session: Annotated[AsyncSession, Depends(get_session)],
    slug: Annotated[str, Path(max_length=200, pattern=SLUG_PATTERN)],
    limit: Annotated[int, Query(ge=1, le=12)] = 4,
) -> RelatedProducts:
    items = await catalog_service.related_products(session, slug, limit)
    if items is None:
        raise AppError(404, "product_not_found", "Product not found.")
    return RelatedProducts(data=[_list_item(p, request) for p in items])
