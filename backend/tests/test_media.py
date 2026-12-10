"""Product photo CLI (app.media): validation, ordering and file cleanup."""

from collections.abc import Iterator
from pathlib import Path

import pytest
from alembic import command
from PIL import Image
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.pool import NullPool

from app import media
from tests.db_utils import alembic_config, execute, fetch, plain_dsn, run, throwaway_database


def _png(path: Path, size: tuple[int, int] = (120, 150)) -> Path:
    Image.new("RGB", size, (200, 180, 150)).save(path, "PNG")
    return path


def test_check_image_accepts_real_photos_only(tmp_path: Path) -> None:
    png = _png(tmp_path / "ok.png")
    assert media.check_image(png) == media.CheckedImage("png", 120, 150)
    jpg = tmp_path / "photo.jpg"
    Image.new("RGB", (64, 48)).save(jpg, "JPEG")
    assert media.check_image(jpg).extension == "jpg"

    renamed = tmp_path / "png-named.jpg"  # extension lies; content decides
    renamed.write_bytes(png.read_bytes())
    assert media.check_image(renamed).extension == "png"

    svg = tmp_path / "x.svg"
    svg.write_text('<svg xmlns="http://www.w3.org/2000/svg"><script>alert(1)</script></svg>')
    fake = tmp_path / "fake.jpg"
    fake.write_bytes(b"not an image at all")
    gif = tmp_path / "anim.gif"
    Image.new("P", (10, 10)).save(gif, "GIF")
    for bad, message in [
        (svg, "Not a readable image"),
        (fake, "Not a readable image"),
        (gif, "GIF images are not accepted"),
        (tmp_path / "missing.png", "No such file"),
    ]:
        with pytest.raises(media.MediaError, match=message):
            media.check_image(bad)


def test_check_image_limits(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(media, "MAX_SIDE", 100)
    with pytest.raises(media.MediaError, match="longest side"):
        media.check_image(_png(tmp_path / "big.png", (101, 50)))
    monkeypatch.setattr(media, "MAX_BYTES", 10)
    with pytest.raises(media.MediaError, match="larger than 10 MB"):
        media.check_image(_png(tmp_path / "heavy.png"))


@pytest.fixture
def db() -> Iterator[str]:
    with throwaway_database("media_test") as url:
        command.upgrade(alembic_config(url), "head")
        dsn = plain_dsn(url)
        run(
            execute(
                dsn,
                "INSERT INTO products (slug, title, status, gst_rate_bps)"
                " VALUES ('ghee', 'Ghee', 'active', 1200)",
            )
        )
        yield url


async def _with_session(url: str, fn):  # type: ignore[no-untyped-def]
    engine = create_async_engine(url, poolclass=NullPool)
    try:
        async with AsyncSession(engine, expire_on_commit=False) as session:
            return await fn(session)
    finally:
        await engine.dispose()


@pytest.mark.db
def test_add_primary_and_remove(db: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    media_dir = tmp_path / "media"
    monkeypatch.setattr(media, "MEDIA_DIR", media_dir)
    monkeypatch.setattr(media, "PRODUCTS_DIR", media_dir / "products")
    first = _png(tmp_path / "a.png", (800, 1000))
    second = _png(tmp_path / "b.png", (600, 600))

    a = run(_with_session(db, lambda s: media.add_image(s, "ghee", first, "  Jar  of ghee ")))
    assert (a.position, a.width, a.height, a.alt) == (0, 800, 1000, "Jar of ghee")
    assert a.url.startswith("/media/products/ghee-") and a.url.endswith(".png")
    assert (media_dir / a.url.removeprefix("/media/")).is_file()

    b = run(_with_session(db, lambda s: media.add_image(s, "ghee", second, "Label", primary=True)))
    rows = run(fetch(plain_dsn(db), "SELECT url, position FROM product_images ORDER BY position"))
    assert [(r["url"], r["position"]) for r in rows] == [(b.url, 0), (a.url, 1)]

    run(_with_session(db, lambda s: media.remove_image(s, "ghee", 1)))
    assert not (media_dir / a.url.removeprefix("/media/")).exists()
    listed = run(_with_session(db, lambda s: media.list_images(s, "ghee")))
    assert [i.url for i in listed] == [b.url]


@pytest.mark.db
def test_errors(db: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(media, "PRODUCTS_DIR", tmp_path / "products")
    png = _png(tmp_path / "a.png")
    with pytest.raises(media.MediaError, match="No product"):
        run(_with_session(db, lambda s: media.add_image(s, "nope", png, "x")))
    with pytest.raises(media.MediaError, match="--alt"):
        run(_with_session(db, lambda s: media.add_image(s, "ghee", png, "   ")))
    with pytest.raises(media.MediaError, match="no image at position 3"):
        run(_with_session(db, lambda s: media.remove_image(s, "ghee", 3)))
    leftovers = list((tmp_path / "products").glob("*")) if (tmp_path / "products").exists() else []
    assert leftovers == []  # nothing copied when validation fails
