from __future__ import annotations

import pytest

from src.prompt_loader import load_prompt
from tools.debug_cases.validators import require_owner_award_language, require_owner_evaluation_language


def test_owner_prompts_discourage_unsafe_price_gap_language() -> None:
    evaluation = load_prompt("owner", "evaluation.md").lower()
    award = load_prompt("owner", "award.md").lower()
    member = load_prompt("owner", "member.md").lower()
    assert "do not use any percentage or ratio expression to compare bid prices" in evaluation
    assert "do not use any percentage or ratio expression to compare bid prices" in award
    assert "do not use percentage or ratio expressions to compare bid prices" in member
    assert "about half, about twice" in evaluation
    assert "about half, about twice" in award
    assert "about half, about twice" in member
    assert "25% price gap" in evaluation
    assert "25% price gap" in award
    assert "2.7 times" in evaluation
    assert "3% cheaper" in member
    assert "if earlier owner discussion used percentage or ratio price comparisons" in evaluation
    assert "distinguish the selected bid's total quotation from any premium" in award
    assert "do not add fallback awards" in award
    assert "select one bidder only" in award
    assert "do not say that the owner will negotiate with" in award
    assert "do not make the final simulated award sound provisional" in award
    assert "avoid phrases like subject to, conditional on" in award
    assert "pre-contract clarification focus" in award
    assert "parenthesized numbering such as `(1)` and `(2)`" in award
    assert "never introduce them with a colon followed by numbered items" in award


def test_owner_evaluation_prompt_requires_price_realism_reasoning() -> None:
    evaluation = load_prompt("owner", "evaluation.md").lower()
    assert "credible low price" in evaluation
    assert "missing scope" in evaluation
    assert "later claim exposure" in evaluation
    assert "do not reject a low price automatically" in evaluation
    assert "must contain only those eight fields" in evaluation
    assert "do not include bidder_type" in evaluation
    assert "bid_type" in evaluation


def test_owner_member_prompt_keeps_clarifications_inside_active_decision_process() -> None:
    member = load_prompt("owner", "member.md").lower()
    assert "unresolved confirmations as risk notes" in member
    assert "possible pre-contract clarification" in member
    assert "do not claim the owner cannot continue evaluation" in member
    assert "do not propose fallback awards" in member
    assert "moving to another bidder" in member
    assert "ask one named colleague or function for one specific response" in member
    assert "one deliverable or one confirmation, not a bundled list of checks" in member
    assert "choose the one that most affects award confidence" in member
    assert "pick the primary risk and ask for evidence on that one only" in member
    assert "do not ask for a statement confirming multiple items joined by" in member
    assert "do not ask for both price lock and interface responsibility" in member
    assert "shorten content if it asks for more than one colleague check" in member
    assert "content between 55 and 90 words" in member
    assert "do not shorten it into a bare action request" in member
    assert "explain why the issue affects award confidence" in member
    assert "confirm non-compliance and proceed" in member


def test_owner_language_validators_reject_bad_percentage_gap() -> None:
    with pytest.raises(ValueError, match="numeric price-comparison"):
        require_owner_evaluation_language(_evaluation_data(comparison_summary="Bidder A is 100% lower than Bidder B."))
    with pytest.raises(ValueError, match="numeric price-comparison"):
        require_owner_award_language({"content": "Award because the price is 50% higher but safer."})
    with pytest.raises(ValueError, match="numeric price-comparison"):
        require_owner_award_language({"decision_reason": "The 25% price gap is justified by delivery certainty."})
    with pytest.raises(ValueError, match="numeric price-comparison"):
        require_owner_evaluation_language(_evaluation_data(comparison_summary="Bidder A is about half of Bidder B."))
    with pytest.raises(ValueError, match="numeric price-comparison"):
        require_owner_award_language({"content": "Award because this bid is about twice the lower bid but safer."})
    data = _evaluation_data()
    data["bid_evaluations"][0]["cost_view"] = "The price is 2.7 times the lower bid."
    with pytest.raises(ValueError, match="numeric price-comparison"):
        require_owner_evaluation_language(data)


def test_owner_award_validator_rejects_numbered_conditions() -> None:
    with pytest.raises(ValueError, match="numbered"):
        require_owner_award_language({"content": "Award subject to (1) staff names and (2) records."})


def test_owner_award_validator_rejects_provisional_award_language() -> None:
    with pytest.raises(ValueError, match="provisional"):
        require_owner_award_language({"content": "Award Apex subject to staffing evidence."})
    with pytest.raises(ValueError, match="provisional"):
        require_owner_award_language({"decision_reason": "The award is conditional on price clarification."})


def test_owner_evaluation_validator_rejects_extra_bid_fields() -> None:
    data = _evaluation_data()
    data["bid_evaluations"][0]["bidder_type"] = "company"
    with pytest.raises(KeyError, match="extra fields"):
        require_owner_evaluation_language(data)


def _evaluation_data(**overrides) -> dict:
    data = {
        "bid_evaluations": [
            {
                "bid_id": "bid_1",
                "bidder_id": "contractor_001",
                "bidder_name": "Macau Builders",
                "technical_view": "Technically credible.",
                "cost_view": "Price is lower in MOP terms.",
                "owner_control_view": "Owner controls are acceptable.",
                "strengths": ["Clear method"],
                "concerns": ["Limited contingency"],
            }
        ],
        "comparison_summary": "Macau Builders is lower in MOP terms.",
        "owner_review_notes": "Proceed with clarification.",
        "recommended_bidder_id": "contractor_001",
    }
    data.update(overrides)
    return data
