from __future__ import annotations

from tools.inspect_awards import unsafe_price_gap_language
from tools.debug_cases.price_language import has_approx_price_ratio, has_exact_price_multiplier, has_percentage_price_gap
from tools.inspect_pricing import bids_with_mismatched_breakdowns, packages_with_identical_prices, shortened_supervision_period_bids
from tools.inspect_result import (
    _duplicate_company_names,
    _external_negotiation_context_leaks,
    _has_non_agentic_text,
)


def test_inspector_prompt_leakage_detection_allows_business_numbering() -> None:
    assert not _has_non_agentic_text("Their MOP 2.5M bid needs scope confirmation.", ())
    assert not _has_non_agentic_text("Key points: 1) check scope 2) confirm staffing.", ())
    assert not _has_non_agentic_text("Macau import procedures need a customs broker.", ())
    assert not _has_non_agentic_text("**View**\n- Bid if MEP is controlled\n- Use review gates", ())
    assert _has_non_agentic_text("Return JSON with all listed fields.", ("return json",))
    assert _has_non_agentic_text("import os", ())


def test_inspector_flags_external_negotiation_internal_wording() -> None:
    messages = [
        {
            "message_id": "msg_1",
            "round_type": "external_role_negotiation",
            "content": "Colleagues, we should form a joint bid.",
            "recommendation": "support",
            "decision_impact": "positive",
        },
        {
            "message_id": "msg_2",
            "round_type": "internal_review",
            "content": "Colleagues, check our internal risk.",
            "recommendation": "review",
            "decision_impact": "neutral",
        },
    ]
    assert _external_negotiation_context_leaks(messages) == ["msg_1"]


def test_inspector_flags_duplicate_company_names() -> None:
    companies = [
        {"company_name": "Urban Link Builders Ltd.", "company_id": "designer_001"},
        {"company_name": "urban link builders ltd.", "company_id": "contractor_001"},
        {"company_name": "Civic Systems Supply Ltd.", "company_id": "supplier_001"},
    ]
    assert _duplicate_company_names(companies) == ["urban link builders ltd."]


def test_inspector_flags_package_identical_bid_prices() -> None:
    bids = [
        {"package_id": "design_package", "bidder_id": "designer_001", "quotation": 2450000},
        {"package_id": "design_package", "bidder_id": "designer_002", "quotation": 2450000},
        {"package_id": "design_package", "bidder_id": "designer_003", "quotation": 1850000},
        {"package_id": "supplier_package", "bidder_id": "supplier_001", "quotation": 1250000},
        {"package_id": "supplier_package", "bidder_id": "supplier_002", "quotation": 2850000},
    ]
    assert packages_with_identical_prices(bids) == ["design_package"]


def test_inspector_flags_mismatched_quotation_breakdowns() -> None:
    bids = [
        {"bidder_id": "bidder_ok", "quotation": 100, "quotation_breakdown": [{"amount": 40}, {"amount": 60}]},
        {"bidder_id": "bidder_bad", "quotation": 100, "quotation_breakdown": [{"amount": 70}]},
        {"bidder_id": "bidder_missing", "quotation": 100},
    ]
    assert bids_with_mismatched_breakdowns(bids) == ["bidder_bad", "bidder_missing"]


def test_inspector_flags_shortened_supervision_period() -> None:
    bids = [
        {
            "package_id": "supervision_package",
            "bidder_id": "supervisor_full",
            "schedule_commitment": "Full 24-month supervision service for the project duration.",
        },
        {
            "package_id": "supervision_package",
            "bidder_id": "supervisor_short",
            "schedule_commitment": "Full supervision for 12 months, with option to extend monthly.",
        },
    ]
    assert shortened_supervision_period_bids(bids) == ["supervisor_short"]


def test_inspector_allows_short_supervision_when_no_longer_reference() -> None:
    bids = [
        {
            "package_id": "supervision_package",
            "bidder_id": "supervisor_annual",
            "schedule_commitment": "Annual supervision service for 12 months.",
        }
    ]
    assert shortened_supervision_period_bids(bids) == []


def test_inspector_allows_full_supervision_with_optional_extra_extension() -> None:
    bids = [
        {
            "package_id": "supervision_package",
            "bidder_id": "supervisor_full",
            "schedule_commitment": "We commit to a base supervision period of 18 months, with optional extension rates for up to 6 additional months beyond the base period.",
        },
        {
            "package_id": "supervision_package",
            "bidder_id": "supervisor_other",
            "schedule_commitment": "We commit to a supervision period of 18 months aligned with construction, with optional extension rates for owner-approved additional service.",
        },
    ]
    assert shortened_supervision_period_bids(bids) == []


def test_inspector_flags_unsafe_owner_price_gap_language() -> None:
    discussion = [{"message_id": "msg_1", "content": "Bid A is 3% cheaper.", "recommendation": "", "decision_impact": ""}]
    evaluations = [
        {"package_id": "design_package", "comparison_summary": "Bid A has a 25% price gap against Bid B."},
        {"package_id": "contractor_package", "comparison_summary": "Bid B is 2.7 times the lower bid."},
    ]
    awards = {"package_awards": [{"package_id": "design_package", "decision_reason": "Use concrete MOP amounts."}]}
    assert unsafe_price_gap_language(discussion, evaluations, awards) == [
        "msg_1",
        "evaluation:design_package",
        "evaluation:contractor_package",
    ]


def test_inspector_flags_approximate_owner_price_ratio_language() -> None:
    discussion = [{"message_id": "msg_1", "content": "Bid A is about half of Bid B.", "recommendation": "", "decision_impact": ""}]
    evaluations = [{"package_id": "design_package", "comparison_summary": "Bid B is roughly twice the lower bid."}]
    awards = {"package_awards": [{"package_id": "supplier_package", "decision_reason": "The total is double the other quotation."}]}
    assert unsafe_price_gap_language(discussion, evaluations, awards) == [
        "msg_1",
        "evaluation:design_package",
        "award:supplier_package",
    ]


def test_price_language_helper_flags_exact_multipliers() -> None:
    assert has_exact_price_multiplier("The quote is 2.7 times the lower bid.")
    assert has_exact_price_multiplier("The price is 1.5x the other offer.")
    assert not has_exact_price_multiplier("The quote is about twice the lower bid.")


def test_price_language_helper_flags_approximate_ratios() -> None:
    assert has_approx_price_ratio("The quote is about twice the lower bid.")
    assert has_approx_price_ratio("The quotation is half of the other offer.")
    assert not has_approx_price_ratio("The quote is MOP 1.25 million lower.")
    assert not has_approx_price_ratio("We flagged GreenBuild's partial scope twice now.")


def test_inspector_allows_plain_owner_price_gap_language() -> None:
    discussion = [{"message_id": "msg_1", "content": "Bid A is MOP 1.25 million lower.", "recommendation": "", "decision_impact": ""}]
    assert unsafe_price_gap_language(discussion, [], {"package_awards": []}) == []


def test_price_language_allows_internal_cost_percentages() -> None:
    assert not has_percentage_price_gap("Their contingency of MOP 50,000 is about 5% of base fee.")
    assert not has_approx_price_ratio("The contingency of only MOP 50,000 is half the typical 10% used by the others.")
    assert has_percentage_price_gap("Bid A is 3% cheaper than Bid B.")
    assert has_percentage_price_gap("The 25% price gap is justified by delivery certainty.")

