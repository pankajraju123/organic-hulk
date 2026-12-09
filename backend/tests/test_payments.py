"""Checkout Step 2 against a real throwaway DB: online payment (simulated gateway), signed
webhooks, unpaid-order expiry, cancellation, and order history."""

import json
import re
import uuid
from collections.abc import Iterator
from typing import Any

import pytest
from alembic import command
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from app.config import Settings, get_settings
from app.main import app
from app.services.payment_providers import (
    EVENT_ID_HEADER,
    SIGNATURE_HEADER,
    SimulatedProvider,
    get_payment_provider,
    parse_razorpay_event,
    sign,
)
from app.workers.expiry import sweep_once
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
from tests.test_orders import Shopper, _add, _count, _error, _inr, _inventory, _place

pytestmark = pytest.mark.db

SETTINGS = Settings(seller_state_code="02")


@pytest.fixture(scope="module")
def db_url() -> Iterator[str]:
    with throwaway_database("payments_test") as url:
        command.upgrade(alembic_config(url), "head")
        yield url


@pytest.fixture
def dsn(db_url: str) -> str:
    dsn = plain_dsn(db_url)
    run(
        execute(
            dsn, "TRUNCATE users, products, product_variants, inventory, webhook_events CASCADE"
        )
    )
    return dsn


@pytest.fixture
def seed(dsn: str) -> Seeder:
    return Seeder(dsn)


@pytest.fixture
def api(db_url: str, dsn: str) -> Iterator[TestClient]:
    with api_client(db_url) as client:
        app.dependency_overrides[get_settings] = lambda: SETTINGS
        yield client


@pytest.fixture
def gateway() -> SimulatedProvider:
    provider = get_payment_provider(SETTINGS)
    assert isinstance(provider, SimulatedProvider)
    return provider


def _online_order(api: TestClient, dsn: str, seed: Seeder, qty: int = 2) -> tuple[Shopper, Any]:
    shopper = Shopper(dsn)
    variant = seed.variant(seed.product("mug", gst_rate_bps=1800), "MUG", 30000, on_hand=5)
    _add(api, shopper, variant, qty)
    res = _place(api, shopper, "online")
    assert res.status_code == 201, res.text
    return shopper, res.json() | {"variant_id": variant}


def _start(api: TestClient, shopper: Shopper, order_id: str, key: str | None = None) -> Any:
    headers = {**shopper.auth, "Idempotency-Key": key or str(uuid.uuid4())}
    return api.post(f"/api/v1/orders/{order_id}/payments", headers=headers)


def _cancel(api: TestClient, shopper: Shopper, order_id: str, key: str | None = None) -> Any:
    headers = {**shopper.auth, "Idempotency-Key": key or str(uuid.uuid4())}
    return api.post(f"/api/v1/orders/{order_id}/cancel", headers=headers)


def _order(api: TestClient, shopper: Shopper, order_id: str) -> Any:
    res = api.get(f"/api/v1/orders/{order_id}", headers=shopper.auth)
    assert res.status_code == 200, res.text
    return res.json()


def _press(api: TestClient, session: Any, action: str) -> Any:
    """Press a button on the simulated checkout page."""
    return api.post(f"{session['checkout_url']}/{action}", follow_redirects=False)


def _webhook(api: TestClient, raw: bytes, headers: dict[str, str], provider: str = "simulated"):
    return api.post(
        f"/api/v1/webhooks/{provider}",
        content=raw,
        headers={**headers, "Content-Type": "application/json"},
    )


def _expire(dsn: str, order_id: str) -> None:
    run(
        execute(
            dsn,
            "UPDATE orders SET reservation_expires_at = now() - interval '1 second' WHERE id = $1",
            uuid.UUID(order_id),
        )
    )


def _sweep(db_url: str) -> int:
    async def go() -> int:
        engine = create_async_engine(db_url, poolclass=NullPool)
        try:
            return await sweep_once(async_sessionmaker(engine, expire_on_commit=False))
        finally:
            await engine.dispose()

    return run(go())


# ── Starting a payment ───────────────────────────────────────────────────────


