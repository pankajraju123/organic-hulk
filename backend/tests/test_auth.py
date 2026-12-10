"""Email-OTP auth endpoints against a real, migrated throwaway PostgreSQL database."""

from collections.abc import Iterator
from typing import Any

import pytest
from alembic import command
from fastapi.testclient import TestClient

from app.config import Settings, get_settings
from app.core.security import create_access_token
from app.main import app
from app.services.email import get_email_sender
from app.services.otp_delivery import OtpDeliveryError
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

EMAIL = "priya@example.com"


class FakeMailer:
    def __init__(self) -> None:
        self.sent: list[tuple[str, str]] = []
        self.fail = False

    async def send_otp(self, destination: str, code: str) -> None:
        if self.fail:
            raise OtpDeliveryError("SMTPServerDisconnected")
        self.sent.append((destination, code))

    @property
    def last_code(self) -> str:
        return self.sent[-1][1]


@pytest.fixture(scope="module")
def auth_db_url() -> Iterator[str]:
    with throwaway_database("auth_test") as url:
        command.upgrade(alembic_config(url), "head")
        yield url


@pytest.fixture
def dsn(auth_db_url: str) -> str:
    dsn = plain_dsn(auth_db_url)
    run(execute(dsn, "TRUNCATE users, otp_challenges, refresh_tokens CASCADE"))
    return dsn


@pytest.fixture
def mailer() -> FakeMailer:
    return FakeMailer()


@pytest.fixture
def settings() -> Settings:
    return Settings(otp_resend_cooldown_seconds=0)  # most tests resend freely


@pytest.fixture
def api(auth_db_url: str, dsn: str, mailer: FakeMailer, settings: Settings) -> Iterator[TestClient]:
    with api_client(auth_db_url) as client:
        app.dependency_overrides[get_email_sender] = lambda: mailer
        app.dependency_overrides[get_settings] = lambda: settings
        yield client


def _request(api: TestClient, email: str = EMAIL) -> Any:
    return api.post("/api/v1/auth/otp/email/request", json={"email": email})


def _verify(api: TestClient, code: str, email: str = EMAIL) -> Any:
    return api.post("/api/v1/auth/otp/email/verify", json={"email": email, "code": code})


def _sign_in(api: TestClient, mailer: FakeMailer, email: str = EMAIL) -> dict[str, Any]:
    assert _request(api, email).status_code == 202
    res = _verify(api, mailer.last_code, email)
    assert res.status_code == 200, res.text
    return res.json()


