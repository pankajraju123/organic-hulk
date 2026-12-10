"""Cart endpoints against a real, migrated throwaway PostgreSQL database."""

import uuid
from collections.abc import Iterator
from typing import Any

import pytest
from alembic import command
from fastapi.testclient import TestClient

from app.config import Settings, get_settings
from app.core.security import create_access_token
from app.main import app
from tests.db_utils import (
    alembic_config,
    api_client,
    execute,
    fetch,
    plain_dsn,
    run,
    throwaway_database,
)
from tests.seed import Seeder

pytestmark = pytest.mark.db


@pytest.fixture(scope="module")
def cart_db_url() -> Iterator[str]:
    with throwaway_database("cart_test") as url:
        command.upgrade(alembic_config(url), "head")
        yield url


@pytest.fixture
def dsn(cart_db_url: str) -> str:
    dsn = plain_dsn(cart_db_url)
    run(execute(dsn, "TRUNCATE users, products, product_variants, inventory CASCADE"))
    return dsn


@pytest.fixture
def seed(dsn: str) -> Seeder:
    return Seeder(dsn)


@pytest.fixture
def api(cart_db_url: str, dsn: str) -> Iterator[TestClient]:
    with api_client(cart_db_url) as client:
        yield client


def _user(dsn: str, email: str = "priya@example.com") -> dict[str, str]:
    """Create a user directly and return Bearer headers for them."""
    rows = run(fetch(dsn, "INSERT INTO users (email) VALUES ($1) RETURNING id", email))
    secret = get_settings().jwt_secret.get_secret_value()
    token = create_access_token(secret, rows[0]["id"], 900)
    return {"Authorization": f"Bearer {token}"}


def _inr(amount: int) -> dict[str, object]:
    return {"amount": amount, "currency": "INR"}


def _put(api: TestClient, auth: dict[str, str], variant: uuid.UUID, qty: int) -> Any:
    return api.put(f"/api/v1/cart/items/{variant}", json={"quantity": qty}, headers=auth)


def _error(res: Any) -> str:
    return res.json()["error"]["code"]


# ── Auth ──────────────────────────────────────────────────────────────────────


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("GET", "/api/v1/cart"),
        ("PUT", f"/api/v1/cart/items/{uuid.uuid4()}"),
        ("DELETE", f"/api/v1/cart/items/{uuid.uuid4()}"),
    ],
)
def test_cart_requires_sign_in(api: TestClient, method: str, path: str) -> None:
    res = api.request(method, path, json={"quantity": 1} if method == "PUT" else None)

    assert res.status_code == 401
    assert _error(res) == "unauthenticated"


# ── Reading and totals ────────────────────────────────────────────────────────


def test_empty_cart(api: TestClient, dsn: str) -> None:
    res = api.get("/api/v1/cart", headers=_user(dsn))

    assert res.status_code == 200
    assert res.json() == {
        "items": [],
        "item_count": 0,
        "max_quantity_per_item": 10,
        "can_checkout": False,
        "delivery": "none",
        "summary": {
            "subtotal": _inr(0),
            "delivery_charge": _inr(0),
            "total": _inr(0),
            "gst_included": _inr(0),
            "free_delivery_threshold": _inr(49_900),
            "amount_to_free_delivery": _inr(49_900),
        },
    }


