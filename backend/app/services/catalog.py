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
from typing import Any, Literal

from sqlalchemy import and_, func, literal, or_, select, tuple_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Category, Inventory, Product, ProductImage, ProductVariant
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
    category: Category | None
    image: ProductImage | None
    badges: list[str]
    short_note: str | None
    unit_label: str
    variant_count: int
    default_variant: ProductVariant
    default_variant_available: int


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


Sort = Literal["newest", "featured", "price_asc", "price_desc"]
SORTS: tuple[Sort, ...] = ("newest", "featured", "price_asc", "price_desc")


def _sort_keys(sub: Any, sort: Sort) -> tuple[list[Any], bool]:
    """Keyset columns for a sort (all in one direction) and whether it is descending."""
    if sort == "featured":
        return [sub.c.featured_rank, sub.c.created_at, sub.c.id], True
    if sort == "price_asc":
        return [sub.c.min_price, sub.c.id], False
    if sort == "price_desc":
        return [sub.c.min_price, sub.c.id], True
    return [sub.c.created_at, sub.c.id], True


def _encode_list_cursor(sort: Sort, row: Any) -> str:
    keys = {
        "newest": [row.created_at.isoformat(), str(row.id)],
        "featured": [row.featured_rank, row.created_at.isoformat(), str(row.id)],
        "price_asc": [row.min_price, str(row.id)],
        "price_desc": [row.min_price, str(row.id)],
    }[sort]
    raw = json.dumps({"s": sort, "k": keys}, separators=(",", ":"))
    return base64.urlsafe_b64encode(raw.encode()).decode().rstrip("=")


def _decode_list_cursor(cursor: str, sort: Sort) -> list[Any]:
    """Opaque cursor -> typed keyset values. A cursor from another sort is invalid."""
    try:
        padded = cursor + "=" * (-len(cursor) % 4)
        data: dict[str, Any] = json.loads(base64.urlsafe_b64decode(padded.encode()))
        if data["s"] != sort:
            raise ValueError("cursor belongs to another sort")
        keys = data["k"]
        if not isinstance(keys, list):
            raise TypeError("keys must be a list")

        def ts(value: Any) -> datetime:
            parsed = datetime.fromisoformat(value)
            if parsed.tzinfo is None:
                raise ValueError("naive timestamp")
            return parsed

        def integer(value: Any) -> int:
            if not isinstance(value, int) or isinstance(value, bool):
                raise TypeError("not an integer")
            return value

        if sort == "featured":
            rank, created, ident = keys
            return [integer(rank), ts(created), uuid.UUID(ident)]
        if sort in ("price_asc", "price_desc"):
            price, ident = keys
            return [integer(price), uuid.UUID(ident)]
        created, ident = keys
        return [ts(created), uuid.UUID(ident)]
    except (ValueError, KeyError, TypeError, binascii.Error) as exc:
        raise InvalidCursorError("Malformed pagination cursor") from exc


def _search_pattern(q: str) -> str:
    escaped = q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    return f"%{escaped}%"


def _visible_products(category: str | None = None, q: str | None = None) -> Any:
    """One row per visible product with its price range, stock flag and sort keys."""
    stmt = (
        select(
            Product.id,
            Product.created_at,
            Product.featured_rank,
            func.min(ProductVariant.price_amount).label("min_price"),
            func.max(ProductVariant.price_amount).label("max_price"),
            func.min(ProductVariant.currency).label("currency"),
            func.bool_or(AVAILABLE_QUANTITY > 0).label("in_stock"),
            func.count(ProductVariant.id).label("variant_count"),
        )
        .join(ProductVariant, SELLABLE_VARIANT)
        .outerjoin(Inventory, Inventory.variant_id == ProductVariant.id)
        .where(VISIBLE_PRODUCT)
        .group_by(Product.id)
    )
    if category is not None:
        stmt = stmt.join(Category, Category.id == Product.category_id).where(
            Category.slug == category, Category.is_active.is_(True)
        )
    if q:
        pattern = _search_pattern(q)
        stmt = stmt.where(
            or_(
                Product.title.ilike(pattern, escape="\\"),
                Product.short_note.ilike(pattern, escape="\\"),
                func.array_to_string(Product.tags, " ").ilike(pattern, escape="\\"),
                Product.category_id.in_(
                    select(Category.id).where(Category.name.ilike(pattern, escape="\\"))
                ),
            )
        )
    return stmt.subquery("visible")


