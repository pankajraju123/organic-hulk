"""india gst split cod razorpay

Single-seller India GST (Meesho-style GST-inclusive pricing):
- products: optional price-based GST slab (threshold + above-slab rate)
- order_items/orders: CGST/SGST/IGST split, HSN snapshot, shipping GST, state codes
- orders: payment_method (online | cod), new status 'confirmed' for COD
- payments: provider limited to razorpay | cod, Razorpay provider_order_id

New NOT NULL columns without defaults are safe: no orders exist yet (nothing deployed).
Alembic does not autogenerate CHECK changes; they are written by hand below.

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-09 15:11:38.198558
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

ORDER_STATUSES_0001 = (
    "'pending_payment', 'paid', 'fulfilled', 'cancelled', 'refunded', 'partially_refunded'"
)
ORDER_STATUSES_0002 = (
    "'pending_payment', 'confirmed', 'paid', 'fulfilled', 'cancelled', 'refunded', "
    "'partially_refunded'"
)

# (constraint name, table, condition) added in this revision.
NEW_CHECKS = [
    (
        "ck_products_gst_rate_above_slab_bps_range",
        "products",
        "gst_rate_above_slab_bps BETWEEN 0 AND 10000",
    ),
    ("ck_products_gst_slab_threshold_positive", "products", "gst_slab_threshold_amount > 0"),
    (
        "ck_products_gst_slab_both_or_neither",
        "products",
        "(gst_slab_threshold_amount IS NULL) = (gst_rate_above_slab_bps IS NULL)",
    ),
    ("ck_orders_payment_method_allowed", "orders", "payment_method IN ('online', 'cod')"),
    ("ck_orders_tax_within_total", "orders", "tax_amount <= subtotal_amount + shipping_amount"),
    (
        "ck_orders_shipping_tax_within_shipping",
        "orders",
        "shipping_tax_amount BETWEEN 0 AND shipping_amount",
    ),
    (
        "ck_orders_shipping_gst_rate_bps_range",
        "orders",
        "shipping_gst_rate_bps BETWEEN 0 AND 10000",
    ),
    (
        "ck_orders_gst_split_non_negative",
        "orders",
        "cgst_amount >= 0 AND sgst_amount >= 0 AND igst_amount >= 0",
    ),
    (
        "ck_orders_gst_split_matches",
        "orders",
        "cgst_amount + sgst_amount + igst_amount = tax_amount",
    ),
    (
        "ck_orders_gst_split_matches_supply_type",
        "orders",
        "(place_of_supply_state_code = seller_state_code AND igst_amount = 0)"
        " OR (place_of_supply_state_code <> seller_state_code"
        " AND cgst_amount = 0 AND sgst_amount = 0)",
    ),
    (
        "ck_orders_gst_state_codes_format",
        "orders",
        "place_of_supply_state_code ~ '^[0-9]{2}$' AND seller_state_code ~ '^[0-9]{2}$'",
    ),
    (
        "ck_order_items_gst_split_non_negative",
        "order_items",
        "cgst_amount >= 0 AND sgst_amount >= 0 AND igst_amount >= 0",
    ),
    (
        "ck_order_items_gst_split_matches",
        "order_items",
        "cgst_amount + sgst_amount + igst_amount = tax_amount",
    ),
    ("ck_payments_provider_allowed", "payments", "provider IN ('razorpay', 'cod')"),
]

revision: str = "0002"
down_revision: str | None = "0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("order_items", sa.Column("hsn_code", sa.String(length=8), nullable=True))
    op.add_column(
        "order_items", sa.Column("cgst_amount", sa.BigInteger(), server_default="0", nullable=False)
    )
    op.add_column(
        "order_items", sa.Column("sgst_amount", sa.BigInteger(), server_default="0", nullable=False)
    )
    op.add_column(
        "order_items", sa.Column("igst_amount", sa.BigInteger(), server_default="0", nullable=False)
    )
    op.add_column("orders", sa.Column("payment_method", sa.String(length=10), nullable=False))
    op.add_column(
        "orders",
        sa.Column("shipping_tax_amount", sa.BigInteger(), server_default="0", nullable=False),
    )
    op.add_column(
        "orders",
        sa.Column("shipping_gst_rate_bps", sa.Integer(), server_default="0", nullable=False),
    )
    op.add_column(
        "orders", sa.Column("cgst_amount", sa.BigInteger(), server_default="0", nullable=False)
    )
    op.add_column(
        "orders", sa.Column("sgst_amount", sa.BigInteger(), server_default="0", nullable=False)
    )
    op.add_column(
        "orders", sa.Column("igst_amount", sa.BigInteger(), server_default="0", nullable=False)
    )
    op.add_column("orders", sa.Column("seller_state_code", sa.String(length=2), nullable=False))
    op.add_column(
        "orders", sa.Column("place_of_supply_state_code", sa.String(length=2), nullable=False)
    )
    op.add_column("payments", sa.Column("provider_order_id", sa.String(length=255), nullable=True))
    op.create_unique_constraint(
        op.f("uq_payments_provider_provider_order_id"),
        "payments",
        ["provider", "provider_order_id"],
    )
    op.add_column(
        "products", sa.Column("gst_slab_threshold_amount", sa.BigInteger(), nullable=True)
    )
    op.add_column("products", sa.Column("gst_rate_above_slab_bps", sa.Integer(), nullable=True))

    # Hand-written CHECK changes.
    op.drop_constraint(op.f("ck_orders_status_allowed"), "orders", type_="check")
    op.create_check_constraint(
        op.f("ck_orders_status_allowed"), "orders", f"status IN ({ORDER_STATUSES_0002})"
    )
    op.drop_constraint(op.f("ck_orders_tax_within_subtotal"), "orders", type_="check")
    for name, table, condition in NEW_CHECKS:
        op.create_check_constraint(op.f(name), table, condition)


def downgrade() -> None:
    for name, table, _ in reversed(NEW_CHECKS):
        op.drop_constraint(op.f(name), table, type_="check")
    op.create_check_constraint(
        op.f("ck_orders_tax_within_subtotal"), "orders", "tax_amount <= subtotal_amount"
    )
    op.drop_constraint(op.f("ck_orders_status_allowed"), "orders", type_="check")
    op.create_check_constraint(
        op.f("ck_orders_status_allowed"), "orders", f"status IN ({ORDER_STATUSES_0001})"
    )

    op.drop_column("products", "gst_rate_above_slab_bps")
    op.drop_column("products", "gst_slab_threshold_amount")
    op.drop_constraint(op.f("uq_payments_provider_provider_order_id"), "payments", type_="unique")
    op.drop_column("payments", "provider_order_id")
    op.drop_column("orders", "place_of_supply_state_code")
    op.drop_column("orders", "seller_state_code")
    op.drop_column("orders", "igst_amount")
    op.drop_column("orders", "sgst_amount")
    op.drop_column("orders", "cgst_amount")
    op.drop_column("orders", "shipping_gst_rate_bps")
    op.drop_column("orders", "shipping_tax_amount")
    op.drop_column("orders", "payment_method")
    op.drop_column("order_items", "igst_amount")
    op.drop_column("order_items", "sgst_amount")
    op.drop_column("order_items", "cgst_amount")
    op.drop_column("order_items", "hsn_code")
