"""The one interface every OTP channel implements (email now, SMS later)."""

from typing import Protocol


class OtpDeliveryError(Exception):
    """Raised by a sender when the provider could not accept the message."""


class OtpSender(Protocol):
    async def send_otp(self, destination: str, code: str) -> None: ...
