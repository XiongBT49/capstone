from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.writers import REQUIRED_OUTPUTS, missing_required_outputs
from tools.inspect_awards import (
    award_fallback_language,
    bad_award_framing,
    numbered_award_conditions,
    provisional_award_language,
    quotation_called_premium,
    unsafe_price_gap_language,
)
from tools.inspect_pricing import bids_with_mismatched_breakdowns, packages_with_identical_prices


ROLE_PROMPT_HEADERS = (
    "you are an owner-side company member agent.",
    "you are a designer company member agent.",
    "you are a supplier company member agent.",
    "you are a contractor company member agent.",
    "you are a third-party supervision service company member agent.",
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Inspect a codedemo_v2 result directory.")
    parser.add_argument("run_dir", type=Path)
    return parser.parse_args()


def main() -> None:
    run_dir = parse_args().run_dir
    missing = missing_required_outputs(run_dir)
    if missing:
        raise SystemExit(f"Missing required outputs: {missing}")
    discussion = json.loads((run_dir / "agent_discussion_history.json").read_text(encoding="utf-8"))
    companies = json.loads((run_dir / "companies.json").read_text(encoding="utf-8"))
    bids = json.loads((run_dir / "bid_documents.json").read_text(encoding="utf-8"))
    events = json.loads((run_dir / "tender_process_log.json").read_text(encoding="utf-8"))
    evaluations = json.loads((run_dir / "evaluation_report.json").read_text(encoding="utf-8"))
    awards = json.loads((run_dir / "simulated_award_result.json").read_text(encoding="utf-8"))
    duplicate_names = _duplicate_company_names(companies)
    if duplicate_names:
        raise SystemExit(f"Duplicate company names in companies.json: {duplicate_names[:10]}")
    duplicated_prices = packages_with_identical_prices(bids)
    if duplicated_prices:
        raise SystemExit(f"Package bid prices need bidder-specific variation: {duplicated_prices[:10]}")
    bad_breakdowns = bids_with_mismatched_breakdowns(bids)
    if bad_breakdowns:
        raise SystemExit(f"Bid quotation_breakdown totals do not match quotation: {bad_breakdowns[:10]}")
    no_thoughts = [item["message_id"] for item in discussion if not item.get("thoughts")]
    if no_thoughts:
        raise SystemExit(f"Discussion messages missing thoughts: {no_thoughts[:10]}")
    weak_messages = _weak_communication_messages(discussion)
    if weak_messages:
        raise SystemExit(f"Agent messages need fuller outward explanation: {weak_messages[:10]}")
    bad_messages = _non_agentic_messages(discussion)
    if bad_messages:
        raise SystemExit(f"Agent messages contain code or prompt-like text: {bad_messages[:10]}")
    mixed_context = _external_negotiation_context_leaks(discussion)
    if mixed_context:
        raise SystemExit(f"External negotiation messages use internal-team wording: {mixed_context[:10]}")
    bad_awards = bad_award_framing(discussion)
    if bad_awards:
        raise SystemExit(f"Award decisions use post-award or benchmark framing: {bad_awards[:10]}")
    unsafe_price_language = unsafe_price_gap_language(discussion, evaluations, awards)
    if unsafe_price_language:
        raise SystemExit(f"Owner outputs use unsafe percentage price-gap language: {unsafe_price_language[:10]}")
    numbered_awards = numbered_award_conditions(discussion)
    if numbered_awards:
        raise SystemExit(f"Award decisions use numbered conditions instead of prose: {numbered_awards[:10]}")
    fallback_awards = award_fallback_language(discussion, awards)
    if fallback_awards:
        raise SystemExit(f"Award decisions include unrequested fallback award paths: {fallback_awards[:10]}")
    provisional_awards = provisional_award_language(discussion, awards)
    if provisional_awards:
        raise SystemExit(f"Award decisions sound provisional instead of final simulated awards: {provisional_awards[:10]}")
    premium_errors = quotation_called_premium(awards)
    if premium_errors:
        raise SystemExit(f"Award decisions call a total quotation a premium: {premium_errors[:10]}")
    if _has_consortium_discussion(discussion) and not _has_original_consortium_request(events):
        raise SystemExit("Consortium discussions exist, but original participation log has no bid_with_consortium snapshot.")
    reconsidered = _event_count(events, "bid_participation_reconsidered")
    print(f"Result OK: {run_dir}")
    print(f"Discussion messages: {len(discussion)}")
    print(f"Award packages: {len(awards.get('package_awards', []))}")
    print(f"Reconsidered decisions: {reconsidered}")


def _event_count(events: list[dict], event_type: str) -> int:
    return len([item for item in events if item.get("event_type") == event_type])


def _duplicate_company_names(companies: list[dict]) -> list[str]:
    names = [str(item.get("company_name", "")).strip().lower() for item in companies]
    return sorted({name for name in names if name and names.count(name) > 1})


def _has_consortium_discussion(discussion: list[dict]) -> bool:
    return any(item.get("stage") == "consortium_formation" for item in discussion)


def _has_original_consortium_request(events: list[dict]) -> bool:
    return any(
        item.get("event_type") == "bid_participation_decided"
        and item.get("payload", {}).get("decision") == "bid_with_consortium"
        for item in events
    )


def _weak_communication_messages(discussion: list[dict]) -> list[str]:
    return [
        item["message_id"]
        for item in discussion
        if item.get("message_type") != "decision" and len(str(item.get("content", "")).split()) < 35
    ]


def _non_agentic_messages(discussion: list[dict]) -> list[str]:
    markers = (
        "```",
        "def ",
        "class ",
        "system prompt",
        "as an ai",
        "json schema",
        "return json",
        "valid json",
        "do not omit",
        "all listed fields are mandatory",
        "system instruction",
        "post-award recap",
        "post-award negotiation",
        "real-world benchmark",
        "ground truth",
        "bidder x",
        "bidder y",
        "colleagues,\n",
        "regards,",
        *ROLE_PROMPT_HEADERS,
    )
    return [
        item["message_id"]
        for item in discussion
        if item.get("message_type") != "decision"
        and _has_non_agentic_text(_message_text(item), markers)
    ]


def _external_negotiation_context_leaks(discussion: list[dict]) -> list[str]:
    markers = ("colleague", "colleagues", "teammate", "teammates", "our team members")
    return [
        item["message_id"]
        for item in discussion
        if str(item.get("round_type", "")).startswith("external_")
        and any(marker in _message_text(item).lower() for marker in markers)
    ]


def _has_non_agentic_text(text: str, markers: tuple[str, ...]) -> bool:
    lowered = text.lower()
    return any(marker in lowered for marker in markers) or bool(re.search(r"(?m)^\s*import\s+\w+", text))


def _message_text(item: dict) -> str:
    fields = ["content", "recommendation", "decision_impact"]
    return "\n".join(str(item.get(field, "")) for field in fields)


if __name__ == "__main__":
    main()
