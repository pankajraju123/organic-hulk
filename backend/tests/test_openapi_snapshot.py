from scripts.export_openapi import SNAPSHOT, render


def test_openapi_snapshot_is_up_to_date() -> None:
    assert SNAPSHOT.exists(), "Missing backend/openapi.json. Run: python -m scripts.export_openapi"
    assert SNAPSHOT.read_text(encoding="utf-8") == render(), (
        "backend/openapi.json is stale. Run: python -m scripts.export_openapi"
    )
