"""Public catalog responses (SOT §4). Money is integer paise + currency, GST-inclusive."""

import uuid
from typing import Any, Literal

from pydantic import Field

from app.schemas.base import StrictModel


class Money(StrictModel):
    amount: int = Field(description="Integer minor units (paise for INR).", examples=[49900])
    currency: str = Field(description="ISO 4217 code.", examples=["INR"])


class ProductListItem(StrictModel):
    id: uuid.UUID
    slug: str
    title: str
    min_price: Money = Field(description="Lowest GST-inclusive price among sellable variants.")
    max_price: Money = Field(description="Highest GST-inclusive price among sellable variants.")
    in_stock: bool = Field(description="True if any sellable variant has available stock.")


class ProductList(StrictModel):
    data: list[ProductListItem]
    next_cursor: str | None = Field(description="Pass as `cursor` for the next page; null at end.")


class GstSlab(StrictModel):
    threshold: Money = Field(description="Per-unit taxable value at the base rate.")
    rate_above_bps: int = Field(description="Rate when the taxable value exceeds the threshold.")


class ProductGst(StrictModel):
    prices_include_gst: Literal[True] = True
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
