"""Development catalog seed: `python -m app.seed` (from backend/, venv active).

Idempotent, matched by slug, in one transaction:
- categories missing by slug are inserted;
- sample products missing by slug are inserted with variants, stock and storefront fields;
- existing sample products that have no category yet get their storefront fields filled in
  (so a catalog seeded before categories existed is upgraded). Nothing else is touched.
Refused in staging/production.

Prices are GST-inclusive paise. GST rates and HSN codes are plausible sample data, not tax
advice (SOT §3 "GST": rates are data; verify with a CA).

Images: sample products without any image get the illustrated packshot
media/products/sample-<slug>.svg (drawn by scripts/make_sample_media.py, 800×1000), if the
file exists. Real photos are added with `python -m app.media add …`.
"""

import asyncio
from dataclasses import dataclass, field

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine

from app.config import Settings, get_settings
from app.main import MEDIA_DIR
from app.models import Category, Inventory, Product, ProductImage, ProductVariant
from app.models.enums import ProductStatus

CATEGORIES: tuple[tuple[str, str, str], ...] = (
    ("grains-rice", "Grains & Rice", "Unpolished rice and whole grains from small farms."),
    ("oils-ghee", "Oils & Ghee", "Cold-pressed oils and slow-cooked ghee."),
    ("honey-sweeteners", "Honey & Sweeteners", "Raw honey and unrefined jaggery."),
    ("handloom", "Handloom & Apparel", "Handwoven cotton from Indian weavers."),
    ("personal-care", "Personal Care", "Plant-based care for every day."),
    ("kitchen-home", "Kitchen & Home", "Copper, wood and clay for the home."),
)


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
    category: str
    short_note: str
    unit_label: str = "pack"
    badges: tuple[str, ...] = ()
    tags: tuple[str, ...] = ()
    specs: tuple[tuple[str, str], ...] = ()
    featured_rank: int = 0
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
        category="grains-rice",
        short_note="Aged 2 years · ideal for biryani and pulao",
        unit_label="bag",
        badges=("organic", "best_seller"),
        tags=("Unpolished", "Aged 2 years", "Long grain"),
        specs=(
            ("Origin", "Dehradun, Uttarakhand"),
            ("Grain length", "8.3 mm average"),
            ("Shelf life", "12 months"),
            ("Storage", "Airtight, cool and dry"),
            ("Cooking", "1 : 1.75 water, soak 30 min"),
        ),
        featured_rank=90,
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
        category="oils-ghee",
        short_note="Wood-pressed · for everyday Indian cooking",
        unit_label="bottle",
        badges=("bulk_save",),
        tags=("Kachi ghani", "Unrefined"),
        specs=(
            ("Extraction", "Wooden cold press (marachekku)"),
            ("Smoke point", "Medium-high, about 160 °C"),
            ("Shelf life", "9 months"),
        ),
        featured_rank=70,
    ),
    SeedProduct(
        "himalayan-wildflower-honey",
        "Himalayan Wildflower Honey",
        "Raw, unfiltered multi-flora honey from Kinnaur bee-keepers.",
        "0409",
        500,
        (SeedVariant("HONEY-WILD-500G", "500 g", 44900, 3, {"size": "500 g"}),),
        category="honey-sweeteners",
        short_note="Raw and unfiltered · small-batch from Kinnaur",
        unit_label="jar",
        badges=("organic",),
        tags=("Raw", "Multi-flora", "Unheated"),
        specs=(("Source", "Kinnaur, Himachal Pradesh"), ("Shelf life", "24 months")),
        featured_rank=80,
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
        category="handloom",
        short_note="Handwoven in Bhagalpur · breathable for summer",
        unit_label="piece",
        tags=("Handwoven", "Natural dyes"),
        specs=(
            ("Fabric", "Handloom cotton / silk blend"),
            ("Care", "Hand wash cold, dry in shade"),
        ),
        slab=(250000, 1800),
        featured_rank=40,
    ),
    SeedProduct(
        "neem-wood-comb",
        "Neem Wood Comb",
        "Hand-carved neem comb. Gentle on the scalp; no static.",
        "9615",
        1800,
        (SeedVariant("COMB-NEEM", "Standard", 14900, 60),),
        category="personal-care",
        short_note="Hand-carved · gentle, anti-static",
        unit_label="piece",
        tags=("Plastic-free",),
        specs=(("Material", "Neem wood"), ("Length", "18 cm")),
        featured_rank=20,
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
        category="kitchen-home",
        short_note="Pure copper · leak-proof cap",
        unit_label="bottle",
        tags=("Ayurvedic", "Leak-proof"),
        specs=(("Material", "99.9% copper"), ("Care", "Clean with lemon and salt weekly")),
        featured_rank=30,
    ),
    SeedProduct(
        "organic-brown-rice",
        "Organic Brown Rice",
        "Whole-grain brown rice with the bran intact: nutty, chewy and filling.",
        "1006",
        500,
        (
            SeedVariant("RICE-BRN-1KG", "1 kg", 15900, 30, {"size": "1 kg"}),
            SeedVariant("RICE-BRN-5KG", "5 kg", 72900, 8, {"size": "5 kg"}),
        ),
        category="grains-rice",
        short_note="High-fibre whole grain · everyday staple",
        unit_label="bag",
        badges=("organic", "bulk_save"),
        tags=("Whole grain", "High fibre"),
        specs=(("Cooking", "1 : 2 water, 35 min"), ("Shelf life", "9 months")),
        featured_rank=60,
    ),
    SeedProduct(
        "a2-desi-cow-ghee",
        "A2 Desi Cow Ghee",
        "Slow-cooked by the bilona method from cultured A2 milk of grass-fed Gir cows.",
        "0405",
        1200,
        (
            SeedVariant("GHEE-A2-500", "500 ml", 89900, 10, {"size": "500 ml"}),
            SeedVariant("GHEE-A2-1L", "1 L", 169900, 4, {"size": "1 L"}),
        ),
        category="oils-ghee",
        short_note="Bilona method · grass-fed Gir cows",
        unit_label="jar",
        badges=("best_seller",),
        tags=("Bilona", "A2 milk", "Grass-fed"),
        specs=(("Method", "Hand-churned bilona"), ("Shelf life", "12 months")),
        featured_rank=85,
    ),
    SeedProduct(
        "organic-jaggery-powder",
        "Organic Jaggery Powder",
        "Chemical-free jaggery powder from organic sugarcane, slow-boiled in open pans.",
        "1701",
        500,
        (
            SeedVariant("JAGG-500G", "500 g", 14900, 50, {"size": "500 g"}),
            SeedVariant("JAGG-2KG", "2 kg", 54900, 14, {"size": "2 kg"}),
        ),
        category="honey-sweeteners",
        short_note="Unrefined · a swap for white sugar",
        unit_label="pack",
        badges=("organic", "bulk_save"),
        tags=("Unrefined", "No sulphur"),
        specs=(("Source", "Organic sugarcane, Maharashtra"), ("Shelf life", "6 months")),
        featured_rank=50,
    ),
    SeedProduct(
        "herbal-neem-soap",
        "Herbal Neem Soap (Pack of 3)",
        "Cold-process soap with neem, tulsi and coconut oil. No synthetic fragrance.",
        "3401",
        1800,
        (SeedVariant("SOAP-NEEM-3", "3 × 100 g", 24900, 25, {"size": "3 × 100 g"}),),
        category="personal-care",
        short_note="Cold-process · neem, tulsi and coconut",
        unit_label="pack",
        badges=("new_arrival",),
        tags=("Cold-process", "Fragrance-free"),
        specs=(("Ingredients", "Neem, tulsi, coconut oil"), ("Weight", "100 g per bar")),
        featured_rank=45,
    ),
    SeedProduct(
        "handwoven-cotton-towel",
        "Handwoven Cotton Towel",
        "Soft, quick-drying handloom towel woven in Kerala.",
        "6302",
        500,
        (SeedVariant("TOWEL-CTN", "75 × 150 cm", 39900, 15, {"size": "75 × 150 cm"}),),
        category="handloom",
        short_note="Quick-drying · woven in Kerala",
        unit_label="piece",
        badges=("new_arrival",),
        tags=("Handwoven", "Quick-dry"),
        specs=(("Size", "75 × 150 cm"), ("Fabric", "100% cotton")),
        featured_rank=35,
    ),
)


