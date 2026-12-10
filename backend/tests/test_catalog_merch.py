"""Catalog merchandising: categories, search, sort, images, specs, related products."""

import json
import uuid
from collections.abc import Iterator
from typing import Any

import pytest
from alembic import command
from fastapi.testclient import TestClient

from tests.db_utils import (
    alembic_config,
    api_client,
    execute,
    fetch,
    plain_dsn,
    run,
    throwaway_database,
)
from tests.seed import Seeder

pytestmark = pytest.mark.db


@pytest.fixture(scope="module")
def db_url() -> Iterator[str]:
    with throwaway_database("catalog_merch_test") as url:
        command.upgrade(alembic_config(url), "head")
        yield url


@pytest.fixture
def dsn(db_url: str) -> str:
    dsn = plain_dsn(db_url)
    run(execute(dsn, "TRUNCATE products, product_variants, inventory, categories CASCADE"))
    return dsn


@pytest.fixture
def seed(dsn: str) -> Seeder:
    return Seeder(dsn)


@pytest.fixture
def api(db_url: str, dsn: str) -> Iterator[TestClient]:
    with api_client(db_url) as client:
        yield client


def _category(dsn: str, slug: str, name: str, position: int = 0, active: bool = True) -> uuid.UUID:
    return run(
        fetch(
            dsn,
            "INSERT INTO categories (slug, name, position, is_active) VALUES ($1, $2, $3, $4)"
            " RETURNING id",
            slug,
            name,
            position,
            active,
        )
    )[0]["id"]


def _merch(dsn: str, product: uuid.UUID, **fields: Any) -> None:
    for column, value in fields.items():
        cast = "::jsonb" if column == "specs" else ""
        value = json.dumps(value) if column == "specs" else value
        run(execute(dsn, f"UPDATE products SET {column} = $1{cast} WHERE id = $2", value, product))


def _slugs(res: Any) -> list[str]:
    assert res.status_code == 200, res.text
    return [p["slug"] for p in res.json()["data"]]


def _walk(api: TestClient, params: dict[str, Any]) -> list[str]:
    """Follow next_cursor with limit=2 until the end."""
    slugs: list[str] = []
    cursor = None
    for _ in range(20):
        query = {"limit": 2, **params} | ({"cursor": cursor} if cursor else {})
        body = api.get("/api/v1/products", params=query).json()
        slugs += [p["slug"] for p in body["data"]]
        cursor = body["next_cursor"]
        if cursor is None:
            return slugs
    raise AssertionError("pagination did not end")


@pytest.fixture
def shelf(dsn: str, seed: Seeder) -> dict[str, uuid.UUID]:
    """Five products across two categories with distinct prices and featured ranks."""
    grains = _category(dsn, "grains-rice", "Grains & Rice", position=1)
    oils = _category(dsn, "oils-ghee", "Oils & Ghee", position=0)
    _category(dsn, "empty-shelf", "Empty Shelf", position=2)
    _category(dsn, "retired", "Retired", position=3, active=False)
    ids = {}
    for slug, price, cat, rank in [
        ("basmati-rice", 18_900, grains, 5),
        ("brown-rice", 15_900, grains, 0),
        ("red-rice", 21_900, grains, 9),
        ("groundnut-oil", 32_900, oils, 0),
        ("mustard-oil", 24_900, oils, 5),
    ]:
        pid = seed.product(slug)
        seed.variant(pid, slug.upper(), price)
        _merch(dsn, pid, category_id=cat, featured_rank=rank)
        ids[slug] = pid
    return ids


# ── Categories ────────────────────────────────────────────────────────────────


