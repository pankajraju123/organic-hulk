import pytest

from app.services.gst import (
    GstSplit,
    delivery_charge,
    effective_gst_rate_bps,
    included_gst,
    shipping_gst_rate_bps,
    split_gst,
)

APPAREL = {"gst_rate_bps": 500, "slab_threshold_amount": 250_000, "rate_above_slab_bps": 1800}


@pytest.mark.parametrize(
    ("unit_price", "expected"),
    [
        (99_900, 500),  # ₹999 shirt -> 5%
        (262_500, 500),  # ₹2,625 incl. 5% = ₹2,500.00 taxable: still 5%
        (262_501, 1800),  # one paisa more -> 18%
        (499_900, 1800),
    ],
)
def test_apparel_price_slab(unit_price: int, expected: int) -> None:
    assert effective_gst_rate_bps(unit_price, **APPAREL) == expected


def test_no_slab_uses_base_rate() -> None:
    assert effective_gst_rate_bps(10_000_000, 1800, None, None) == 1800


@pytest.mark.parametrize(
    ("amount", "rate", "expected"),
    [
        (118_000, 1800, 18_000),  # ₹1,180 incl. 18% -> ₹180.00
        (105_000, 500, 5_000),  # ₹1,050 incl. 5% -> ₹50.00
        (99_900, 500, 4_757),  # 4757.14 -> 4757
        (4_900, 1800, 747),  # ₹49 delivery: 747.46 -> 747
        (1, 1800, 0),
        (50_000, 0, 0),  # exempt
    ],
)
def test_included_gst(amount: int, rate: int, expected: int) -> None:
    assert included_gst(amount, rate) == expected


def test_included_gst_rounds_half_up() -> None:
    # 201 paise at 100%: exact GST is 100.5 paise -> rounds half-up to 101.
    assert included_gst(201, 10_000) == 101


def test_split_intra_state_cgst_sgst_with_odd_paisa() -> None:
    assert split_gst(4_757, "29", "29") == GstSplit(2_378, 2_379, 0)


def test_split_inter_state_igst() -> None:
    assert split_gst(4_757, "29", "27") == GstSplit(0, 0, 4_757)


def test_split_for_himachal_seller() -> None:
    assert split_gst(18_000, "02", "02") == GstSplit(9_000, 9_000, 0)  # within Himachal
    assert split_gst(18_000, "02", "03") == GstSplit(0, 0, 18_000)  # to Punjab


@pytest.mark.parametrize(
    ("subtotal", "expected"), [(49_899, 4_900), (49_900, 0), (150_000, 0), (0, 4_900)]
)
def test_delivery_charge_free_at_or_above_threshold(subtotal: int, expected: int) -> None:
    assert delivery_charge(subtotal, free_threshold_amount=49_900, charge_amount=4_900) == expected


def test_shipping_gst_uses_principal_line_rate() -> None:
    assert shipping_gst_rate_bps([(99_900, 500), (150_000, 1800)]) == 1800
    assert shipping_gst_rate_bps([(150_000, 500), (150_000, 1800)]) == 1800  # tie -> higher
    assert shipping_gst_rate_bps([]) == 0
