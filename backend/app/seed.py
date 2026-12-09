"""Development catalog seed: `python -m app.seed` (from backend/, venv active).

Idempotent: inserts the sample catalog only when the products table is empty, in one
transaction, and does nothing on later runs. Refused in staging/production.

Prices are GST-inclusive paise. GST rates and HSN codes are plausible sample data, not tax
advice (SOT §3 "GST": rates are data; verify with a CA).
"""

import asyncio
from dataclasses import dataclass, field

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine

from app.config import Settings, get_settings
from app.models import Inventory, Product, ProductVariant
from app.models.enums import ProductStatus


@dataclass(frozen=True)
class SeedVariant:
    sku: str
    name: str
    price_amount: int
    on_hand: int
    options: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class SeedProduct:
    slug: str
    title: str
    description: str
    hsn_code: str
    gst_rate_bps: int
    variants: tuple[SeedVariant, ...]
    slab: tuple[int, int] | None = None  # (threshold paise, rate above) — apparel style


CATALOG: tuple[SeedProduct, ...] = (
    SeedProduct(
        "organic-basmati-rice",
        "Organic Basmati Rice",
        "Aged long-grain basmati from the Himalayan foothills. Fluffy, fragrant, unpolished.",
        "1006",
        500,
        (
            SeedVariant("RICE-BAS-1KG", "1 kg", 18900, 40, {"size": "1 kg"}),
            SeedVariant("RICE-BAS-5KG", "5 kg", 84900, 12, {"size": "5 kg"}),
        ),
    ),
    SeedProduct(
        "cold-pressed-groundnut-oil",
        "Cold-Pressed Groundnut Oil",
        "Wood-pressed (kachi ghani) groundnut oil. No heat, no chemicals.",
        "1508",
        500,
        (
            SeedVariant("OIL-GNUT-1L", "1 L", 32900, 25, {"size": "1 L"}),
            SeedVariant("OIL-GNUT-5L", "5 L", 154900, 6, {"size": "5 L"}),
        ),
    ),
    SeedProduct(
        "himalayan-wildflower-honey",
        "Himalayan Wildflower Honey",
        "Raw, unfiltered multi-flora honey from Kinnaur bee-keepers.",
        "0409",
        500,
        (SeedVariant("HONEY-WILD-500G", "500 g", 44900, 3, {"size": "500 g"}),),
    ),
    SeedProduct(
        "handloom-cotton-kurta",
        "Handloom Cotton Kurta",
        "Breathable handloom kurta. Cotton is 5% GST; the silk blend crosses the ₹2,500 slab "
        "and is taxed at 18%.",
        "6211",
        500,
        (
            SeedVariant("KURTA-COT-M", "Cotton / M", 89900, 8, {"fabric": "Cotton", "size": "M"}),
            SeedVariant("KURTA-COT-L", "Cotton / L", 89900, 0, {"fabric": "Cotton", "size": "L"}),
            SeedVariant(
                "KURTA-SILK-M", "Silk blend / M", 299900, 4, {"fabric": "Silk blend", "size": "M"}
            ),
        ),
        slab=(250000, 1800),
    ),
    SeedProduct(
        "neem-wood-comb",
        "Neem Wood Comb",
        "Hand-carved neem comb. Gentle on the scalp; no static.",
        "9615",
        1800,
        (SeedVariant("COMB-NEEM", "Standard", 14900, 60),),
    ),
    SeedProduct(
        "copper-water-bottle",
        "Copper Water Bottle",
        "Pure copper bottle with a leak-proof cap.",
        "7418",
        1800,
        (
            SeedVariant("BOTTLE-CU-750", "750 ml", 64900, 0, {"size": "750 ml"}),
            SeedVariant("BOTTLE-CU-1L", "1 L", 79900, 2, {"size": "1 L"}),
        ),
    ),
)


async def seed_catalog(session: AsyncSession) -> int:
    """Insert CATALOG if there are no products yet. Returns how many products were added."""
    if await session.scalar(select(func.count()).select_from(Product)):
        return 0
    for item in CATALOG:
        product = Product(
            slug=item.slug,
            title=item.title,
            description=item.description,
            status=ProductStatus.ACTIVE.value,
            hsn_code=item.hsn_code,
            gst_rate_bps=item.gst_rate_bps,
            gst_slab_threshold_amount=item.slab[0] if item.slab else None,
            gst_rate_above_slab_bps=item.slab[1] if item.slab else None,
        )
        session.add(product)
        await session.flush()
        for v in item.variants:
            variant = ProductVariant(
                product_id=product.id,
                sku=v.sku,
                name=v.name,
                options=v.options,
                price_amount=v.price_amount,
            )
            session.add(variant)
            await session.flush()
            session.add(Inventory(variant_id=variant.id, on_hand=v.on_hand))
    await session.commit()
    return len(CATALOG)


async def main(settings: Settings | None = None) -> int:
    settings = settings or get_settings()
    if settings.environment not in ("local", "test"):
        raise SystemExit("Refusing to seed sample data outside local/test.")
    engine = create_async_engine(str(settings.database_url))
    try:
        async with AsyncSession(engine, expire_on_commit=False) as session:
            added = await seed_catalog(session)
    finally:
        await engine.dispose()
    print(
        f"Seeded {added} sample products."
        if added
        else "Catalog already has products; nothing to seed."
    )
    return added


if __name__ == "__main__":
    asyncio.run(main())
