from __future__ import annotations

from src.agent_runtime import AgentRuntime
from src.models import BidDocument, Company, EvaluationReport, ParticipationDecision, ProjectIdea, SimulationState, TenderPackage
from src.writers import render_final_report


def test_final_report_includes_package_level_traceability() -> None:
    state = _state()
    text = render_final_report(state)

    assert "## Package Details" in text
    assert "- Submitted bids: 1" in text
    assert "- Discussion messages: 1" in text
    assert "- Evaluation recommendation: contractor_001" in text
    assert "- contractor_001: Urban Link" in text
    assert "quotation=MOP 100" in text
    assert "- contractor_001: bid, submitted bid." in text
    assert "- contractor_002: no_bid, did not submit bid." in text
    assert "Evaluation summary: Urban Link fits best." in text


def _state() -> SimulationState:
    state = SimulationState(project_idea=ProjectIdea("project_001", "Test", "construction", "Macau", "Build", "", "", "", [], "user"))
    company = Company("owner_001", "Owner Co.", "owner", "owner", [], [], [], [], "medium", [], [])
    package = TenderPackage("contractor_package", "contractor", "Contractor Package", "Build", "contractor", [], [], "lump sum", [], "owner decides")
    state.companies = [company]
    state.tender_packages = [package]
    state.bid_documents = [BidDocument("bid_001", "contractor_package", "company", "contractor_001", "Urban Link", "technical", "plan", 100.0, "schedule", "control", "risk", "summary")]
    state.participation_decisions = [
        ParticipationDecision("contractor_001", "contractor_package", "bid", "can deliver"),
        ParticipationDecision("contractor_002", "contractor_package", "no_bid", "capacity conflict"),
    ]
    state.evaluation_report = [EvaluationReport("contractor_package", ["owner_agent"], [], "Urban Link fits best.", "contractor_001", "Review notes.")]
    state.simulated_award_result = {"package_awards": [{"package_id": "contractor_package", "selected_bidder_name": "Urban Link", "bidder_type": "company", "decision_reason": "best fit"}]}
    state.agent_discussion_history = [
        AgentRuntime(None).add_message(state, "evaluation", 1, "review", company, "contractor_package", _agent(company), "opinion", "private", "public", [], [], "support", "positive", "")
    ]
    return state


def _agent(company: Company):
    from src.models import MemberAgent

    return MemberAgent("agent_001", "Alex", company.company_id, company.company_role, "Delivery", "Manager", "delivery-focused", ["advise"], "final", "direct")
