from __future__ import annotations

import pytest

from tools.debug_cases.pricing_validators import require_bidder_specific_pricing


def test_no_month_supervision_validator_rejects_breakdown_month_basis() -> None:
    data = _supervision_bid()
    data["quotation_breakdown"][0]["basis"] = "Resident inspector at MOP 40,000 per month for full service."
    with pytest.raises(ValueError, match="invented a month count"):
        require_bidder_specific_pricing("supervisor-no-month-count-pricing-bid-document", data)


def test_no_month_supervision_validator_rejects_hidden_estimated_month_count() -> None:
    data = _supervision_bid()
    data["quotation_breakdown"][0]["basis"] = "Staffing allowance based on estimated 18-month project duration."
    data["schedule_commitment"] = "Full service including the first 3 months of extension."
    with pytest.raises(ValueError, match="invented a month count"):
        require_bidder_specific_pricing("supervisor-no-month-count-pricing-bid-document", data)


def test_no_month_supervision_validator_accepts_project_duration_basis() -> None:
    require_bidder_specific_pricing("supervisor-no-month-count-pricing-bid-document", _supervision_bid())


def _supervision_bid() -> dict:
    return {
        "technical_proposal": "Full project-duration resident supervision with owner escalation and sample handling.",
        "implementation_plan": "Resident coverage, reporting, and sample coordination continue for the project duration.",
        "quotation_breakdown": [
            {"item": "Resident staff", "amount": 487300, "basis": "Full project-duration resident staffing allowance."},
            {"item": "Reporting", "amount": 96320, "basis": "Project duration reporting and owner escalation allowance."},
            {"item": "Sample coordination", "amount": 74380, "basis": "Testing-provider sample coordination allowance."},
        ],
        "quotation": 658000,
        "schedule_commitment": "Full project-duration supervision with no assumed month count.",
        "owner_control_response": "Owner escalation and reporting controls are accepted.",
        "risk_response": "Backup coverage handles workload spikes.",
        "submission_summary": "Full project-duration resident supervision, reporting, sample handling, and owner escalation.",
    }
