"""Admin role assignment, admin-only access, and admin catalog / stock / order operations."""

import uuid
from collections.abc import Iterator
from typing import Any

import pytest
from alembic import command
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.pool import NullPool

from app import admin as admin_cli
from app.config import Settings, get_settings
from app.core.security import create_access_token
from app.main import app
from app.models import User
from app.models.enums import UserRole
from app.services.roles import apply_sign_in_role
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
from tests.test_orders import Shopper, _add, _inventory, _place

pytestmark = pytest.mark.db

SETTINGS = Settings(seller_state_code="02")


@pytest.fixture(scope="module")
def db_url() -> Iterator[str]:
    with throwaway_database("admin_test") as url:
        command.upgrade(alembic_config(url), "head")
        yield url


@pytest.fixture
def dsn(db_url: str) -> str:
    dsn = plain_dsn(db_url)
    run(execute(dsn, "TRUNCATE users, products, product_variants, inventory, categories CASCADE"))
    run(execute(dsn, "INSERT INTO categories (slug, name) VALUES ('grains-rice', 'Grains & Rice')"))
    return dsn


@pytest.fixture
def seed(dsn: str) -> Seeder:
    return Seeder(dsn)


@pytest.fixture
def api(db_url: str, dsn: str) -> Iterator[TestClient]:
    with api_client(db_url) as client:
        app.dependency_overrides[get_settings] = lambda: SETTINGS
        yield client


def _admin(dsn: str, email: str = "owner@example.com") -> dict[str, str]:
    rows = run(
        fetch(dsn, "INSERT INTO users (email, role) VALUES ($1, 'admin') RETURNING id", email)
    )
    token = create_access_token(get_settings().jwt_secret.get_secret_value(), rows[0]["id"], 900)
    return {"Authorization": f"Bearer {token}"}


def _error(res: Any) -> str:
    return res.json()["error"]["code"]


def _key() -> dict[str, str]:
    return {"Idempotency-Key": str(uuid.uuid4())}


# ── Role assignment ──────────────────────────────────────────────────────────


async def _sign_in_role(db_url: str, email: str, settings: Settings, *, created: bool) -> str:
    engine = create_async_engine(db_url, poolclass=NullPool)
    try:
        async with AsyncSession(engine, expire_on_commit=False) as session:
            user = await session.scalar(select(User).where(User.email == email))
            if user is None:
                user = User(email=email)
                session.add(user)
                await session.flush()
            await apply_sign_in_role(session, settings, user, created=created)
            await session.commit()
            return user.role
    finally:
        await engine.dispose()


def test_first_user_becomes_admin_then_customers(db_url: str, dsn: str) -> None:
    local = Settings(environment="local")
    assert run(_sign_in_role(db_url, "first@example.com", local, created=True)) == "admin"
    assert run(_sign_in_role(db_url, "second@example.com", local, created=True)) == "customer"
    # Existing accounts never become admin by the bootstrap rule, even with no admin left.
    run(execute(dsn, "UPDATE users SET role = 'customer'"))
    assert run(_sign_in_role(db_url, "second@example.com", local, created=False)) == "customer"


def test_bootstrap_is_off_when_deployed_unless_enabled(db_url: str, dsn: str) -> None:
    deployed = Settings(environment="test", admin_bootstrap_first_user=False)
    assert not deployed.first_user_admin_enabled
    assert run(_sign_in_role(db_url, "a@example.com", deployed, created=True)) == "customer"
    assert Settings(environment="test").first_user_admin_enabled  # local/test default: on


def test_admin_emails_promote_on_sign_in(db_url: str, dsn: str) -> None:
    settings = Settings(admin_emails=[" Boss@Example.com "], admin_bootstrap_first_user=False)
    assert settings.admin_emails == ["boss@example.com"]
    run(execute(dsn, "INSERT INTO users (email) VALUES ('boss@example.com')"))
    assert run(_sign_in_role(db_url, "boss@example.com", settings, created=False)) == "admin"


def test_cli_grant_revoke_and_last_admin_guard(db_url: str, dsn: str) -> None:
    run(execute(dsn, "INSERT INTO users (email) VALUES ('a@example.com'), ('b@example.com')"))

    async def go(fn, *args):  # type: ignore[no-untyped-def]
        engine = create_async_engine(db_url, poolclass=NullPool)
        try:
            async with AsyncSession(engine, expire_on_commit=False) as session:
                return await fn(session, *args)
        finally:
            await engine.dispose()

    assert run(go(admin_cli.set_role, "A@example.com", UserRole.ADMIN)).role == "admin"
    with pytest.raises(admin_cli.AdminCliError, match="last admin"):
        run(go(admin_cli.set_role, "a@example.com", UserRole.CUSTOMER))
    run(go(admin_cli.set_role, "b@example.com", UserRole.ADMIN))
    assert run(go(admin_cli.set_role, "a@example.com", UserRole.CUSTOMER)).role == "customer"
    assert [u.email for u in run(go(admin_cli.list_admins))] == ["b@example.com"]
    with pytest.raises(admin_cli.AdminCliError, match="No account"):
        run(go(admin_cli.set_role, "nobody@example.com", UserRole.ADMIN))


