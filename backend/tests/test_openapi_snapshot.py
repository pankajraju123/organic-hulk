from scripts.export_openapi import SNAPSHOT, render


def test_openapi_snapshot_is_up_to_date() -> None:
    assert SNAPSHOT.exists(), "Missing backend/openapi.json. Run: python -m scripts.export_openapi"
    assert SNAPSHOT.read_text(encoding="utf-8") == render(), (
        "backend/openapi.json is stale. Run: python -m scripts.export_openapi"
    )


def test_spec_documents_only_the_sot_error_envelope() -> None:
    # FastAPI's default 422 schema differs from our envelope; endpoints must declare
    # `422: {"model": ErrorResponse}` so generated clients expect the real shape.
    assert "HTTPValidationError" not in render()
