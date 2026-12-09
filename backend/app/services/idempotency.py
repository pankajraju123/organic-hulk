"""Idempotency-Key handling (SOT §4 "Idempotency keys"), scoped per user, kept 24h.

The key row is inserted in the **same transaction** as the work it protects and marked
completed with the response before commit. So:
- a successful request commits the work and its stored response together;
- a failed request rolls back, which releases the key (retry with the same key is fine);
- rows past `expires_at` are only eligible for cleanup; until deleted they behave the same;
- a concurrent duplicate blocks on the uncommitted row, then replays the stored response,
  or gets 409 `idempotency_in_progress` if the first request holds it longer than
  `LOCK_TIMEOUT_MS`.
"""

import hashlib
import json
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Any

from sqlalchemy import select, text
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import DBAPIError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import AppError
from app.models import IdempotencyKey
from app.models.enums import IdempotencyStatus

KEY_TTL = timedelta(hours=24)
LOCK_TIMEOUT_MS = 5_000
_LOCK_NOT_AVAILABLE = "55P03"


@dataclass(frozen=True, slots=True)
class StoredResponse:
    status_code: int
    body: dict[str, Any]


def request_hash(body: dict[str, Any]) -> str:
    """sha256 of the canonical JSON body, so key order and whitespace don't matter."""
    canonical = json.dumps(body, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode()).hexdigest()


def _in_progress() -> AppError:
    return AppError(
        409, "idempotency_in_progress", "A request with this Idempotency-Key is still running."
    )


async def claim(
    session: AsyncSession,
    user_id: uuid.UUID,
    key: str,
    method: str,
    path: str,
    body_hash: str,
) -> StoredResponse | None:
    """Claim the key inside the caller's transaction. Returns a response to replay, or None."""
    now = datetime.now(UTC)
    await session.execute(text(f"SET LOCAL lock_timeout = {LOCK_TIMEOUT_MS}"))
    try:
        claimed = await session.scalar(
            insert(IdempotencyKey)
            .values(
                user_id=user_id,
                key=key,
                request_method=method,
                request_path=path,
                request_hash=body_hash,
                expires_at=now + KEY_TTL,
            )
            .on_conflict_do_nothing(index_elements=[IdempotencyKey.user_id, IdempotencyKey.key])
            .returning(IdempotencyKey.id)
        )
        row = None
        if claimed is None:
            row = await session.scalar(
                select(IdempotencyKey)
                .where(IdempotencyKey.user_id == user_id, IdempotencyKey.key == key)
                .with_for_update()
            )
    except DBAPIError as exc:
        if getattr(exc.orig, "sqlstate", None) == _LOCK_NOT_AVAILABLE:
            raise _in_progress() from exc
        raise
    await session.execute(text("SET LOCAL lock_timeout = 0"))

    if row is None:
        return None
    if (row.request_method, row.request_path, row.request_hash) != (method, path, body_hash):
        raise AppError(
            422,
            "idempotency_key_mismatch",
            "This Idempotency-Key was already used with a different request.",
        )
    if row.status != IdempotencyStatus.COMPLETED or row.response_status is None:
        raise _in_progress()
    return StoredResponse(row.response_status, row.response_body or {})


async def complete(
    session: AsyncSession, user_id: uuid.UUID, key: str, status_code: int, body: dict[str, Any]
) -> None:
    """Store the response; committed together with the caller's work."""
    row = await session.scalar(
        select(IdempotencyKey).where(IdempotencyKey.user_id == user_id, IdempotencyKey.key == key)
    )
    assert row is not None  # claimed earlier in this transaction
    row.status = IdempotencyStatus.COMPLETED.value
    row.response_status = status_code
    row.response_body = body
    await session.flush()


async def stored_response(
    session: AsyncSession,
    user_id: uuid.UUID,
    key: str,
    method: str,
    path: str,
    body_hash: str,
) -> StoredResponse | None:
    """Read-only peek: the completed response for this key, if any (no lock taken).

    Lets a handler replay before doing work that must not run twice (e.g. a gateway call).
    """
    row = await session.scalar(
        select(IdempotencyKey).where(IdempotencyKey.user_id == user_id, IdempotencyKey.key == key)
    )
    if row is None or row.status != IdempotencyStatus.COMPLETED or row.response_status is None:
        return None
    if (row.request_method, row.request_path, row.request_hash) != (method, path, body_hash):
        raise AppError(
            422,
            "idempotency_key_mismatch",
            "This Idempotency-Key was already used with a different request.",
        )
    return StoredResponse(row.response_status, row.response_body or {})
