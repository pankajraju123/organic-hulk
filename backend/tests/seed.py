"""Raw-SQL catalog seeding shared by DB-backed tests."""

import json
import uuid
from datetime import UTC, datetime, timedelta

from tests.db_utils import execute, fetch, run

BASE_TIME = datetime(2026, 12, 1, tzinfo=UTC)


class Seeder:
    """Inserts catalog rows with raw SQL so tests control every column (incl. created_at)."""

    def __init__(self, dsn: str) -> None:
        self.dsn = dsn
        self._minutes = 0

    def product(
        self,
        slug: str,
        *,
        status: str = "active",
        deleted: bool = False,
        gst_rate_bps: int = 1800,
        hsn_code: str | None = "6109",
        slab: tuple[int, int] | None = None,
        created_at: datetime | None = None,
    ) -> uuid.UUID:
        if created_at is None:  # each new product is one minute newer than the last
            self._minutes += 1
            created_at = BASE_TIME + timedelta(minutes=self._minutes)
        rows = run(
            fetch(
                self.dsn,
                "INSERT INTO products (slug, title, description, status, hsn_code, gst_rate_bps,"
                " gst_slab_threshold_amount, gst_rate_above_slab_bps, deleted_at, created_at)"
                " VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10) RETURNING id",
                slug,
                slug.replace("-", " ").title(),
                f"About {slug}",
                status,
                hsn_code,
                gst_rate_bps,
                slab[0] if slab else None,
                slab[1] if slab else None,
                created_at if deleted else None,
                created_at,
            )
        )
        return rows[0]["id"]

    def variant(
        self,
        product_id: uuid.UUID,
        sku: str,
        price_amount: int,
        *,
        on_hand: int | None = 10,
        reserved: int = 0,
        active: bool = True,
        deleted: bool = False,
        options: dict[str, str] | None = None,
    ) -> uuid.UUID:
        rows = run(
            fetch(
                self.dsn,
                "INSERT INTO product_variants (product_id, sku, name, options, price_amount,"
                " is_active, deleted_at) VALUES ($1, $2, $3, $4::jsonb, $5, $6, $7) RETURNING id",
                product_id,
                sku,
                f"Variant {sku}",
                json.dumps(options or {}),
                price_amount,
                active,
                BASE_TIME if deleted else None,
            )
        )
        variant_id = rows[0]["id"]
        if on_hand is not None:  # None = no inventory row at all
            run(
                execute(
                    self.dsn,
                    "INSERT INTO inventory (variant_id, on_hand, reserved) VALUES ($1, $2, $3)",
                    variant_id,
                    on_hand,
                    reserved,
                )
            )
        return variant_id
