import pytest
from pydantic import ValidationError

from app.config import Settings

SMTP = {"email_provider": "smtp", "smtp_host": "smtp.example.com", "email_from": "S <a@b.co>"}


@pytest.mark.parametrize("environment", ["staging", "production"])
def test_console_email_refused_when_deployed(environment: str) -> None:
    with pytest.raises(ValidationError, match="EMAIL_PROVIDER=console"):
        Settings(environment=environment)


def test_smtp_settings_accepted_when_deployed() -> None:
    settings = Settings(environment="production", jwt_secret="p" * 40, **SMTP)
    assert settings.email_provider == "smtp"
    assert settings.sms_provider == "disabled"


@pytest.mark.parametrize(
    ("overrides", "message"),
    [
        ({"sms_provider": "console"}, "SMS_PROVIDER=console"),
        ({"smtp_security": "none"}, "SMTP_SECURITY=none"),
        ({"jwt_secret": "change-me-to-a-random-string-of-at-least-32-chars"}, "JWT_SECRET"),
    ],
)
def test_unsafe_settings_refused_when_deployed(overrides: dict[str, str], message: str) -> None:
    values = {"environment": "production", "jwt_secret": "p" * 40, **SMTP, **overrides}
    with pytest.raises(ValidationError, match=message):
        Settings(**values)


def test_smtp_requires_host_and_from() -> None:
    with pytest.raises(ValidationError, match="SMTP_HOST and EMAIL_FROM"):
        Settings(email_provider="smtp", smtp_host="smtp.example.com")


def test_short_jwt_secret_refused() -> None:
    with pytest.raises(ValidationError):
        Settings(jwt_secret="too-short")
