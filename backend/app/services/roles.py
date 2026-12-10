"""Admin role assignment (SOT §3 users "Roles").

- A user whose email is in ADMIN_EMAILS is made admin at sign-in (new or existing account).
- Bootstrap: when the first-user rule is enabled (default: local/test only) and no admin
  exists, the user being **created** becomes admin. A transaction-scoped advisory lock makes
  two simultaneous first sign-ups take turns, so only one becomes admin.
- Everyone else is a customer. Admins can also be granted with `python -m app.admin`.
"""

from sqlalchemy import exists, select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import Settings
from app.models import User
from app.models.enums import UserRole

_BOOTSTRAP_LOCK = "SELECT pg_advisory_xact_lock(hashtext('bootstrap_admin'))"


async def admin_exists(session: AsyncSession, excluding: User | None = None) -> bool:
    query = select(User.id).where(User.role == UserRole.ADMIN.value, User.is_active.is_(True))
    if excluding is not None:
        query = query.where(User.id != excluding.id)
    return bool(await session.scalar(select(exists(query))))


async def apply_sign_in_role(
    session: AsyncSession, settings: Settings, user: User, *, created: bool
) -> None:
    """Called inside the sign-in transaction, before commit."""
    if user.role == UserRole.ADMIN:
        return
    if user.email and user.email in settings.admin_emails:
        user.role = UserRole.ADMIN.value
        return
    if created and settings.first_user_admin_enabled:
        await session.execute(text(_BOOTSTRAP_LOCK))
        if not await admin_exists(session, excluding=user):
            user.role = UserRole.ADMIN.value
