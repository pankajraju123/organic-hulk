"""Cancel unpaid online orders past their stock hold (SOT §4 "Checkout rules").

Runs inside the API process (started from the lifespan every ORDER_EXPIRY_SWEEP_SECONDS).
Safe with several API processes: the sweep uses SELECT ... FOR UPDATE SKIP LOCKED.
One-off run: `python -m app.workers.expiry`.
"""

import asyncio
import logging

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config import get_settings
from app.services.orders import EXPIRY_BATCH, expire_unpaid_orders

logger = logging.getLogger(__name__)


async def sweep_once(maker: async_sessionmaker[AsyncSession]) -> int:
    """Expire every overdue order, batch by batch. Returns how many were cancelled."""
    total = 0
    while True:
        async with maker() as session:
            count = await expire_unpaid_orders(session)
        total += count
        if count < EXPIRY_BATCH:
            return total


async def sweep_forever(maker: async_sessionmaker[AsyncSession], interval_seconds: int) -> None:
    while True:
        try:
            if expired := await sweep_once(maker):
                logger.info("Cancelled %d unpaid order(s) past their payment window", expired)
        except Exception:  # keep sweeping; the next run retries
            logger.exception("Order expiry sweep failed")
        await asyncio.sleep(interval_seconds)


async def _main() -> None:
    engine = create_async_engine(str(get_settings().database_url))
    try:
        print(f"Cancelled {await sweep_once(async_sessionmaker(engine))} unpaid order(s).")
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(_main())
