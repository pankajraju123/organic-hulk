import uuid

from app.db.ids import uuid7


def test_uuid7_version_and_variant() -> None:
    value = uuid7()
    assert value.version == 7
    assert value.variant == uuid.RFC_4122


def test_uuid7_is_time_ordered_across_milliseconds() -> None:
    import time

    first = uuid7()
    time.sleep(0.002)
    second = uuid7()
    assert first < second