def test_categories_in_display_order_with_visible_counts(
    api: TestClient, seed: Seeder, shelf: dict[str, uuid.UUID], dsn: str
) -> None:
    hidden = seed.product("draft-rice", status="draft")
    seed.variant(hidden, "DRAFT", 100)
    grains = run(fetch(dsn, "SELECT id FROM categories WHERE slug = 'grains-rice'"))[0]["id"]
    _merch(dsn, hidden, category_id=grains)

    res = api.get("/api/v1/categories")
    assert res.status_code == 200
    assert res.json()["data"] == [
        {"slug": "oils-ghee", "name": "Oils & Ghee", "description": None, "product_count": 2},
        {"slug": "grains-rice", "name": "Grains & Rice", "description": None, "product_count": 3},
        {"slug": "empty-shelf", "name": "Empty Shelf", "description": None, "product_count": 0},
    ]


def test_filter_by_category(api: TestClient, shelf: dict[str, uuid.UUID]) -> None:
    oils = api.get("/api/v1/products", params={"category": "oils-ghee"})
    assert set(_slugs(oils)) == {"groundnut-oil", "mustard-oil"}
    assert oils.json()["data"][0]["category"] == {"slug": "oils-ghee", "name": "Oils & Ghee"}
    assert _slugs(api.get("/api/v1/products", params={"category": "retired"})) == []
    assert _slugs(api.get("/api/v1/products", params={"category": "nope"})) == []
    assert api.get("/api/v1/products", params={"category": "Bad Slug"}).status_code == 422


# ── Search ────────────────────────────────────────────────────────────────────


def test_search_matches_title_note_tags_and_category(
    api: TestClient, shelf: dict[str, uuid.UUID], dsn: str
) -> None:
    _merch(dsn, shelf["groundnut-oil"], short_note="Kachi ghani, wood pressed")
    _merch(dsn, shelf["basmati-rice"], tags=["Unpolished", "Aged 2 years"])

    def search(q: str) -> set[str]:
        return set(_slugs(api.get("/api/v1/products", params={"q": q})))

    assert search("RICE") == {"basmati-rice", "brown-rice", "red-rice"}
    assert search("wood") == {"groundnut-oil"}
    assert search("unpolished") == {"basmati-rice"}
    assert search("ghee") == {"groundnut-oil", "mustard-oil"}  # category name
    assert search("  mustard   oil ") == {"mustard-oil"}  # whitespace collapsed
    assert search("%") == set() and search("_") == set()  # LIKE wildcards are literal
    combined = api.get("/api/v1/products", params={"q": "rice", "category": "oils-ghee"})
    assert _slugs(combined) == []


def test_search_validation(api: TestClient) -> None:
    assert api.get("/api/v1/products", params={"q": ""}).status_code == 422
    assert api.get("/api/v1/products", params={"q": "x" * 101}).status_code == 422


# ── Sorting + cursors ─────────────────────────────────────────────────────────


@pytest.mark.parametrize(
    ("sort", "expected"),
    [
        ("price_asc", ["brown-rice", "basmati-rice", "red-rice", "mustard-oil", "groundnut-oil"]),
        ("price_desc", ["groundnut-oil", "mustard-oil", "red-rice", "basmati-rice", "brown-rice"]),
        # featured_rank desc, then newest first among equal ranks
        ("featured", ["red-rice", "mustard-oil", "basmati-rice", "groundnut-oil", "brown-rice"]),
        ("newest", ["mustard-oil", "groundnut-oil", "red-rice", "brown-rice", "basmati-rice"]),
    ],
)
def test_sorts_paginate_without_gaps(
    api: TestClient, shelf: dict[str, uuid.UUID], sort: str, expected: list[str]
) -> None:
    assert _slugs(api.get("/api/v1/products", params={"sort": sort, "limit": 100})) == expected
    assert _walk(api, {"sort": sort}) == expected


def test_price_sort_ties_are_stable_across_pages(api: TestClient, seed: Seeder) -> None:
    for i in range(5):
        seed.variant(seed.product(f"same-price-{i}"), f"SAME-{i}", 10_000)
    walked = _walk(api, {"sort": "price_asc"})
    assert sorted(walked) == [f"same-price-{i}" for i in range(5)]  # each exactly once