@dataclass(frozen=True)
class SeedResult:
    categories_added: int = 0
    products_added: int = 0
    products_enriched: int = 0
    images_added: int = 0

    def __bool__(self) -> bool:
        return bool(
            self.categories_added
            or self.products_added
            or self.products_enriched
            or self.images_added
        )


SAMPLE_IMAGE_SIZE = (800, 1000)


async def _seed_sample_images(session: AsyncSession) -> int:
    """Attach the illustrated packshot to sample products that have no image at all."""
    added = 0
    for item in CATALOG:
        if not (MEDIA_DIR / "products" / f"sample-{item.slug}.svg").is_file():
            continue
        product = await session.scalar(select(Product).where(Product.slug == item.slug))
        if product is None:
            continue
        has_images = await session.scalar(
            select(func.count())
            .select_from(ProductImage)
            .where(ProductImage.product_id == product.id)
        )
        if has_images:
            continue
        session.add(
            ProductImage(
                product_id=product.id,
                url=f"/media/products/sample-{item.slug}.svg",
                alt=f"Illustration of {item.title}",
                width=SAMPLE_IMAGE_SIZE[0],
                height=SAMPLE_IMAGE_SIZE[1],
                position=0,
            )
        )
        added += 1
    return added


def _merch_fields(item: SeedProduct, category_id: object) -> dict[str, object]:
    return {
        "category_id": category_id,
        "short_note": item.short_note,
        "unit_label": item.unit_label,
        "badges": list(item.badges),
        "tags": list(item.tags),
        "specs": [{"label": label, "value": value} for label, value in item.specs],
        "featured_rank": item.featured_rank,
    }


