"""Catalog endpoints against a real, migrated throwaway PostgreSQL database."""

import json
import uuid
from collections.abc import AsyncIterator, Iterator
from datetime import UTC, datetime, timedelta

import pytest
from alembic import command
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from app.api.deps import get_session
from app.main import app
from tests.db_utils import alembic_config, execute, fetch, plain_dsn, run, throwaway_database

pytestmark = pytest.mark.db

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


@pytest.fixture(scope="module")
def catalog_db_url() -> Iterator[str]:
    with throwaway_database("catalog_test") as url:
        command.upgrade(alembic_config(url), "head")
        yield url


@pytest.fixture
def seed(catalog_db_url: str) -> Seeder:
    dsn = plain_dsn(catalog_db_url)
    run(execute(dsn, "TRUNCATE products, product_variants, inventory CASCADE"))
    return Seeder(dsn)


@pytest.fixture
def api(catalog_db_url: str) -> Iterator[TestClient]:
    # NullPool: each TestClient request runs in its own event loop, so never reuse connections.
    engine = create_async_engine(catalog_db_url, poolclass=NullPool)
    maker = async_sessionmaker(engine, expire_on_commit=False)

    async def session_override() -> AsyncIterator[AsyncSession]:
        async with maker() as session:
            yield session

    app.dependency_overrides[get_session] = session_override
    yield TestClient(app)
    app.dependency_overrides.clear()
    run(engine.dispose())


def _inr(amount: int) -> dict[str, object]:
    return {"amount": amount, "currency": "INR"}


# ── List ──────────────────────────────────────────────────────────────────────


def test_list_shows_only_visible_sellable_products(seed: Seeder, api: TestClient) -> None:
    tee = seed.product("cotton-tee")
    seed.variant(tee, "TEE-S", 49_900, on_hand=5)
    seed.variant(tee, "TEE-L", 79_900, on_hand=0)

    sold_out = seed.product("sold-out-kurta")
    seed.variant(sold_out, "KUR-M", 99_900, on_hand=3, reserved=3)  # all stock held

    for status in ("draft", "archived"):
        seed.variant(seed.product(f"{status}-item", status=status), f"{status}-1", 10_000)
    seed.variant(seed.product("deleted-item", deleted=True), "DEL-1", 10_000)
    seed.variant(seed.product("inactive-only"), "INA-1", 10_000, active=False)
    seed.variant(seed.product("deleted-variant-only"), "DV-1", 10_000, deleted=True)
    seed.product("no-variants")

    res = api.get("/api/v1/products")

    assert res.status_code == 200
    assert res.json() == {
        "data": [
            {
                "id": str(sold_out),
                "slug": "sold-out-kurta",
                "title": "Sold Out Kurta",
                "min_price": _inr(99_900),
                "max_price": _inr(99_900),
                "in_stock": False,
            },
            {
                "id": str(tee),
                "slug": "cotton-tee",
                "title": "Cotton Tee",
                "min_price": _inr(49_900),
                "max_price": _inr(79_900),
                "in_stock": True,
            },
        ],
        "next_cursor": None,
    }


def test_price_range_ignores_hidden_variants(seed: Seeder, api: TestClient) -> None:
    p = seed.product("mug")
    seed.variant(p, "MUG-1", 29_900)
    seed.variant(p, "MUG-GOLD", 1_99_900, active=False)  # hidden: must not widen the range
    seed.variant(p, "MUG-OLD", 9_900, deleted=True)

    item = api.get("/api/v1/products").json()["data"][0]

    assert (item["min_price"], item["max_price"]) == (_inr(29_900), _inr(29_900))


def test_pagination_walks_every_product_once_newest_first(seed: Seeder, api: TestClient) -> None:
    for i in range(5):
        seed.variant(seed.product(f"item-{i}"), f"SKU-{i}", 10_000 + i)
    same_time = BASE_TIME + timedelta(days=1)  # newer than all above; tie broken by id
    tie_ids = [seed.product(f"tie-{i}", created_at=same_time) for i in range(2)]
    for i, pid in enumerate(tie_ids):
        seed.variant(pid, f"TIE-{i}", 20_000)

    seen: list[str] = []
    cursor = None
    pages = 0
    while True:
        params = {"limit": 2} | ({"cursor": cursor} if cursor else {})
        body = api.get("/api/v1/products", params=params).json()
        assert len(body["data"]) <= 2
        seen += [p["slug"] for p in body["data"]]
        pages += 1
        cursor = body["next_cursor"]
        if cursor is None:
            break

    ties = [s for _, s in sorted(((str(pid), f"tie-{i}") for i, pid in enumerate(tie_ids)))]
    assert seen == ties[::-1] + [f"item-{i}" for i in range(4, -1, -1)]
    assert pages == 4  # 7 products, 2 per page


