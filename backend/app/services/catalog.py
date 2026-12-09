"""Public catalog queries. Read-only; no HTTP concerns (SOT §5.4).

Visibility rules (SOT §4 "Catalog"):
- product: status = 'active' AND deleted_at IS NULL, with at least one sellable variant
- sellable variant: is_active AND deleted_at IS NULL
- available stock = max(on_hand - reserved, 0); a missing inventory row means 0
"""

import base64
import binascii
import json
import uuid
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from sqlalchemy import and_, func, select, tuple_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Inventory, Product, ProductVariant
from app.models.enums import ProductStatus

AVAILABLE_QUANTITY = func.greatest(
    func.coalesce(Inventory.on_hand, 0) - func.coalesce(Inventory.reserved, 0), 0
)
SELLABLE_VARIANT = and_(
    ProductVariant.product_id == Product.id,
    ProductVariant.is_active.is_(True),
    ProductVariant.deleted_at.is_(None),
)
VISIBLE_PRODUCT = and_(Product.status == ProductStatus.ACTIVE.value, Product.deleted_at.is_(None))


class InvalidCursorError(ValueError):
    pass


@dataclass(frozen=True, slots=True)
class ProductSummary:
    id: uuid.UUID
    slug: str
    title: str
    min_price_amount: int
    max_price_amount: int
    currency: str
    in_stock: bool


@dataclass(frozen=True, slots=True)
class VariantStock:
    variant: ProductVariant
    available_quantity: int


@dataclass(frozen=True, slots=True)
class ProductWithVariants:
    product: Product
    variants: list[VariantStock]


def encode_cursor(created_at: datetime, product_id: uuid.UUID) -> str:
    raw = json.dumps({"c": created_at.isoformat(), "i": str(product_id)}, separators=(",", ":"))
    return base64.urlsafe_b64encode(raw.encode()).decode().rstrip("=")


def decode_cursor(cursor: str) -> tuple[datetime, uuid.UUID]:
    try:
        padded = cursor + "=" * (-len(cursor) % 4)
        data: dict[str, Any] = json.loads(base64.urlsafe_b64decode(padded.encode()))
        created_at = datetime.fromisoformat(data["c"])
        if created_at.tzinfo is None:
            raise ValueError("naive timestamp")
        return created_at, uuid.UUID(data["i"])
    except (ValueError, KeyError, TypeError, binascii.Error) as exc:
        raise InvalidCursorError("Malformed pagination cursor") from exc


async def list_products(
    session: AsyncSession, limit: int, cursor: str | None
) -> tuple[list[ProductSummary], str | None]:
    """Newest first, keyset-paginated on (created_at, id)."""
    stmt = (
        select(
            Product.id,
            Product.slug,
            Product.title,
            Product.created_at,
            func.min(ProductVariant.price_amount).label("min_price"),
            func.max(ProductVariant.price_amount).label("max_price"),
            func.min(ProductVariant.currency).label("currency"),
            func.bool_or(AVAILABLE_QUANTITY > 0).label("in_stock"),
        )
        .join(ProductVariant, SELLABLE_VARIANT)
        .outerjoin(Inventory, Inventory.variant_id == ProductVariant.id)
        .where(VISIBLE_PRODUCT)
        .group_by(Product.id)
        .order_by(Product.created_at.desc(), Product.id.desc())
        .limit(limit + 1)
    )
    if cursor is not None:
        created_at, product_id = decode_cursor(cursor)
        stmt = stmt.where(tuple_(Product.created_at, Product.id) < tuple_(created_at, product_id))

    rows = (await session.execute(stmt)).all()
    page, has_more = rows[:limit], len(rows) > limit
    next_cursor = encode_cursor(page[-1].created_at, page[-1].id) if has_more else None
    return [
        ProductSummary(
            id=r.id,
            slug=r.slug,
            title=r.title,
            min_price_amount=r.min_price,
            max_price_amount=r.max_price,
            currency=r.currency,
            in_stock=bool(r.in_stock),
        )
        for r in page
    ], next_cursor


async def get_product(session: AsyncSession, slug: str) -> ProductWithVariants | None:
    """Visible product with its sellable variants (cheapest first), or None."""
    product = await session.scalar(select(Product).where(Product.slug == slug, VISIBLE_PRODUCT))
    if product is None:
        return None

    rows = (
        await session.execute(
            select(ProductVariant, AVAILABLE_QUANTITY.label("available"))
            .outerjoin(Inventory, Inventory.variant_id == ProductVariant.id)
            .where(
                ProductVariant.product_id == product.id,
                ProductVariant.is_active.is_(True),
                ProductVariant.deleted_at.is_(None),
            )
            .order_by(ProductVariant.price_amount, ProductVariant.sku)
        )
    ).all()
    if not rows:
        return None  # not sellable: hidden, consistent with the list
    return ProductWithVariants(
        product=product,
        variants=[VariantStock(variant=v, available_quantity=a) for v, a in rows],
    )