def test_start_payment_returns_a_simulated_checkout(
    api: TestClient, dsn: str, seed: Seeder
) -> None:
    shopper, order = _online_order(api, dsn, seed)
    res = _start(api, shopper, order["id"], key="pay-key-1")
    assert res.status_code == 200, res.text
    session = res.json()
    assert session["provider"] == "simulated"
    assert session["status"] == "requires_action"
    assert session["amount"] == order["total"]
    assert session["order_number"] == order["number"]
    assert session["expires_at"] == order["payment_expires_at"]
    assert session["razorpay_key_id"] is None
    assert re.fullmatch(r"order_sim[0-9a-f]{32}", session["provider_order_id"])
    assert session["checkout_url"].endswith(
        f"/api/v1/payments/simulated/{session['provider_order_id']}"
    )

    replay = _start(api, shopper, order["id"], key="pay-key-1")
    assert replay.headers["Idempotent-Replayed"] == "true"
    assert replay.json() == session
    resumed = _start(api, shopper, order["id"])  # new key: the open attempt is reused
    assert resumed.json()["payment_id"] == session["payment_id"]
    assert _count(dsn, "payments") == 1
    assert _order(api, shopper, order["id"])["payment"]["status"] == "requires_action"


def test_cod_and_other_users_orders_are_not_payable(
    api: TestClient, dsn: str, seed: Seeder
) -> None:
    shopper = Shopper(dsn)
    _add(api, shopper, seed.variant(seed.product("tee"), "TEE", 59900), 1)
    cod = _place(api, shopper, "cod").json()
    res = _start(api, shopper, cod["id"])
    assert res.status_code == 409
    assert _error(res) == "order_not_payable"

    other = Shopper(dsn, email="ravi@example.com")
    assert _error(_start(api, other, cod["id"])) == "order_not_found"
    assert _error(_start(api, shopper, str(uuid.uuid4()))) == "order_not_found"


def test_payment_window_expired(api: TestClient, dsn: str, seed: Seeder) -> None:
    shopper, order = _online_order(api, dsn, seed)
    _expire(dsn, order["id"])
    res = _start(api, shopper, order["id"])
    assert res.status_code == 409
    assert _error(res) == "payment_window_expired"


def test_start_payment_requires_idempotency_key(api: TestClient, dsn: str, seed: Seeder) -> None:
    shopper, order = _online_order(api, dsn, seed)
    res = api.post(f"/api/v1/orders/{order['id']}/payments", headers=shopper.auth)
    assert res.status_code == 422


# ── Simulated checkout page ──────────────────────────────────────────────────


def test_simulated_pay_commits_the_held_stock(api: TestClient, dsn: str, seed: Seeder) -> None:
    shopper, order = _online_order(api, dsn, seed, qty=2)
    assert _inventory(dsn, order["variant_id"]) == (5, 2)
    session = _start(api, shopper, order["id"]).json()

    page = api.get(session["checkout_url"])
    assert page.status_code == 200
    assert "text/html" in page.headers["content-type"]
    assert order["number"] in page.text
    assert "Pay ₹600" in page.text and "Simulated gateway" in page.text

    res = _press(api, session, "succeed")
    assert res.status_code == 303
    assert res.headers["location"] == session["checkout_url"]

    paid = _order(api, shopper, order["id"])
    assert paid["status"] == "paid"
    assert paid["payment"]["status"] == "succeeded"
    assert paid["refund_due"] is False
    assert _inventory(dsn, order["variant_id"]) == (3, 0)  # held units left the warehouse
    pay = run(fetch(dsn, "SELECT provider, provider_payment_id FROM payments"))[0]
    assert pay["provider"] == "simulated" and pay["provider_payment_id"].startswith("pay_sim")
    event = run(fetch(dsn, "SELECT status, signature_verified, event_type FROM webhook_events"))
    assert [dict(e) for e in event] == [
        {"status": "processed", "signature_verified": True, "event_type": "payment.captured"}
    ]
    after = api.get(session["checkout_url"]).text
    assert "Payment successful" in after and "<form" not in after


