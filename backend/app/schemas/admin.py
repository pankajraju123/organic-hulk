"""Admin API schemas (SOT §4 "Admin"). Money is integer paise; prices are GST-inclusive."""

import uuid
from datetime import datetime
from typing import Annotated, Any, Literal

from pydantic import AfterValidator, Field, model_validator

from app.schemas.base import StrictModel
from app.schemas.catalog import (
    Badge,
    CategoryRef,
    Money,
    ProductImageOut,
    ProductSpec,
)
from app.schemas.order import OrderOut

SLUG = r"^[a-z0-9]+(-[a-z0-9]+)*$"
SKU = r"^[A-Z0-9][A-Z0-9._-]{1,63}$"
HSN = r"^[0-9]{4,8}$"
ProductStatus = Literal["draft", "active", "archived"]


def _clean(value: str) -> str:
    cleaned = " ".join(value.split())
    if not cleaned:
        raise ValueError("must not be blank")
    return cleaned


def _text(max_length: int) -> Any:
    return Annotated[str, Field(min_length=1, max_length=max_length), AfterValidator(_clean)]


def _unique(values: list[Any]) -> list[Any]:
    if len(set(values)) != len(values):
        raise ValueError("items must be unique")
    return values


Title = _text(300)
ShortNote = _text(160)
UnitLabel = _text(20)
Tag = _text(40)
Rate = Annotated[int, Field(ge=0, le=10_000, description="Basis points: 1800 = 18%.")]
Amount = Annotated[int, Field(ge=0, le=10_000_000_00, description="Paise.")]


class SpecIn(StrictModel):
    label: _text(60)  # type: ignore[valid-type]
    value: _text(200)  # type: ignore[valid-type]


class _ProductFields(StrictModel):
    """Shared by create (required where noted) and update (all optional)."""

    @model_validator(mode="after")
    def _slab_pair(self) -> "_ProductFields":
        fields = self.model_fields_set
        if ("gst_slab_threshold_amount" in fields) != ("gst_rate_above_slab_bps" in fields):
            raise ValueError("set gst_slab_threshold_amount and gst_rate_above_slab_bps together")
        threshold = getattr(self, "gst_slab_threshold_amount", None)
        above = getattr(self, "gst_rate_above_slab_bps", None)
        if (threshold is None) != (above is None):
            raise ValueError("gst slab threshold and rate must both be set or both be null")
        return self


class AdminProductCreate(_ProductFields):
    slug: Annotated[str, Field(max_length=200, pattern=SLUG)]
    title: Title  # type: ignore[valid-type]
    description: Annotated[str | None, Field(max_length=5000)] = None
    # Required (no default): the Dart generator can't emit enum/list defaults (SOT §4).
    status: ProductStatus = Field(description="Use `draft` until variants and stock are set.")
    hsn_code: Annotated[str | None, Field(pattern=HSN)] = None
    gst_rate_bps: Rate
    gst_slab_threshold_amount: Annotated[int | None, Field(gt=0)] = None
    gst_rate_above_slab_bps: Rate | None = None
    category_slug: Annotated[str | None, Field(max_length=80, pattern=SLUG)] = None
    short_note: ShortNote | None = None  # type: ignore[valid-type]
    unit_label: UnitLabel = "pack"  # type: ignore[valid-type]
    # null = none (lists have no defaults, for the Dart generator).
    badges: Annotated[list[Badge] | None, Field(max_length=4)] = None
    tags: Annotated[list[Tag] | None, Field(max_length=12)] = None  # type: ignore[valid-type]
    specs: Annotated[list[SpecIn] | None, Field(max_length=20)] = None
    featured_rank: Annotated[int, Field(ge=0, le=1_000_000)] = 0

    @model_validator(mode="after")
    def _unique_lists(self) -> "AdminProductCreate":
        for name in ("badges", "tags"):
            value = getattr(self, name)
            if value is not None:
                _unique(value)
        return self


