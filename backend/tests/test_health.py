import asyncio

import pytest
from fastapi.testclient import TestClient

from app.config import Settings, get_settings
from app.main import app
from app.services import health as health_service

URL = "/api/v1/health"


async def _ok(_: object) -> None:
    return None


async def _fail(_: object) -> None:
    raise ConnectionError("boom")


async def _hang(_: object) -> None:
    await asyncio.sleep(5)


def test_health_ok(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(health_service, "check_postgres", _ok)
    monkeypatch.setattr(health_service, "check_redis", _ok)

    res = client.get(URL)

    assert res.status_code == 200
    assert res.json() == {"status": "ok", "checks": {"postgres": "ok", "redis": "ok"}}
    assert res.headers["X-Request-ID"]


def test_health_postgres_down_returns_error_envelope(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(health_service, "check_postgres", _fail)
    monkeypatch.setattr(health_service, "check_redis", _ok)

    res = client.get(URL, headers={"X-Request-ID": "req-123"})

    assert res.status_code == 503
    assert res.json() == {
        "error": {
            "code": "service_unavailable",
            "message": "One or more dependencies are unavailable.",
            "details": [{"field": "postgres", "issue": "unreachable"}],
            "request_id": "req-123",
        }
    }
    assert "boom" not in res.text  # internals never leak


def test_health_timeout_counts_as_unavailable(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(health_service, "check_postgres", _ok)
    monkeypatch.setattr(health_service, "check_redis", _hang)
    app.dependency_overrides[get_settings] = lambda: Settings(health_check_timeout_seconds=0.05)

    res = client.get(URL)

    assert res.status_code == 503
    assert res.json()["error"]["details"] == [{"field": "redis", "issue": "unreachable"}]


def test_unknown_route_uses_error_envelope(client: TestClient) -> None:
    res = client.get("/api/v1/does-not-exist")

    assert res.status_code == 404
    body = res.json()["error"]
    assert body["code"] == "not_found"
    assert body["request_id"] == res.headers["X-Request-ID"]


def test_invalid_request_id_header_is_replaced(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(health_service, "check_postgres", _ok)
    monkeypatch.setattr(health_service, "check_redis", _ok)

    res = client.get(URL, headers={"X-Request-ID": "bad value with spaces!"})

    assert res.headers["X-Request-ID"] != "bad value with spaces!"
