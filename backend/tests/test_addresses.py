"""Address book endpoints against a real, migrated throwaway PostgreSQL database."""

import uuid
from collections.abc import Iterator
from typing import Any

import pytest
from alembic import command
from fastapi.testclient import TestClient

from app.config import get_settings
from app.core.security import create_access_token
from tests.db_utils import (
    alembic_config,
    api_client,
    execute,
    fetch,
    plain_dsn,
    run,
    throwaway_database,
)

pytestmark = pytest.mark.db

URL = "/api/v1/addresses"
HOME = {
    "full_name": "  Priya   Sharma ",
    "phone": "98765 43210",
    "line1": "House 12, Mall Road",
    "line2": "Lakkar Bazaar",
    "landmark": "Near Ridge Ground",
    "city": "Shimla",
    "state_code": "02",
    "pincode": "171001",
}
WORK = HOME | {
    "line1": "Office 4, IT Park",
    "city": "Mohali",
    "state_code": "03",
    "pincode": "160062",
}


@pytest.fixture(scope="module")
def db_url() -> Iterator[str]:
    with throwaway_database("address_test") as url:
        command.upgrade(alembic_config(url), "head")
        yield url


@pytest.fixture
def dsn(db_url: str) -> str:
    dsn = plain_dsn(db_url)
    run(execute(dsn, "TRUNCATE users CASCADE"))
    return dsn


@pytest.fixture
def api(db_url: str, dsn: str) -> Iterator[TestClient]:
    with api_client(db_url) as client:
        yield client


def _user(dsn: str, email: str = "priya@example.com") -> dict[str, str]:
    rows = run(fetch(dsn, "INSERT INTO users (email) VALUES ($1) RETURNING id", email))
    token = create_access_token(get_settings().jwt_secret.get_secret_value(), rows[0]["id"], 900)
    return {"Authorization": f"Bearer {token}"}


def _create(api: TestClient, auth: dict[str, str], body: dict[str, Any]) -> dict[str, Any]:
    res = api.post(URL, json=body, headers=auth)
    assert res.status_code == 201, res.text
    return res.json()


def _defaults(api: TestClient, auth: dict[str, str]) -> list[str]:
    return [a["id"] for a in api.get(URL, headers=auth).json()["data"] if a["is_default"]]


def _error(res: Any) -> str:
    return res.json()["error"]["code"]


# ── CRUD ──────────────────────────────────────────────────────────────────────


def test_create_normalises_and_first_is_default(api: TestClient, dsn: str) -> None:
    created = _create(api, _user(dsn), HOME)

    assert created == {
        "id": created["id"],
        "full_name": "Priya Sharma",  # trimmed, inner spaces collapsed
        "phone": "+919876543210",  # normalised
        "line1": "House 12, Mall Road",
        "line2": "Lakkar Bazaar",
        "landmark": "Near Ridge Ground",
        "city": "Shimla",
        "state_code": "02",
        "state_name": "Himachal Pradesh",
        "pincode": "171001",
        "is_default": True,  # first address, even without is_default
    }


def test_list_get_update_delete(api: TestClient, dsn: str) -> None:
    auth = _user(dsn)
    home = _create(api, auth, HOME)
    work = _create(api, auth, WORK | {"line2": None, "landmark": None})
    assert work["is_default"] is False

    listed = api.get(URL, headers=auth).json()["data"]
    assert [a["id"] for a in listed] == [home["id"], work["id"]]  # default first
    assert api.get(f"{URL}/{work['id']}", headers=auth).json() == work

    patched = api.patch(
        f"{URL}/{home['id']}", json={"city": "Manali", "landmark": None}, headers=auth
    )
    assert patched.status_code == 200
    assert (patched.json()["city"], patched.json()["landmark"]) == ("Manali", None)
    assert patched.json()["line1"] == "House 12, Mall Road"  # untouched fields kept

    assert api.delete(f"{URL}/{work['id']}", headers=auth).status_code == 204
    assert api.get(f"{URL}/{work['id']}", headers=auth).status_code == 404
    assert [a["id"] for a in api.get(URL, headers=auth).json()["data"]] == [home["id"]]


# ── Default switching ─────────────────────────────────────────────────────────


def test_create_with_is_default_switches_default(api: TestClient, dsn: str) -> None:
    auth = _user(dsn)
    _create(api, auth, HOME)
    work = _create(api, auth, WORK | {"is_default": True})

    assert _defaults(api, auth) == [work["id"]]


def test_set_default_endpoint_is_idempotent(api: TestClient, dsn: str) -> None:
    auth = _user(dsn)
    home = _create(api, auth, HOME)
    work = _create(api, auth, WORK)

    for _ in range(2):
        res = api.post(f"{URL}/{work['id']}/default", headers=auth)
        assert res.status_code == 200
        assert res.json()["is_default"] is True
    assert _defaults(api, auth) == [work["id"]]

    api.post(f"{URL}/{home['id']}/default", headers=auth)
    assert _defaults(api, auth) == [home["id"]]


def test_deleting_default_promotes_latest_other(api: TestClient, dsn: str) -> None:
    auth = _user(dsn)
    home = _create(api, auth, HOME)
    older = _create(api, auth, WORK)
    newer = _create(api, auth, WORK | {"line1": "Shop 9, Sector 17"})
    api.patch(f"{URL}/{older['id']}", json={"landmark": "Gate 2"}, headers=auth)  # now latest

    api.delete(f"{URL}/{home['id']}", headers=auth)

    assert _defaults(api, auth) == [older["id"]]
    api.delete(f"{URL}/{older['id']}", headers=auth)
    assert _defaults(api, auth) == [newer["id"]]
    api.delete(f"{URL}/{newer['id']}", headers=auth)
    assert api.get(URL, headers=auth).json() == {"data": []}