def test_me_reports_role(api: TestClient, dsn: str) -> None:
    assert api.get("/api/v1/me", headers=_admin(dsn)).json()["role"] == "admin"
    assert api.get("/api/v1/me", headers=Shopper(dsn).auth).json()["role"] == "customer"


# ── Access control ───────────────────────────────────────────────────────────


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("GET", "/api/v1/admin/products"),
        ("POST", "/api/v1/admin/products"),
        ("GET", f"/api/v1/admin/products/{uuid.uuid4()}"),
        ("PATCH", f"/api/v1/admin/variants/{uuid.uuid4()}"),
        ("PUT", f"/api/v1/admin/variants/{uuid.uuid4()}/stock"),
        ("GET", "/api/v1/admin/orders"),
        ("POST", f"/api/v1/admin/orders/{uuid.uuid4()}/actions"),
    ],
)
def test_admin_routes_need_an_admin(api: TestClient, dsn: str, method: str, path: str) -> None:
    anonymous = api.request(method, path, json={})
    assert anonymous.status_code == 401
    customer = api.request(method, path, json={}, headers=Shopper(dsn).auth)
    assert customer.status_code == 403
    assert _error(customer) == "admin_required"


# ── Products, variants, stock ────────────────────────────────────────────────


def _create(api: TestClient, auth: dict[str, str], **extra: Any) -> Any:
    body = {
        "slug": "red-rice",
        "title": "  Red   Rice ",
        "status": "draft",
        "gst_rate_bps": 500,
        "category_slug": "grains-rice",
        "badges": ["organic"],
        "tags": ["Unpolished"],
        "specs": [{"label": "Origin", "value": "Kerala"}],
        "unit_label": "bag",
    } | extra
    return api.post("/api/v1/admin/products", json=body, headers=auth)


def test_create_product_variant_and_stock(api: TestClient, dsn: str) -> None:
    auth = _admin(dsn)
    res = _create(api, auth)
    assert res.status_code == 201, res.text
    product = res.json()
    assert product["title"] == "Red Rice"  # whitespace normalised
    assert product["status"] == "draft"  # new products start hidden
    assert product["category"] == {"slug": "grains-rice", "name": "Grains & Rice"}
    assert product["variants"] == []
    assert api.get("/api/v1/products/red-rice").status_code == 404  # draft: not public

    res = api.post(
        f"/api/v1/admin/products/{product['id']}/variants",
        json={"sku": "RICE-RED-1KG", "name": "1 kg", "price_amount": 21900, "on_hand": 12},
        headers=auth,
    )
    assert res.status_code == 201, res.text
    [variant] = res.json()["variants"]
    assert (variant["on_hand"], variant["reserved"], variant["available"]) == (12, 0, 12)

    res = api.patch(
        f"/api/v1/admin/products/{product['id']}", json={"status": "active"}, headers=auth
    )
    assert res.json()["status"] == "active"
    public = api.get("/api/v1/products/red-rice").json()
    assert public["variants"][0]["available_quantity"] == 12

    res = api.patch(
        f"/api/v1/admin/variants/{variant['id']}", json={"price_amount": 19900}, headers=auth
    )
    assert res.json()["variants"][0]["price"] == {"amount": 19900, "currency": "INR"}
    res = api.put(
        f"/api/v1/admin/variants/{variant['id']}/stock", json={"on_hand": 3}, headers=auth
    )
    assert res.json()["variants"][0]["on_hand"] == 3

    listed = api.get("/api/v1/admin/products", params={"q": "red"}, headers=auth).json()["data"]
    assert [(p["slug"], p["variant_count"], p["available"]) for p in listed] == [("red-rice", 1, 3)]


def test_product_validation_and_conflicts(api: TestClient, dsn: str) -> None:
    auth = _admin(dsn)
    assert _create(api, auth).status_code == 201
    dup = _create(api, auth)
    assert dup.status_code == 409 and _error(dup) == "slug_taken"
    bad_cat = _create(api, auth, slug="x-1", category_slug="nope")
    assert bad_cat.status_code == 422 and _error(bad_cat) == "category_not_found"
    for extra in (
        {"slug": "Bad Slug"},
        {"gst_rate_bps": 20000},
        {"badges": ["free_money"]},
        {"gst_slab_threshold_amount": 250000},  # without the rate above
        {"price": 1},  # unknown field
    ):
        assert _create(api, auth, **extra).status_code == 422, extra
    pid = api.get("/api/v1/admin/products", headers=auth).json()["data"][0]["id"]
    assert api.patch(f"/api/v1/admin/products/{pid}", json={}, headers=auth).status_code == 422
    assert (
        api.patch(f"/api/v1/admin/products/{pid}", json={"title": None}, headers=auth).status_code
        == 422
    )
    sku = {"sku": "SKU-1", "name": "1 kg", "price_amount": 100}
    assert (
        api.post(f"/api/v1/admin/products/{pid}/variants", json=sku, headers=auth).status_code
        == 201
    )
    taken = api.post(f"/api/v1/admin/products/{pid}/variants", json=sku, headers=auth)
    assert taken.status_code == 409 and _error(taken) == "sku_taken"
    lower = sku | {"sku": "lower-case"}
    assert (
        api.post(f"/api/v1/admin/products/{pid}/variants", json=lower, headers=auth).status_code
        == 422
    )


