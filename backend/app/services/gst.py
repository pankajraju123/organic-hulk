"""India GST maths for GST-inclusive prices (SOT §3 "GST"). Pure functions, integer paise only.

Rates are basis points (1800 = 18%). Nothing here touches the DB or HTTP.
"""

from collections.abc import Sequence
from dataclasses import dataclass

BPS = 10_000


def effective_gst_rate_bps(
    unit_price_amount: int,
    gst_rate_bps: int,
    slab_threshold_amount: int | None,
    rate_above_slab_bps: int | None,
) -> int:
    """Rate for one unit, applying an optional price slab (e.g. apparel 5% / 18%).

    The slab compares the unit's taxable value at the base rate,
    unit_price / (1 + base rate), with the threshold. Integer arithmetic avoids rounding.
    """
    if slab_threshold_amount is None or rate_above_slab_bps is None:
        return gst_rate_bps
    if unit_price_amount * BPS <= slab_threshold_amount * (BPS + gst_rate_bps):
        return gst_rate_bps
    return rate_above_slab_bps


def included_gst(amount: int, rate_bps: int) -> int:
    """GST contained in a GST-inclusive amount, rounded half-up to the paisa."""
    denominator = BPS + rate_bps
    return (2 * amount * rate_bps + denominator) // (2 * denominator)


@dataclass(frozen=True, slots=True)
class GstSplit:
    cgst_amount: int
    sgst_amount: int
    igst_amount: int


def split_gst(tax_amount: int, seller_state_code: str, place_of_supply_state_code: str) -> GstSplit:
    """Intra-state: CGST + SGST (odd paisa goes to SGST). Inter-state: IGST."""
    if seller_state_code == place_of_supply_state_code:
        cgst = tax_amount // 2
        return GstSplit(cgst_amount=cgst, sgst_amount=tax_amount - cgst, igst_amount=0)
    return GstSplit(cgst_amount=0, sgst_amount=0, igst_amount=tax_amount)


def delivery_charge(subtotal_amount: int, free_threshold_amount: int, charge_amount: int) -> int:
    """Free delivery when the GST-inclusive subtotal reaches the threshold, else a flat fee."""
    return 0 if subtotal_amount >= free_threshold_amount else charge_amount


def shipping_gst_rate_bps(lines: Sequence[tuple[int, int]]) -> int:
    """Delivery is part of a composite supply: tax it at the principal supply's rate.

    lines = [(line_total_amount, gst_rate_bps), ...]. Principal = highest line total
    (ties go to the higher rate). An empty order has no shipping GST.
    """
    if not lines:
        return 0
    return max(lines)[1]
