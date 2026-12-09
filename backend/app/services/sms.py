"""SMS delivery behind a small interface so providers can be swapped (SOT §4 "Auth").

Only the console sender exists today; it is refused outside local/test by Settings.
MSG91 (DLT-registered OTP template) will be added once the account and template exist.
"""

import logging
from typing import Protocol

from app.config import get_settings
from app.core.security import mask_phone

logger = logging.getLogger(__name__)


class SmsSender(Protocol):
    async def send_otp(self, phone: str, code: str) -> None: ...


class ConsoleSmsSender:
    """Development only: writes the code to the server log instead of sending an SMS."""

    async def send_otp(self, phone: str, code: str) -> None:
        logger.warning("DEV OTP for %s: %s (console SMS sender)", mask_phone(phone), code)


def get_sms_sender() -> SmsSender:
    provider = get_settings().sms_provider
    if provider == "console":
        return ConsoleSmsSender()
    raise RuntimeError(f"Unsupported SMS provider: {provider}")  # pragma: no cover
