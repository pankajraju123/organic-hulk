import uuid

from sqlalchemy import CheckConstraint, ForeignKey, Index, String, text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.india import GST_STATES, PINCODE_PATTERN
from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin
from app.models.user import PHONE_E164_INDIA

_STATE_CODES = ", ".join(f"'{code}'" for code in sorted(GST_STATES))


class Address(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """A user's saved delivery address. Orders snapshot it, so rows can be hard-deleted."""

    __tablename__ = "addresses"
    __table_args__ = (
        CheckConstraint(f"phone ~ '{PHONE_E164_INDIA}'", name="phone_e164_india"),
        CheckConstraint(f"pincode ~ '{PINCODE_PATTERN}'", name="pincode_format"),
        CheckConstraint(f"state_code IN ({_STATE_CODES})", name="state_code_allowed"),
        CheckConstraint(
            "length(btrim(full_name)) > 0 AND length(btrim(line1)) > 0 AND length(btrim(city)) > 0",
            name="required_text_not_blank",
        ),
        # At most one default address per user.
        Index(
            "uq_addresses_default_user_id",
            "user_id",
            unique=True,
            postgresql_where=text("is_default"),
        ),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    full_name: Mapped[str] = mapped_column(String(100))  # recipient
    phone: Mapped[str] = mapped_column(String(13))  # courier contact, +91 E.164
    line1: Mapped[str] = mapped_column(String(200))  # house / flat / building
    line2: Mapped[str | None] = mapped_column(String(200))  # street / area / locality
    landmark: Mapped[str | None] = mapped_column(String(120))
    city: Mapped[str] = mapped_column(String(100))
    state_code: Mapped[str] = mapped_column(String(2))  # GST state code = place of supply
    pincode: Mapped[str] = mapped_column(String(6))
    is_default: Mapped[bool] = mapped_column(default=False, server_default=text("false"))