@pytest.mark.parametrize("action", ["fail", "cancel"])
def test_simulated_fail_or_cancel_releases_the_hold(
    api: TestClient, dsn: str, seed: Seeder, action: str
) -> None:
    shopper, order = _online_order(api, dsn, seed, qty=2)
    session = _start(api, shopper, order["id"]).json()
    assert _press(api, session, action).status_code == 303

    cancelled = _order(api, shopper, order["id"])
    assert cancelled["status"] == "cancelled"
    assert cancelled["cancellation_reason"] == "payment_failed"
    assert cancelled["cancelled_at"] is not None
    assert cancelled["payment"]["status"] == "failed"
    assert _inventory(dsn, order["variant_id"]) == (5, 0)
    reason = "payment_cancelled" if action == "cancel" else "payment_failed"
    raw = run(fetch(dsn, "SELECT raw_last_event FROM payments"))[0]["raw_last_event"]
    assert json.loads(raw)["payload"]["payment"]["entity"]["error_reason"] == reason
    # The gateway lets the customer retry; a later capture revives the order (stock allows).
    assert _press(api, session, "succeed").status_code == 303
    assert _order(api, shopper, order["id"])["status"] == "paid"
    assert _inventory(dsn, order["variant_id"]) == (3, 0)


def test_simulated_routes_hidden_when_using_razorpay(
    api: TestClient, dsn: str, seed: Seeder
) -> None:
    shopper, order = _online_order(api, dsn, seed)
    session = _start(api, shopper, order["id"]).json()
    app.dependency_overrides[get_settings] = lambda: Settings(
        seller_state_code="02",
        payment_provider="razorpay",
        razorpay_key_id="rzp_test_x",
        razorpay_key_secret="secret",
        razorpay_webhook_secret="whsecret",
    )
    assert api.get(session["checkout_url"]).status_code == 404
    assert _press(api, session, "succeed").status_code == 404
    assert _error(_webhook(api, b"{}", {}, "simulated")) == "not_found"


def test_unknown_simulated_payment(api: TestClient) -> None:
    res = api.get(f"/api/v1/payments/simulated/order_sim{'0' * 32}")
    assert res.status_code == 404
    assert _error(res) == "payment_not_found"
    assert api.get("/api/v1/payments/simulated/not-an-id").status_code == 422


# ── Webhooks: signature, dedupe, idempotent processing ───────────────────────


def test_webhook_duplicate_and_replayed_events(
    api: TestClient, dsn: str, seed: Seeder, gateway: SimulatedProvider
) -> None:
    shopper, order = _online_order(api, dsn, seed, qty=2)
    session = _start(api, shopper, order["id"]).json()
    raw, headers = gateway.build_event(
        session["provider_order_id"], session["amount"]["amount"], "INR", "succeed"
    )

    assert _webhook(api, raw, headers).json() == {"status": "processed"}
    assert _webhook(api, raw, headers).json() == {"status": "duplicate"}  # same event id
    # The same body under a new event id (a replay): stored, but changes nothing.
    replay = {**headers, EVENT_ID_HEADER: "evt_replayed_1"}
    assert _webhook(api, raw, replay).json() == {"status": "ignored"}
    assert _inventory(dsn, order["variant_id"]) == (3, 0)
    assert _count(dsn, "webhook_events") == 2
    # A late failure for a paid attempt is ignored too.
    raw_fail, h_fail = gateway.build_event(
        session["provider_order_id"], session["amount"]["amount"], "INR", "fail"
    )
    assert _webhook(api, raw_fail, h_fail).json() == {"status": "ignored"}
    assert _order(api, shopper, order["id"])["status"] == "paid"


