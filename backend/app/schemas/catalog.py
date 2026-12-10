"""Public catalog responses (SOT §4). Money is integer paise + currency, GST-inclusive."""

import uuid
from typing import Any, Literal

from pydantic import Field

from app.schemas.base import StrictModel


class Money(StrictModel):
    amount: int = Field(description="Integer minor units (paise for INR).", examples=[49900])
    currency: str = Field(description="ISO 4217 code.", examples=["INR"])


Badge = Literal["organic", "best_seller", "bulk_save", "new_arrival"]


class CategoryRef(StrictModel):
    slug: str
    name: str


class ProductImageOut(StrictModel):
    url: str = Field(description="Absolute URL (API-served /media/ paths are resolved).")
    alt: str
    width: int = Field(description="Intrinsic pixel width; reserve space to avoid layout shift.")
    height: int


class DefaultVariant(StrictModel):
    """The variant a product card adds to the cart: cheapest in stock, else cheapest."""

    id: uuid.UUID
    name: str = Field(description="Pack size / option label, e.g. `1 kg`.")
    price: Money
    available_quantity: int = Field(ge=0)
    in_stock: bool


class ProductListItem(StrictModel):
    id: uuid.UUID
    slug: str
    title: str
    min_price: Money = Field(description="Lowest GST-inclusive price among sellable variants.")
    max_price: Money = Field(description="Highest GST-inclusive price among sellable variants.")
    in_stock: bool = Field(description="True if any sellable variant has available stock.")
    category: CategoryRef | None
    image: ProductImageOut | None = Field(description="First image, if any.")
    badges: list[Badge]
    short_note: str | None = Field(description="One line shown under the title.")
    unit_label: str = Field(description="Price suffix, e.g. `pack` → `₹189 / pack`.")
    variant_count: int = Field(description="Sellable variants (pack sizes).")
    default_variant: DefaultVariant


class ProductList(StrictModel):
    data: list[ProductListItem]
    next_cursor: str | None = Field(description="Pass as `cursor` for the next page; null at end.")


class RelatedProducts(StrictModel):
    data: list[ProductListItem] = Field(description="Same category first, then featured.")


class CategoryOut(StrictModel):
    slug: str
    name: str
    description: str | None
    product_count: int = Field(description="Visible products in this category.")


class CategoryList(StrictModel):
    data: list[CategoryOut] = Field(description="In display order.")


class ProductSpec(StrictModel):
    label: str
    value: str


class GstSlab(StrictModel):
    threshold: Money = Field(description="Per-unit taxable value at the base rate.")
    rate_above_bps: int = Field(description="Rate when the taxable value exceeds the threshold.")


class ProductGst(StrictModel):
    prices_include_gst: bool = Field(
        default=True, description="Always true: every price includes GST (SOT §3 GST)."
    )
    hsn_code: str | None
    rate_bps: int = Field(description="Base GST rate in basis points (1800 = 18%).")
    slab: GstSlab | None = Field(description="Optional price-based slab (e.g. apparel).")


class VariantDetail(StrictModel):
    id: uuid.UUID
    sku: str
    name: str
    options: dict[str, Any]
    price: Money = Field(description="GST-inclusive unit price.")
    gst_rate_bps: int = Field(description="Effective GST rate for this price (after any slab).")
    gst_included: Money = Field(description="GST contained in one unit's price.")
    available_quantity: int = Field(ge=0, description="on_hand - reserved, never negative.")
    in_stock: bool


class ProductDetail(StrictModel):
    id: uuid.UUID
    slug: str
    title: str
    description: str | None
    gst: ProductGst
    in_stock: bool
    variants: list[VariantDetail] = Field(description="Sellable variants, cheapest first.")
    category: CategoryRef | None
    images: list[ProductImageOut] = Field(description="In display order; may be empty.")
    badges: list[Badge]
    tags: list[str] = Field(description="Short highlights, e.g. `Unpolished`.")
    short_note: str | None
    unit_label: str
    specs: list[ProductSpec] = Field(description="Specification table rows.")
