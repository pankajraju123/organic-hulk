from datetime import datetime

from sqlalchemy import CheckConstraint, String, Text, true
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin, enum_check
from app.models.enums import UserRole


class User(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "users"
    __table_args__ = (
        # App normalises to lowercase; the CHECK makes plain UNIQUE case-insensitive.
        CheckConstraint("email = lower(email)", name="email_lowercase"),
        enum_check("role", UserRole),
    )

    email: Mapped[str] = mapped_column(String(320), unique=True)
    password_hash: Mapped[str] = mapped_column(Text)  # argon2id; never serialised
    full_name: Mapped[str] = mapped_column(String(200))
    role: Mapped[str] = mapped_column(
        String(20), default=UserRole.CUSTOMER, server_default=UserRole.CUSTOMER.value
    )
    is_active: Mapped[bool] = mapped_column(default=True, server_default=true())
    email_verified_at: Mapped[datetime | None]
