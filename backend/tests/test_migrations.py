"""Round-trip the Alembic migrations against the local PostgreSQL.

Runs in a throwaway database (created and dropped here), so the dev database is untouched.
Skipped only when no DATABASE_URL is configured at all; an unreachable server fails the test.
"""

import re
from collections.abc import Iterator

import asyncpg
import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import CheckConstraint
from sqlalchemy.exc import IntegrityError

from app.models import Base
from tests.db_utils import alembic_config, execute, fetch, plain_dsn, run, throwaway_database

pytestmark = pytest.mark.db

EXPECTED_TABLES = {
    "alembic_version",
    "addresses",
    "categories",
    "product_images",
    "users",
    "products",
    "product_variants",
    "inventory",
    "carts",
    "cart_items",
    "orders",
    "order_items",
    "payments",
    "webhook_events",
    "idempotency_keys",
    "otp_challenges",
    "refresh_tokens",
}

TempDatabase = tuple[Config, str]

# Aliases keep the test bodies below unchanged.
_run, _fetch, _execute = run, fetch, execute


@pytest.fixture
def temp_database() -> Iterator[TempDatabase]:
    with throwaway_database("migration_test") as url:
        yield alembic_config(url), plain_dsn(url)


def _public_tables(dsn: str) -> set[str]:
    rows = _run(_fetch(dsn, "SELECT tablename FROM pg_tables WHERE schemaname = 'public'"))
    return {r["tablename"] for r in rows}


def _model_check_names() -> set[str]:
    """CHECK constraint names the models declare (naming convention already applied)."""
    return {
        str(constraint.name)
        for table in Base.metadata.tables.values()
        for constraint in table.constraints
        if isinstance(constraint, CheckConstraint)
    }


def test_upgrade_head_then_downgrade_base_leaves_clean_db(temp_database: TempDatabase) -> None:
    cfg, dsn = temp_database

    command.upgrade(cfg, "head")
    assert _public_tables(dsn) == EXPECTED_TABLES
    command.check(cfg)  # models and migrations agree (raises on any autogenerate diff)

    # alembic check ignores CHECK constraints, so compare them by name.
    db_checks = _run(
        _fetch(
            dsn,
            "SELECT conname FROM pg_constraint c JOIN pg_namespace n ON n.oid = c.connamespace "
            "WHERE n.nspname = 'public' AND c.contype = 'c'",
        )
    )
    assert {r["conname"] for r in db_checks} == _model_check_names()

    command.downgrade(cfg, "base")
    assert _public_tables(dsn) == {"alembic_version"}  # alembic's own (now empty) table
    leftovers = _run(
        _fetch(
            dsn,
            """
            SELECT 'version' AS kind, version_num AS name FROM alembic_version
            UNION ALL SELECT 'sequence', sequence_name FROM information_schema.sequences
              WHERE sequence_schema = 'public'
            UNION ALL SELECT 'function', routine_name FROM information_schema.routines
              WHERE routine_schema = 'public'
            """,
        )
    )
    assert [dict(r) for r in leftovers] == []

    command.upgrade(cfg, "head")  # re-applies cleanly after a full downgrade
    command.downgrade(cfg, "base")


