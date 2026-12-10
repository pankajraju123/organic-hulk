"""catalog merchandising: categories, product images, storefront fields

Storefront redesign, step 1 (owner, 2026-12-10). Additive only:
- categories (single level, ordered by position) and products.category_id (nullable)
- product_images (https:// or API-served /media/ URLs, with width/height for layout)
- products: short_note, unit_label ('pack'), badges (CHECK: allowed values), tags (<= 12),
  specs (jsonb array of {label, value}), featured_rank (>= 0, higher first)

Downgrade refuses while categories or images exist (that data would be lost).

Revision ID: 0008
Revises: 0007
Create Date: 2026-12-10 11:09:00.989555
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0008"
down_revision: str | None = "0007"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "categories",
        sa.Column("slug", sa.String(length=80), nullable=False),
        sa.Column("name", sa.String(length=80), nullable=False),
        sa.Column("description", sa.String(length=300), nullable=True),
        sa.Column("position", sa.Integer(), server_default="0", nullable=False),
        sa.Column("is_active", sa.Boolean(), server_default=sa.text("true"), nullable=False),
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
        sa.CheckConstraint("btrim(name) <> ''", name=op.f("ck_categories_name_not_blank")),
        sa.CheckConstraint(
            "slug ~ '^[a-z0-9]+(-[a-z0-9]+)*$'", name=op.f("ck_categories_slug_format")
        ),
        sa.CheckConstraint("position >= 0", name=op.f("ck_categories_position_non_negative")),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_categories")),
        sa.UniqueConstraint("slug", name=op.f("uq_categories_slug")),
    )
    op.create_table(
        "product_images",
        sa.Column("product_id", sa.Uuid(), nullable=False),
        sa.Column("url", sa.String(length=500), nullable=False),
        sa.Column("alt", sa.String(length=200), nullable=False),
        sa.Column("width", sa.Integer(), nullable=False),
        sa.Column("height", sa.Integer(), nullable=False),
        sa.Column("position", sa.Integer(), server_default="0", nullable=False),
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
            "url ~ '^(https://|/media/)'", name=op.f("ck_product_images_url_format")
        ),
        sa.CheckConstraint("position >= 0", name=op.f("ck_product_images_position_non_negative")),
        sa.CheckConstraint(
            "width > 0 AND height > 0", name=op.f("ck_product_images_dimensions_positive")
        ),
        sa.ForeignKeyConstraint(
            ["product_id"],
            ["products.id"],
            name=op.f("fk_product_images_product_id_products"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_product_images")),
        sa.UniqueConstraint(
            "product_id", "position", name=op.f("uq_product_images_product_id_position")
        ),
    )
    op.add_column("products", sa.Column("category_id", sa.Uuid(), nullable=True))
    op.add_column("products", sa.Column("short_note", sa.String(length=160), nullable=True))
    op.add_column(
        "products",
        sa.Column("unit_label", sa.String(length=20), server_default="pack", nullable=False),
    )
    op.add_column(
        "products",
        sa.Column(
            "badges",
            postgresql.ARRAY(sa.String(length=20)),
            server_default=sa.text("'{}'"),
            nullable=False,
        ),
    )
    op.add_column(
        "products",
        sa.Column(
            "tags",
            postgresql.ARRAY(sa.String(length=40)),
            server_default=sa.text("'{}'"),
            nullable=False,
        ),
    )
    op.add_column(
        "products",
        sa.Column(
            "specs",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=sa.text("'[]'"),
            nullable=False,
        ),
    )
    op.add_column(
        "products", sa.Column("featured_rank", sa.Integer(), server_default="0", nullable=False)
    )
    op.create_index(op.f("ix_products_category_id"), "products", ["category_id"], unique=False)
    op.create_foreign_key(
        op.f("fk_products_category_id_categories"),
        "products",
        "categories",
        ["category_id"],
        ["id"],
        ondelete="RESTRICT",
    )
    op.create_check_constraint(
        op.f("ck_products_badges_allowed"),
        "products",
        "badges <@ ARRAY['organic', 'best_seller', 'bulk_save', 'new_arrival']::varchar[]",
    )
    op.create_check_constraint(
        op.f("ck_products_tags_max_12"), "products", "cardinality(tags) <= 12"
    )
    op.create_check_constraint(
        op.f("ck_products_specs_is_array"), "products", "jsonb_typeof(specs) = 'array'"
    )
    op.create_check_constraint(
        op.f("ck_products_unit_label_not_blank"), "products", "btrim(unit_label) <> ''"
    )
    op.create_check_constraint(
        op.f("ck_products_featured_rank_non_negative"), "products", "featured_rank >= 0"
    )


def downgrade() -> None:
    blocked = op.get_bind().scalar(
        sa.text("SELECT (SELECT count(*) FROM categories) + (SELECT count(*) FROM product_images)")
    )
    if blocked:
        raise RuntimeError("Refusing to downgrade 0008: categories or product images exist.")
    for name in (
        "featured_rank_non_negative",
        "unit_label_not_blank",
        "specs_is_array",
        "tags_max_12",
        "badges_allowed",
    ):
        op.drop_constraint(op.f(f"ck_products_{name}"), "products", type_="check")
    op.drop_constraint(op.f("fk_products_category_id_categories"), "products", type_="foreignkey")
    op.drop_index(op.f("ix_products_category_id"), table_name="products")
    op.drop_column("products", "featured_rank")
    op.drop_column("products", "specs")
    op.drop_column("products", "tags")
    op.drop_column("products", "badges")
    op.drop_column("products", "unit_label")
    op.drop_column("products", "short_note")
    op.drop_column("products", "category_id")
    op.drop_table("product_images")
    op.drop_table("categories")
