"""Gateway webhooks, and the simulated checkout page (local/test only)."""

import html
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Path, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_session
from app.config import Settings, get_settings
from app.core.errors import AppError
from app.schemas.errors import ErrorResponse
from app.schemas.order import WebhookAck
from app.services import payments as payments_service
from app.services.payment_providers import (
    EVENT_ID_HEADER,
    SIGNATURE_HEADER,
    SimulatedProvider,
    get_payment_provider,
)

router = APIRouter(tags=["payments"])

ProviderOrderId = Annotated[str, Path(pattern=SimulatedProvider.ORDER_ID_PATTERN)]


def _not_found() -> AppError:
    return AppError(404, "not_found", "Not found.")


def _simulated(settings: Annotated[Settings, Depends(get_settings)]) -> SimulatedProvider:
    """The simulated routes exist only while PAYMENT_PROVIDER=simulated (local/test)."""
    provider = get_payment_provider(settings)
    if not isinstance(provider, SimulatedProvider):
        raise _not_found()
    return provider


@router.post(
    "/webhooks/{provider}",
    response_model=WebhookAck,
    summary="Payment gateway webhook (signed). Only the configured provider is accepted.",
    description=(
        f"Verifies `{SIGNATURE_HEADER}` (HMAC-SHA256 of the raw body) and dedupes on "
        f"`{EVENT_ID_HEADER}`. `payment.captured` / `order.paid` mark the payment succeeded "
        "and the order `paid` (held stock is committed); `payment.failed` cancels a pending "
        "order and releases its stock. Always `200` once the signature is valid, so the "
        "gateway stops retrying."
    ),
    openapi_extra={
        "requestBody": {
            "required": True,
            "content": {"application/json": {"schema": {"type": "object"}}},
        }
    },
    responses={
        400: {"model": ErrorResponse, "description": "`invalid_signature` or `invalid_webhook`."},
        404: {"model": ErrorResponse, "description": "`not_found` (provider not configured)."},
        422: {"model": ErrorResponse, "description": "`validation_error` (unknown provider)."},
    },
)
async def receive_webhook(
    provider: Literal["razorpay", "simulated"],
    request: Request,
    session: Annotated[AsyncSession, Depends(get_session)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> WebhookAck:
    if provider != settings.payment_provider:
        raise _not_found()
    raw = await request.body()
    result = await payments_service.handle_webhook(
        session, get_payment_provider(settings), raw, request.headers
    )
    return WebhookAck(status=result)


_PAGE_ERRORS: dict[int | str, dict[str, object]] = {
    404: {
        "model": ErrorResponse,
        "description": "`payment_not_found`, or `not_found` when not in simulated mode.",
    },
    422: {"model": ErrorResponse, "description": "`validation_error` (malformed id)."},
}


@router.get(
    "/payments/simulated/{provider_order_id}",
    response_class=HTMLResponse,
    name="simulated_checkout_page",
    summary="Simulated checkout page (local/test only): pay, fail or cancel",
    responses={200: {"content": {"text/html": {}}}, **_PAGE_ERRORS},
)
async def simulated_checkout_page(
    provider_order_id: ProviderOrderId,
    request: Request,
    session: Annotated[AsyncSession, Depends(get_session)],
    _: Annotated[SimulatedProvider, Depends(_simulated)],
) -> HTMLResponse:
    view = await payments_service.simulated_checkout(session, provider_order_id)
    return HTMLResponse(_page(view, str(request.url)))


@router.post(
    "/payments/simulated/{provider_order_id}/{action}",
    status_code=303,
    summary="Simulated checkout button (local/test only): sends the signed webhook",
    responses={303: {"description": "Back to the checkout page."}, **_PAGE_ERRORS},
)
async def simulated_checkout_action(
    provider_order_id: ProviderOrderId,
    action: Literal["succeed", "fail", "cancel"],
    request: Request,
    session: Annotated[AsyncSession, Depends(get_session)],
    provider: Annotated[SimulatedProvider, Depends(_simulated)],
) -> RedirectResponse:
    await payments_service.simulate_action(session, provider, provider_order_id, action)
    page = request.url_for("simulated_checkout_page", provider_order_id=provider_order_id)
    return RedirectResponse(str(page), status_code=303)


# ── Page (design tokens from docs/design-system.md) ─────────────────────────

_STATUS_TEXT = {
    "paid": ("ok", "Payment successful. Your order is paid."),
    "cancelled": ("neutral", "This order is cancelled. Any held stock was released."),
    "pending_payment": ("warning", "Waiting for payment."),
}
_TONES = {
    "ok": ("#156338", "#ECF8F0", "#A6DDBA"),
    "warning": ("#92400E", "#FFF7E6", "#FFD98A"),
    "neutral": ("#4D555E", "#F1F3F5", "#E4E7EB"),
}


def _rupees(amount: int) -> str:
    rupees, paise = divmod(amount, 100)
    digits = str(rupees)
    if len(digits) > 3:  # Indian grouping: 1,23,456
        head, tail = digits[:-3], digits[-3:]
        groups = []
        while len(head) > 2:
            groups.insert(0, head[-2:])
            head = head[:-2]
        digits = ",".join([head, *groups, tail]) if head else ",".join([*groups, tail])
    return f"₹{digits}" + (f".{paise:02d}" if paise else "")


def _page(view: payments_service.SimulatedCheckout, url: str) -> str:
    tone, message = _STATUS_TEXT.get(view.order_status, ("neutral", view.order_status))
    fg, bg, border = _TONES[tone]
    is_open = view.order_status == "pending_payment" and view.payment_status in (
        "requires_action",
        "processing",
    )
    buttons = ""
    if is_open:
        base = html.escape(url.rstrip("/"))
        buttons = "".join(
            f'<form method="post" action="{base}/{action}">'
            f'<button class="{css}">{label}</button></form>'
            for action, css, label in (
                ("succeed", "primary", f"Pay {_rupees(view.amount)}"),
                ("fail", "secondary", "Simulate failure"),
                ("cancel", "text", "Cancel payment"),
            )
        )
    expires = (
        f'<p class="hint">Pay before {view.expires_at:%H:%M} UTC.</p>'
        if is_open and view.expires_at
        else ""
    )
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Simulated payment · {html.escape(view.order_number)}</title>
<style>
  body {{ margin:0; font-family:"Noto Sans",system-ui,sans-serif;
         background:#F8F9FA; color:#14181C; }}
  main {{ max-width:420px; margin:48px auto; padding:24px; background:#FFFFFF;
         border:1px solid #E4E7EB; border-radius:12px; }}
  .badge {{ display:inline-block; padding:2px 8px; border-radius:999px; font-size:12px;
           background:#EFF8FF; color:#175CD3; border:1px solid #B2DDFF; }}
  h1 {{ font-size:20px; margin:12px 0 4px; }}
  .amount {{ font-size:28px; font-weight:700; margin:8px 0 16px; }}
  .status {{ padding:12px; border-radius:8px; color:{fg}; background:{bg};
            border:1px solid {border}; }}
  .hint {{ color:#6B737C; font-size:14px; }}
  form {{ margin:8px 0; }}
  button {{ width:100%; padding:12px; font-size:16px; border-radius:8px; cursor:pointer; }}
  button:focus-visible {{ outline:2px solid #175CD3; outline-offset:2px; }}
  .primary {{ background:#1A7A43; color:#FFFFFF; border:0; }}
  .primary:hover {{ background:#156338; }}
  .secondary {{ background:#FFFFFF; color:#B42318; border:1px solid #858C94; }}
  .text {{ background:none; border:0; color:#156338; }}
</style></head>
<body><main>
  <span class="badge">Simulated gateway · no real money</span>
  <h1>Order {html.escape(view.order_number)}</h1>
  <div class="amount">{_rupees(view.amount)}</div>
  <div class="status" role="status">{html.escape(message)}</div>
  {expires}{buttons}
</main></body></html>"""
