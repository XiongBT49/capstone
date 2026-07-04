from __future__ import annotations

import json
import re

from src.mock_messages import mock_agent_message


class MockLLMClient:
    """Deterministic local LLM substitute for end-to-end prototype verification."""

    env_files: list[str] = []

    async def achat(self, messages: list[dict[str, str]], temperature: float = 0.2) -> str:
        return self.chat(messages, temperature)

    def chat(self, messages: list[dict[str, str]], temperature: float = 0.2) -> str:
        prompt = messages[-1]["content"]
        if "PROJECT_IDEA" in prompt:
            return self._json(
                project_name="AI Generated Transit-Oriented Mixed-Use Complex",
                project_type="urban_infrastructure_building",
                location="Macau",
                owner_intent="Build an integrated transit-adjacent public facility with commercial and community functions.",
                scale_hint="medium-large",
                budget_hint="MOP 1.8-2.6 billion",
                schedule_hint="36 months",
                constraints=["tight urban site", "public safety", "interface with transit assets"],
            )
        if "COMPANIES" in prompt:
            return self._json(companies=self._companies())
        if "AGENT_MESSAGE" in prompt:
            return self._json(**mock_agent_message(prompt))
        if "MANAGEMENT_DECISION" in prompt:
            decision = "bid_with_consortium" if "contractor_package" in prompt and "Company id: contractor_001" in prompt else "bid"
            return self._json(
                thoughts="I am balancing fit, risk, resources, and commercial value before making the accountable decision.",
                decision=decision,
                reason="Management balances opportunity, capability, resources, and risk based on discussion.",
                content=f"Final management decision: {decision}.",
            )
        if "ROSTER" in prompt:
            return self._json(
                members=[
                    self._member("Technical Lead", "Technical Department", "Technical Lead", ["judge technical fit"], "medium"),
                    self._member("Commercial Manager", "Commercial Department", "Commercial Manager", ["judge commercial risk"], "medium"),
                    self._member("General Manager", "Management", "General Manager", ["make final company decision"], "final"),
                ]
            )
        if "OWNER_PACKAGE_BRIEF" in prompt:
            return self._json(
                project_scope="Owner-refined public facility with design, construction, supply, and supervision needs.",
                functional_needs=["public access", "transport interface", "community service"],
                technical_needs=["BIM coordination", "safe urban logistics", "quality reporting"],
                budget_approach="Use owner budget hint as affordability boundary.",
                schedule_approach="Use owner schedule hint as target delivery window.",
                owner_control_needs=["owner review cadence", "site safety expectations", "quality target tracking"],
                risk_priorities=["interface risk", "public safety", "schedule pressure"],
                package_plan=self._packages(),
            )
        if "CONSORTIUM" in prompt:
            return self._json(
                status="formed",
                consortium_name="Great Bay-Sino Transit Contractor Consortium",
                member_company_ids=["contractor_001", "contractor_002"],
                formation_reason="Members combine local delivery capacity with transit-interface expertise.",
                role_split={
                    "contractor_001": "lead construction coordination and local delivery",
                    "contractor_002": "transit-interface method and specialist support",
                },
                agreement_summary="Great Bay Construction and Sino Transit Builders form a contractor-package consortium.",
            )
        if "BID_DOCUMENT" in prompt:
            return self._json(
                technical_proposal="Role-specific proposal tailored to package requirements.",
                implementation_plan="Mobilize a dedicated team and manage delivery through milestones.",
                quotation=100000000.0,
                schedule_commitment="Meet owner schedule with staged deliverables.",
                owner_control_response="Responds to owner review, safety expectations, quality targets, and reporting discipline.",
                risk_response="Control risks through interface meetings and management review.",
                submission_summary="Complete technical, commercial, owner-control, and risk submission.",
                quotation_breakdown=[{"item": "complete package allowance", "amount": 100000000.0, "basis": "mock lump sum"}],
            )
        if "EVALUATION" in prompt:
            ids = re.findall(r"bidder_id: ([^\n]+)", prompt)
            names = re.findall(r"bidder_name: ([^\n]+)", prompt)
            bid_ids = re.findall(r"bid_id: ([^\n]+)", prompt)
            winner = ids[0] if ids else ""
            return self._json(
                bid_evaluations=[
                    {
                        "bid_id": bid_ids[index],
                        "bidder_id": bidder_id,
                        "bidder_name": names[index],
                        "technical_view": "Proposal responds to package scope.",
                        "cost_view": "Quotation is reviewed against delivery confidence.",
                        "owner_control_view": "Submission responds to owner review, safety expectations, and reporting discipline.",
                        "strengths": ["clear package response"],
                        "concerns": ["requires owner monitoring"],
                    }
                    for index, bidder_id in enumerate(ids)
                ],
                comparison_summary="Recommended bidder best balances technical fit, price, owner-control fit, and delivery confidence.",
                owner_review_notes="Owner reviewers discussed technical, cost, package-management, and owner-control concerns.",
                recommended_bidder_id=winner,
            )
        if "AWARD" in prompt:
            ids = re.findall(r"- ([^:]+):", prompt)
            selected = ids[0] if ids else ""
            name_match = re.search(rf"- {re.escape(selected)}: ([^,\n]+)", prompt)
            name = name_match.group(1) if name_match else selected
            return self._json(
                thoughts="I am checking whether the evaluation record supports an accountable owner award.",
                selected_bidder_id=selected,
                decision_reason=(
                    f"Owner confirms award to {name} because the evaluation record identifies this bidder as the best "
                    "available balance of technical response, delivery confidence, cost exposure, and owner risk control."
                ),
                content=f"Final owner award decision selects {name} and records the award accountability for this package.",
            )
        return self._json(thoughts="Mock internal reasoning.", content="Mock response", recommendation="continue", decision_impact="neutral")

    @staticmethod
    def _json(**kwargs) -> str:
        return json.dumps(kwargs, ensure_ascii=False)

    @staticmethod
    def _packages() -> list[dict[str, object]]:
        return [
            MockLLMClient._package("design_package", "design", "Design Services Package", "designer"),
            MockLLMClient._package("supplier_package", "supplier", "Supply Package", "supplier"),
            MockLLMClient._package("contractor_package", "contractor", "Main Construction Package", "contractor"),
            MockLLMClient._package("supervision_package", "supervision", "Supervision Package", "supervisor"),
        ]

    @staticmethod
    def _companies() -> list[dict[str, object]]:
        return [
            MockLLMClient._company("owner_001", "Harbour City Development Owner Ltd.", "owner", ["design_package", "supplier_package", "contractor_package", "supervision_package"]),
            MockLLMClient._company("designer_001", "Apex Integrated Design Ltd.", "designer", ["design_package"]),
            MockLLMClient._company("designer_002", "Pearl River Engineering Design Institute", "designer", ["design_package"]),
            MockLLMClient._company("designer_003", "Harbour Axis Design Studio", "designer", ["design_package"]),
            MockLLMClient._company("supplier_001", "Smart Systems Supply Co.", "supplier", ["supplier_package"]),
            MockLLMClient._company("supplier_002", "Metro Materials and Equipment Ltd.", "supplier", ["supplier_package"]),
            MockLLMClient._company("supplier_003", "Civic Equipment Supply Ltd.", "supplier", ["supplier_package"]),
            MockLLMClient._company("contractor_001", "Great Bay Construction Ltd.", "contractor", ["contractor_package"]),
            MockLLMClient._company("contractor_002", "Sino Transit Builders Ltd.", "contractor", ["contractor_package"]),
            MockLLMClient._company("contractor_003", "Urban Link Builders Ltd.", "contractor", ["contractor_package"]),
            MockLLMClient._company("supervisor_001", "Integrity Supervision Services Ltd.", "supervisor", ["supervision_package"]),
            MockLLMClient._company("supervisor_002", "Civic Quality and Safety Consultants", "supervisor", ["supervision_package"]),
            MockLLMClient._company("supervisor_003", "Apex Site Monitoring Ltd.", "supervisor", ["supervision_package"]),
        ]

    @staticmethod
    def _company(company_id: str, name: str, role: str, packages: list[str]) -> dict[str, object]:
        return {
            "company_id": company_id,
            "company_name": name,
            "company_role": role,
            "profile": f"{role.title()} organization for Macau construction tender simulation.",
            "strengths": ["credible delivery record", "role-specific technical capacity"],
            "weaknesses": ["resource pressure under compact urban constraints"],
            "capability_areas": [f"{role} capability"],
            "sim_experience_notes": ["urban public facility project"],
            "capacity": "medium-large team",
            "risk_signals": ["coordination risk"],
            "eligible_packages": packages,
        }

    @staticmethod
    def _package(package_id: str, package_type: str, name: str, role: str) -> dict[str, object]:
        return {
            "package_id": package_id,
            "package_type": package_type,
            "package_name": name,
            "scope": f"{name} scope refined by owner agents.",
            "required_company_role": role,
            "package_capability_needs": ["role capability", "available team"],
            "bid_content_requests": ["technical response", "quotation", "schedule", "risk response"],
            "pricing_approach": "Submit MOP quotation.",
            "owner_comparison_focus": ["technical fit", "price reasonableness", "delivery confidence"],
            "owner_decision_policy": "Owner selects after qualitative agent evaluation.",
        }

    @staticmethod
    def _member(name: str, department: str, position: str, responsibilities: list[str], authority: str) -> dict[str, object]:
        return {
            "agent_name": name,
            "department": department,
            "position": position,
            "personal_profile": f"{name} is a pragmatic {position.lower()} who notices role-specific tradeoffs before speaking.",
            "responsibilities": responsibilities,
            "decision_authority": authority,
            "communication_style": "direct, role-specific, practical",
        }
