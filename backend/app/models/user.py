from datetime import datetime

from sqlalchemy import CheckConstraint, String, true
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin, enum_check
from app.models.enums import UserRole

PHONE_E164_INDIA = "^\\+91[6-9][0-9]{9}$"
EMAIL_SHAPE = "^[^@[:space:]]+@[^@[:space:]]+\\.[^@[:space:]]+$"


class User(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Identity is a verified email (email OTP, live) or Indian mobile (SMS OTP, later).
    No passwords. At least one of email/phone is always present."""

    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint("email IS NOT NULL OR phone IS NOT NULL", name="has_identity"),
        CheckConstraint(f"phone ~ '{PHONE_E164_INDIA}'", name="phone_e164_india"),
        # App normalises to lowercase; the CHECK makes plain UNIQUE case-insensitive.
        CheckConstraint("email = lower(email)", name="email_lowercase"),
        enum_check("role", UserRole),
    )

    email: Mapped[str | None] = mapped_column(String(320), unique=True)
    email_verified_at: Mapped[datetime | None]
    phone: Mapped[str | None] = mapped_column(String(13), unique=True)  # +91XXXXXXXXXX
    phone_verified_at: Mapped[datetime | None]
    full_name: Mapped[str | None] = mapped_column(String(200))  # collected after sign-in
    role: Mapped[str] = mapped_column(
        String(20), default=UserRole.CUSTOMER, server_default=UserRole.CUSTOMER.value
    )
    is_active: Mapped[bool] = mapped_column(default=True, server_default=true())
