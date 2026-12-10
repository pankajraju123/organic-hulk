"""Product photo management from the command line (until an admin panel exists).

    .venv/bin/python -m app.media list   <product-slug>
    .venv/bin/python -m app.media add    <product-slug> <file> --alt "Jar of A2 ghee" [--primary]
    .venv/bin/python -m app.media remove <product-slug> <position>

`add` checks the file is a real JPEG, PNG or WebP (≤ 10 MB, ≤ 8000 px), copies it into
backend/media/products/ under a new name, and records its pixel size so the storefront
reserves space (no layout shift). `--primary` makes it the first (card) image.
SVG uploads are refused: SVG can carry scripts.
"""

import argparse
import asyncio
import shutil
import sys
import uuid
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, UnidentifiedImageError
from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine

from app.config import get_settings
from app.main import MEDIA_DIR
from app.models import Product, ProductImage

PRODUCTS_DIR = MEDIA_DIR / "products"
MAX_BYTES = 10 * 1024 * 1024
MAX_SIDE = 8000
FORMATS = {"JPEG": "jpg", "PNG": "png", "WEBP": "webp"}


class MediaError(Exception):
    pass


@dataclass(frozen=True)
class CheckedImage:
    extension: str
    width: int
    height: int


def check_image(path: Path) -> CheckedImage:
    """Validate an uploaded photo by its content, never by its file name."""
    if not path.is_file():
        raise MediaError(f"No such file: {path}")
    if path.stat().st_size > MAX_BYTES:
        raise MediaError("File is larger than 10 MB; please resize it (about 1600 px is plenty).")
    try:
        with Image.open(path) as img:
            img.verify()  # structural check, also guards against decompression bombs
        with Image.open(path) as img:
            fmt, (width, height) = img.format, img.size
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as exc:
        raise MediaError("Not a readable image. Use JPEG, PNG or WebP.") from exc
    if fmt not in FORMATS:
        raise MediaError(f"{fmt} images are not accepted. Use JPEG, PNG or WebP.")
    if max(width, height) > MAX_SIDE:
        raise MediaError(f"Image is {width}×{height}; the longest side must be ≤ {MAX_SIDE} px.")
    return CheckedImage(FORMATS[fmt], width, height)


async def _product(session: AsyncSession, slug: str) -> Product:
    product = await session.scalar(select(Product).where(Product.slug == slug))
    if product is None:
        raise MediaError(f"No product with slug {slug!r}.")
    return product


async def list_images(session: AsyncSession, slug: str) -> list[ProductImage]:
    product = await _product(session, slug)
    return list(
        await session.scalars(
            select(ProductImage)
            .where(ProductImage.product_id == product.id)
            .order_by(ProductImage.position)
        )
    )


async def add_image(
    session: AsyncSession, slug: str, source: Path, alt: str, *, primary: bool = False
) -> ProductImage:
    alt = " ".join(alt.split())
    if not 1 <= len(alt) <= 200:
        raise MediaError("--alt must describe the photo (1–200 characters).")
    checked = check_image(source)
    product = await _product(session, slug)

    if primary:
        # Shift existing images down by one (two steps keep the unique (product, position) happy).
        await session.execute(
            update(ProductImage)
            .where(ProductImage.product_id == product.id)
            .values(position=ProductImage.position + 100_000)
        )
        await session.execute(
            update(ProductImage)
            .where(ProductImage.product_id == product.id)
            .values(position=ProductImage.position - 100_000 + 1)
        )
        position = 0
    else:
        last = await session.scalar(
            select(func.max(ProductImage.position)).where(ProductImage.product_id == product.id)
        )
        position = 0 if last is None else last + 1

    PRODUCTS_DIR.mkdir(parents=True, exist_ok=True)
    name = f"{slug}-{uuid.uuid4().hex[:10]}.{checked.extension}"
    target = PRODUCTS_DIR / name
    shutil.copyfile(source, target)
    image = ProductImage(
        product_id=product.id,
        url=f"/media/products/{name}",
        alt=alt,
        width=checked.width,
        height=checked.height,
        position=position,
    )
    session.add(image)
    try:
        await session.commit()
    except Exception:
        target.unlink(missing_ok=True)  # keep disk and DB in step
        raise
    return image


async def remove_image(session: AsyncSession, slug: str, position: int) -> ProductImage:
    product = await _product(session, slug)
    image = await session.scalar(
        select(ProductImage).where(
            ProductImage.product_id == product.id, ProductImage.position == position
        )
    )
    if image is None:
        raise MediaError(f"{slug} has no image at position {position}.")
    url = image.url
    await session.delete(image)
    await session.commit()
    if url.startswith("/media/products/"):
        still_used = await session.scalar(
            select(func.count()).select_from(ProductImage).where(ProductImage.url == url)
        )
        if not still_used:
            (MEDIA_DIR / url.removeprefix("/media/")).unlink(missing_ok=True)
    return image


async def _run(args: argparse.Namespace) -> None:
    engine = create_async_engine(str(get_settings().database_url))
    try:
        async with AsyncSession(engine, expire_on_commit=False) as session:
            if args.command == "list":
                images = await list_images(session, args.slug)
                if not images:
                    print(f"{args.slug} has no images.")
                for img in images:
                    print(f"[{img.position}] {img.url}  {img.width}×{img.height}  alt={img.alt!r}")
            elif args.command == "add":
                img = await add_image(
                    session, args.slug, Path(args.file), args.alt, primary=args.primary
                )
                print(f"Added {img.url} ({img.width}×{img.height}) at position {img.position}.")
            else:
                img = await remove_image(session, args.slug, args.position)
                print(f"Removed {img.url}.")
    finally:
        await engine.dispose()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m app.media", description=__doc__.split("\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    p_list = sub.add_parser("list", help="show a product's images in order")
    p_list.add_argument("slug")
    p_add = sub.add_parser("add", help="add a JPEG/PNG/WebP photo to a product")
    p_add.add_argument("slug")
    p_add.add_argument("file")
    p_add.add_argument("--alt", required=True, help="what the photo shows (for screen readers)")
    p_add.add_argument("--primary", action="store_true", help="make it the first (card) image")
    p_rm = sub.add_parser("remove", help="remove the image at a position (see `list`)")
    p_rm.add_argument("slug")
    p_rm.add_argument("position", type=int)
    args = parser.parse_args(argv)
    try:
        asyncio.run(_run(args))
    except MediaError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
