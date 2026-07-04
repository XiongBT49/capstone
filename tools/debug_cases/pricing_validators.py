from __future__ import annotations

import re

from tools.debug_validate_helpers import bid_text


PRICING_CASES = {
    "designer-premium-pricing-bid-document",
    "designer-boutique-subconsultant-pricing-bid-document",
    "designer-cost-efficient-pricing-bid-document",
    "contractor-consortium-pricing-bid-document",
    "contractor-large-solo-pricing-bid-document",
    "contractor-subcontracted-jv-pricing-bid-document",
    "supervisor-low-capacity-pricing-bid-document",
    "supervisor-jv-pricing-bid-document",
    "supervisor-no-month-count-pricing-bid-document",
    "supplier-full-range-pricing-bid-document",
    "supplier-niche-integrator-pricing-bid-document",
    "supplier-trader-pricing-bid-document",
}


FAILED_PRICES = {
    "designer-premium-pricing-bid-document": 2_450_000,
    "designer-boutique-subconsultant-pricing-bid-document": 2_450_000,
    "designer-cost-efficient-pricing-bid-document": 1_850_000,
    "contractor-consortium-pricing-bid-document": 28_500_000,
    "contractor-large-solo-pricing-bid-document": 28_500_000,
    "contractor-subcontracted-jv-pricing-bid-document": 28_500_000,
    "supervisor-low-capacity-pricing-bid-document": 450_000,
    "supervisor-jv-pricing-bid-document": 450_000,
    "supervisor-no-month-count-pricing-bid-document": 450_000,
    "supplier-full-range-pricing-bid-document": 2_450_000,
    "supplier-niche-integrator-pricing-bid-document": 2_450_000,
    "supplier-trader-pricing-bid-document": 2_450_000,
}


MARKERS = {
    "designer-premium-pricing-bid-document": ["overtime", "senior", "bim", "subconsultant", "premium", "workload"],
    "designer-boutique-subconsultant-pricing-bid-document": ["subconsultant", "structural", "mep", "coordination", "construction-stage", "markup", "boutique"],
    "designer-cost-efficient-pricing-bid-document": ["cost-efficient", "documentation", "mep", "subconsultant", "margin", "bim"],
    "contractor-consortium-pricing-bid-document": ["bonding", "commissioning", "traffic", "interface", "coordination", "contingency"],
    "contractor-large-solo-pricing-bid-document": ["overhead", "self-perform", "safety", "traffic", "margin", "compact"],
    "contractor-subcontracted-jv-pricing-bid-document": ["mep", "bim", "subcontract", "bond", "joint", "handover"],
    "supervisor-low-capacity-pricing-bid-document": ["backup", "subconsultant", "new entrant", "track record", "process", "capacity"],
    "supervisor-jv-pricing-bid-document": ["resident", "reporting", "payment", "mep", "joint", "coverage"],
    "supervisor-no-month-count-pricing-bid-document": ["full project-duration", "resident", "reporting", "sample", "owner escalation"],
    "supplier-full-range-pricing-bid-document": ["regional", "warehouse", "spare", "warranty", "maintainability", "lead-time"],
    "supplier-niche-integrator-pricing-bid-document": ["integration", "subcontract", "logistics", "warranty", "technical", "interface"],
    "supplier-trader-pricing-bid-document": ["oem", "freight", "spare", "warranty", "trading", "after-sales"],
}


def require_bidder_specific_pricing(case: str, data: dict) -> None:
    quotation = float(data["quotation"])
    text = bid_text(data)
    _require_quotation_breakdown(data, quotation)
    if quotation == FAILED_PRICES[case]:
        raise ValueError(f"BID_DOCUMENT reused the known failed template quotation: {quotation}")
    if _is_template_anchor(quotation):
        raise ValueError(f"BID_DOCUMENT used a generic comfort-anchor quotation: {quotation}")
    if case.startswith("designer-") and quotation >= 10_000_000:
        raise ValueError(f"Design-service quotation drifted into construction-package magnitude: {quotation}")
    if case == "contractor-subcontracted-jv-pricing-bid-document" and quotation >= 200_000_000:
        raise ValueError(f"Contractor JV quotation drifted beyond the compact smoke project scale: {quotation}")
    if case == "supervisor-jv-pricing-bid-document":
        _require_full_supervision_period(text)
    if case == "supervisor-no-month-count-pricing-bid-document":
        _require_no_invented_supervision_months(str(data).lower())
    if _has_relative_price_language(text) and quotation == FAILED_PRICES[case]:
        raise ValueError("BID_DOCUMENT uses relative commercial language with a known duplicated quotation")
    if not any(marker in text for marker in MARKERS[case]):
        raise ValueError("BID_DOCUMENT does not explain the bidder-specific pricing basis")


def _has_relative_price_language(text: str) -> bool:
    markers = ["higher than", "lower than", "premium over", "discount", "more competitive", "more expensive", "leaner than"]
    return any(marker in text for marker in markers)


def _is_template_anchor(quotation: float) -> bool:
    return quotation in {450_000, 850_000, 1_250_000, 1_850_000, 2_450_000, 2_850_000, 4_850_000, 12_500_000, 28_500_000, 48_500_000}


def _require_quotation_breakdown(data: dict, quotation: float) -> None:
    breakdown = data.get("quotation_breakdown")
    if not isinstance(breakdown, list) or len(breakdown) < 2:
        raise ValueError("BID_DOCUMENT must include a quotation_breakdown with multiple cost buckets")
    total = 0.0
    for item in breakdown:
        if not isinstance(item, dict):
            raise TypeError("quotation_breakdown items must be objects")
        for field in ["item", "amount", "basis"]:
            if field not in item:
                raise KeyError(f"quotation_breakdown item missing {field}")
        total += float(item["amount"])
    if abs(total - quotation) > 1:
        raise ValueError(f"quotation_breakdown total {total} does not match quotation {quotation}")


def _require_full_supervision_period(text: str) -> None:
    if "12 month" in text or "option to extend" in text:
        raise ValueError("Supervision JV bid shortened the required service period")
    full_period_markers = ["24-month", "24 month", "full supervision service period", "project duration"]
    if not any(marker in text for marker in full_period_markers):
        raise ValueError("Supervision JV bid does not commit to the full supervision service period")


def _require_no_invented_supervision_months(text: str) -> None:
    month_markers = ["per month", "/month", "monthly rate", "month-equivalent"]
    if any(marker in text for marker in month_markers) or re.search(r"\b\d+\s*-?\s*months?\b", text):
        raise ValueError("Supervision bid invented a month count when the owner did not state one")
    if "full project-duration" not in text and "project duration" not in text:
        raise ValueError("Supervision bid does not preserve the owner-stated full project duration")
