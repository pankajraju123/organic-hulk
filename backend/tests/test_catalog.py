"""Catalog endpoints against a real, migrated throwaway PostgreSQL database."""

from collections.abc import Iterator
from datetime import timedelta

import pytest
from alembic import command
from fastapi.testclient import TestClient

from tests.db_utils import (
    alembic_config,
    api_client,
    execute,
    plain_dsn,
    run,
    throwaway_database,
)
from tests.seed import BASE_TIME, Seeder

pytestmark = pytest.mark.db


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
    with api_client(catalog_db_url) as client:
        yield client


def _inr(amount: int) -> dict[str, object]:
    return {"amount": amount, "currency": "INR"}


# ── List ──────────────────────────────────────────────────────────────────────


# Merchandising fields of a product that has none set (all optional / defaulted).
_NO_MERCH = {
    "category": None,
    "image": None,
    "badges": [],
    "short_note": None,
    "unit_label": "pack",
}


def test_list_shows_only_visible_sellable_products(seed: Seeder, api: TestClient) -> None:
    tee = seed.product("cotton-tee")
    tee_s = seed.variant(tee, "TEE-S", 49_900, on_hand=5)
    seed.variant(tee, "TEE-L", 79_900, on_hand=0)

    sold_out = seed.product("sold-out-kurta")
    kur_m = seed.variant(sold_out, "KUR-M", 99_900, on_hand=3, reserved=3)  # all stock held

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
                **_NO_MERCH,
                "variant_count": 1,
                "default_variant": {
                    "id": str(kur_m),
                    "name": "Variant KUR-M",
                    "price": _inr(99_900),
                    "available_quantity": 0,
                    "in_stock": False,
                },
            },
            {
                "id": str(tee),
                "slug": "cotton-tee",
                "title": "Cotton Tee",
                "min_price": _inr(49_900),
                "max_price": _inr(79_900),
                "in_stock": True,
                **_NO_MERCH,
                "variant_count": 2,
                "default_variant": {
                    "id": str(tee_s),
                    "name": "Variant TEE-S",
                    "price": _inr(49_900),
                    "available_quantity": 5,
                    "in_stock": True,
                },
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
        "category": None,
        "images": [],
        "badges": [],
        "tags": [],
        "short_note": None,
        "unit_label": "pack",
        "specs": [],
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
