"""Auth request/response schemas (SOT §4 "Auth")."""

import uuid
from typing import Annotated, Literal

from pydantic import AfterValidator, Field

from app.core.security import normalize_email, normalize_indian_mobile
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


EmailAddress = Annotated[
    str,
    Field(
        min_length=3,
        max_length=254,
        description="Email address; trimmed and lowercased.",
        examples=["priya@example.com"],
    ),
    AfterValidator(normalize_email),
]

OtpCode = Annotated[str, Field(pattern=r"^[0-9]{6}$", examples=["123456"])]


class EmailOtpRequest(StrictModel):
    email: EmailAddress


class EmailOtpVerify(StrictModel):
    email: EmailAddress
    code: OtpCode


# Reserved for SMS OTP (MSG91/DLT, deferred): no route uses these yet.
class SmsOtpRequest(StrictModel):
    phone: IndianMobile


class SmsOtpVerify(StrictModel):
    phone: IndianMobile
    code: OtpCode


class OtpRequested(StrictModel):
    expires_in_seconds: int
    resend_after_seconds: int


class RefreshRequest(StrictModel):
    refresh_token: str = Field(min_length=20, max_length=200)


class TokenPair(StrictModel):
    token_type: Literal["bearer"]
    access_token: str
    expires_in: int = Field(description="Access-token lifetime in seconds.")
    refresh_token: str = Field(description="Opaque; rotated on every refresh. Store securely.")
    refresh_expires_in: int


class UserProfile(StrictModel):
    id: uuid.UUID
    email: str | None
    phone: str | None
    full_name: str | None
    role: Literal["customer", "admin"] = Field(description="`admin` can use /api/v1/admin/*.")


class SignInResponse(TokenPair):
    user: UserProfile
    is_new_user: bool = Field(description="True on first sign-in: prompt for name.")
