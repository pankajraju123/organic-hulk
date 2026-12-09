"""Payment provider interface (SOT §3 "payments") and its two implementations.

- `SimulatedProvider`: local/test fake gateway. No account, keys or network. It speaks
  Razorpay's webhook wire format (same headers, HMAC-SHA256 over the raw body, same event
  JSON), so the webhook verification and processing code paths are exactly Razorpay's.
- `RazorpayProvider`: the real gateway (Orders API + webhooks).

Settings refuse `simulated` in staging/production; switching is a `.env` change.
"""

import asyncio
import base64
import hashlib
import hmac
import json
import secrets
import time
import urllib.error
import urllib.request
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any, Literal, Protocol

from app.config import Settings
from app.core.errors import AppError

SIGNATURE_HEADER = "X-Razorpay-Signature"
EVENT_ID_HEADER = "X-Razorpay-Event-Id"
_MAX_EVENT_ID = 255

Outcome = Literal["succeeded", "failed", "ignored"]
_OUTCOMES: dict[str, Outcome] = {
    "payment.captured": "succeeded",
    "order.paid": "succeeded",
    "payment.failed": "failed",
}


@dataclass(frozen=True, slots=True)
class ProviderOrder:
    provider_order_id: str


@dataclass(frozen=True, slots=True)
class PaymentEvent:
    event_id: str
    event_type: str
    outcome: Outcome
    provider_order_id: str | None
    provider_payment_id: str | None
    amount: int | None
    currency: str | None
    payload: dict[str, Any]


class PaymentProvider(Protocol):
    """What checkout needs from a gateway. Implementations never touch the DB."""

    name: Literal["simulated", "razorpay"]

    async def create_order(self, *, amount: int, currency: str, receipt: str) -> ProviderOrder:
        """Create the gateway-side order the customer pays against."""
        ...

    def parse_webhook(self, raw_body: bytes, headers: Mapping[str, str]) -> PaymentEvent:
        """Verify the signature over the raw body and parse the event, or raise AppError 400."""
        ...


def sign(secret: str, raw_body: bytes) -> str:
    return hmac.new(secret.encode(), raw_body, hashlib.sha256).hexdigest()


def _invalid(code: str, message: str) -> AppError:
    return AppError(400, code, message)


def parse_razorpay_event(secret: str, raw_body: bytes, headers: Mapping[str, str]) -> PaymentEvent:
    """Razorpay webhook format: verify `X-Razorpay-Signature`, then read the payment entity."""
    signature = headers.get(SIGNATURE_HEADER, "")
    if not signature or not hmac.compare_digest(sign(secret, raw_body), signature):
        raise _invalid("invalid_signature", "Webhook signature verification failed.")
    event_id = headers.get(EVENT_ID_HEADER, "")
    if not 0 < len(event_id) <= _MAX_EVENT_ID:
        raise _invalid("invalid_webhook", f"Missing or invalid {EVENT_ID_HEADER} header.")
    try:
        payload = json.loads(raw_body)
        event_type = payload["event"]
        if not isinstance(payload, dict) or not isinstance(event_type, str):
            raise TypeError("not an event object")
        entity = (payload.get("payload") or {}).get("payment", {}).get("entity") or {}
        if not isinstance(entity, dict):
            raise TypeError("payment entity is not an object")
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        raise _invalid("invalid_webhook", "Webhook body is not a valid event.") from exc

    def text(key: str) -> str | None:
        value = entity.get(key)
        return value if isinstance(value, str) else None

    amount = entity.get("amount")
    return PaymentEvent(
        event_id=event_id,
        event_type=event_type[:100],
        outcome=_OUTCOMES.get(event_type, "ignored"),
        provider_order_id=text("order_id"),
        provider_payment_id=text("id"),
        amount=amount if isinstance(amount, int) and not isinstance(amount, bool) else None,
        currency=text("currency"),
        payload=payload,
    )