@pytest.mark.parametrize(
    ("tamper", "code"),
    [
        (lambda raw, h: (raw + b" ", h), "invalid_signature"),
        (lambda raw, h: (raw, {**h, SIGNATURE_HEADER: "0" * 64}), "invalid_signature"),
        (lambda raw, h: (raw, {EVENT_ID_HEADER: h[EVENT_ID_HEADER]}), "invalid_signature"),
        (lambda raw, h: (raw, {SIGNATURE_HEADER: h[SIGNATURE_HEADER]}), "invalid_webhook"),
    ],
)
def test_webhook_rejects_unverified_events(
    api: TestClient, dsn: str, seed: Seeder, gateway: SimulatedProvider, tamper: Any, code: str
) -> None:
    shopper, order = _online_order(api, dsn, seed)
    session = _start(api, shopper, order["id"]).json()
    raw, headers = tamper(
        *gateway.build_event(
            session["provider_order_id"], order["total"]["amount"], "INR", "succeed"
        )
    )
    res = _webhook(api, raw, headers)
    assert res.status_code == 400
    assert _error(res) == code
    assert _count(dsn, "webhook_events") == 0
    assert _order(api, shopper, order["id"])["status"] == "pending_payment"


def test_webhook_signed_with_another_secret_is_rejected(
    api: TestClient, dsn: str, seed: Seeder
) -> None:
    forger = SimulatedProvider("not-the-real-secret")
    shopper, order = _online_order(api, dsn, seed)
    session = _start(api, shopper, order["id"]).json()
    raw, headers = forger.build_event(session["provider_order_id"], 60000, "INR", "succeed")
    assert _error(_webhook(api, raw, headers)) == "invalid_signature"


def test_webhook_for_unconfigured_or_unknown_provider(api: TestClient) -> None:
    assert _webhook(api, b"{}", {}, "razorpay").status_code == 404
    assert _webhook(api, b"{}", {}, "paypal").status_code == 422


def test_webhook_amount_mismatch_is_not_applied(
    api: TestClient, dsn: str, seed: Seeder, gateway: SimulatedProvider
) -> None:
    shopper, order = _online_order(api, dsn, seed)
    session = _start(api, shopper, order["id"]).json()
    raw, headers = gateway.build_event(session["provider_order_id"], 1, "INR", "succeed")
    assert _webhook(api, raw, headers).json() == {"status": "ignored"}
    assert _order(api, shopper, order["id"])["status"] == "pending_payment"
    row = run(fetch(dsn, "SELECT status, last_error FROM webhook_events"))[0]
    assert row["status"] == "failed" and "amount" in row["last_error"]


def test_webhook_unknown_order_and_unhandled_event(
    api: TestClient, gateway: SimulatedProvider
) -> None:
    raw, headers = gateway.build_event(f"order_sim{'1' * 32}", 100, "INR", "succeed")
    assert _webhook(api, raw, headers).json() == {"status": "ignored"}
    body = json.dumps({"event": "refund.created", "payload": {}}).encode()
    headers = {SIGNATURE_HEADER: sign(gateway._secret, body), EVENT_ID_HEADER: "evt_other"}
    assert _webhook(api, body, headers).json() == {"status": "ignored"}


def test_razorpay_format_parser() -> None:
    """Razorpay's documented shape: order.paid with payment + order entities."""
    body = json.dumps(
        {
            "entity": "event",
            "event": "order.paid",
            "contains": ["payment", "order"],
            "payload": {
                "payment": {
                    "entity": {
                        "id": "pay_ABC",
                        "amount": 50000,
                        "currency": "INR",
                        "order_id": "order_XYZ",
                        "status": "captured",
                    }
                },
                "order": {"entity": {"id": "order_XYZ", "status": "paid"}},
            },
        }
    ).encode()
    headers = {SIGNATURE_HEADER: sign("whsec", body), EVENT_ID_HEADER: "evt_1"}
    event = parse_razorpay_event("whsec", body, headers)
    assert (event.outcome, event.provider_order_id, event.provider_payment_id) == (
        "succeeded",
        "order_XYZ",
        "pay_ABC",
    )
    assert (event.amount, event.currency) == (50000, "INR")


# ── Late payment after expiry ────────────────────────────────────────────────


def test_late_payment_revives_an_expired_order_when_stock_allows(
    api: TestClient, db_url: str, dsn: str, seed: Seeder
) -> None:
    shopper, order = _online_order(api, dsn, seed, qty=2)
    session = _start(api, shopper, order["id"]).json()
    _expire(dsn, order["id"])
    assert _sweep(db_url) == 1
    assert _inventory(dsn, order["variant_id"]) == (5, 0)

    _press(api, session, "succeed")  # the gateway captured it anyway
    revived = _order(api, shopper, order["id"])
    assert revived["status"] == "paid"
    assert revived["cancellation_reason"] is None and revived["cancelled_at"] is None
    assert _inventory(dsn, order["variant_id"]) == (3, 0)


