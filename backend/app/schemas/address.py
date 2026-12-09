"""Address book schemas (SOT §4 "Addresses")."""

import uuid
from typing import Annotated, Literal

from pydantic import AfterValidator, Field, model_validator

from app.core.india import GST_STATES, PINCODE_PATTERN
from app.schemas.auth import IndianMobile
from app.schemas.base import StrictModel

StateCode = Literal[tuple(sorted(GST_STATES))]  # type: ignore[valid-type]


def _clean(value: str) -> str:
    """Trim and collapse internal whitespace; reject blank."""
    cleaned = " ".join(value.split())
    if not cleaned:
        raise ValueError("must not be blank")
    return cleaned


def _text(max_length: int, example: str) -> object:
    return Annotated[
        str, Field(min_length=1, max_length=max_length, examples=[example]), AfterValidator(_clean)
    ]


FullName = _text(100, "Priya Sharma")
Line = _text(200, "House 12, Mall Road")
Landmark = _text(120, "Near Ridge Ground")
City = _text(100, "Shimla")
Pincode = Annotated[str, Field(pattern=PINCODE_PATTERN, examples=["171001"])]


class AddressCreate(StrictModel):
    full_name: FullName  # type: ignore[valid-type]
    phone: IndianMobile
    line1: Line  # type: ignore[valid-type]
    line2: Line | None = None  # type: ignore[valid-type]
    landmark: Landmark | None = None  # type: ignore[valid-type]
    city: City  # type: ignore[valid-type]
    state_code: StateCode = Field(description="GST state code, e.g. 02 = Himachal Pradesh.")
    pincode: Pincode
    is_default: bool = Field(
        default=False, description="Make this the default. The first address is always default."
    )


class AddressUpdate(StrictModel):
    """Partial update: send only fields to change. `null` clears line2/landmark only.
    Use POST /addresses/{id}/default to change the default."""

    full_name: FullName | None = None  # type: ignore[valid-type]
    phone: IndianMobile | None = None
    line1: Line | None = None  # type: ignore[valid-type]
    line2: Line | None = None  # type: ignore[valid-type]
    landmark: Landmark | None = None  # type: ignore[valid-type]
    city: City | None = None  # type: ignore[valid-type]
    state_code: StateCode | None = None
    pincode: Pincode | None = None

    @model_validator(mode="after")
    def _required_fields_not_null(self) -> "AddressUpdate":
        for name in ("full_name", "phone", "line1", "city", "state_code", "pincode"):
            if name in self.model_fields_set and getattr(self, name) is None:
                raise ValueError(f"{name} cannot be null")
        if not self.model_fields_set:
            raise ValueError("send at least one field to update")
        return self


class AddressOut(StrictModel):
    id: uuid.UUID
    full_name: str
    phone: str
    line1: str
    line2: str | None
    landmark: str | None
    city: str
    state_code: str
    state_name: str
    pincode: str
    is_default: bool


class AddressList(StrictModel):
    data: list[AddressOut] = Field(description="Default first, then most recently updated.")


class StateOut(StrictModel):
    code: str
    name: str


class StateList(StrictModel):
    data: list[StateOut]