def test_order_number_and_money_constraints(temp_database: TempDatabase) -> None:
    cfg, dsn = temp_database
    command.upgrade(cfg, "head")

    async def scenario() -> None:
        conn = await asyncpg.connect(dsn)
        try:
            user_id = await conn.fetchval(
                "INSERT INTO users (phone, email) "
                "VALUES ('+919876543210', 'a@example.com') RETURNING id"
            )
            insert_order = (
                "INSERT INTO orders (user_id, payment_method, subtotal_amount, shipping_amount, "
                "total_amount, tax_amount, shipping_tax_amount, shipping_gst_rate_bps, "
                "cgst_amount, sgst_amount, igst_amount, seller_state_code, "
                "place_of_supply_state_code, shipping_address, idempotency_key) "
                "VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13, '{}', $14) "
                "RETURNING number, currency, status"
            )
            # Intra-state COD: ₹1,180.00 incl. 18% GST (₹180.00) + ₹49.00 delivery incl.
            # ₹7.47 GST -> tax 18747 split CGST 9373 + SGST 9374.
            first = await conn.fetchrow(
                insert_order, user_id, "cod", 118000, 4900, 122900,
                18747, 747, 1800, 9373, 9374, 0, "29", "29", "k1",
            )  # fmt: skip
            # Inter-state online order above the free-delivery threshold: all IGST.
            second = await conn.fetchrow(
                insert_order, user_id, "online", 118000, 0, 118000,
                18000, 0, 0, 0, 0, 18000, "29", "27", "k2",
            )  # fmt: skip

            assert re.fullmatch(r"ORD-\d{4}-\d{6}", first["number"])
            assert first["currency"] == "INR"
            assert int(second["number"][-6:]) == int(first["number"][-6:]) + 1

            # GST-inclusive: total must equal subtotal + shipping (tax is NOT added).
            with pytest.raises(asyncpg.CheckViolationError):
                await conn.execute(
                    insert_order, user_id, "online", 118000, 0, 136000,
                    18000, 0, 0, 0, 0, 18000, "29", "27", "k3",
                )  # fmt: skip
            # Inter-state order must not carry CGST/SGST.
            with pytest.raises(asyncpg.CheckViolationError):
                await conn.execute(
                    insert_order, user_id, "online", 118000, 0, 118000,
                    18000, 0, 0, 9000, 9000, 0, "29", "27", "k4",
                )  # fmt: skip
            # Unknown payment method is rejected.
            with pytest.raises(asyncpg.CheckViolationError):
                await conn.execute(
                    insert_order, user_id, "upi_direct", 118000, 0, 118000,
                    18000, 0, 0, 0, 0, 18000, "29", "27", "k5",
                )  # fmt: skip
            with pytest.raises(asyncpg.CheckViolationError):
                await conn.execute(
                    "INSERT INTO users (phone, email) VALUES ('+919876543211', 'Upper@Example.com')"
                )
            with pytest.raises(asyncpg.CheckViolationError):  # phone must be +91 mobile
                await conn.execute("INSERT INTO users (phone) VALUES ('+14155552671')")
            # 0004: email-only users are allowed, identity-less users are not.
            await conn.execute("INSERT INTO users (email) VALUES ('email.only@example.com')")
            with pytest.raises(asyncpg.CheckViolationError):
                await conn.execute("INSERT INTO users (full_name) VALUES ('Nobody')")
            # OTP destinations are validated per channel.
            insert_otp = (
                "INSERT INTO otp_challenges (channel, destination, code_hash, expires_at) "
                "VALUES ($1, $2, 'h', now())"
            )
            await conn.execute(insert_otp, "email", "priya@example.com")
            await conn.execute(insert_otp, "sms", "+919876543210")
            for channel, destination in [
                ("email", "Priya@Example.com"),  # must be lowercased
                ("email", "+919876543210"),
                ("sms", "priya@example.com"),
                ("whatsapp", "+919876543210"),
            ]:
                with pytest.raises(asyncpg.CheckViolationError):
                    await conn.execute(insert_otp, channel, destination)
        finally:
            await conn.close()

    _run(scenario())

    # By design, 0004's downgrade refuses to drop email-only users (phone NOT NULL again)...
    with pytest.raises(IntegrityError, match="phone"):
        command.downgrade(cfg, "0003")
    _run(_execute(dsn, "DELETE FROM users WHERE phone IS NULL"))
    command.downgrade(cfg, "0003")
    # ...keeps SMS challenges (renamed back to phone) and drops short-lived email ones.
    rows = _run(_fetch(dsn, "SELECT phone FROM otp_challenges"))
    assert [r["phone"] for r in rows] == ["+919876543210"]

    # 0003's downgrade likewise refuses to invent names for OTP-only users...
    with pytest.raises(IntegrityError, match="full_name"):
        command.downgrade(cfg, "0002")
    # ...and succeeds once no such users remain.
    _run(_execute(dsn, "TRUNCATE users CASCADE"))
    command.downgrade(cfg, "base")