class SimulatedProvider:
    name: Literal["simulated"] = "simulated"
    ORDER_ID_PATTERN = r"^order_sim[0-9a-f]{32}$"

    def __init__(self, webhook_secret: str) -> None:
        self._secret = webhook_secret

    async def create_order(self, *, amount: int, currency: str, receipt: str) -> ProviderOrder:
        return ProviderOrder(provider_order_id=f"order_sim{secrets.token_hex(16)}")

    def parse_webhook(self, raw_body: bytes, headers: Mapping[str, str]) -> PaymentEvent:
        return parse_razorpay_event(self._secret, raw_body, headers)

    def build_event(
        self,
        provider_order_id: str,
        amount: int,
        currency: str,
        action: Literal["succeed", "fail", "cancel"],
    ) -> tuple[bytes, dict[str, str]]:
        """What the simulated checkout page 'sends': a signed Razorpay-format webhook."""
        payment: dict[str, Any] = {
            "id": f"pay_sim{secrets.token_hex(12)}",
            "entity": "payment",
            "amount": amount,
            "currency": currency,
            "order_id": provider_order_id,
            "method": "upi",
            "status": "captured" if action == "succeed" else "failed",
            "error_code": None,
            "error_reason": None,
            "error_description": None,
        }
        if action != "succeed":
            payment["error_code"] = "BAD_REQUEST_ERROR"
            payment["error_reason"] = (
                "payment_cancelled" if action == "cancel" else "payment_failed"
            )
            payment["error_description"] = (
                "Customer cancelled the payment."
                if action == "cancel"
                else "Simulated payment failure."
            )
        body = {
            "entity": "event",
            "account_id": "acc_simulated",
            "event": "payment.captured" if action == "succeed" else "payment.failed",
            "contains": ["payment"],
            "payload": {"payment": {"entity": payment}},
            "created_at": int(time.time()),
        }
        raw = json.dumps(body, separators=(",", ":")).encode()
        headers = {
            SIGNATURE_HEADER: sign(self._secret, raw),
            EVENT_ID_HEADER: f"evt_sim{secrets.token_hex(12)}",
        }
        return raw, headers


class RazorpayProvider:
    """Real gateway. Order creation uses the Orders API over HTTPS (stdlib, in a thread).

    Not exercised against live Razorpay yet (no keys); the webhook parser is shared with
    the simulated provider and fully tested.
    """

    name: Literal["razorpay"] = "razorpay"
    ORDERS_URL = "https://api.razorpay.com/v1/orders"
    TIMEOUT_SECONDS = 10

    def __init__(self, key_id: str, key_secret: str, webhook_secret: str) -> None:
        self.key_id = key_id
        self._key_secret = key_secret
        self._webhook_secret = webhook_secret

    async def create_order(self, *, amount: int, currency: str, receipt: str) -> ProviderOrder:
        body = json.dumps({"amount": amount, "currency": currency, "receipt": receipt}).encode()
        auth = base64.b64encode(f"{self.key_id}:{self._key_secret}".encode()).decode()
        request = urllib.request.Request(
            self.ORDERS_URL,
            data=body,
            method="POST",
            headers={"Content-Type": "application/json", "Authorization": f"Basic {auth}"},
        )

        def call() -> dict[str, Any]:
            with urllib.request.urlopen(request, timeout=self.TIMEOUT_SECONDS) as response:  # noqa: S310
                return json.loads(response.read())

        try:
            data = await asyncio.to_thread(call)
            return ProviderOrder(provider_order_id=str(data["id"]))
        except (urllib.error.URLError, TimeoutError, ValueError, KeyError) as exc:
            raise AppError(
                502, "payment_provider_error", "The payment gateway is unavailable. Try again."
            ) from exc

    def parse_webhook(self, raw_body: bytes, headers: Mapping[str, str]) -> PaymentEvent:
        return parse_razorpay_event(self._webhook_secret, raw_body, headers)


def simulated_webhook_secret(settings: Settings) -> str:
    """Derived from JWT_SECRET so local setups need no extra secret."""
    key = settings.jwt_secret.get_secret_value().encode()
    return hmac.new(key, b"simulated-payment-webhook", hashlib.sha256).hexdigest()


def get_payment_provider(settings: Settings) -> SimulatedProvider | RazorpayProvider:
    """The configured provider (Settings guarantee razorpay has all its secrets)."""
    if settings.payment_provider == "razorpay":
        assert settings.razorpay_key_id and settings.razorpay_key_secret
        assert settings.razorpay_webhook_secret
        return RazorpayProvider(
            settings.razorpay_key_id,
            settings.razorpay_key_secret.get_secret_value(),
            settings.razorpay_webhook_secret.get_secret_value(),
        )
    return SimulatedProvider(simulated_webhook_secret(settings))
