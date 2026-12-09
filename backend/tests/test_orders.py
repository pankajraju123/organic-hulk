"""Order placement (POST /api/v1/orders) against a real, migrated throwaway database."""

import asyncio
import re
import threading
import uuid
from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from typing import Any

import asyncpg
import pytest
from alembic import command
from fastapi.testclient import TestClient

from app.config import Settings, get_settings
from app.core.security import create_access_token
from app.main import app
from app.services import idempotency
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

ORDERS = "/api/v1/orders"


@pytest.fixture(scope="module")
def orders_db_url() -> Iterator[str]:
    with throwaway_database("orders_test") as url:
        command.upgrade(alembic_config(url), "head")
        yield url


@pytest.fixture
def dsn(orders_db_url: str) -> str:
    dsn = plain_dsn(orders_db_url)
    run(execute(dsn, "TRUNCATE users, products, product_variants, inventory CASCADE"))
    return dsn


@pytest.fixture
def seed(dsn: str) -> Seeder:
    return Seeder(dsn)


@pytest.fixture
def api(orders_db_url: str, dsn: str) -> Iterator[TestClient]:
    with api_client(orders_db_url) as client:
        app.dependency_overrides[get_settings] = lambda: Settings(seller_state_code="02")
        yield client


class Shopper:
    """A user with Bearer headers and one saved address."""

    def __init__(self, dsn: str, email: str = "priya@example.com", state_code: str = "02"):
        rows = run(fetch(dsn, "INSERT INTO users (email) VALUES ($1) RETURNING id", email))
        self.id = rows[0]["id"]
        token = create_access_token(get_settings().jwt_secret.get_secret_value(), self.id, 900)
        self.auth = {"Authorization": f"Bearer {token}"}
        self.address_id = run(
            fetch(
                dsn,
                "INSERT INTO addresses (user_id, full_name, phone, line1, city, state_code,"
                " pincode, is_default) VALUES ($1, 'Priya Sharma', '+919876543210',"
                " 'House 12, Mall Road', 'Shimla', $2, '171001', true) RETURNING id",
                self.id,
                state_code,
            )
        )[0]["id"]


def _add(api: TestClient, shopper: Shopper, variant: uuid.UUID, qty: int) -> None:
    res = api.put(f"/api/v1/cart/items/{variant}", json={"quantity": qty}, headers=shopper.auth)
    assert res.status_code == 200, res.text


def _cart_total(api: TestClient, shopper: Shopper) -> int:
    return api.get("/api/v1/cart", headers=shopper.auth).json()["summary"]["total"]["amount"]


def _place(
    api: TestClient,
    shopper: Shopper,
    method: str = "cod",
    *,
    total: int | None = None,
    key: str | None = None,
    address_id: Any = None,
) -> Any:
    body = {
        "address_id": str(address_id or shopper.address_id),
        "payment_method": method,
        "expected_total": {
            "amount": _cart_total(api, shopper) if total is None else total,
            "currency": "INR",
        },
    }
    headers = {**shopper.auth, "Idempotency-Key": key or str(uuid.uuid4())}
    return api.post(ORDERS, json=body, headers=headers)


def _inventory(dsn: str, variant: uuid.UUID) -> tuple[int, int]:
    row = run(fetch(dsn, "SELECT on_hand, reserved FROM inventory WHERE variant_id = $1", variant))
    return row[0]["on_hand"], row[0]["reserved"]


def _count(dsn: str, table: str) -> int:
    return run(fetch(dsn, f"SELECT count(*) AS n FROM {table}"))[0]["n"]


def _error(res: Any) -> str:
    return res.json()["error"]["code"]


def _inr(amount: int) -> dict[str, object]:
    return {"amount": amount, "currency": "INR"}


# ── Happy paths ──────────────────────────────────────────────────────────────