def test_late_payment_without_stock_is_flagged_for_refund(
    api: TestClient, db_url: str, dsn: str, seed: Seeder
) -> None:
    shopper, order = _online_order(api, dsn, seed, qty=2)
    session = _start(api, shopper, order["id"]).json()
    _expire(dsn, order["id"])
    _sweep(db_url)
    run(execute(dsn, "UPDATE inventory SET on_hand = 1"))  # sold elsewhere meanwhile

    _press(api, session, "succeed")
    stuck = _order(api, shopper, order["id"])
    assert stuck["status"] == "cancelled"
    assert stuck["payment"]["status"] == "succeeded"
    assert stuck["refund_due"] is True
    assert _inventory(dsn, order["variant_id"]) == (1, 0)
    note = run(fetch(dsn, "SELECT last_error FROM webhook_events"))[0]["last_error"]
    assert "refund due" in note


# ── 15-minute expiry ─────────────────────────────────────────────────────────


def test_expiry_releases_held_stock_only_for_overdue_unpaid_orders(
    api: TestClient, db_url: str, dsn: str, seed: Seeder
) -> None:
    shopper = Shopper(dsn)
    mug = seed.variant(seed.product("mug"), "MUG", 30000, on_hand=10)
    _add(api, shopper, mug, 2)
    overdue = _place(api, shopper, "online").json()
    _start(api, shopper, overdue["id"])
    _add(api, shopper, mug, 3)
    fresh = _place(api, shopper, "online").json()
    _add(api, shopper, mug, 1)
    cod = _place(api, shopper, "cod").json()
    assert _inventory(dsn, mug) == (9, 5)

    _expire(dsn, overdue["id"])
    assert _sweep(db_url) == 1
    assert _sweep(db_url) == 0  # nothing left to do

    expired = _order(api, shopper, overdue["id"])
    assert expired["status"] == "cancelled"
    assert expired["cancellation_reason"] == "payment_expired"
    assert expired["payment"]["status"] == "failed"
    assert _order(api, shopper, fresh["id"])["status"] == "pending_payment"
    assert _order(api, shopper, cod["id"])["status"] == "confirmed"
    assert _inventory(dsn, mug) == (9, 3)  # only the overdue hold of 2 was released


def test_paid_order_is_never_expired(api: TestClient, db_url: str, dsn: str, seed: Seeder) -> None:
    shopper, order = _online_order(api, dsn, seed)
    _press(api, _start(api, shopper, order["id"]).json(), "succeed")
    _expire(dsn, order["id"])
    assert _sweep(db_url) == 0
    assert _order(api, shopper, order["id"])["status"] == "paid"


# ── Customer cancel ──────────────────────────────────────────────────────────


def test_cancel_pending_online_order_releases_the_hold(
    api: TestClient, dsn: str, seed: Seeder
) -> None:
    shopper, order = _online_order(api, dsn, seed, qty=2)
    _start(api, shopper, order["id"])
    res = _cancel(api, shopper, order["id"], key="cancel-key-1")
    assert res.status_code == 200, res.text
    body = res.json()
    assert body["status"] == "cancelled"
    assert body["cancellation_reason"] == "customer"
    assert body["payment"]["status"] == "failed"
    assert _inventory(dsn, order["variant_id"]) == (5, 0)

    replay = _cancel(api, shopper, order["id"], key="cancel-key-1")
    assert replay.headers["Idempotent-Replayed"] == "true"
    again = _cancel(api, shopper, order["id"])  # new key: already cancelled, unchanged
    assert again.status_code == 200
    assert again.json()["cancelled_at"] == body["cancelled_at"]
    assert _inventory(dsn, order["variant_id"]) == (5, 0)
    assert _error(_start(api, shopper, order["id"])) == "order_not_payable"