class AdminProductUpdate(_ProductFields):
    """Partial update: send only fields to change. `null` clears nullable fields."""

    slug: Annotated[str | None, Field(max_length=200, pattern=SLUG)] = None
    title: Title | None = None  # type: ignore[valid-type]
    description: Annotated[str | None, Field(max_length=5000)] = None
    status: ProductStatus | None = None
    hsn_code: Annotated[str | None, Field(pattern=HSN)] = None
    gst_rate_bps: Rate | None = None
    gst_slab_threshold_amount: Annotated[int | None, Field(gt=0)] = None
    gst_rate_above_slab_bps: Rate | None = None
    category_slug: Annotated[str | None, Field(max_length=80, pattern=SLUG)] = None
    short_note: ShortNote | None = None  # type: ignore[valid-type]
    unit_label: UnitLabel | None = None  # type: ignore[valid-type]
    badges: Annotated[list[Badge] | None, Field(max_length=4)] = None
    tags: Annotated[list[Tag] | None, Field(max_length=12)] = None  # type: ignore[valid-type]
    specs: Annotated[list[SpecIn] | None, Field(max_length=20)] = None
    featured_rank: Annotated[int | None, Field(ge=0, le=1_000_000)] = None

    @model_validator(mode="after")
    def _not_null_required(self) -> "AdminProductUpdate":
        if not self.model_fields_set:
            raise ValueError("send at least one field to update")
        required = (
            "slug",
            "title",
            "status",
            "gst_rate_bps",
            "unit_label",
            "badges",
            "tags",
            "specs",
            "featured_rank",
        )
        for name in required:
            if name in self.model_fields_set and getattr(self, name) is None:
                raise ValueError(f"{name} cannot be null")
        for name in ("badges", "tags"):
            value = getattr(self, name)
            if value is not None:
                _unique(value)
        return self


class AdminVariantCreate(StrictModel):
    sku: Annotated[str, Field(pattern=SKU, description="Uppercase letters, digits, . _ -")]
    name: _text(200)  # type: ignore[valid-type]
    options: Annotated[dict[str, str] | None, Field(max_length=10)] = None  # null = none
    price_amount: Amount
    is_active: bool = True
    on_hand: Annotated[int, Field(ge=0, le=1_000_000)] = 0


class AdminVariantUpdate(StrictModel):
    name: _text(200) | None = None  # type: ignore[valid-type]
    options: Annotated[dict[str, str] | None, Field(max_length=10)] = None
    price_amount: Amount | None = None
    is_active: bool | None = None

    @model_validator(mode="after")
    def _non_empty(self) -> "AdminVariantUpdate":
        if not self.model_fields_set:
            raise ValueError("send at least one field to update")
        for name in self.model_fields_set:
            if getattr(self, name) is None:
                raise ValueError(f"{name} cannot be null")
        return self


class StockUpdate(StrictModel):
    on_hand: Annotated[
        int,
        Field(ge=0, le=1_000_000, description="Units physically in stock (must be ≥ reserved)."),
    ]


class AdminVariant(StrictModel):
    id: uuid.UUID
    sku: str
    name: str
    options: dict[str, Any]
    price: Money
    is_active: bool
    on_hand: int
    reserved: int = Field(description="Held by unpaid online orders.")
    available: int = Field(description="on_hand − reserved, never negative.")


class AdminProduct(StrictModel):
    id: uuid.UUID
    slug: str
    title: str
    description: str | None
    status: ProductStatus
    hsn_code: str | None
    gst_rate_bps: int
    gst_slab_threshold_amount: int | None
    gst_rate_above_slab_bps: int | None
    category: CategoryRef | None
    short_note: str | None
    unit_label: str
    badges: list[Badge]
    tags: list[str]
    specs: list[ProductSpec]
    featured_rank: int
    images: list[ProductImageOut]
    variants: list[AdminVariant] = Field(description="Not deleted; inactive ones included.")
    created_at: datetime
    updated_at: datetime


class AdminProductSummary(StrictModel):
    id: uuid.UUID
    slug: str
    title: str
    status: ProductStatus
    category: CategoryRef | None
    variant_count: int
    available: int = Field(description="Sum of available units over active variants.")
    min_price: Money | None
    updated_at: datetime


class AdminProductList(StrictModel):
    data: list[AdminProductSummary]
    next_cursor: str | None


OrderAction = Literal["fulfill", "cancel", "delivery_failed"]


class AdminOrderActionIn(StrictModel):
    action: OrderAction = Field(
        description="`fulfill`: paid/confirmed → fulfilled (COD: cash collected). "
        "`cancel`: pending_payment/confirmed → cancelled (stock released / restocked). "
        "`delivery_failed`: COD confirmed → cancelled, restocked, COD payment failed."
    )


class AdminCustomer(StrictModel):
    id: uuid.UUID
    email: str | None


class AdminOrder(StrictModel):
    order: OrderOut
    customer: AdminCustomer
    allowed_actions: list[OrderAction]


class AdminOrderSummary(StrictModel):
    id: uuid.UUID
    number: str
    status: str
    payment_method: Literal["cod", "online"]
    payment_status: str | None
    total: Money
    item_count: int
    customer_email: str | None
    created_at: datetime


class AdminOrderList(StrictModel):
    data: list[AdminOrderSummary]
    next_cursor: str | None