def test_cod_order_intra_state(api: TestClient, dsn: str, seed: Seeder) -> None:
    shopper = Shopper(dsn, state_code="02")  # seller is 02 Himachal → CGST + SGST
    tee = seed.variant(seed.product("tee", gst_rate_bps=500, hsn_code="6109"), "TEE-M", 59900)
    _add(api, shopper, tee, 2)

    res = _place(api, shopper, "cod")
    assert res.status_code == 201, res.text
    assert "Idempotent-Replayed" not in res.headers
    order = res.json()
    assert re.fullmatch(r"ORD-\d{4}-\d{6,}", order["number"])
    assert order["status"] == "confirmed"
    assert order["payment_method"] == "cod"
    assert order["payment_expires_at"] is None
    # ₹1,198 subtotal ≥ ₹499 → free delivery. GST in 119800 at 5% = 5705 (half-up).
    assert order["subtotal"] == _inr(119800)
    assert order["delivery_charge"] == _inr(0)
    assert order["total"] == _inr(119800)
    assert order["gst"] == {
        "total": _inr(5705),
        "cgst": _inr(2852),
        "sgst": _inr(2853),  # the odd paisa goes to SGST
        "igst": _inr(0),
        "supply_type": "intra_state",
        "seller_state_code": "02",
        "place_of_supply_state_code": "02",
        "delivery_gst_rate_bps": 500,
        "delivery_gst": _inr(0),
    }
    [item] = order["items"]
    assert item["sku"] == "TEE-M"
    assert item["title"] == "Tee - Variant TEE-M"
    assert item["hsn_code"] == "6109"
    assert item["unit_price"] == _inr(59900)
    assert item["quantity"] == 2
    assert item["gst_rate_bps"] == 500
    assert item["gst"]["total"] == _inr(5705)
    assert order["shipping_address"]["state_name"] == "Himachal Pradesh"
    assert order["shipping_address"]["pincode"] == "171001"

    assert _inventory(dsn, tee) == (8, 0)  # COD commits stock now
    stored = run(fetch(dsn, "SELECT billing_address IS NULL AS ok FROM orders"))
    assert stored[0]["ok"]
    payment = run(fetch(dsn, "SELECT provider, status, amount FROM payments"))
    assert [dict(p) for p in payment] == [
        {"provider": "cod", "status": "processing", "amount": 119800}
    ]
    cart = api.get("/api/v1/cart", headers=shopper.auth).json()
    assert cart["items"] == []  # the cart was converted; a fresh one starts empty


def test_online_order_inter_state_holds_stock(api: TestClient, dsn: str, seed: Seeder) -> None:
    shopper = Shopper(dsn, state_code="29")  # Karnataka → IGST
    mug = seed.variant(seed.product("mug", gst_rate_bps=1200), "MUG", 30000, on_hand=5)
    _add(api, shopper, mug, 3)

    before = datetime.now(UTC)
    res = _place(api, shopper, "online")
    assert res.status_code == 201, res.text
    order = res.json()
    assert order["status"] == "pending_payment"
    expires = datetime.fromisoformat(order["payment_expires_at"])
    assert before + timedelta(minutes=14) < expires < before + timedelta(minutes=16)
    assert order["total"] == _inr(90000)
    assert order["gst"]["supply_type"] == "inter_state"
    assert order["gst"]["igst"] == order["gst"]["total"] == _inr(9643)  # 90000 × 12/112
    assert order["gst"]["cgst"] == order["gst"]["sgst"] == _inr(0)

    assert _inventory(dsn, mug) == (5, 3)  # held, not committed
    assert _count(dsn, "payments") == 0  # the online payment starts in Checkout Step 2

    # Held stock is not available to anyone else.
    other = Shopper(dsn, email="ravi@example.com")
    res = api.put(f"/api/v1/cart/items/{mug}", json={"quantity": 3}, headers=other.auth)
    assert res.status_code == 409
    assert res.json()["error"]["details"][0]["meta"]["available"] == 2


