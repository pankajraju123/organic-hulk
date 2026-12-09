"""cart added price and quantity cap

Owner decisions 2026-12-09: cart requires sign-in; live prices with a "price changed" flag;
max quantity per item is a setting (default 10) with a DB backstop of 10.
- cart_items.added_price_amount: unit price when first added (for the flag only)
- CHECKs: quantity <= 10, added_price_amount >= 0

added_price_amount is NOT NULL without a default: safe because no carts exist yet.

Revision ID: 0005
Revises: 0004
Create Date: 2026-12-09 16:10:09.034390
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0005"
down_revision: str | None = "0004"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("cart_items", sa.Column("added_price_amount", sa.BigInteger(), nullable=False))
    op.create_check_constraint(
        op.f("ck_cart_items_quantity_within_limit"), "cart_items", "quantity <= 10"
    )
    op.create_check_constraint(
        op.f("ck_cart_items_added_price_non_negative"), "cart_items", "added_price_amount >= 0"
    )


def downgrade() -> None:
    op.drop_constraint(op.f("ck_cart_items_added_price_non_negative"), "cart_items", "check")
    op.drop_constraint(op.f("ck_cart_items_quantity_within_limit"), "cart_items", "check")
    op.drop_column("cart_items", "added_price_amount")