def test_add_item_below_free_delivery(api: TestClient, dsn: str, seed: Seeder) -> None:
    p = seed.product("cotton-tee", gst_rate_bps=500)
    variant = seed.variant(p, "TEE-M", 19_900, on_hand=8, reserved=1, options={"size": "M"})
    auth = _user(dsn)

    res = _put(api, auth, variant, 2)

    assert res.status_code == 200
    body = res.json()
    assert body["items"] == [
        {
            "variant_id": str(variant),
            "product_id": str(p),
            "product_slug": "cotton-tee",
            "product_title": "Cotton Tee",
            "variant_name": "Variant TEE-M",
            "sku": "TEE-M",
            "options": {"size": "M"},
            "quantity": 2,
            "unit_price": _inr(19_900),
            "added_unit_price": _inr(19_900),
            "price_changed": False,
            "line_total": _inr(39_800),
            "gst_included": _inr(1_895),  # 39800 * 5 / 105 = 1895.24
            "available_quantity": 7,  # 8 on hand - 1 reserved
            "max_quantity": 7,  # min(10, available)
            "status": "ok",
            "image": None,
        }
    ]
    assert body["delivery"] == "charged"
    assert body["can_checkout"] is True
    assert body["summary"] == {
        "subtotal": _inr(39_800),
        "delivery_charge": _inr(4_900),  # below ₹499
        "total": _inr(44_700),
        "gst_included": _inr(1_895 + 233),  # ₹49 delivery at the line's 5%: 233.33
        "free_delivery_threshold": _inr(49_900),
        "amount_to_free_delivery": _inr(10_100),
    }
    assert api.get("/api/v1/cart", headers=auth).json() == body  # GET matches PUT response


def test_cart_line_has_the_first_product_image(api: TestClient, dsn: str, seed: Seeder) -> None:
    p = seed.product("honey")
    variant = seed.variant(p, "HONEY-1", 44_900)
    run(
        execute(
            dsn,
            "INSERT INTO product_images (product_id, url, alt, width, height, position) VALUES"
            " ($1, '/media/products/honey-2.jpg', 'Label', 600, 600, 1),"
            " ($1, '/media/products/honey-1.jpg', 'Jar of honey', 800, 1000, 0)",
            p,
        )
    )
    item = _put(api, _user(dsn), variant, 1).json()["items"][0]
    assert item["image"] == {
        "url": "http://testserver/media/products/honey-1.jpg",
        "alt": "Jar of honey",
        "width": 800,
        "height": 1000,
    }


def test_free_delivery_at_threshold(api: TestClient, dsn: str, seed: Seeder) -> None:
    variant = seed.variant(seed.product("kurta"), "KUR-1", 49_900)

    body = _put(api, _user(dsn), variant, 1).json()

    assert body["delivery"] == "free"
    assert body["summary"]["delivery_charge"] == _inr(0)
    assert body["summary"]["total"] == _inr(49_900)
    assert body["summary"]["amount_to_free_delivery"] == _inr(0)


def test_put_sets_quantity_and_delete_removes(api: TestClient, dsn: str, seed: Seeder) -> None:
    variant = seed.variant(seed.product("mug"), "MUG-1", 29_900)
    auth = _user(dsn)

    _put(api, auth, variant, 3)
    again = _put(api, auth, variant, 3).json()  # idempotent: still 3, not 6
    assert again["items"][0]["quantity"] == 3
    assert _put(api, auth, variant, 1).json()["item_count"] == 1

    removed = api.delete(f"/api/v1/cart/items/{variant}", headers=auth)
    assert removed.status_code == 200
    assert removed.json()["items"] == []
    absent = api.delete(f"/api/v1/cart/items/{variant}", headers=auth)  # no-op
    assert absent.status_code == 200


def test_carts_are_per_user(api: TestClient, dsn: str, seed: Seeder) -> None:
    variant = seed.variant(seed.product("mug"), "MUG-1", 29_900)
    _put(api, _user(dsn, "a@example.com"), variant, 2)

    other = api.get("/api/v1/cart", headers=_user(dsn, "b@example.com")).json()

    assert other["items"] == []


# ── Limits and validation ─────────────────────────────────────────────────────


@pytest.mark.parametrize("qty", [0, -1, 11])
def test_quantity_outside_schema_bounds(api: TestClient, dsn: str, seed: Seeder, qty: int) -> None:
    variant = seed.variant(seed.product("mug"), "MUG-1", 29_900)

    res = _put(api, _user(dsn), variant, qty)

    assert res.status_code == 422
    assert _error(res) == "validation_error"


def test_configured_quantity_limit(api: TestClient, dsn: str, seed: Seeder) -> None:
    variant = seed.variant(seed.product("mug"), "MUG-1", 29_900, on_hand=50)
    app.dependency_overrides[get_settings] = lambda: Settings(max_quantity_per_item=5)
    auth = _user(dsn)

    res = _put(api, auth, variant, 6)

    assert res.status_code == 422
    assert _error(res) == "quantity_limit_exceeded"
    assert res.json()["error"]["details"][0]["meta"] == {"max_quantity": 5}
    assert _put(api, auth, variant, 5).json()["max_quantity_per_item"] == 5


