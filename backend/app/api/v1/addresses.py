import uuid
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_session
from app.core.india import GST_STATES
from app.models import Address, User
from app.schemas.address import (
    AddressCreate,
    AddressList,
    AddressOut,
    AddressUpdate,
    StateList,
    StateOut,
)
from app.schemas.errors import ErrorResponse
from app.services import addresses as address_service

router = APIRouter(prefix="/addresses", tags=["addresses"])

_AUTH: dict[int | str, dict[str, Any]] = {
    401: {"model": ErrorResponse, "description": "`unauthenticated` or `token_expired`."},
    403: {"model": ErrorResponse, "description": "`account_disabled`."},
}
_NOT_FOUND: dict[int | str, dict[str, Any]] = {
    404: {"model": ErrorResponse, "description": "`address_not_found` (also for others' ids)."},
    422: {"model": ErrorResponse, "description": "`validation_error`."},
}

CurrentUser = Annotated[User, Depends(get_current_user)]
Session = Annotated[AsyncSession, Depends(get_session)]


def _out(a: Address) -> AddressOut:
    return AddressOut(
        id=a.id,
        full_name=a.full_name,
        phone=a.phone,
        line1=a.line1,
        line2=a.line2,
        landmark=a.landmark,
        city=a.city,
        state_code=a.state_code,
        state_name=GST_STATES[a.state_code],
        pincode=a.pincode,
        is_default=a.is_default,
    )


@router.get(
    "/states",
    response_model=StateList,
    summary="States/UTs accepted for delivery, with GST state codes (public)",
)
async def list_states() -> StateList:
    return StateList(data=[StateOut(code=c, name=n) for c, n in sorted(GST_STATES.items())])


@router.get("", response_model=AddressList, summary="My saved addresses", responses=_AUTH)
async def list_addresses(user: CurrentUser, session: Session) -> AddressList:
    return AddressList(
        data=[_out(a) for a in await address_service.list_addresses(session, user.id)]
    )


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=AddressOut,
    summary="Save an address (the first one becomes the default)",
    responses={
        **_AUTH,
        409: {"model": ErrorResponse, "description": "`address_limit_reached` (max 20)."},
        422: {"model": ErrorResponse, "description": "`validation_error`."},
    },
)
async def create_address(body: AddressCreate, user: CurrentUser, session: Session) -> AddressOut:
    fields = body.model_dump(exclude={"is_default"})
    address = await address_service.create_address(session, user.id, fields, body.is_default)
    return _out(address)


@router.get(
    "/{address_id}",
    response_model=AddressOut,
    summary="One of my addresses",
    responses={**_AUTH, **_NOT_FOUND},
)
async def get_address(address_id: uuid.UUID, user: CurrentUser, session: Session) -> AddressOut:
    return _out(await address_service.get_address(session, user.id, address_id))


@router.patch(
    "/{address_id}",
    response_model=AddressOut,
    summary="Update some fields of an address",
    responses={**_AUTH, **_NOT_FOUND},
)
async def update_address(
    address_id: uuid.UUID, body: AddressUpdate, user: CurrentUser, session: Session
) -> AddressOut:
    changes = body.model_dump(exclude_unset=True)
    return _out(await address_service.update_address(session, user.id, address_id, changes))


@router.post(
    "/{address_id}/default",
    response_model=AddressOut,
    summary="Make this my default address (idempotent)",
    responses={**_AUTH, **_NOT_FOUND},
)
async def set_default(address_id: uuid.UUID, user: CurrentUser, session: Session) -> AddressOut:
    return _out(await address_service.set_default(session, user.id, address_id))


@router.delete(
    "/{address_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    summary="Delete an address (if it was the default, the latest other one takes over)",
    responses={**_AUTH, **_NOT_FOUND},
)
async def delete_address(address_id: uuid.UUID, user: CurrentUser, session: Session) -> Response:
    await address_service.delete_address(session, user.id, address_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
