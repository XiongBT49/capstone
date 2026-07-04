from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools.debug_cases.price_language import has_approx_price_ratio, has_exact_price_multiplier, has_percentage_price_gap


def bad_award_framing(discussion: list[dict]) -> list[str]:
    markers = ("post-award recap", "post-award negotiation", "real-world benchmark", "ground truth")
    return [
        item["message_id"]
        for item in discussion
        if item.get("stage") == "owner_award_decision"
        and any(marker in str(item.get("content", "")).lower() for marker in markers)
    ]


def unsafe_price_gap_language(discussion: list[dict], evaluations: list[dict], awards: dict) -> list[str]:
    items = [(item.get("message_id", "discussion"), _message_text(item)) for item in discussion]
    items.extend((f"evaluation:{item.get('package_id')}", json.dumps(item)) for item in evaluations)
    items.extend((f"award:{item.get('package_id')}", json.dumps(item)) for item in awards.get("package_awards", []))
    return [label for label, text in items if has_percentage_price_gap(text) or has_exact_price_multiplier(text) or has_approx_price_ratio(text)]


def numbered_award_conditions(discussion: list[dict]) -> list[str]:
    markers = ("(1)", "(2)")
    return [
        item["message_id"]
        for item in discussion
        if item.get("stage") == "owner_award_decision"
        and item.get("message_type") == "decision"
        and any(marker in str(item.get("content", "")) for marker in markers)
    ]


def award_fallback_language(discussion: list[dict], awards: dict) -> list[str]:
    markers = ("if negotiation fails", "if the negotiation fails", "revisit the award", "award to shield")
    labels = [
        (item.get("message_id", "discussion"), _message_text(item))
        for item in discussion
        if item.get("stage") == "owner_award_decision" and item.get("message_type") == "decision"
    ]
    labels.extend((f"award:{item.get('package_id')}", json.dumps(item)) for item in awards.get("package_awards", []))
    return [label for label, text in labels if any(marker in text.lower() for marker in markers)]


def provisional_award_language(discussion: list[dict], awards: dict) -> list[str]:
    markers = ("subject to", "conditional on", "award condition", "award is conditional")
    labels = [
        (item.get("message_id", "discussion"), _message_text(item))
        for item in discussion
        if item.get("stage") == "owner_award_decision" and item.get("message_type") == "decision"
    ]
    labels.extend((f"award:{item.get('package_id')}", json.dumps(item)) for item in awards.get("package_awards", []))
    return [label for label, text in labels if any(marker in text.lower() for marker in markers)]


def quotation_called_premium(awards: dict) -> list[str]:
    markers = ("premium from mop", "premium from ")
    return [
        f"award:{item.get('package_id')}"
        for item in awards.get("package_awards", [])
        if any(marker in json.dumps(item).lower() for marker in markers)
    ]


def _message_text(item: dict) -> str:
    fields = ["content", "recommendation", "decision_impact"]
    return "\n".join(str(item.get(field, "")) for field in fields)


def main() -> None:
    parser = argparse.ArgumentParser(description="Inspect owner award and price-language quality.")
    parser.add_argument("run_dir", type=Path)
    run_dir = parser.parse_args().run_dir
    discussion = json.loads((run_dir / "agent_discussion_history.json").read_text(encoding="utf-8"))
    evaluations = json.loads((run_dir / "evaluation_report.json").read_text(encoding="utf-8"))
    awards = json.loads((run_dir / "simulated_award_result.json").read_text(encoding="utf-8"))
    findings = {
        "bad_award_framing": bad_award_framing(discussion),
        "unsafe_price_gap_language": unsafe_price_gap_language(discussion, evaluations, awards),
        "numbered_award_conditions": numbered_award_conditions(discussion),
        "award_fallback_language": award_fallback_language(discussion, awards),
        "provisional_award_language": provisional_award_language(discussion, awards),
        "quotation_called_premium": quotation_called_premium(awards),
    }
    failed = {key: value for key, value in findings.items() if value}
    if failed:
        raise SystemExit(json.dumps(failed, indent=2))
    print(f"Award inspection OK: {run_dir}")


if __name__ == "__main__":
    main()
