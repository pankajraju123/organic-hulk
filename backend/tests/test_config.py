import pytest
from pydantic import ValidationError

from app.config import Settings


@pytest.mark.parametrize("environment", ["staging", "production"])
def test_console_sms_refused_outside_local(environment: str) -> None:
    with pytest.raises(ValidationError, match="SMS_PROVIDER=console"):
        Settings(environment=environment)


def test_placeholder_jwt_secret_refused_when_deployed(monkeypatch: pytest.MonkeyPatch) -> None:
    secret = "change-me-to-a-random-string-of-at-least-32-chars"
    with pytest.raises(ValidationError):
        Settings(environment="production", jwt_secret=secret)


def test_short_jwt_secret_refused() -> None:
    with pytest.raises(ValidationError):
        Settings(jwt_secret="too-short")