def test_delivery_charge_and_gst_split_across_lines(
    api: TestClient, dsn: str, seed: Seeder
) -> None:
    shopper = Shopper(dsn, state_code="02")
    soap = seed.variant(seed.product("soap", gst_rate_bps=1800), "SOAP", 9900)
    sock = seed.variant(seed.product("sock", gst_rate_bps=500), "SOCK", 14900)
    _add(api, shopper, soap, 1)
    _add(api, shopper, sock, 1)

    order = _place(api, shopper, "cod").json()
    # Subtotal ₹248 < ₹499 → ₹49 delivery, taxed at the principal (largest) line's rate: 5%.
    assert order["subtotal"] == _inr(24800)
    assert order["delivery_charge"] == _inr(4900)
    assert order["total"] == _inr(29700)
    soap_tax, sock_tax, ship_tax = 1510, 710, 233  # 9900×18/118, 14900×5/105, 4900×5/105
    assert order["gst"]["delivery_gst_rate_bps"] == 500
    assert order["gst"]["delivery_gst"] == _inr(ship_tax)
    assert order["gst"]["total"] == _inr(soap_tax + sock_tax + ship_tax)
    # Each part splits separately; the odd paisa goes to SGST each time.
    assert order["gst"]["cgst"] == _inr(755 + 355 + 116)
    assert order["gst"]["sgst"] == _inr(755 + 355 + 117)
    rows = run(fetch(dsn, "SELECT tax_amount, shipping_tax_amount, total_amount FROM orders"))
    assert dict(rows[0]) == {
        "tax_amount": soap_tax + sock_tax + ship_tax,
        "shipping_tax_amount": ship_tax,
        "total_amount": 29700,
    }


def test_order_snapshots_survive_catalog_and_address_changes(
    api: TestClient, dsn: str, seed: Seeder
) -> None:
    shopper = Shopper(dsn)
    tee = seed.variant(seed.product("tee"), "TEE", 59900)
    _add(api, shopper, tee, 1)
    order_id = _place(api, shopper).json()["id"]

    run(execute(dsn, "UPDATE product_variants SET price_amount = 1"))
    run(execute(dsn, "DELETE FROM addresses"))
    item = run(fetch(dsn, "SELECT unit_price_amount FROM order_items"))[0]
    order = run(fetch(dsn, "SELECT shipping_address FROM orders WHERE id = $1", order_id))[0]
    assert item["unit_price_amount"] == 59900
    assert '"city": "Shimla"' in order["shipping_address"]


# ── Idempotency ──────────────────────────────────────────────────────────────


def test_same_key_and_body_replays_without_a_second_order(
    api: TestClient, dsn: str, seed: Seeder
) -> None:
    shopper = Shopper(dsn)
    tee = seed.variant(seed.product("tee"), "TEE", 59900)
    _add(api, shopper, tee, 1)
    total = _cart_total(api, shopper)

    first = _place(api, shopper, total=total, key="checkout-key-1")
    again = _place(api, shopper, total=total, key="checkout-key-1")
    assert first.status_code == again.status_code == 201
    assert again.headers["Idempotent-Replayed"] == "true"
    assert again.json() == first.json()
    assert _count(dsn, "orders") == 1
    assert _inventory(dsn, tee) == (9, 0)


def test_same_key_with_different_body_is_rejected(api: TestClient, dsn: str, seed: Seeder) -> None:
    shopper = Shopper(dsn)
    _add(api, shopper, seed.variant(seed.product("tee"), "TEE", 59900), 1)
    total = _cart_total(api, shopper)
    assert _place(api, shopper, "cod", total=total, key="checkout-key-2").status_code == 201

    res = _place(api, shopper, "online", total=total, key="checkout-key-2")
    assert res.status_code == 422
    assert _error(res) == "idempotency_key_mismatch"


