"""Attach an X-Request-ID to every request/response (SOT §4)."""

import re
import uuid
from collections.abc import Awaitable, Callable

from fastapi import Request, Response

HEADER = "X-Request-ID"
_VALID = re.compile(r"^[A-Za-z0-9._-]{1,128}$")


def get_request_id(request: Request) -> str:
    return getattr(request.state, "request_id", None) or "unknown"


async def request_id_middleware(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    incoming = request.headers.get(HEADER, "")
    request.state.request_id = incoming if _VALID.match(incoming) else uuid.uuid4().hex
    response = await call_next(request)
    response.headers[HEADER] = request.state.request_id
    return response