def _bearer(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def _error(res: Any) -> str:
    return res.json()["error"]["code"]


# ── Sign-in flow ──────────────────────────────────────────────────────────────


def test_first_sign_in_creates_user_and_me_works(api: TestClient, mailer: FakeMailer) -> None:
    res = _request(api, "  Priya@Example.COM ")

    assert res.status_code == 202
    assert res.json() == {"expires_in_seconds": 600, "resend_after_seconds": 0}
    assert mailer.sent[0][0] == EMAIL  # normalised before sending

    body = _verify(api, mailer.last_code, "PRIYA@example.com").json()
    assert body["token_type"] == "bearer"
    assert body["expires_in"] == 900
    assert body["refresh_expires_in"] == 30 * 86400
    assert body["is_new_user"] is True
    assert body["user"] == {
        "id": body["user"]["id"],
        "email": EMAIL,
        "phone": None,
        "full_name": None,
        "role": "admin",  # first user while no admin exists (bootstrap, on in test env)
    }

    me = api.get("/api/v1/me", headers=_bearer(body["access_token"]))
    assert me.status_code == 200
    assert me.json() == body["user"]


def test_second_sign_in_returns_same_user(api: TestClient, mailer: FakeMailer) -> None:
    first = _sign_in(api, mailer)
    second = _sign_in(api, mailer)

    assert second["is_new_user"] is False
    assert second["user"]["id"] == first["user"]["id"]


@pytest.mark.parametrize("email", ["not-an-email", "a@b", "two@@example.com", "sp ace@x.com"])
def test_rejects_invalid_email(api: TestClient, email: str) -> None:
    res = _request(api, email)

    assert res.status_code == 422
    assert res.json()["error"]["details"][0]["field"] == "email"


def test_phone_otp_routes_are_not_exposed_yet(api: TestClient) -> None:
    res = api.post("/api/v1/auth/otp/request", json={"phone": "9876543210"})
    assert res.status_code == 404


def test_rejects_unknown_fields_and_bad_code_format(api: TestClient) -> None:
    assert _error(api.post("/api/v1/auth/otp/email/request", json={"email": EMAIL, "x": 1})) == (
        "validation_error"
    )
    assert _verify(api, "12ab56").status_code == 422


# ── Code checks ───────────────────────────────────────────────────────────────


def test_wrong_code_counts_attempts_then_locks(api: TestClient, mailer: FakeMailer) -> None:
    _request(api)
    good = mailer.last_code
    bad = "000000" if good != "000000" else "111111"

    first = _verify(api, bad)
    assert first.status_code == 400
    assert first.json()["error"]["details"][0]["meta"] == {"attempts_remaining": 4}
    for _ in range(4):
        _verify(api, bad)

    locked = _verify(api, good)  # even the right code is refused now
    assert locked.status_code == 429
    assert _error(locked) == "otp_attempts_exceeded"


def test_expired_or_missing_code(api: TestClient, mailer: FakeMailer, dsn: str) -> None:
    assert _error(_verify(api, "123456")) == "otp_expired"  # never requested

    _request(api)
    run(execute(dsn, "UPDATE otp_challenges SET expires_at = now() - interval '1 second'"))
    assert _error(_verify(api, mailer.last_code)) == "otp_expired"


def test_code_is_single_use(api: TestClient, mailer: FakeMailer) -> None:
    _request(api)
    code = mailer.last_code
    assert _verify(api, code).status_code == 200
    assert _error(_verify(api, code)) == "otp_expired"


def test_new_code_supersedes_old_one(api: TestClient, mailer: FakeMailer) -> None:
    _request(api)
    old = mailer.last_code
    _request(api)
    new = mailer.last_code
    if old != new:  # 1-in-a-million collision would make this check meaningless
        assert _error(_verify(api, old)) == "otp_invalid"
    assert _verify(api, new).status_code == 200


def test_secrets_are_never_stored_in_plaintext(
    api: TestClient, mailer: FakeMailer, dsn: str
) -> None:
    body = _sign_in(api, mailer)

    otp_row = run(fetch(dsn, "SELECT code_hash FROM otp_challenges"))[0]
    token_row = run(fetch(dsn, "SELECT token_hash FROM refresh_tokens"))[0]
    assert mailer.last_code not in otp_row["code_hash"]
    assert token_row["token_hash"] != body["refresh_token"]


# ── Rate limits ───────────────────────────────────────────────────────────────


def test_resend_cooldown(api: TestClient, settings: Settings) -> None:
    app.dependency_overrides[get_settings] = lambda: Settings(otp_resend_cooldown_seconds=30)
    assert _request(api).status_code == 202

    res = _request(api)

    assert res.status_code == 429
    assert _error(res) == "otp_rate_limited"
    retry = int(res.headers["Retry-After"])
    assert 1 <= retry <= 30
    assert res.json()["error"]["details"][0]["meta"] == {"retry_after_seconds": retry}


def test_hourly_cap_per_destination(api: TestClient) -> None:
    app.dependency_overrides[get_settings] = lambda: Settings(
        otp_resend_cooldown_seconds=0, otp_max_sends_per_hour=3
    )
    for _ in range(3):
        assert _request(api).status_code == 202

    assert _error(_request(api)) == "otp_rate_limited"
    assert _request(api, "someone.else@example.com").status_code == 202  # others unaffected


def test_delivery_failure_returns_503(api: TestClient, mailer: FakeMailer) -> None:
    mailer.fail = True

    res = _request(api)

    assert res.status_code == 503
    assert _error(res) == "otp_delivery_failed"


# ── Tokens ────────────────────────────────────────────────────────────────────


def test_refresh_rotates_and_reuse_revokes_family(api: TestClient, mailer: FakeMailer) -> None:
    first = _sign_in(api, mailer)

    rotated = api.post("/api/v1/auth/refresh", json={"refresh_token": first["refresh_token"]})
    assert rotated.status_code == 200
    new = rotated.json()
    assert new["refresh_token"] != first["refresh_token"]
    assert api.get("/api/v1/me", headers=_bearer(new["access_token"])).status_code == 200

    reuse = api.post("/api/v1/auth/refresh", json={"refresh_token": first["refresh_token"]})
    assert _error(reuse) == "refresh_token_reused"
    # Theft response: the legitimately rotated token is revoked too.
    after = api.post("/api/v1/auth/refresh", json={"refresh_token": new["refresh_token"]})
    assert after.status_code == 401


def test_refresh_does_not_affect_other_sign_ins(api: TestClient, mailer: FakeMailer) -> None:
    mobile_app = _sign_in(api, mailer)  # e.g. Flutter app
    web = _sign_in(api, mailer)  # e.g. web BFF, separate family

    api.post("/api/v1/auth/logout", json={"refresh_token": mobile_app["refresh_token"]})

    res = api.post("/api/v1/auth/refresh", json={"refresh_token": web["refresh_token"]})
    assert res.status_code == 200


def test_logout_revokes_and_is_idempotent(api: TestClient, mailer: FakeMailer) -> None:
    body = _sign_in(api, mailer)

    logout = api.post("/api/v1/auth/logout", json={"refresh_token": body["refresh_token"]})
    assert logout.status_code == 204
    assert api.post("/api/v1/auth/logout", json={"refresh_token": "x" * 40}).status_code == 204
    res = api.post("/api/v1/auth/refresh", json={"refresh_token": body["refresh_token"]})
    assert res.status_code == 401


def test_unknown_and_expired_refresh_tokens(api: TestClient, mailer: FakeMailer, dsn: str) -> None:
    res = api.post("/api/v1/auth/refresh", json={"refresh_token": "y" * 40})
    assert _error(res) == "invalid_refresh_token"

    body = _sign_in(api, mailer)
    run(execute(dsn, "UPDATE refresh_tokens SET expires_at = now() - interval '1 second'"))
    res = api.post("/api/v1/auth/refresh", json={"refresh_token": body["refresh_token"]})
    assert _error(res) == "refresh_token_expired"


@pytest.mark.parametrize(
    ("headers", "code"),
    [
        ({}, "unauthenticated"),
        ({"Authorization": "Bearer not-a-jwt"}, "unauthenticated"),
        ({"Authorization": "Basic abc"}, "unauthenticated"),
    ],
)
def test_me_requires_valid_bearer(api: TestClient, headers: dict[str, str], code: str) -> None:
    res = api.get("/api/v1/me", headers=headers)

    assert res.status_code == 401
    assert _error(res) == code
    assert res.headers["WWW-Authenticate"] == "Bearer"


def test_me_rejects_expired_token_and_refresh_token(
    api: TestClient, mailer: FakeMailer, settings: Settings
) -> None:
    body = _sign_in(api, mailer)
    user_id = body["user"]["id"]
    expired = create_access_token(settings.jwt_secret.get_secret_value(), user_id, -1)

    assert _error(api.get("/api/v1/me", headers=_bearer(expired))) == "token_expired"
    res = api.get("/api/v1/me", headers=_bearer(body["refresh_token"]))
    assert _error(res) == "unauthenticated"


def test_disabled_account_is_blocked_everywhere(
    api: TestClient, mailer: FakeMailer, dsn: str
) -> None:
    body = _sign_in(api, mailer)
    run(execute(dsn, "UPDATE users SET is_active = false"))

    assert _error(api.get("/api/v1/me", headers=_bearer(body["access_token"]))) == (
        "account_disabled"
    )
    res = api.post("/api/v1/auth/refresh", json={"refresh_token": body["refresh_token"]})
    assert _error(res) == "account_disabled"
    _request(api)
    assert _error(_verify(api, mailer.last_code)) == "account_disabled"
