"""Dev seed script (idempotent) and local-dev CORS."""

import pytest
from alembic import command
from fastapi.testclient import TestClient

from app import seed
from app.config import Settings
from app.main import DEV_WEB_ORIGINS, cors_origins
from tests.db_utils import alembic_config, api_client, fetch, plain_dsn, run, throwaway_database


@pytest.mark.db
def test_seed_is_idempotent_and_feeds_the_catalog(capsys: pytest.CaptureFixture[str]) -> None:
    with throwaway_database("seed_test") as url:
        command.upgrade(alembic_config(url), "head")
        settings = Settings(database_url=url)
        first = run(seed.main(settings))
        n = len(seed.CATALOG)
        assert first == seed.SeedResult(len(seed.CATEGORIES), n, 0, n)  # + one illustration each
        assert not run(seed.main(settings))  # second run: nothing to do
        assert "already up to date" in capsys.readouterr().out

        dsn = plain_dsn(url)
        counts = run(
            fetch(
                dsn,
                "SELECT (SELECT count(*) FROM products) AS p,"
                " (SELECT count(*) FROM product_variants) AS v,"
                " (SELECT count(*) FROM inventory) AS i,"
                " (SELECT count(*) FROM products WHERE category_id IS NULL) AS uncategorised",
            )
        )[0]
        variants = sum(len(p.variants) for p in seed.CATALOG)
        assert (counts["p"], counts["v"], counts["i"]) == (len(seed.CATALOG), variants, variants)
        assert counts["uncategorised"] == 0

        with api_client(url) as api:
            products = api.get("/api/v1/products?limit=100").json()["data"]
            assert len(products) == len(seed.CATALOG)
            kurta = api.get("/api/v1/products/handloom-cotton-kurta").json()
            rates = {v["sku"]: v["gst_rate_bps"] for v in kurta["variants"]}
            assert rates == {"KURTA-COT-M": 500, "KURTA-COT-L": 500, "KURTA-SILK-M": 1800}
            categories = api.get("/api/v1/categories").json()["data"]
            assert [c["slug"] for c in categories] == [c[0] for c in seed.CATEGORIES]
            assert all(c["product_count"] >= 1 for c in categories)
            featured = api.get("/api/v1/products?sort=featured&limit=1").json()["data"][0]
            assert featured["slug"] == "organic-basmati-rice"
            assert featured["badges"] == ["organic", "best_seller"]
            assert featured["image"] == {
                "url": "http://testserver/media/products/sample-organic-basmati-rice.svg",
                "alt": "Illustration of Organic Basmati Rice",
                "width": 800,
                "height": 1000,
            }


@pytest.mark.db
def test_seed_upgrades_a_catalog_seeded_before_categories() -> None:
    """Products from the first seed (no category) get storefront fields; stock is untouched."""
    with throwaway_database("seed_upgrade_test") as url:
        command.upgrade(alembic_config(url), "head")
        dsn = plain_dsn(url)
        rows = run(
            fetch(
                dsn,
                "INSERT INTO products (slug, title, status, gst_rate_bps)"
                " VALUES ('organic-basmati-rice', 'Organic Basmati Rice', 'active', 500)"
                " RETURNING id",
            )
        )
        run(
            fetch(
                dsn,
                "WITH v AS (INSERT INTO product_variants (product_id, sku, name, price_amount)"
                " VALUES ($1, 'RICE-BAS-1KG', '1 kg', 18900) RETURNING id)"
                " INSERT INTO inventory (variant_id, on_hand) SELECT id, 7 FROM v RETURNING id",
                rows[0]["id"],
            )
        )
        result = run(seed.main(Settings(database_url=url)))
        assert result.products_enriched == 1
        assert result.products_added == len(seed.CATALOG) - 1
        rice = run(
            fetch(
                dsn,
                "SELECT p.unit_label, p.featured_rank, c.slug, i.on_hand FROM products p"
                " JOIN categories c ON c.id = p.category_id"
                " JOIN product_variants v ON v.product_id = p.id"
                " JOIN inventory i ON i.variant_id = v.id WHERE p.slug = 'organic-basmati-rice'",
            )
        )
        assert [tuple(r) for r in rice] == [("bag", 90, "grains-rice", 7)]


def test_seed_refused_outside_local() -> None:
    settings = Settings(
        environment="production",
        jwt_secret="p" * 40,
        email_provider="smtp",
        smtp_host="smtp.example.com",
        email_from="S <a@b.co>",
        payment_provider="razorpay",
        razorpay_key_id="rzp_live_x",
        razorpay_key_secret="s" * 20,
        razorpay_webhook_secret="w" * 20,
    )
    with pytest.raises(SystemExit):
        run(seed.main(settings))


def test_cors_allows_the_dev_web_origins(client: TestClient) -> None:
    for origin in DEV_WEB_ORIGINS:
        res = client.options(
            "/api/v1/products",
            headers={
                "Origin": origin,
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "Idempotency-Key, Content-Type",
            },
        )
        assert res.status_code == 200
        assert res.headers["access-control-allow-origin"] == origin
    res = client.options(
        "/api/v1/products",
        headers={"Origin": "https://evil.example", "Access-Control-Request-Method": "GET"},
    )
    assert "access-control-allow-origin" not in res.headers


def test_cors_origins_per_environment() -> None:
    assert cors_origins(Settings()) == DEV_WEB_ORIGINS  # test env
    assert cors_origins(Settings(cors_allow_origins=["https://shop.example"])) == [
        "https://shop.example"
    ]
    deployed = Settings(
        environment="staging",
        jwt_secret="p" * 40,
        email_provider="smtp",
        smtp_host="smtp.example.com",
        email_from="S <a@b.co>",
        payment_provider="razorpay",
        razorpay_key_id="rzp_test_x",
        razorpay_key_secret="s" * 20,
        razorpay_webhook_secret="w" * 20,
    )
    assert cors_origins(deployed) == []