def test_stock_cannot_go_below_reserved(api: TestClient, dsn: str, seed: Seeder) -> None:
    auth = _admin(dsn)
    shopper = Shopper(dsn)
    variant = seed.variant(seed.product("ghee"), "GHEE", 50000, on_hand=5)
    _add(api, shopper, variant, 3)
    assert _place(api, shopper, "online").status_code == 201  # holds 3
    res = api.put(f"/api/v1/admin/variants/{variant}/stock", json={"on_hand": 2}, headers=auth)
    assert res.status_code == 409
    assert _error(res) == "stock_below_reserved"
    assert res.json()["error"]["details"][0]["meta"] == {"reserved": 3}
    assert _inventory(dsn, variant) == (5, 3)


# ── Orders ───────────────────────────────────────────────────────────────────


def _action(
    api: TestClient, auth: dict[str, str], order_id: str, action: str, key: str | None = None
) -> Any:
    headers = auth | {"Idempotency-Key": key or str(uuid.uuid4())}
    return api.post(
        f"/api/v1/admin/orders/{order_id}/actions", json={"action": action}, headers=headers
    )


def test_fulfil_cod_order_marks_cash_collected(api: TestClient, dsn: str, seed: Seeder) -> None:
    auth = _admin(dsn)
    shopper = Shopper(dsn, email="priya@example.com")
    _add(api, shopper, seed.variant(seed.product("tee"), "TEE", 59900), 1)
    order = _place(api, shopper, "cod").json()

    listed = api.get("/api/v1/admin/orders", headers=auth).json()["data"]
    assert [(o["number"], o["customer_email"], o["payment_status"]) for o in listed] == [
        (order["number"], "priya@example.com", "processing")
    ]
    detail = api.get(f"/api/v1/admin/orders/{order['id']}", headers=auth).json()
    assert detail["allowed_actions"] == ["fulfill", "cancel", "delivery_failed"]
    assert detail["customer"]["email"] == "priya@example.com"

    res = _action(api, auth, order["id"], "fulfill", key="fulfil-key-1")
    assert res.status_code == 200, res.text
    assert res.json()["order"]["status"] == "fulfilled"
    assert res.json()["order"]["payment"]["status"] == "succeeded"
    assert res.json()["allowed_actions"] == []
    replay = _action(api, auth, order["id"], "fulfill", key="fulfil-key-1")
    assert replay.headers["Idempotent-Replayed"] == "true"
    again = _action(api, auth, order["id"], "cancel")
    assert again.status_code == 409 and _error(again) == "order_action_not_allowed"
    filtered = api.get("/api/v1/admin/orders", params={"status": "fulfilled"}, headers=auth)
    assert len(filtered.json()["data"]) == 1


def test_cod_delivery_failed_restocks(api: TestClient, dsn: str, seed: Seeder) -> None:
    auth = _admin(dsn)
    shopper = Shopper(dsn)
    variant = seed.variant(seed.product("tee"), "TEE", 59900, on_hand=5)
    _add(api, shopper, variant, 2)
    order = _place(api, shopper, "cod").json()
    assert _inventory(dsn, variant) == (3, 0)

    body = _action(api, auth, order["id"], "delivery_failed").json()["order"]
    assert body["status"] == "cancelled"
    assert body["cancellation_reason"] == "delivery_failed"
    assert body["payment"]["status"] == "failed"
    assert _inventory(dsn, variant) == (5, 0)


def test_seller_cancel_releases_online_hold(api: TestClient, dsn: str, seed: Seeder) -> None:
    auth = _admin(dsn)
    shopper = Shopper(dsn)
    variant = seed.variant(seed.product("mug"), "MUG", 30000, on_hand=5)
    _add(api, shopper, variant, 2)
    order = _place(api, shopper, "online").json()
    detail = api.get(f"/api/v1/admin/orders/{order['id']}", headers=auth).json()
    assert detail["allowed_actions"] == ["cancel"]  # unpaid online orders can't be fulfilled
    body = _action(api, auth, order["id"], "cancel").json()["order"]
    assert body["cancellation_reason"] == "seller"
    assert _inventory(dsn, variant) == (5, 0)
    assert _error(_action(api, auth, str(uuid.uuid4()), "cancel")) == "order_not_found"
