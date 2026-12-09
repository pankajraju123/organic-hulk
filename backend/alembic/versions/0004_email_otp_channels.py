"""email otp channels

Owner decision 2026-12-09: sign in with email OTP now; mobile OTP (MSG91/DLT) later.
- users: phone becomes optional; CHECK has_identity (email or phone present)
- otp_challenges: phone -> destination (renamed, widened to 320), + channel ('email' | 'sms');
  existing rows become channel 'sms'; the destination CHECK depends on the channel

Downgrade: email-channel challenges are deleted (short-lived codes, nothing of value), and
making users.phone NOT NULL again refuses - by design - while email-only users exist.

Revision ID: 0004
Revises: 0003
Create Date: 2026-12-09 16:05:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0004"
down_revision: str | None = "0003"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

PHONE_E164_INDIA = "^\\+91[6-9][0-9]{9}$"
EMAIL_SHAPE = "^[^@[:space:]]+@[^@[:space:]]+\\.[^@[:space:]]+$"
DESTINATION_FORMAT = (
    f"(channel = 'email' AND destination = lower(destination) AND destination ~ '{EMAIL_SHAPE}')"
    f" OR (channel = 'sms' AND destination ~ '{PHONE_E164_INDIA}')"
)


def upgrade() -> None:
    # users: phone optional, but every user needs an email or a phone.
    op.alter_column("users", "phone", existing_type=sa.String(13), nullable=True)
    op.create_check_constraint(
        op.f("ck_users_has_identity"), "users", "email IS NOT NULL OR phone IS NOT NULL"
    )

    # otp_challenges: generic (channel, destination).
    op.drop_index("ix_otp_challenges_phone_created_at", table_name="otp_challenges")
    op.drop_constraint(op.f("ck_otp_challenges_phone_e164_india"), "otp_challenges", "check")
    op.alter_column(
        "otp_challenges",
        "phone",
        new_column_name="destination",
        existing_type=sa.String(13),
        type_=sa.String(320),
        existing_nullable=False,
    )
    op.add_column(
        "otp_challenges",
        sa.Column("channel", sa.String(10), server_default="sms", nullable=False),
    )
    op.alter_column("otp_challenges", "channel", server_default=None)
    op.create_check_constraint(
        op.f("ck_otp_challenges_channel_allowed"), "otp_challenges", "channel IN ('email', 'sms')"
    )
    op.create_check_constraint(
        op.f("ck_otp_challenges_destination_format"), "otp_challenges", DESTINATION_FORMAT
    )
    op.create_index(
        "ix_otp_challenges_channel_destination_created_at",
        "otp_challenges",
        ["channel", "destination", "created_at"],
    )


def downgrade() -> None:
    op.execute("DELETE FROM otp_challenges WHERE channel = 'email'")
    op.drop_index("ix_otp_challenges_channel_destination_created_at", table_name="otp_challenges")
    op.drop_constraint(op.f("ck_otp_challenges_destination_format"), "otp_challenges", "check")
    op.drop_constraint(op.f("ck_otp_challenges_channel_allowed"), "otp_challenges", "check")
    op.drop_column("otp_challenges", "channel")
    op.alter_column(
        "otp_challenges",
        "destination",
        new_column_name="phone",
        existing_type=sa.String(320),
        type_=sa.String(13),
        existing_nullable=False,
    )
    op.create_check_constraint(
        op.f("ck_otp_challenges_phone_e164_india"),
        "otp_challenges",
        f"phone ~ '{PHONE_E164_INDIA}'",
    )
    op.create_index("ix_otp_challenges_phone_created_at", "otp_challenges", ["phone", "created_at"])

    op.drop_constraint(op.f("ck_users_has_identity"), "users", "check")
    op.alter_column("users", "phone", existing_type=sa.String(13), nullable=False)
