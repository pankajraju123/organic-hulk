"""Auth request/response schemas (SOT §4 "Auth")."""

import uuid
from typing import Annotated, Literal

from pydantic import AfterValidator, Field

from app.core.security import normalize_indian_mobile
from app.schemas.base import StrictModel

IndianMobile = Annotated[
    str,
    Field(
        min_length=10,
        max_length=20,
        description="Indian mobile number; normalised to +91XXXXXXXXXX.",
        examples=["9876543210"],
    ),
    AfterValidator(normalize_indian_mobile),
]


class OtpRequest(StrictModel):
    phone: IndianMobile


class OtpRequested(StrictModel):
    expires_in_seconds: int
    resend_after_seconds: int


class OtpVerify(StrictModel):
    phone: IndianMobile
    code: str = Field(pattern=r"^[0-9]{6}$", examples=["123456"])


class RefreshRequest(StrictModel):
    refresh_token: str = Field(min_length=20, max_length=200)


class TokenPair(StrictModel):
    token_type: Literal["bearer"] = "bearer"
    access_token: str
    expires_in: int = Field(description="Access-token lifetime in seconds.")
    refresh_token: str = Field(description="Opaque; rotated on every refresh. Store securely.")
    refresh_expires_in: int


class UserProfile(StrictModel):
    id: uuid.UUID
    phone: str
    full_name: str | None
    email: str | None


class SignInResponse(TokenPair):
    user: UserProfile
    is_new_user: bool = Field(description="True on first sign-in: prompt for name.")