def test_cursor_is_bound_to_its_sort(api: TestClient, shelf: dict[str, uuid.UUID]) -> None:
    cursor = api.get("/api/v1/products", params={"sort": "price_asc", "limit": 1}).json()[
        "next_cursor"
    ]
    res = api.get("/api/v1/products", params={"sort": "newest", "cursor": cursor})
    assert res.status_code == 422
    assert res.json()["error"]["code"] == "invalid_cursor"
    assert api.get("/api/v1/products", params={"sort": "cheapest"}).status_code == 422


# ── Card fields: default variant, image, badges ───────────────────────────────


def test_list_card_fields(api: TestClient, seed: Seeder, dsn: str) -> None:
    p = seed.product("ghee")
    seed.variant(p, "GHEE-200", 29_900, on_hand=0)  # cheapest but sold out
    mid = seed.variant(p, "GHEE-500", 64_900, on_hand=4)
    seed.variant(p, "GHEE-1L", 1_19_900, on_hand=9)
    _merch(
        dsn,
        p,
        badges=["organic", "best_seller"],
        short_note="Bilona method, A2 milk",
        unit_label="jar",
    )
    run(
        execute(
            dsn,
            "INSERT INTO product_images (product_id, url, alt, width, height, position) VALUES"
            " ($1, '/media/products/ghee-2.jpg', 'Back', 800, 1000, 1),"
            " ($1, 'https://cdn.example.com/ghee-1.jpg', 'Jar of ghee', 1200, 1500, 0)",
            p,
        )
    )
    item = api.get("/api/v1/products").json()["data"][0]
    assert item["badges"] == ["organic", "best_seller"]
    assert item["short_note"] == "Bilona method, A2 milk"
    assert item["unit_label"] == "jar"
    assert item["variant_count"] == 3
    assert item["default_variant"]["id"] == str(mid)  # cheapest *in stock*
    assert item["default_variant"]["available_quantity"] == 4
    assert item["image"] == {
        "url": "https://cdn.example.com/ghee-1.jpg",
        "alt": "Jar of ghee",
        "width": 1200,
        "height": 1500,
    }

    detail = api.get("/api/v1/products/ghee").json()
    assert [img["url"] for img in detail["images"]] == [
        "https://cdn.example.com/ghee-1.jpg",
        "http://testserver/media/products/ghee-2.jpg",  # /media resolved to absolute
    ]


def test_db_rejects_unknown_badges_and_bad_image_urls(seed: Seeder, dsn: str) -> None:
    p = seed.product("soap")
    with pytest.raises(Exception, match="badges_allowed"):
        _merch(dsn, p, badges=["free_money"])
    with pytest.raises(Exception, match="url_format"):
        run(
            execute(
                dsn,
                "INSERT INTO product_images (product_id, url, alt, width, height)"
                " VALUES ($1, 'http://insecure.example/a.jpg', 'a', 1, 1)",
                p,
            )
        )


# ── Detail extras + related ───────────────────────────────────────────────────


def test_detail_has_category_tags_and_specs(
    api: TestClient, shelf: dict[str, uuid.UUID], dsn: str
) -> None:
    specs = [
        {"label": "Shelf life", "value": "12 months"},
        {"label": "Origin", "value": "Dehradun"},
    ]
    _merch(dsn, shelf["basmati-rice"], tags=["Unpolished"], specs=specs, unit_label="bag")
    detail = api.get("/api/v1/products/basmati-rice").json()
    assert detail["category"] == {"slug": "grains-rice", "name": "Grains & Rice"}
    assert detail["tags"] == ["Unpolished"]
    assert detail["specs"] == specs
    assert detail["unit_label"] == "bag"


def test_related_prefers_same_category(api: TestClient, shelf: dict[str, uuid.UUID]) -> None:
    res = api.get("/api/v1/products/basmati-rice/related", params={"limit": 3})
    assert _slugs(res) == ["red-rice", "brown-rice", "mustard-oil"]  # grains first, then featured
    assert len(_slugs(api.get("/api/v1/products/basmati-rice/related", params={"limit": 12}))) == 4
    assert api.get("/api/v1/products/nope/related").status_code == 404
    assert api.get("/api/v1/products/basmati-rice/related?limit=13").status_code == 422
