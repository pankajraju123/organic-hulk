"""Round-trip the Alembic migrations against the local PostgreSQL.

Runs in a throwaway database (created and dropped here), so the dev database is untouched.
Skipped only when no DATABASE_URL is configured at all; an unreachable server fails the test.
"""

import asyncio
import re
import uuid
from collections.abc import Coroutine, Iterator
from pathlib import Path
from typing import Any

import asyncpg
import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import CheckConstraint
from sqlalchemy.engine import make_url

from app.models import Base
from tests.conftest import REAL_DATABASE_URL

pytestmark = pytest.mark.db

BACKEND_DIR = Path(__file__).resolve().parents[1]
EXPECTED_TABLES = {
    "alembic_version",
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
}


def _plain_dsn(sqlalchemy_url: str) -> str:
    """postgresql+asyncpg://... -> postgresql://... for asyncpg.connect."""
    url = make_url(sqlalchemy_url).set(drivername="postgresql")
    return url.render_as_string(hide_password=False)


TempDatabase = tuple[Config, str]


def _run[T](coro: Coroutine[Any, Any, T]) -> T:
    return asyncio.run(coro)


async def _fetch(dsn: str, sql: str, *args: object) -> list[asyncpg.Record]:
    conn = await asyncpg.connect(dsn)
    try:
        return await conn.fetch(sql, *args)
    finally:
        await conn.close()


async def _execute(dsn: str, sql: str, *args: object) -> None:
    conn = await asyncpg.connect(dsn)
    try:
        await conn.execute(sql, *args)
    finally:
        await conn.close()


@pytest.fixture
def temp_database() -> Iterator[TempDatabase]:
    if not REAL_DATABASE_URL:
        pytest.skip("No DATABASE_URL configured; start docker compose and create .env")

    name = f"migration_test_{uuid.uuid4().hex[:12]}"
    admin_dsn = _plain_dsn(REAL_DATABASE_URL)
    test_url = make_url(REAL_DATABASE_URL).set(database=name)

    _run(_execute(admin_dsn, f'CREATE DATABASE "{name}"'))
    cfg = Config(str(BACKEND_DIR / "alembic.ini"))
    cfg.set_main_option("sqlalchemy.url", test_url.render_as_string(hide_password=False))
    cfg.attributes["configure_logger"] = False
    try:
        yield cfg, _plain_dsn(test_url.render_as_string(hide_password=False))
    finally:
        _run(_execute(admin_dsn, f'DROP DATABASE IF EXISTS "{name}" WITH (FORCE)'))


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
                "INSERT INTO users (email, password_hash, full_name) "
                "VALUES ('a@example.com', 'x', 'A') RETURNING id"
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
                    "INSERT INTO users (email, password_hash, full_name) "
                    "VALUES ('Upper@Example.com', 'x', 'B')"
                )
        finally:
            await conn.close()

    _run(scenario())
    command.downgrade(cfg, "base")