def test_insufficient_stock(api: TestClient, dsn: str, seed: Seeder) -> None:
    variant = seed.variant(seed.product("mug"), "MUG-1", 29_900, on_hand=5, reserved=2)

    res = _put(api, _user(dsn), variant, 4)

    assert res.status_code == 409
    assert _error(res) == "insufficient_stock"
    assert res.json()["error"]["details"][0]["meta"] == {"available": 3}


@pytest.mark.parametrize("state", ["unknown", "inactive", "deleted", "draft_product"])
def test_unsellable_variant_cannot_be_added(
    api: TestClient, dsn: str, seed: Seeder, state: str
) -> None:
    if state == "unknown":
        variant = uuid.uuid4()
    elif state == "draft_product":
        variant = seed.variant(seed.product("draft", status="draft"), "D-1", 10_000)
    else:
        variant = seed.variant(
            seed.product("thing"),
            "T-1",
            10_000,
            active=state != "inactive",
            deleted=state == "deleted",
        )

    res = _put(api, _user(dsn), variant, 1)

    assert res.status_code == 404
    assert _error(res) == "variant_not_found"


def test_rejects_unknown_body_fields(api: TestClient, dsn: str, seed: Seeder) -> None:
    variant = seed.variant(seed.product("mug"), "MUG-1", 29_900)
    res = api.put(
        f"/api/v1/cart/items/{variant}", json={"quantity": 1, "price": 1}, headers=_user(dsn)
    )
    assert _error(res) == "validation_error"


# ── Live prices and line states ───────────────────────────────────────────────


def test_live_price_with_price_changed_flag(api: TestClient, dsn: str, seed: Seeder) -> None:
    variant = seed.variant(seed.product("mug"), "MUG-1", 29_900)
    auth = _user(dsn)
    _put(api, auth, variant, 2)

    run(execute(dsn, "UPDATE product_variants SET price_amount = 24_900"))
    item = api.get("/api/v1/cart", headers=auth).json()["items"][0]

    assert item["price_changed"] is True
    assert item["unit_price"] == _inr(24_900)  # totals always use the live price
    assert item["added_unit_price"] == _inr(29_900)
    assert item["line_total"] == _inr(49_800)
    # Changing the quantity keeps the original "added" price for the flag.
    assert _put(api, auth, variant, 1).json()["items"][0]["added_unit_price"] == _inr(29_900)


def test_line_states_exclude_lines_from_totals(api: TestClient, dsn: str, seed: Seeder) -> None:
    p = seed.product("set")
    ok = seed.variant(p, "OK", 60_000, on_hand=5)
    short = seed.variant(p, "SHORT", 10_000, on_hand=5)
    gone = seed.variant(p, "GONE", 10_000, on_hand=5)
    hidden = seed.variant(p, "HIDDEN", 10_000, on_hand=5)
    auth = _user(dsn)
    for variant, qty in [(ok, 1), (short, 3), (gone, 1), (hidden, 1)]:
        assert _put(api, auth, variant, qty).status_code == 200

    run(execute(dsn, "UPDATE inventory SET reserved = 4 WHERE variant_id = $1", short))
    run(execute(dsn, "UPDATE inventory SET on_hand = 0 WHERE variant_id = $1", gone))
    run(execute(dsn, "UPDATE product_variants SET is_active = false WHERE id = $1", hidden))
    body = api.get("/api/v1/cart", headers=auth).json()

    states = {i["sku"]: (i["status"], i["max_quantity"]) for i in body["items"]}
    assert states == {
        "OK": ("ok", 5),
        "SHORT": ("insufficient_stock", 1),
        "GONE": ("out_of_stock", 0),
        "HIDDEN": ("unavailable", 0),
    }
    assert body["can_checkout"] is False
    assert body["item_count"] == 6
    assert body["summary"]["subtotal"] == _inr(60_000)  # only the "ok" line
    assert body["delivery"] == "free"
