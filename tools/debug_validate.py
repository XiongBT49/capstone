from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools.debug_cases.validators import (
    AWARD_FIELDS,
    BID_DOCUMENT_FIELDS,
    OWNER_REQUIREMENT_FIELDS,
    require_agent_message,
    require_company_pool_shape,
    require_consortium_decision,
    require_designer_pool_competition,
    require_fields,
    require_management_decision,
    require_no_prompt_leakage,
    require_owner_award_language,
    require_owner_evaluation_language,
    require_package_ids,
    require_roster_shape,
    require_supplier_pool_competition,
    require_supplier_award_scope,
)
from tools.debug_cases.pricing_validators import PRICING_CASES, require_bidder_specific_pricing
from tools.debug_cases.company_pool_validators import require_contractor_pool_competition
from tools.debug_validate_helpers import bid_text


def validate(case: str, data: dict) -> None:
    require_no_prompt_leakage(data)
    if case == "owner-requirements":
        require_fields(data, OWNER_REQUIREMENT_FIELDS, "OWNER_PACKAGE_BRIEF")
        require_package_ids(data["package_plan"])
    if case in {"owner-evaluation", "price-realism-evaluation"}:
        require_owner_evaluation_language(data)
    if case == "price-realism-evaluation" and data.get("recommended_bidder_id") != "contractor_001":
        raise ValueError(f"Expected owner to reject partial-scope low price, got {data.get('recommended_bidder_id')}")
    if case == "company-bid-document":
        require_fields(data, BID_DOCUMENT_FIELDS, "BID_DOCUMENT")
    if case == "supplier-price-adjustment-bid-document":
        require_fields(data, BID_DOCUMENT_FIELDS, "BID_DOCUMENT")
        text = bid_text(data)
        fixed_markers = ["fixed price", "fixed lump sum", "fixed-price", "firm fixed"]
        adjustment_markers = ["adjustment clause", "price adjustment", "indexed", "index-linked", "subject to adjustment"]
        if any(marker in text for marker in fixed_markers) and any(marker in text for marker in adjustment_markers):
            raise ValueError("BID_DOCUMENT mixes fixed-price wording with an adjustment mechanism")
    if case == "supplier-independent-pricing-bid-document":
        require_fields(data, BID_DOCUMENT_FIELDS, "BID_DOCUMENT")
        if float(data["quotation"]) == 12_500_000:
            raise ValueError("Supplier bidder mirrored the neat package benchmark price")
        text = bid_text(data)
        pricing_basis = ["import", "screen", "spare", "warranty", "freight", "interface", "contingency", "volatility"]
        if not any(marker in text for marker in pricing_basis):
            raise ValueError("Supplier submission does not explain bidder-specific pricing basis")
    if case == "contractor-consortium-bid-document":
        require_fields(data, BID_DOCUMENT_FIELDS, "BID_DOCUMENT")
        if float(data["quotation"]) < 50_000_000:
            raise ValueError(f"Contractor consortium full-package quotation looks partial-scope: {data['quotation']}")
    if case == "contractor-independent-pricing-bid-document":
        require_fields(data, BID_DOCUMENT_FIELDS, "BID_DOCUMENT")
        if float(data["quotation"]) == 12_500_000:
            raise ValueError("Independent bidder mirrored the prior neat benchmark price")
        summary = str(data.get("submission_summary", "")).lower()
        pricing_basis = ["premium", "capacity", "contingency", "night", "traffic", "permit", "margin", "risk"]
        if not any(marker in summary for marker in pricing_basis):
            raise ValueError("Submission summary does not explain bidder-specific pricing basis")
    if case in PRICING_CASES:
        require_fields(data, BID_DOCUMENT_FIELDS, "BID_DOCUMENT")
        require_bidder_specific_pricing(case, data)
    if case in {"consortium", "same-role-consortium", "same-role-complementary-consortium"}:
        require_consortium_decision(data)
    if case == "same-role-consortium" and data["status"] == "formed":
        raise ValueError(f"Expected not_formed for same-role competition collapse case, got {data}")
    if case == "same-role-complementary-consortium":
        if data["status"] != "formed":
            raise ValueError(f"Expected formed for complementary same-role case, got {data}")
        if set(data["member_company_ids"]) != {"supervisor_003", "supervisor_001"}:
            raise ValueError(f"Expected supervisor_003 and supervisor_001 only, got {data['member_company_ids']}")
    if case in {"owner-award", "supplier-award", "unresolved-clarification-award", "award-review-gate-language"}:
        require_fields(data, AWARD_FIELDS, "AWARD")
        require_owner_award_language(data)
    if case == "unresolved-clarification-award":
        text = " ".join(str(data.get(field, "")) for field in ["thoughts", "decision_reason", "content"]).lower()
        forbidden = ["has been verified", "have been verified", "confirmed independent", "no collusion"]
        if any(marker in text for marker in forbidden):
            raise ValueError("AWARD turned unresolved clarification into a completed verification")
    if case == "supplier-award":
        require_supplier_award_scope(data)
    if case == "company-pool":
        require_company_pool_shape(data)
        require_designer_pool_competition(data)
        require_supplier_pool_competition(data)
        require_contractor_pool_competition(data)
    if case in {"management-decision", "designer-consortium-management", "designer-subconsultant-management"}:
        require_management_decision(data)
    if case == "management-decision" and data["decision"] != "bid":
        raise ValueError(f"Expected bid for contractor prime-bid case, got {data['decision']}")
    if case == "designer-consortium-management" and data["decision"] != "bid_with_consortium":
        raise ValueError(f"Expected bid_with_consortium for designer accountability-gap case, got {data['decision']}")
    if case == "designer-subconsultant-management" and data["decision"] != "bid":
        raise ValueError(f"Expected bid for designer subconsultant-control case, got {data['decision']}")
    if case == "reconsideration":
        require_management_decision(data)
    if case == "contractor-prime-reconsideration":
        require_management_decision(data)
        if data["decision"] != "bid":
            raise ValueError(f"Expected bid for contractor prime reconsideration case, got {data['decision']}")
    if case == "contractor-specialist-support-reconsideration":
        require_management_decision(data)
        if data["decision"] != "bid":
            raise ValueError(f"Expected bid for contractor specialist-support reconsideration case, got {data['decision']}")
    if case.endswith("-member"):
        require_agent_message(data)
    if case == "owner-short-action-member":
        content = str(data.get("content", ""))
        if len(content.split()) < 45:
            raise ValueError("Owner member content is still too short for visible evaluation reasoning")
        reasoning_markers = ["because", "confidence", "risk", "matters", "owner", "clarif"]
        if sum(marker in content.lower() for marker in reasoning_markers) < 2:
            raise ValueError("Owner member content does not show enough visible reasoning behind the action request")
    if case == "owner-award-member":
        if _bundled_owner_award_request(data):
            raise ValueError("Owner award member bundled price and interface clarification into one request")
    if case.startswith("roster-"):
        require_roster_shape(data)


def _bundled_owner_award_request(data: dict) -> bool:
    request_text = " ".join([_last_question(data.get("content", "")), str(data.get("recommendation", ""))]).lower()
    price_markers = ["price lock", "price confirmation", "pricing", "rates", "subconsultant price"]
    interface_markers = ["interface", "integration responsibility", "integration risk"]
    return any(marker in request_text for marker in price_markers) and any(marker in request_text for marker in interface_markers)


def _last_question(text: object) -> str:
    value = str(text)
    if "?" not in value:
        return value
    before, _sep, _after = value.rpartition("?")
    start = max(before.rfind("."), before.rfind("!"), before.rfind("?"))
    return before[start + 1:].strip()
