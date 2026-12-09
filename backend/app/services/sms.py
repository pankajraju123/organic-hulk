"""SMS OTP delivery - DEFERRED (SOT §4 "Auth"): MSG91 with a DLT-registered template later.

Kept behind the same OtpSender shape as email so adding SMS needs no auth-flow changes.
No API route uses SMS yet.
"""

import logging

from app.config import get_settings
from app.core.security import mask_phone
from app.services.otp_delivery import OtpSender

logger = logging.getLogger(__name__)


class ConsoleSmsSender:
    """Local experiments only: writes the code to the server log."""

    async def send_otp(self, destination: str, code: str) -> None:
        logger.warning("DEV SMS OTP for %s: %s", mask_phone(destination), code)


def get_sms_sender() -> OtpSender:
    provider = get_settings().sms_provider
    if provider == "console":
        return ConsoleSmsSender()
    raise RuntimeError("SMS delivery is disabled (SMS_PROVIDER=disabled)")
