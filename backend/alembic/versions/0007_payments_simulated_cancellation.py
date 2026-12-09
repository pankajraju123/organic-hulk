"""payments: simulated provider, order cancellation, open-attempt and expiry indexes

Checkout Step 2 (owner, 2026-12-09):
- payments.provider may be 'simulated' (local/test fake gateway, refused in staging/production)
- orders.cancellation_reason (customer | payment_failed | payment_expired) + cancelled_at,
  set together; a cancelled order always has them
- uq_payments_open_order_id: at most one open (requires_action/processing) attempt per order
- ix_orders_pending_payment_expiry: partial index for the unpaid-order expiry sweep

Downgrade refuses while simulated payments or cancelled orders exist (data would not fit).

Revision ID: 0007
Revises: 0006
Create Date: 2026-12-09 18:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0007"
down_revision: str | None = "0006"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

_PROVIDERS_OLD = "provider IN ('razorpay', 'cod')"
_PROVIDERS_NEW = "provider IN ('razorpay', 'cod', 'simulated')"


def upgrade() -> None:
    op.drop_constraint(op.f("ck_payments_provider_allowed"), "payments", "check")
    op.create_check_constraint(op.f("ck_payments_provider_allowed"), "payments", _PROVIDERS_NEW)

    op.add_column("orders", sa.Column("cancellation_reason", sa.String(length=20), nullable=True))
    op.add_column("orders", sa.Column("cancelled_at", sa.DateTime(timezone=True), nullable=True))
    op.create_check_constraint(
        op.f("ck_orders_cancellation_reason_allowed"),
        "orders",
        "cancellation_reason IN ('customer', 'payment_failed', 'payment_expired')",
    )
    op.create_check_constraint(
        op.f("ck_orders_cancellation_complete"),
        "orders",
        "(cancelled_at IS NULL) = (cancellation_reason IS NULL)",
    )
    op.create_check_constraint(
        op.f("ck_orders_cancelled_has_reason"),
        "orders",
        "status <> 'cancelled' OR cancelled_at IS NOT NULL",
    )
    op.create_index(
        "ix_orders_pending_payment_expiry",
        "orders",
        ["reservation_expires_at"],
        postgresql_where=sa.text("status = 'pending_payment'"),
    )
    op.create_index(
        "uq_payments_open_order_id",
        "payments",
        ["order_id"],
        unique=True,
        postgresql_where=sa.text("status IN ('requires_action', 'processing')"),
    )


def downgrade() -> None:
    conn = op.get_bind()
    blocked = conn.scalar(
        sa.text(
            "SELECT (SELECT count(*) FROM payments WHERE provider = 'simulated')"
            " + (SELECT count(*) FROM orders WHERE status = 'cancelled')"
        )
    )
    if blocked:
        raise RuntimeError(
            "Refusing to downgrade 0007: simulated payments or cancelled orders exist."
        )
    op.drop_index("uq_payments_open_order_id", table_name="payments")
    op.drop_index("ix_orders_pending_payment_expiry", table_name="orders")
    op.drop_constraint(op.f("ck_orders_cancelled_has_reason"), "orders", "check")
    op.drop_constraint(op.f("ck_orders_cancellation_complete"), "orders", "check")
    op.drop_constraint(op.f("ck_orders_cancellation_reason_allowed"), "orders", "check")
    op.drop_column("orders", "cancelled_at")
    op.drop_column("orders", "cancellation_reason")
    op.drop_constraint(op.f("ck_payments_provider_allowed"), "payments", "check")
    op.create_check_constraint(op.f("ck_payments_provider_allowed"), "payments", _PROVIDERS_OLD)
