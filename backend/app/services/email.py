"""Email OTP delivery (SOT §4 "Auth"): console for local/test, SMTP for real mail.

SMTP works with any provider (Gmail/Google Workspace, Zoho, Brevo, Amazon SES, Mailgun...).
Uses only the standard library; the blocking send runs in a worker thread.
"""

import asyncio
import logging
import smtplib
import ssl
from email.message import EmailMessage

from app.config import Settings, get_settings
from app.core.security import mask_email
from app.services.otp_delivery import OtpDeliveryError, OtpSender

logger = logging.getLogger(__name__)


def build_otp_email(settings: Settings, to: str, code: str) -> EmailMessage:
    minutes = settings.otp_ttl_seconds // 60
    msg = EmailMessage()
    msg["From"] = settings.email_from or f"{settings.brand_name} <no-reply@localhost>"
    msg["To"] = to
    msg["Subject"] = f"{code} is your {settings.brand_name} sign-in code"
    msg.set_content(
        f"Your {settings.brand_name} sign-in code is: {code}\n\n"
        f"It expires in {minutes} minutes and can be used once.\n"
        "If you did not try to sign in, you can ignore this email.\n"
        "We will never ask you to share this code.\n"
    )
    return msg


class ConsoleEmailSender:
    """Local/test only: writes the code to the server log instead of sending mail."""

    async def send_otp(self, destination: str, code: str) -> None:
        logger.warning(
            "DEV EMAIL OTP for %s: %s (console email sender)", mask_email(destination), code
        )


class SmtpEmailSender:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    async def send_otp(self, destination: str, code: str) -> None:
        message = build_otp_email(self.settings, destination, code)
        try:
            await asyncio.to_thread(self._send, message)
        except (OSError, smtplib.SMTPException) as exc:
            raise OtpDeliveryError(type(exc).__name__) from exc

    def _send(self, message: EmailMessage) -> None:
        s = self.settings
        assert s.smtp_host is not None  # enforced by Settings
        context = ssl.create_default_context()
        smtp: smtplib.SMTP
        if s.smtp_security == "ssl":
            smtp = smtplib.SMTP_SSL(
                s.smtp_host, s.smtp_port, timeout=s.smtp_timeout_seconds, context=context
            )
        else:
            smtp = smtplib.SMTP(s.smtp_host, s.smtp_port, timeout=s.smtp_timeout_seconds)
        with smtp:
            if s.smtp_security == "starttls":
                smtp.starttls(context=context)
            if s.smtp_username and s.smtp_password:
                smtp.login(s.smtp_username, s.smtp_password.get_secret_value())
            smtp.send_message(message)


def get_email_sender() -> OtpSender:
    settings = get_settings()
    if settings.email_provider == "smtp":
        return SmtpEmailSender(settings)
    return ConsoleEmailSender()
