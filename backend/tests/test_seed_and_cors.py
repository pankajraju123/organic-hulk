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
        assert run(seed.main(settings)) == len(seed.CATALOG)
        assert run(seed.main(settings)) == 0  # second run: nothing to do
        assert "already has products" in capsys.readouterr().out

        dsn = plain_dsn(url)
        counts = run(
            fetch(
                dsn,
                "SELECT (SELECT count(*) FROM products) AS p,"
                " (SELECT count(*) FROM product_variants) AS v,"
                " (SELECT count(*) FROM inventory) AS i",
            )
        )[0]
        variants = sum(len(p.variants) for p in seed.CATALOG)
        assert (counts["p"], counts["v"], counts["i"]) == (len(seed.CATALOG), variants, variants)

        with api_client(url) as api:
            products = api.get("/api/v1/products?limit=100").json()["data"]
            assert len(products) == len(seed.CATALOG)
            kurta = api.get("/api/v1/products/handloom-cotton-kurta").json()
            rates = {v["sku"]: v["gst_rate_bps"] for v in kurta["variants"]}
            assert rates == {"KURTA-COT-M": 500, "KURTA-COT-L": 500, "KURTA-SILK-M": 1800}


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
