from __future__ import annotations

from tools.inspect_pricing import bids_with_summary_price_mismatch


def test_inspector_flags_summary_price_mismatch() -> None:
    bids = [
        {
            "bidder_id": "bidder_bad",
            "quotation": 2_700_000,
            "submission_summary": "The bidder submits MOP 1,350,000 for the complete package.",
        },
        {
            "bidder_id": "bidder_ok",
            "quotation": 2_700_000,
            "submission_summary": "The bidder submits MOP 2,700,000 for the complete package.",
        },
    ]
    assert bids_with_summary_price_mismatch(bids) == ["bidder_bad"]


def test_inspector_allows_component_amounts_in_summary() -> None:
    bids = [
        {
            "bidder_id": "bidder_components",
            "quotation": 2_700_000,
            "submission_summary": "The price includes MOP 450,000 design, MOP 680,000 review, and MOP 225,000 overhead.",
        }
    ]
    assert bids_with_summary_price_mismatch(bids) == []


def test_inspector_allows_bid_total_with_component_amounts() -> None:
    bids = [
        {
            "bidder_id": "bidder_components",
            "quotation": 720_000,
            "submission_summary": (
                "Civic Oversight Services Ltd. bids MOP 720,000 for independent supervision. "
                "The lump sum covers staffing (MOP 420,000), reporting (MOP 80,000), "
                "BIM support (MOP 60,000), and overhead/profit (MOP 60,000)."
            ),
        }
    ]
    assert bids_with_summary_price_mismatch(bids) == []
