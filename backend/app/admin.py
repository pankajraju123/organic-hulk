"""Grant or revoke the admin role from the command line (SOT §3 users "Roles").

    .venv/bin/python -m app.admin list
    .venv/bin/python -m app.admin grant you@example.com
    .venv/bin/python -m app.admin revoke someone@example.com

The account must already exist (sign in once with email OTP). The last active admin
cannot be revoked, so the panel is never locked out by accident.
"""

import argparse
import asyncio
import sys

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine

from app.config import get_settings
from app.core.security import normalize_email
from app.models import User
from app.models.enums import UserRole
from app.services.roles import admin_exists


class AdminCliError(Exception):
    pass


async def set_role(session: AsyncSession, email: str, role: UserRole) -> User:
    email = normalize_email(email)
    user = await session.scalar(select(User).where(User.email == email).with_for_update())
    if user is None:
        raise AdminCliError(f"No account for {email}. Sign in once with that email first.")
    if role == UserRole.CUSTOMER and user.role == UserRole.ADMIN:
        if not await admin_exists(session, excluding=user):
            raise AdminCliError("Refusing to revoke the last admin.")
    user.role = role.value
    await session.commit()
    return user


async def list_admins(session: AsyncSession) -> list[User]:
    return list(
        await session.scalars(
            select(User).where(User.role == UserRole.ADMIN.value).order_by(User.created_at)
        )
    )


async def _run(args: argparse.Namespace) -> None:
    engine = create_async_engine(str(get_settings().database_url))
    try:
        async with AsyncSession(engine, expire_on_commit=False) as session:
            if args.command == "list":
                admins = await list_admins(session)
                lines = [f"{u.email}{'' if u.is_active else ' (disabled)'}" for u in admins]
                print("\n".join(lines) or "No admins yet.")
            else:
                role = UserRole.ADMIN if args.command == "grant" else UserRole.CUSTOMER
                user = await set_role(session, args.email, role)
                print(f"{user.email} is now {user.role}.")
    finally:
        await engine.dispose()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m app.admin", description=__doc__.split("\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("list", help="show admin accounts")
    for name in ("grant", "revoke"):
        p = sub.add_parser(name, help=f"{name} the admin role")
        p.add_argument("email")
    args = parser.parse_args(argv)
    try:
        asyncio.run(_run(args))
    except (AdminCliError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
