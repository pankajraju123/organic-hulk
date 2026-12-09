"""mobile otp auth

Sign-in switches from email+password to Indian mobile OTP (owner decision 2026-12-09):
- users: + phone (unique, +91 E.164 CHECK), + phone_verified_at; email and full_name become
  optional; password_hash dropped
- otp_challenges: HMAC'd one-time codes with expiry and attempt counter
- refresh_tokens: hashed, rotated tokens grouped by family for reuse detection

users.phone is NOT NULL without a default: safe because no users exist yet (nothing deployed).
Downgrade restores password_hash as '!' (unusable) and will refuse - by design - to make
email/full_name NOT NULL again while OTP-only users exist, rather than invent data.

Revision ID: 0003
Revises: 0002
Create Date: 2026-12-09 15:30:13.421412
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0003"
down_revision: str | None = "0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "otp_challenges",
        sa.Column("phone", sa.String(length=13), nullable=False),
        sa.Column("code_hash", sa.String(length=64), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("attempts", sa.Integer(), server_default="0", nullable=False),
        sa.Column("consumed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "phone ~ '^\\+91[6-9][0-9]{9}$'", name=op.f("ck_otp_challenges_phone_e164_india")
        ),
        sa.CheckConstraint("attempts >= 0", name=op.f("ck_otp_challenges_attempts_non_negative")),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_otp_challenges")),
    )
    op.create_index(
        "ix_otp_challenges_phone_created_at",
        "otp_challenges",
        ["phone", "created_at"],
        unique=False,
    )
    op.create_table(
        "refresh_tokens",
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("family_id", sa.Uuid(), nullable=False),
        sa.Column("token_hash", sa.String(length=64), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("replaced_by_id", sa.Uuid(), nullable=True),
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["replaced_by_id"],
            ["refresh_tokens.id"],
            name=op.f("fk_refresh_tokens_replaced_by_id_refresh_tokens"),
            ondelete="SET NULL",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name=op.f("fk_refresh_tokens_user_id_users"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_refresh_tokens")),
        sa.UniqueConstraint("token_hash", name=op.f("uq_refresh_tokens_token_hash")),
    )
    op.create_index(
        op.f("ix_refresh_tokens_family_id"), "refresh_tokens", ["family_id"], unique=False
    )
    op.create_index(op.f("ix_refresh_tokens_user_id"), "refresh_tokens", ["user_id"], unique=False)
    op.add_column("users", sa.Column("phone", sa.String(length=13), nullable=False))
    op.add_column(
        "users", sa.Column("phone_verified_at", sa.DateTime(timezone=True), nullable=True)
    )
    op.alter_column("users", "email", existing_type=sa.VARCHAR(length=320), nullable=True)
    op.alter_column("users", "full_name", existing_type=sa.VARCHAR(length=200), nullable=True)
    op.create_unique_constraint(op.f("uq_users_phone"), "users", ["phone"])
    op.drop_column("users", "password_hash")
    op.create_check_constraint(
        op.f("ck_users_phone_e164_india"), "users", "phone ~ '^\\+91[6-9][0-9]{9}$'"
    )


def downgrade() -> None:
    op.drop_constraint(op.f("ck_users_phone_e164_india"), "users", type_="check")
    op.add_column(
        "users", sa.Column("password_hash", sa.Text(), server_default="!", nullable=False)
    )
    op.alter_column("users", "password_hash", server_default=None)
    op.drop_constraint(op.f("uq_users_phone"), "users", type_="unique")
    op.alter_column("users", "full_name", existing_type=sa.VARCHAR(length=200), nullable=False)
    op.alter_column("users", "email", existing_type=sa.VARCHAR(length=320), nullable=False)
    op.drop_column("users", "phone_verified_at")
    op.drop_column("users", "phone")
    op.drop_index(op.f("ix_refresh_tokens_user_id"), table_name="refresh_tokens")
    op.drop_index(op.f("ix_refresh_tokens_family_id"), table_name="refresh_tokens")
    op.drop_table("refresh_tokens")
    op.drop_index("ix_otp_challenges_phone_created_at", table_name="otp_challenges")
    op.drop_table("otp_challenges")