async def seed_catalog(session: AsyncSession) -> SeedResult:
    existing_cats = {c.slug: c for c in await session.scalars(select(Category))}
    cats_added = 0
    for position, (slug, name, description) in enumerate(CATEGORIES):
        if slug not in existing_cats:
            category = Category(slug=slug, name=name, description=description, position=position)
            session.add(category)
            existing_cats[slug] = category
            cats_added += 1
    await session.flush()

    products = {
        p.slug: p
        for p in await session.scalars(
            select(Product).where(Product.slug.in_([i.slug for i in CATALOG]))
        )
    }
    added = enriched = 0
    for item in CATALOG:
        merch = _merch_fields(item, existing_cats[item.category].id)
        product = products.get(item.slug)
        if product is not None:
            if product.category_id is None:  # seeded before categories existed
                for name, value in merch.items():
                    setattr(product, name, value)
                enriched += 1
            continue
        product = Product(
            slug=item.slug,
            title=item.title,
            description=item.description,
            status=ProductStatus.ACTIVE.value,
            hsn_code=item.hsn_code,
            gst_rate_bps=item.gst_rate_bps,
            gst_slab_threshold_amount=item.slab[0] if item.slab else None,
            gst_rate_above_slab_bps=item.slab[1] if item.slab else None,
            **merch,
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
        added += 1
    await session.flush()
    images = await _seed_sample_images(session)
    await session.commit()
    return SeedResult(cats_added, added, enriched, images)


async def main(settings: Settings | None = None) -> SeedResult:
    settings = settings or get_settings()
    if settings.environment not in ("local", "test"):
        raise SystemExit("Refusing to seed sample data outside local/test.")
    engine = create_async_engine(str(settings.database_url))
    try:
        async with AsyncSession(engine, expire_on_commit=False) as session:
            result = await seed_catalog(session)
    finally:
        await engine.dispose()
    if result:
        print(
            f"Seeded {result.categories_added} categories and {result.products_added} products;"
            f" filled storefront fields on {result.products_enriched} existing products;"
            f" added {result.images_added} sample images."
        )
    else:
        print("Sample catalog already up to date; nothing to seed.")
    return result


if __name__ == "__main__":
    asyncio.run(main())