def test_cancel_cod_order_restocks(api: TestClient, dsn: str, seed: Seeder) -> None:
    shopper = Shopper(dsn)
    tee = seed.variant(seed.product("tee"), "TEE", 59900, on_hand=5)
    _add(api, shopper, tee, 2)
    order = _place(api, shopper, "cod").json()
    assert _inventory(dsn, tee) == (3, 0)

    body = _cancel(api, shopper, order["id"]).json()
    assert body["status"] == "cancelled"
    assert body["payment"] == {**order["payment"], "status": "failed"}
    assert _inventory(dsn, tee) == (5, 0)


def test_paid_order_cannot_be_cancelled(api: TestClient, dsn: str, seed: Seeder) -> None:
    shopper, order = _online_order(api, dsn, seed)
    _press(api, _start(api, shopper, order["id"]).json(), "succeed")
    res = _cancel(api, shopper, order["id"])
    assert res.status_code == 409
    assert _error(res) == "order_not_cancellable"
    assert res.json()["error"]["details"][0]["meta"] == {"status": "paid"}
    assert _count(dsn, "idempotency_keys") == 2  # placement + payment; the failure released


def test_cancel_scoping_and_key(api: TestClient, dsn: str, seed: Seeder) -> None:
    shopper, order = _online_order(api, dsn, seed)
    other = Shopper(dsn, email="ravi@example.com")
    assert _error(_cancel(api, other, order["id"])) == "order_not_found"
    res = api.post(f"/api/v1/orders/{order['id']}/cancel", headers=shopper.auth)
    assert res.status_code == 422
    assert _order(api, shopper, order["id"])["status"] == "pending_payment"


# ── History ──────────────────────────────────────────────────────────────────


def test_order_list_is_paginated_and_user_scoped(api: TestClient, dsn: str, seed: Seeder) -> None:
    shopper = Shopper(dsn)
    tee = seed.variant(seed.product("tee"), "TEE", 59900)
    numbers = []
    for qty in (1, 2, 3):
        _add(api, shopper, tee, qty)
        numbers.append(_place(api, shopper, "online").json()["number"])
    other = Shopper(dsn, email="ravi@example.com")
    _add(api, other, tee, 1)
    _place(api, other, "cod")

    first = api.get("/api/v1/orders?limit=2", headers=shopper.auth).json()
    assert [o["number"] for o in first["data"]] == numbers[:0:-1]  # newest first
    assert first["data"][0]["item_count"] == 3
    assert first["data"][0]["first_item_title"] == "Tee - Variant TEE"
    assert first["data"][0]["total"] == _inr(179700)
    assert first["next_cursor"]
    second = api.get(
        "/api/v1/orders", params={"limit": 2, "cursor": first["next_cursor"]}, headers=shopper.auth
    ).json()
    assert [o["number"] for o in second["data"]] == numbers[:1]
    assert second["next_cursor"] is None

    assert len(api.get("/api/v1/orders", headers=other.auth).json()["data"]) == 1
    bad = api.get("/api/v1/orders?cursor=nope", headers=shopper.auth)
    assert bad.status_code == 422 and _error(bad) == "invalid_cursor"
    assert api.get("/api/v1/orders?limit=101", headers=shopper.auth).status_code == 422
    assert api.get("/api/v1/orders").status_code == 401


def test_order_detail(api: TestClient, dsn: str, seed: Seeder) -> None:
    shopper = Shopper(dsn)
    _add(api, shopper, seed.variant(seed.product("tee"), "TEE", 59900), 1)
    placed = _place(api, shopper, "cod").json()
    detail = _order(api, shopper, placed["id"])
    assert detail == placed  # placement already returns the full order
    assert detail["payment"]["provider"] == "cod"
    assert detail["refund_due"] is False

    other = Shopper(dsn, email="ravi@example.com")
    res = api.get(f"/api/v1/orders/{placed['id']}", headers=other.auth)
    assert res.status_code == 404 and _error(res) == "order_not_found"
    assert api.get("/api/v1/orders/not-a-uuid", headers=shopper.auth).status_code == 422