def test_failed_attempt_releases_the_key(api: TestClient, dsn: str, seed: Seeder) -> None:
    shopper = Shopper(dsn)
    _add(api, shopper, seed.variant(seed.product("tee"), "TEE", 59900), 1)
    total = _cart_total(api, shopper)

    assert _error(_place(api, shopper, total=total - 1, key="checkout-key-3")) == "price_changed"
    assert _count(dsn, "idempotency_keys") == 0
    assert _place(api, shopper, total=total, key="checkout-key-3").status_code == 201


def test_key_of_an_old_order_cannot_be_reused(api: TestClient, dsn: str, seed: Seeder) -> None:
    """After the 24h key row is cleaned up, the order still owns the key: never a 2nd order."""
    shopper = Shopper(dsn)
    tee = seed.variant(seed.product("tee"), "TEE", 59900)
    _add(api, shopper, tee, 1)
    assert _place(api, shopper, key="checkout-key-4").status_code == 201
    run(execute(dsn, "DELETE FROM idempotency_keys"))

    _add(api, shopper, tee, 2)
    res = _place(api, shopper, key="checkout-key-4")
    assert res.status_code == 422
    assert _error(res) == "idempotency_key_mismatch"
    assert _count(dsn, "orders") == 1


def test_concurrent_duplicate_gets_in_progress(
    api: TestClient, dsn: str, seed: Seeder, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A second request with the same key waits for the first; past the lock timeout: 409."""
    shopper = Shopper(dsn)
    _add(api, shopper, seed.variant(seed.product("tee"), "TEE", 59900), 1)
    monkeypatch.setattr(idempotency, "LOCK_TIMEOUT_MS", 200)
    holding, release = threading.Event(), threading.Event()

    async def hold_key() -> None:  # an in-flight request: key row inserted, not committed
        conn = await asyncpg.connect(dsn)
        try:
            async with conn.transaction():
                await conn.execute(
                    "INSERT INTO idempotency_keys (user_id, key, request_method, request_path,"
                    " request_hash, expires_at) VALUES ($1, 'checkout-key-5', 'POST',"
                    " '/api/v1/orders', 'x', now() + interval '1 day')",
                    shopper.id,
                )
                holding.set()
                await asyncio.to_thread(release.wait, 10)
                raise asyncio.CancelledError  # roll back, like a failed request
        except asyncio.CancelledError:
            pass
        finally:
            await conn.close()

    holder = threading.Thread(target=lambda: asyncio.run(hold_key()))
    holder.start()
    try:
        assert holding.wait(10)
        res = _place(api, shopper, key="checkout-key-5")
        assert res.status_code == 409
        assert _error(res) == "idempotency_in_progress"
    finally:
        release.set()
        holder.join(10)
    # Once the first attempt rolled back, the key is free again.
    assert _place(api, shopper, key="checkout-key-5").status_code == 201


@pytest.mark.parametrize("key", [None, "short", "has spaces in it", "x" * 256])
def test_idempotency_key_is_required_and_validated(
    api: TestClient, dsn: str, seed: Seeder, key: str | None
) -> None:
    shopper = Shopper(dsn)
    _add(api, shopper, seed.variant(seed.product("tee"), "TEE", 59900), 1)
    body = {
        "address_id": str(shopper.address_id),
        "payment_method": "cod",
        "expected_total": _inr(59900),
    }
    headers = dict(shopper.auth) | ({"Idempotency-Key": key} if key is not None else {})
    res = api.post(ORDERS, json=body, headers=headers)
    assert res.status_code == 422
    assert _error(res) == "validation_error"
    assert res.json()["error"]["details"][0]["field"] == "Idempotency-Key"
    assert _count(dsn, "orders") == 0


# ── COD limit ────────────────────────────────────────────────────────────────


def test_cod_cap(api: TestClient, dsn: str, seed: Seeder) -> None:
    shopper = Shopper(dsn)
    _add(api, shopper, seed.variant(seed.product("shoe"), "SHOE", 100001), 2)  # ₹2,000.02

    res = _place(api, shopper, "cod")
    assert res.status_code == 422
    assert _error(res) == "cod_limit_exceeded"
    assert res.json()["error"]["details"][0]["meta"] == {"max_amount": 200000, "amount": 200002}
    assert _count(dsn, "orders") == 0

    assert _place(api, shopper, "online").status_code == 201  # online has no cap


def test_cod_allowed_at_exactly_the_cap(api: TestClient, dsn: str, seed: Seeder) -> None:
    shopper = Shopper(dsn)
    _add(api, shopper, seed.variant(seed.product("shoe"), "SHOE", 100000), 2)  # ₹2,000
    assert _place(api, shopper, "cod").status_code == 201


# ── Cart, stock and price validation ─────────────────────────────────────────


def test_empty_cart(api: TestClient, dsn: str) -> None:
    shopper = Shopper(dsn)
    res = _place(api, shopper, total=0)
    assert res.status_code == 409
    assert _error(res) == "cart_empty"


@pytest.mark.parametrize(
    ("break_it", "issue"),
    [
        ("UPDATE inventory SET on_hand = 1", "insufficient_stock"),
        ("UPDATE inventory SET reserved = on_hand", "out_of_stock"),
        ("UPDATE products SET status = 'archived'", "unavailable"),
        ("UPDATE product_variants SET is_active = false", "unavailable"),
    ],
)
def test_cart_lines_must_be_ok(
    api: TestClient, dsn: str, seed: Seeder, break_it: str, issue: str
) -> None:
    shopper = Shopper(dsn)
    tee = seed.variant(seed.product("tee"), "TEE", 59900, on_hand=5)
    _add(api, shopper, tee, 2)
    total = _cart_total(api, shopper)
    run(execute(dsn, break_it))

    res = _place(api, shopper, total=total)
    assert res.status_code == 409
    assert _error(res) == "cart_not_ready"
    [detail] = res.json()["error"]["details"]
    assert detail["field"] == "items[0]"
    assert detail["issue"] == issue
    assert detail["meta"]["variant_id"] == str(tee)
    assert _count(dsn, "orders") == 0


def test_quantity_above_the_current_cap(api: TestClient, dsn: str, seed: Seeder) -> None:
    shopper = Shopper(dsn)
    _add(api, shopper, seed.variant(seed.product("tee"), "TEE", 9900), 7)
    app.dependency_overrides[get_settings] = lambda: Settings(
        seller_state_code="02", max_quantity_per_item=5
    )

    res = _place(api, shopper)
    assert res.status_code == 409
    [detail] = res.json()["error"]["details"]
    assert detail["issue"] == "quantity_limit_exceeded"
    assert detail["meta"]["max_quantity"] == 5


def test_price_changed_is_refused_then_accepted_at_the_new_total(
    api: TestClient, dsn: str, seed: Seeder
) -> None:
    shopper = Shopper(dsn)
    tee = seed.variant(seed.product("tee"), "TEE", 59900)
    _add(api, shopper, tee, 1)
    seen_total = _cart_total(api, shopper)
    run(execute(dsn, "UPDATE product_variants SET price_amount = 64900"))

    res = _place(api, shopper, total=seen_total)
    assert res.status_code == 409
    assert _error(res) == "price_changed"
    details = res.json()["error"]["details"]
    assert details[0]["field"] == "items[0].unit_price"
    assert details[0]["meta"] == {
        "variant_id": str(tee),
        "previous_amount": 59900,
        "amount": 64900,
    }
    assert details[-1]["meta"] == {"expected_amount": 59900, "amount": 64900}
    assert _inventory(dsn, tee) == (10, 0)

    res = _place(api, shopper, total=_cart_total(api, shopper))  # the user re-confirms
    assert res.status_code == 201
    assert res.json()["items"][0]["unit_price"] == _inr(64900)


def test_client_total_is_never_trusted(api: TestClient, dsn: str, seed: Seeder) -> None:
    shopper = Shopper(dsn)
    _add(api, shopper, seed.variant(seed.product("tee"), "TEE", 59900), 1)
    res = _place(api, shopper, total=100)
    assert res.status_code == 409
    assert _error(res) == "price_changed"


def test_expected_total_currency_must_match(api: TestClient, dsn: str, seed: Seeder) -> None:
    shopper = Shopper(dsn)
    _add(api, shopper, seed.variant(seed.product("tee"), "TEE", 59900), 1)
    body = {
        "address_id": str(shopper.address_id),
        "payment_method": "cod",
        "expected_total": {"amount": 59900, "currency": "USD"},
    }
    res = api.post(ORDERS, json=body, headers={**shopper.auth, "Idempotency-Key": "k-currency"})
    assert res.status_code == 422
    assert res.json()["error"]["details"][0]["field"] == "expected_total.currency"


# ── Address, auth, configuration, body validation ────────────────────────────


def test_another_users_address_is_not_found(api: TestClient, dsn: str, seed: Seeder) -> None:
    shopper = Shopper(dsn)
    other = Shopper(dsn, email="ravi@example.com")
    _add(api, shopper, seed.variant(seed.product("tee"), "TEE", 59900), 1)

    for address_id in (other.address_id, uuid.uuid4()):
        res = _place(api, shopper, address_id=address_id)
        assert res.status_code == 404
        assert _error(res) == "address_not_found"


def test_requires_auth(api: TestClient) -> None:
    res = api.post(ORDERS, json={}, headers={"Idempotency-Key": "checkout-key-x"})
    assert res.status_code in (401, 422)
    res = api.post(
        ORDERS,
        json={
            "address_id": str(uuid.uuid4()),
            "payment_method": "cod",
            "expected_total": _inr(1),
        },
        headers={"Idempotency-Key": "checkout-key-x"},
    )
    assert res.status_code == 401
    assert _error(res) == "unauthenticated"


def test_refused_without_seller_state(api: TestClient, dsn: str, seed: Seeder) -> None:
    shopper = Shopper(dsn)
    _add(api, shopper, seed.variant(seed.product("tee"), "TEE", 59900), 1)
    app.dependency_overrides[get_settings] = lambda: Settings(seller_state_code=None)
    res = _place(api, shopper)
    assert res.status_code == 503
    assert _error(res) == "checkout_unavailable"


@pytest.mark.parametrize(
    "patch",
    [
        {"payment_method": "upi"},
        {"address_id": "not-a-uuid"},
        {"expected_total": {"amount": "59900", "currency": "INR"}},
        {"unit_price": 1},
    ],
)
def test_body_validation(api: TestClient, dsn: str, patch: dict[str, Any]) -> None:
    shopper = Shopper(dsn)
    body = {
        "address_id": str(shopper.address_id),
        "payment_method": "cod",
        "expected_total": _inr(1),
    } | patch
    res = api.post(ORDERS, json=body, headers={**shopper.auth, "Idempotency-Key": "k-body-1"})
    assert res.status_code == 422
    assert _error(res) == "validation_error"


def test_order_and_cart_conversion_are_atomic_with_stock(
    api: TestClient, dsn: str, seed: Seeder
) -> None:
    """Two lines, the second fails validation: nothing is written for either."""
    shopper = Shopper(dsn)
    a = seed.variant(seed.product("a"), "A", 9900, on_hand=5)
    b = seed.variant(seed.product("b"), "B", 9900, on_hand=5)
    _add(api, shopper, a, 2)
    _add(api, shopper, b, 2)
    total = _cart_total(api, shopper)
    run(execute(dsn, "UPDATE inventory SET on_hand = 1 WHERE variant_id = $1", b))

    assert _error(_place(api, shopper, total=total)) == "cart_not_ready"
    assert _inventory(dsn, a) == (5, 0)
    assert _count(dsn, "orders") == 0
    assert len(api.get("/api/v1/cart", headers=shopper.auth).json()["items"]) == 2
