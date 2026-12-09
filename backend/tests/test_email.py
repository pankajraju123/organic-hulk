import smtplib
from typing import Any

import pytest

from app.config import Settings
from app.services import email as email_module
from app.services.email import SmtpEmailSender, build_otp_email
from app.services.otp_delivery import OtpDeliveryError
from app.services.sms import get_sms_sender


def _settings(**overrides: Any) -> Settings:
    values: dict[str, Any] = {
        "email_provider": "smtp",
        "smtp_host": "smtp.example.com",
        "smtp_port": 587,
        "smtp_username": "mailer",
        "smtp_password": "app-password",
        "email_from": "Organic Store <no-reply@example.com>",
        "brand_name": "Organic Store",
    }
    return Settings(**(values | overrides))


class FakeSMTP:
    instances: list["FakeSMTP"] = []

    def __init__(self, host: str, port: int, timeout: float, **kwargs: Any) -> None:
        self.host, self.port, self.timeout, self.kwargs = host, port, timeout, kwargs
        self.calls: list[str] = []
        self.sent: list[Any] = []
        FakeSMTP.instances.append(self)

    def __enter__(self) -> "FakeSMTP":
        return self

    def __exit__(self, *args: object) -> None:
        self.calls.append("quit")

    def starttls(self, context: Any) -> None:
        self.calls.append("starttls")

    def login(self, user: str, password: str) -> None:
        self.calls.append(f"login:{user}:{password}")

    def send_message(self, message: Any) -> None:
        self.calls.append("send")
        self.sent.append(message)


@pytest.fixture(autouse=True)
def fake_smtp(monkeypatch: pytest.MonkeyPatch) -> None:
    FakeSMTP.instances = []
    monkeypatch.setattr(email_module.smtplib, "SMTP", FakeSMTP)
    monkeypatch.setattr(email_module.smtplib, "SMTP_SSL", FakeSMTP)


def test_otp_email_content() -> None:
    msg = build_otp_email(_settings(), "priya@example.com", "123456")

    assert msg["To"] == "priya@example.com"
    assert msg["From"] == "Organic Store <no-reply@example.com>"
    assert msg["Subject"] == "123456 is your Organic Store sign-in code"
    body = msg.get_content()
    assert "123456" in body and "10 minutes" in body and "used once" in body


async def _send(settings: Settings) -> FakeSMTP:
    await SmtpEmailSender(settings).send_otp("priya@example.com", "654321")
    return FakeSMTP.instances[-1]


def test_smtp_starttls_login_send() -> None:
    import asyncio

    smtp = asyncio.run(_send(_settings()))

    assert (smtp.host, smtp.port) == ("smtp.example.com", 587)
    assert smtp.calls == ["starttls", "login:mailer:app-password", "send", "quit"]
    assert smtp.sent[0]["To"] == "priya@example.com"


def test_smtp_implicit_tls_without_starttls() -> None:
    import asyncio

    smtp = asyncio.run(_send(_settings(smtp_security="ssl", smtp_port=465)))

    assert "context" in smtp.kwargs  # SMTP_SSL with a verified TLS context
    assert smtp.calls == ["login:mailer:app-password", "send", "quit"]


def test_smtp_errors_become_delivery_errors(monkeypatch: pytest.MonkeyPatch) -> None:
    import asyncio

    def boom(*args: Any, **kwargs: Any) -> None:
        raise smtplib.SMTPAuthenticationError(535, b"bad credentials")

    monkeypatch.setattr(FakeSMTP, "login", boom)
    with pytest.raises(OtpDeliveryError):
        asyncio.run(_send(_settings()))


def test_sms_is_disabled_by_default() -> None:
    with pytest.raises(RuntimeError, match="disabled"):
        get_sms_sender()
