"""Error envelope shared by every non-2xx response (SOT §4)."""

from typing import Any

from app.schemas.base import StrictModel


class ErrorDetail(StrictModel):
    field: str | None = None
    issue: str
    meta: dict[str, Any] | None = None


class ErrorBody(StrictModel):
    code: str
    message: str
    details: list[ErrorDetail] = []
    request_id: str


class ErrorResponse(StrictModel):
    error: ErrorBody
