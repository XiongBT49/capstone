from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools.debug_validate_helpers import bid_text


def packages_with_identical_prices(bids: list[dict]) -> list[str]:
    packages = sorted({item.get("package_id") for item in bids})
    bad = []
    for package_id in packages:
        prices = [item.get("quotation") for item in bids if item.get("package_id") == package_id]
        if len(prices) > 1 and len(set(prices)) < len(prices):
            bad.append(str(package_id))
    return bad


def bids_with_mismatched_breakdowns(bids: list[dict]) -> list[str]:
    bad = []
    for bid in bids:
        breakdown = bid.get("quotation_breakdown", [])
        if not breakdown:
            bad.append(str(bid.get("bidder_id")))
            continue
        total = sum(float(item.get("amount", 0)) for item in breakdown)
        if abs(total - float(bid.get("quotation", 0))) > 1:
            bad.append(str(bid.get("bidder_id")))
    return bad


def bids_with_summary_price_mismatch(bids: list[dict]) -> list[str]:
    bad = []
    for bid in bids:
        quotation = float(bid.get("quotation", 0))
        summary = str(bid.get("submission_summary", ""))
        amounts = _summary_total_amounts(summary)
        if [amount for amount in amounts if abs(amount - quotation) > 1]:
            bad.append(str(bid.get("bidder_id")))
    return bad


def shortened_supervision_period_bids(bids: list[dict]) -> list[str]:
    supervision_bids = [bid for bid in bids if bid.get("package_id") == "supervision_package"]
    periods = {bid.get("bidder_id"): _month_counts(bid_text(bid)) for bid in supervision_bids}
    expected = max([count for counts in periods.values() for count in counts], default=0)
    if expected < 18:
        return []
    bad = []
    for bid in supervision_bids:
        text = bid_text(bid)
        counts = periods.get(bid.get("bidder_id"), [])
        covers_expected = _covers_expected_period(text, expected)
        optional_extension = ("option to extend" in text or "optional extension" in text) and not covers_expected
        short_period = any(count <= expected / 2 for count in counts) and not covers_expected
        if optional_extension or short_period:
            bad.append(str(bid.get("bidder_id")))
    return bad


def _summary_total_amounts(summary: str) -> list[float]:
    patterns = [
        r"\b(?:submits?|submitted|offers?|quotes?|bids?)\s+MOP\s*([0-9][0-9,]*(?:\.[0-9]+)?)",
        r"\b(?:quotation|total|lump[- ]sum|fixed[- ]price(?: bid)?)\s+(?:is|of|at|equals?|amounts? to|comes to)\s+MOP\s*([0-9][0-9,]*(?:\.[0-9]+)?)",
        r"\b(?:quotation|total|lump[- ]sum|fixed[- ]price(?: bid)?):\s*MOP\s*([0-9][0-9,]*(?:\.[0-9]+)?)",
    ]
    values = []
    for pattern in patterns:
        values.extend(_parse_money(match) for match in re.findall(pattern, summary, flags=re.I))
    return values


def _parse_money(value: str) -> float:
    return float(value.replace(",", ""))


def _month_counts(text: str) -> list[int]:
    return [int(match) for match in re.findall(r"\b(\d{1,2})[- ]?month", text)]


def _covers_expected_period(text: str, expected: int) -> bool:
    patterns = [
        rf"\b{expected}[- ]?month\s+(?:base|full|supervision|service|period)",
        rf"(?:base|full)\s+(?:supervision\s+)?(?:period\s+of\s+)?{expected}[- ]?month",
        rf"supervision\s+period\s+of\s+{expected}\s+months?",
        rf"for\s+(?:the\s+)?(?:full\s+)?{expected}[- ]?month",
    ]
    return any(re.search(pattern, text) for pattern in patterns)


def main() -> None:
    parser = argparse.ArgumentParser(description="Inspect bid pricing quality.")
    parser.add_argument("run_dir", type=Path)
    run_dir = parser.parse_args().run_dir
    bids = json.loads((run_dir / "bid_documents.json").read_text(encoding="utf-8"))
    findings = {
        "identical_package_prices": packages_with_identical_prices(bids),
        "mismatched_breakdowns": bids_with_mismatched_breakdowns(bids),
        "summary_price_mismatch": bids_with_summary_price_mismatch(bids),
        "shortened_supervision_period": shortened_supervision_period_bids(bids),
    }
    failed = {key: value for key, value in findings.items() if value}
    if failed:
        raise SystemExit(json.dumps(failed, indent=2))
    print(f"Pricing inspection OK: {run_dir}")


if __name__ == "__main__":
    main()
