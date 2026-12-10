"""Cart responses (SOT §4 "Cart"). All money is live, GST-inclusive, integer paise."""

import uuid
from typing import Any, Literal

from pydantic import Field

from app.schemas.base import StrictModel
from app.schemas.catalog import Money, ProductImageOut


class SetQuantity(StrictModel):
    quantity: int = Field(ge=1, le=10, description="Absolute quantity (not a delta).")


class CartItemOut(StrictModel):
    variant_id: uuid.UUID
    product_id: uuid.UUID
    product_slug: str
    product_title: str
    variant_name: str
    sku: str
    options: dict[str, Any]
    quantity: int
    unit_price: Money = Field(description="Live GST-inclusive unit price.")
    added_unit_price: Money = Field(description="Unit price when first added to the cart.")
    price_changed: bool = Field(description="True if the live price differs from when added.")
    line_total: Money
    gst_included: Money = Field(description="GST contained in line_total.")
    available_quantity: int
    max_quantity: int = Field(description="Highest quantity that can be set right now.")
    status: Literal["ok", "insufficient_stock", "out_of_stock", "unavailable"] = Field(
        description="Only `ok` lines count towards totals and checkout."
    )
    image: ProductImageOut | None = Field(
        default=None, description="The product's first image (thumbnail), if any."
    )


class CartSummary(StrictModel):
    subtotal: Money
    delivery_charge: Money
    total: Money
    gst_included: Money = Field(description="GST inside total (lines + delivery).")
    free_delivery_threshold: Money
    amount_to_free_delivery: Money = Field(description="0 when delivery is already free.")


class CartOut(StrictModel):
    items: list[CartItemOut]
    item_count: int = Field(description="Sum of quantities across all lines.")
    max_quantity_per_item: int
    can_checkout: bool = Field(description="True when there are items and every line is `ok`.")
    summary: CartSummary
    delivery: Literal["free", "charged", "none"] = "none"
