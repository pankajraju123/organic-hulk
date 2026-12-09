"""Order placement schemas (SOT §4 "Orders"). Money is integer paise + currency."""

import uuid
from datetime import datetime
from typing import Annotated, Literal

from pydantic import Field

from app.schemas.base import StrictModel
from app.schemas.catalog import Money

# Clients send a fresh UUID per checkout intent and reuse it on retries.
IDEMPOTENCY_KEY_PATTERN = r"^[A-Za-z0-9._:-]{8,255}$"


class PlaceOrder(StrictModel):
    # JSON carries UUIDs as strings; strict mode would only accept uuid.UUID instances.
    address_id: Annotated[uuid.UUID, Field(strict=False)] = Field(
        description="Delivery address from the address book; snapshotted on the order."
    )
    payment_method: Literal["cod", "online"] = Field(
        description="`cod` = Cash on Delivery (order confirmed now). `online` = pay via the "
        "payment gateway; stock is held for the payment window."
    )
    expected_total: Money = Field(
        description="The total the user confirmed (cart `summary.total`). If the live total "
        "differs, the order is refused with `409 price_changed` and nothing is charged."
    )


class GstBreakdown(StrictModel):
    total: Money
    cgst: Money
    sgst: Money
    igst: Money


class OrderItemOut(StrictModel):
    variant_id: uuid.UUID
    sku: str
    title: str = Field(description="Product title + variant name, as at order time.")
    hsn_code: str | None
    unit_price: Money = Field(description="GST-inclusive, as at order time.")
    quantity: int
    line_total: Money
    gst_rate_bps: int = Field(description="Effective rate after any price slab.")
    gst: GstBreakdown = Field(description="GST included in `line_total`.")


class OrderGst(GstBreakdown):
    supply_type: Literal["intra_state", "inter_state"] = Field(
        description="intra_state = CGST + SGST; inter_state = IGST."
    )
    seller_state_code: str
    place_of_supply_state_code: str
    delivery_gst_rate_bps: int = Field(description="Principal line's rate.")
    delivery_gst: Money = Field(description="GST included in `delivery_charge`.")


class ShippingAddressOut(StrictModel):
    full_name: str
    phone: str
    line1: str
    line2: str | None
    landmark: str | None
    city: str
    state_code: str
    state_name: str
    pincode: str


class OrderOut(StrictModel):
    id: uuid.UUID
    number: str = Field(examples=["ORD-2026-000001"])
    status: Literal[
        "pending_payment",
        "confirmed",
        "paid",
        "fulfilled",
        "cancelled",
        "refunded",
        "partially_refunded",
    ]
    payment_method: Literal["cod", "online"]
    items: list[OrderItemOut]
    subtotal: Money
    delivery_charge: Money
    total: Money = Field(description="subtotal + delivery_charge; GST is included, not added.")
    gst: OrderGst
    shipping_address: ShippingAddressOut
    payment_expires_at: datetime | None = Field(
        description="Online orders: pay before this time or the order is cancelled and the "
        "held stock released. Null for COD."
    )
    created_at: datetime
