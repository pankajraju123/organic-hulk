import pytest
from pydantic import ValidationError

from app.config import Settings

# _env_file=None: these tests check defaults and guards, so the developer's .env must not leak in.

SMTP = {"email_provider": "smtp", "smtp_host": "smtp.example.com", "email_from": "S <a@b.co>"}
RAZORPAY = {
    "payment_provider": "razorpay",
    "razorpay_key_id": "rzp_live_x",
    "razorpay_key_secret": "s" * 20,
    "razorpay_webhook_secret": "w" * 20,
}


@pytest.mark.parametrize("environment", ["staging", "production"])
def test_console_email_refused_when_deployed(environment: str) -> None:
    with pytest.raises(ValidationError, match="EMAIL_PROVIDER=console"):
        Settings(_env_file=None, environment=environment)


def test_smtp_settings_accepted_when_deployed() -> None:
    settings = Settings(
        _env_file=None, environment="production", jwt_secret="p" * 40, **SMTP, **RAZORPAY
    )
    assert settings.email_provider == "smtp"
    assert settings.sms_provider == "disabled"


@pytest.mark.parametrize(
    ("overrides", "message"),
    [
        ({"sms_provider": "console"}, "SMS_PROVIDER=console"),
        ({"payment_provider": "simulated"}, "PAYMENT_PROVIDER=simulated"),
        ({"smtp_security": "none"}, "SMTP_SECURITY=none"),
        ({"jwt_secret": "change-me-to-a-random-string-of-at-least-32-chars"}, "JWT_SECRET"),
    ],
)
def test_unsafe_settings_refused_when_deployed(overrides: dict[str, str], message: str) -> None:
    values = {"environment": "production", "jwt_secret": "p" * 40, **SMTP, **RAZORPAY, **overrides}
    with pytest.raises(ValidationError, match=message):
        Settings(_env_file=None, **values)


def test_smtp_requires_host_and_from() -> None:
    with pytest.raises(ValidationError, match="SMTP_HOST and EMAIL_FROM"):
        Settings(_env_file=None, email_provider="smtp", smtp_host="smtp.example.com")


def test_short_jwt_secret_refused() -> None:
    with pytest.raises(ValidationError):
        Settings(_env_file=None, jwt_secret="too-short")


def test_simulated_payments_are_the_local_default() -> None:
    settings = Settings(_env_file=None)
    assert settings.payment_provider == "simulated"
    assert settings.cod_max_order_amount == 200_000  # ₹2,000 (provisional)
    assert settings.payment_hold_minutes == 15  # (provisional)


def test_razorpay_requires_all_keys() -> None:
    with pytest.raises(ValidationError, match="PAYMENT_PROVIDER=razorpay needs"):
        Settings(_env_file=None, payment_provider="razorpay", razorpay_key_id="rzp_test_x")
