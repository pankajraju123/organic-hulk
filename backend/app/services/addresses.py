"""Address book (SOT §3 addresses, §4 "Addresses"). One default per user, always.

Every mutation first locks the user's row (SELECT ... FOR UPDATE) so concurrent requests
for the same user serialise; the partial unique index is the final backstop.
"""

import uuid
from typing import Any

from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import AppError
from app.db.ids import uuid7
from app.models import Address, User

MAX_ADDRESSES_PER_USER = 20


def _not_found() -> AppError:
    return AppError(404, "address_not_found", "Address not found.")


async def _lock_user(session: AsyncSession, user_id: uuid.UUID) -> None:
    await session.execute(select(User.id).where(User.id == user_id).with_for_update())


async def _owned(session: AsyncSession, user_id: uuid.UUID, address_id: uuid.UUID) -> Address:
    address = await session.scalar(
        select(Address).where(Address.id == address_id, Address.user_id == user_id)
    )
    if address is None:  # another user's id looks exactly like a missing one
        raise _not_found()
    return address


async def _clear_default(session: AsyncSession, user_id: uuid.UUID) -> None:
    await session.execute(
        update(Address)
        .where(Address.user_id == user_id, Address.is_default.is_(True))
        .values(is_default=False, updated_at=func.now())
    )


async def list_addresses(session: AsyncSession, user_id: uuid.UUID) -> list[Address]:
    rows = await session.scalars(
        select(Address)
        .where(Address.user_id == user_id)
        .order_by(Address.is_default.desc(), Address.updated_at.desc(), Address.id.desc())
    )
    return list(rows)


async def get_address(session: AsyncSession, user_id: uuid.UUID, address_id: uuid.UUID) -> Address:
    return await _owned(session, user_id, address_id)


async def create_address(
    session: AsyncSession, user_id: uuid.UUID, fields: dict[str, Any], make_default: bool
) -> Address:
    await _lock_user(session, user_id)
    count = await session.scalar(
        select(func.count()).select_from(Address).where(Address.user_id == user_id)
    )
    if count >= MAX_ADDRESSES_PER_USER:
        raise AppError(
            409,
            "address_limit_reached",
            f"You can save up to {MAX_ADDRESSES_PER_USER} addresses.",
            [{"field": None, "issue": "limit", "meta": {"max": MAX_ADDRESSES_PER_USER}}],
        )
    is_default = make_default or count == 0  # the first address is always the default
    if is_default:
        await _clear_default(session, user_id)
    address = Address(id=uuid7(), user_id=user_id, is_default=is_default, **fields)
    session.add(address)
    await session.commit()
    await session.refresh(address)
    return address


async def update_address(
    session: AsyncSession, user_id: uuid.UUID, address_id: uuid.UUID, changes: dict[str, Any]
) -> Address:
    address = await _owned(session, user_id, address_id)
    for name, value in changes.items():
        setattr(address, name, value)
    await session.commit()
    await session.refresh(address)
    return address


async def set_default(session: AsyncSession, user_id: uuid.UUID, address_id: uuid.UUID) -> Address:
    await _lock_user(session, user_id)
    address = await _owned(session, user_id, address_id)
    if not address.is_default:
        await _clear_default(session, user_id)
        await session.flush()  # clear first, or the partial unique index would trip
        address.is_default = True
        await session.commit()
        await session.refresh(address)
    return address


async def delete_address(session: AsyncSession, user_id: uuid.UUID, address_id: uuid.UUID) -> None:
    """Delete; if it was the default, the most recently updated remaining address takes over."""
    await _lock_user(session, user_id)
    address = await _owned(session, user_id, address_id)
    was_default = address.is_default
    await session.delete(address)
    await session.flush()
    if was_default:
        successor = await session.scalar(
            select(Address)
            .where(Address.user_id == user_id)
            .order_by(Address.updated_at.desc(), Address.id.desc())
            .limit(1)
        )
        if successor is not None:
            successor.is_default = True
    await session.commit()