def test_patch_cannot_change_default(api: TestClient, dsn: str) -> None:
    auth = _user(dsn)
    _create(api, auth, HOME)
    work = _create(api, auth, WORK)

    res = api.patch(f"{URL}/{work['id']}", json={"is_default": True}, headers=auth)

    assert _error(res) == "validation_error"


def test_db_allows_only_one_default_per_user(api: TestClient, dsn: str) -> None:
    import asyncpg

    auth = _user(dsn)
    home = _create(api, auth, HOME)
    with pytest.raises(asyncpg.UniqueViolationError):
        run(
            execute(
                dsn,
                "INSERT INTO addresses (user_id, full_name, phone, line1, city, state_code,"
                " pincode, is_default) SELECT user_id, 'X', phone, 'L', 'C', '02', '171001', true"
                " FROM addresses WHERE id = $1",
                uuid.UUID(home["id"]),
            )
        )


# ── Validation ────────────────────────────────────────────────────────────────


@pytest.mark.parametrize(
    ("override", "field"),
    [
        ({"pincode": "17100"}, "pincode"),
        ({"pincode": "071001"}, "pincode"),
        ({"pincode": "17100A"}, "pincode"),
        ({"state_code": "25"}, "state_code"),  # retired (merged into 26)
        ({"state_code": "28"}, "state_code"),  # old Andhra Pradesh
        ({"state_code": "99"}, "state_code"),
        ({"state_code": "2"}, "state_code"),
        ({"phone": "12345"}, "phone"),
        ({"line1": "   "}, "line1"),
        ({"full_name": ""}, "full_name"),
        ({"city": "x" * 101}, "city"),
    ],
)
def test_create_validation(api: TestClient, dsn: str, override: dict[str, str], field: str) -> None:
    res = api.post(URL, json=HOME | override, headers=_user(dsn))

    assert res.status_code == 422
    assert res.json()["error"]["details"][0]["field"] == field


def test_create_requires_fields_and_rejects_unknown(api: TestClient, dsn: str) -> None:
    auth = _user(dsn)
    missing = {k: v for k, v in HOME.items() if k != "pincode"}
    assert _error(api.post(URL, json=missing, headers=auth)) == "validation_error"
    assert _error(api.post(URL, json=HOME | {"country": "IN"}, headers=auth)) == (
        "validation_error"
    )


@pytest.mark.parametrize("body", [{}, {"city": None}, {"pincode": None}, {"pincode": "1"}])
def test_patch_validation(api: TestClient, dsn: str, body: dict[str, Any]) -> None:
    auth = _user(dsn)
    home = _create(api, auth, HOME)

    res = api.patch(f"{URL}/{home['id']}", json=body, headers=auth)

    assert res.status_code == 422


def test_address_limit(api: TestClient, dsn: str) -> None:
    auth = _user(dsn)
    _create(api, auth, HOME)
    run(
        execute(
            dsn,
            "INSERT INTO addresses (user_id, full_name, phone, line1, city, state_code, pincode)"
            " SELECT user_id, full_name, phone, line1, city, state_code, pincode"
            " FROM addresses, generate_series(1, 19)",
        )
    )

    res = api.post(URL, json=WORK, headers=auth)

    assert res.status_code == 409
    assert _error(res) == "address_limit_reached"


# ── Isolation and auth ────────────────────────────────────────────────────────


def test_other_users_addresses_are_invisible(api: TestClient, dsn: str) -> None:
    owner = _user(dsn, "owner@example.com")
    intruder = _user(dsn, "intruder@example.com")
    home = _create(api, owner, HOME)
    path = f"{URL}/{home['id']}"

    assert api.get(URL, headers=intruder).json() == {"data": []}
    for res in [
        api.get(path, headers=intruder),
        api.patch(path, json={"city": "Hacked"}, headers=intruder),
        api.post(f"{path}/default", headers=intruder),
        api.delete(path, headers=intruder),
    ]:
        assert res.status_code == 404
        assert _error(res) == "address_not_found"
    assert api.get(path, headers=owner).json() == home  # untouched


def test_unknown_id_and_bad_id(api: TestClient, dsn: str) -> None:
    auth = _user(dsn)
    assert api.get(f"{URL}/{uuid.uuid4()}", headers=auth).status_code == 404
    assert api.get(f"{URL}/not-a-uuid", headers=auth).status_code == 422


@pytest.mark.parametrize(
    ("method", "path"),
    [("GET", URL), ("POST", URL), ("PATCH", f"{URL}/{uuid.uuid4()}"),
     ("DELETE", f"{URL}/{uuid.uuid4()}"), ("POST", f"{URL}/{uuid.uuid4()}/default")],
)  # fmt: skip
def test_requires_sign_in(api: TestClient, method: str, path: str) -> None:
    res = api.request(method, path, json=HOME if method in ("POST", "PATCH") else None)

    assert res.status_code == 401


def test_states_list_is_public(api: TestClient) -> None:
    states = api.get(f"{URL}/states").json()["data"]

    assert {"code": "02", "name": "Himachal Pradesh"} in states
    assert len(states) == 36
    assert [s["code"] for s in states] == sorted(s["code"] for s in states)
    assert not {"25", "28", "97", "99"} & {s["code"] for s in states}
