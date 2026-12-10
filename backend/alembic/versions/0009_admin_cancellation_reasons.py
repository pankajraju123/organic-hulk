"""admin cancellation reasons: seller, delivery_failed

Admin order actions (owner, 2026-12-10): an admin may cancel an unshipped order
(`seller`) or mark a COD order as returned undelivered (`delivery_failed`).
users.role (customer | admin) already exists since 0001, so roles need no schema change.

Downgrade refuses while orders use the new reasons.

Revision ID: 0009
Revises: 0008
Create Date: 2026-12-10 14:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0009"
down_revision: str | None = "0008"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

_NAME = "ck_orders_cancellation_reason_allowed"
_OLD = "cancellation_reason IN ('customer', 'payment_failed', 'payment_expired')"
_NEW = (
    "cancellation_reason IN ('customer', 'payment_failed', 'payment_expired', 'seller',"
    " 'delivery_failed')"
)


def upgrade() -> None:
    op.drop_constraint(op.f(_NAME), "orders", type_="check")
    op.create_check_constraint(op.f(_NAME), "orders", _NEW)


def downgrade() -> None:
    used = op.get_bind().scalar(
        sa.text(
            "SELECT count(*) FROM orders WHERE cancellation_reason IN ('seller', 'delivery_failed')"
        )
    )
    if used:
        raise RuntimeError("Refusing to downgrade 0009: orders use the new cancellation reasons.")
    op.drop_constraint(op.f(_NAME), "orders", type_="check")
    op.create_check_constraint(op.f(_NAME), "orders", _OLD)