async def _summaries(session: AsyncSession, rows: list[Any]) -> list[ProductSummary]:
    """Attach product fields, category, first image and default variant to ranked rows."""
    if not rows:
        return []
    ids = [r.id for r in rows]
    products = {p.id: p for p in await session.scalars(select(Product).where(Product.id.in_(ids)))}
    category_ids = {p.category_id for p in products.values() if p.category_id}
    categories = {
        c.id: c
        for c in await session.scalars(select(Category).where(Category.id.in_(category_ids)))
    }
    images = {
        img.product_id: img
        for img in await session.scalars(
            select(ProductImage)
            .where(ProductImage.product_id.in_(ids))
            .order_by(ProductImage.product_id, ProductImage.position)
            .distinct(ProductImage.product_id)
        )
    }
    # Cheapest in-stock sellable variant, else the cheapest one.
    defaults = {
        variant.product_id: (variant, available)
        for variant, available in await session.execute(
            select(ProductVariant, AVAILABLE_QUANTITY.label("available"))
            .outerjoin(Inventory, Inventory.variant_id == ProductVariant.id)
            .where(
                ProductVariant.product_id.in_(ids),
                ProductVariant.is_active.is_(True),
                ProductVariant.deleted_at.is_(None),
            )
            .order_by(
                ProductVariant.product_id,
                (AVAILABLE_QUANTITY > 0).desc(),
                ProductVariant.price_amount,
                ProductVariant.sku,
            )
            .distinct(ProductVariant.product_id)
        )
    }
    out = []
    for r in rows:
        product = products[r.id]
        variant, available = defaults[r.id]
        out.append(
            ProductSummary(
                id=r.id,
                slug=product.slug,
                title=product.title,
                min_price_amount=r.min_price,
                max_price_amount=r.max_price,
                currency=r.currency,
                in_stock=bool(r.in_stock),
                category=categories.get(product.category_id) if product.category_id else None,
                image=images.get(r.id),
                badges=list(product.badges),
                short_note=product.short_note,
                unit_label=product.unit_label,
                variant_count=r.variant_count,
                default_variant=variant,
                default_variant_available=available,
            )
        )
    return out


async def list_products(
    session: AsyncSession,
    limit: int,
    cursor: str | None,
    *,
    sort: Sort = "newest",
    category: str | None = None,
    q: str | None = None,
) -> tuple[list[ProductSummary], str | None]:
    """Keyset-paginated per sort: newest (default), featured, price_asc, price_desc."""
    sub = _visible_products(category, q)
    keys, descending = _sort_keys(sub, sort)
    stmt = select(sub).order_by(*[k.desc() if descending else k.asc() for k in keys])
    if cursor is not None:
        after = tuple_(*[literal(v) for v in _decode_list_cursor(cursor, sort)])
        stmt = stmt.where(tuple_(*keys) < after if descending else tuple_(*keys) > after)
    rows = (await session.execute(stmt.limit(limit + 1))).all()
    page, has_more = rows[:limit], len(rows) > limit
    next_cursor = _encode_list_cursor(sort, page[-1]) if has_more else None
    return await _summaries(session, page), next_cursor


async def related_products(
    session: AsyncSession, slug: str, limit: int
) -> list[ProductSummary] | None:
    """Same category first, then the rest by featured order. None if the product is hidden."""
    product = await session.scalar(select(Product).where(Product.slug == slug, VISIBLE_PRODUCT))
    if product is None:
        return None
    sub = _visible_products()
    same = (
        sub.c.id.in_(select(Product.id).where(Product.category_id == product.category_id))
        if product.category_id
        else literal(False)
    )
    rows = (
        await session.execute(
            select(sub)
            .where(sub.c.id != product.id)
            .order_by(same.desc(), sub.c.featured_rank.desc(), sub.c.created_at.desc(), sub.c.id)
            .limit(limit)
        )
    ).all()
    return await _summaries(session, rows)


@dataclass(frozen=True, slots=True)
class CategoryCount:
    category: Category
    product_count: int


async def list_categories(session: AsyncSession) -> list[CategoryCount]:
    """Active categories in display order, with how many visible products each has."""
    visible = _visible_products()
    counts = (
        select(Product.category_id, func.count().label("n"))
        .where(Product.id.in_(select(visible.c.id)))
        .group_by(Product.category_id)
        .subquery()
    )
    rows = await session.execute(
        select(Category, func.coalesce(counts.c.n, 0))
        .outerjoin(counts, counts.c.category_id == Category.id)
        .where(Category.is_active.is_(True))
        .order_by(Category.position, Category.name)
    )
    return [CategoryCount(category=c, product_count=n) for c, n in rows]


async def product_extras(
    session: AsyncSession, product: Product
) -> tuple[Category | None, list[ProductImage]]:
    category = await session.get(Category, product.category_id) if product.category_id else None
    images = list(
        await session.scalars(
            select(ProductImage)
            .where(ProductImage.product_id == product.id)
            .order_by(ProductImage.position)
        )
    )
    return category, images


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