@pytest.mark.parametrize(
    ("params", "code"),
    [
        ({"limit": 0}, "validation_error"),
        ({"limit": 101}, "validation_error"),
        ({"cursor": "not-a-cursor"}, "invalid_cursor"),
        ({"cursor": "eyJjIjoiMjAyNi0xMi0wMSIsImkiOiJ4In0"}, "invalid_cursor"),  # bad id/naive
    ],
)
def test_list_rejects_bad_query(
    seed: Seeder, api: TestClient, params: dict[str, object], code: str
) -> None:
    res = api.get("/api/v1/products", params=params)

    assert res.status_code == 422
    assert res.json()["error"]["code"] == code


# ── Detail ────────────────────────────────────────────────────────────────────


def test_detail_returns_sellable_variants_with_gst_and_stock(seed: Seeder, api: TestClient) -> None:
    p = seed.product("cotton-tee", gst_rate_bps=1800, hsn_code="6109")
    large = seed.variant(p, "TEE-L", 1_18_000, on_hand=10, reserved=4, options={"size": "L"})
    small = seed.variant(p, "TEE-S", 59_000, on_hand=None, options={"size": "S"})  # no row
    seed.variant(p, "TEE-XL", 1_18_000, active=False)
    seed.variant(p, "TEE-XS", 59_000, deleted=True)

    res = api.get("/api/v1/products/cotton-tee")

    assert res.status_code == 200
    assert res.json() == {
        "id": str(p),
        "slug": "cotton-tee",
        "title": "Cotton Tee",
        "description": "About cotton-tee",
        "gst": {"prices_include_gst": True, "hsn_code": "6109", "rate_bps": 1800, "slab": None},
        "in_stock": True,
        "variants": [
            {
                "id": str(small),
                "sku": "TEE-S",
                "name": "Variant TEE-S",
                "options": {"size": "S"},
                "price": _inr(59_000),
                "gst_rate_bps": 1800,
                "gst_included": _inr(9_000),  # ₹590 incl. 18% -> ₹90
                "available_quantity": 0,
                "in_stock": False,
            },
            {
                "id": str(large),
                "sku": "TEE-L",
                "name": "Variant TEE-L",
                "options": {"size": "L"},
                "price": _inr(1_18_000),
                "gst_rate_bps": 1800,
                "gst_included": _inr(18_000),
                "available_quantity": 6,  # 10 on hand - 4 reserved
                "in_stock": True,
            },
        ],
    }


def test_detail_applies_apparel_gst_slab_per_variant(seed: Seeder, api: TestClient) -> None:
    p = seed.product("silk-saree", gst_rate_bps=500, hsn_code="5007", slab=(2_50_000, 1800))
    seed.variant(p, "SAREE-BASIC", 99_900)  # ₹999 -> 5%
    seed.variant(p, "SAREE-PREMIUM", 2_99_900)  # ₹2,999 -> taxable > ₹2,500 -> 18%

    body = api.get("/api/v1/products/silk-saree").json()

    assert body["gst"]["slab"] == {"threshold": _inr(2_50_000), "rate_above_bps": 1800}
    rates = [(v["sku"], v["gst_rate_bps"], v["gst_included"]["amount"]) for v in body["variants"]]
    assert rates == [("SAREE-BASIC", 500, 4_757), ("SAREE-PREMIUM", 1800, 45_747)]


def test_detail_fully_reserved_product_is_out_of_stock(seed: Seeder, api: TestClient) -> None:
    p = seed.product("last-piece")
    seed.variant(p, "LP-1", 49_900, on_hand=2, reserved=2)

    body = api.get("/api/v1/products/last-piece").json()

    assert body["in_stock"] is False
    assert body["variants"][0]["available_quantity"] == 0


@pytest.mark.parametrize(
    "setup",
    ["missing", "draft", "archived", "deleted", "only-inactive-variants", "no-variants"],
)
def test_detail_hidden_products_return_404(seed: Seeder, api: TestClient, setup: str) -> None:
    if setup in ("draft", "archived"):
        seed.variant(seed.product("thing", status=setup), "T-1", 10_000)
    elif setup == "deleted":
        seed.variant(seed.product("thing", deleted=True), "T-1", 10_000)
    elif setup == "only-inactive-variants":
        seed.variant(seed.product("thing"), "T-1", 10_000, active=False)
    elif setup == "no-variants":
        seed.product("thing")

    res = api.get("/api/v1/products/thing")

    assert res.status_code == 404
    assert res.json()["error"]["code"] == "product_not_found"


def test_detail_rejects_malformed_slug(seed: Seeder, api: TestClient) -> None:
    res = api.get("/api/v1/products/Bad_Slug")

    assert res.status_code == 422
    assert res.json()["error"]["details"][0]["field"] == "slug"
