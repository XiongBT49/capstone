from __future__ import annotations

import pytest

from tools.debug_case_registry import CASES
from tools.debug_validate import _bundled_owner_award_request, validate


def test_owner_award_member_validator_allows_single_price_request() -> None:
    assert not _bundled_owner_award_request(
        {
            "content": "Price certainty matters. João, can you request fixed subconsultant rates?",
            "recommendation": "Request written confirmation of subconsultant price lock before award.",
        }
    )


def test_designer_consortium_outreach_case_uses_member_validator() -> None:
    assert "designer-consortium-outreach-member" in CASES


def test_owner_award_member_validator_allows_interface_request_with_price_reasoning() -> None:
    assert not _bundled_owner_award_request(
        {
            "content": "Price certainty is fragile. João, can you request interface responsibility confirmation?",
            "recommendation": "Request interface ownership clarification before award.",
        }
    )


def test_owner_award_member_validator_rejects_bundled_request() -> None:
    data = {
        "thoughts": "private",
        "content": (
            "João, the bid is technically strong, but the commercial risk is still unclear because both subconsultant pricing "
            "and interface ownership could affect owner control after award. Can you request subconsultant price lock and "
            "interface responsibility confirmation before we proceed?"
        ),
        "recommendation": "Request price and interface clarification before award.",
        "decision_impact": "mixed",
    }
    with pytest.raises(ValueError, match="bundled price and interface"):
        validate("owner-award-member", data)


def test_company_pool_validator_rejects_weak_second_designer() -> None:
    data = _company_pool()
    data["companies"][2]["weaknesses"] = ["Less emphasis on cutting-edge BIM."]
    data["companies"][3]["weaknesses"] = ["Smaller in-house structural team."]
    with pytest.raises(ValueError, match="solo-capable designer"):
        validate("company-pool", data)


def test_company_pool_validator_rejects_single_supplier_competitor() -> None:
    data = _company_pool()
    data["companies"][5]["risk_signals"] = ["Best suited for partial supply."]
    data["companies"][6]["risk_signals"] = ["May require consortium for full supply package."]
    with pytest.raises(ValueError, match="solo-capable supplier"):
        validate("company-pool", data)


def test_company_pool_validator_rejects_single_contractor_competitor() -> None:
    data = _company_pool()
    data["companies"][8]["risk_signals"] = ["Best suited for consortium on the contractor package."]
    data["companies"][9]["risk_signals"] = ["Limited bonding and may require consortium."]
    with pytest.raises(ValueError, match="solo-capable contractor"):
        validate("company-pool", data)


def _company_pool() -> dict:
    def company(company_id: str, role: str, capabilities: list[str]) -> dict:
        package = {
            "owner": ["design_package", "supplier_package", "contractor_package", "supervision_package"],
            "designer": ["design_package"],
            "supplier": ["supplier_package"],
            "contractor": ["contractor_package"],
            "supervisor": ["supervision_package"],
        }[role]
        return {
            "company_id": company_id,
            "company_name": f"{company_id} Ltd.",
            "company_role": role,
            "profile": " ".join(capabilities),
            "strengths": capabilities,
            "weaknesses": ["price pressure"],
            "capability_areas": capabilities,
            "sim_experience_notes": ["compact facility simulation"],
            "capacity": "available team",
            "risk_signals": ["normal workload risk"],
            "eligible_packages": package,
        }

    designer = [
        "architectural design capability",
        "structural engineering capability",
        "MEP coordination capability",
        "BIM/model governance capability",
        "owner review submission capability",
        "ordinary subconsultant management capability",
    ]
    supplier = [
        "product fit capability",
        "supply coordination capability",
        "delivery logistics capability",
        "quality documentation capability",
        "warranty and spare parts support capability",
        "after-sales support capability",
        "contractor interface information capability",
    ]
    contractor = [
        "construction management capability",
        "construction safety management capability",
        "programme control capability",
        "subcontractor coordination capability",
        "quality records capability",
        "live-traffic interface control capability",
    ]
    return {
        "companies": [
            company("owner_001", "owner", ["owner package management"]),
            company("designer_001", "designer", designer),
            company("designer_002", "designer", designer),
            company("designer_003", "designer", designer),
            company("supplier_001", "supplier", supplier),
            company("supplier_002", "supplier", supplier),
            company("supplier_003", "supplier", supplier),
            company("contractor_001", "contractor", contractor),
            company("contractor_002", "contractor", contractor),
            company("contractor_003", "contractor", contractor),
            company("supervisor_001", "supervisor", ["monitoring"]),
            company("supervisor_002", "supervisor", ["monitoring"]),
            company("supervisor_003", "supervisor", ["monitoring"]),
        ]
    }
