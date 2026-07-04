from __future__ import annotations

from src.agent_runtime import AgentRuntime
from src.models import BidDocument, Company, EvaluationReport, MemberAgent, ProjectIdea, SimulationState
from src.stages.execution_handoff import write_execution_handoff


def test_execution_handoff_links_awards_to_bid_evaluation_and_discussion() -> None:
    state = _state()
    write_execution_handoff(state)

    handoffs = state.project_execution_log["package_handoffs"]
    assert state.project_execution_log["status"] == "not_implemented_in_mvp"
    assert state.project_execution_log["next_stage_inputs"][0] == "simulated_award_result.json"
    assert len(handoffs) == 1
    assert handoffs[0]["selected_bidder_id"] == "contractor_001"
    assert handoffs[0]["quotation"] == 100.0
    assert handoffs[0]["evaluation_summary"] == "Urban Link fits best."
    assert handoffs[0]["discussion_references"] == ["msg_000001"]
    assert state.tender_process_log[-1]["event_type"] == "project_execution_handoff_written"


def _state() -> SimulationState:
    state = SimulationState(project_idea=ProjectIdea("project_001", "Test", "construction", "Macau", "Build", "", "", "", [], "user"))
    state.companies = [Company("owner_001", "Owner Co.", "owner", "owner", [], [], [], [], "medium", [], [])]
    state.bid_documents = [
        BidDocument(
            "bid_001",
            "contractor_package",
            "company",
            "contractor_001",
            "Urban Link",
            "technical",
            "plan",
            100.0,
            "schedule",
            "compliance",
            "risk",
            "summary",
        )
    ]
    state.evaluation_report = [
        EvaluationReport("contractor_package", ["owner_001_01"], [], "Urban Link fits best.", "contractor_001", "Clarify staffing.")
    ]
    runtime = AgentRuntime(None)
    runtime.add_message(
        state,
        "owner_award_decision",
        3,
        "owner_decision",
        state.companies[0],
        "contractor_package",
        _agent(),
        "decision",
        "I accept the award.",
        "Owner awards Urban Link.",
        ["evaluation_report"],
        [],
        "award",
        "final",
        "award",
    )
    state.simulated_award_result = {
        "project_id": "project_001",
        "package_awards": [
            {
                "package_id": "contractor_package",
                "selected_bidder_id": "contractor_001",
                "selected_bidder_name": "Urban Link",
                "bidder_type": "company",
                "decision_reason": "Best accountability.",
            }
        ],
    }
    return state


def _agent():
    return MemberAgent("owner_001_02", "Maria", "owner_001", "owner", "Executive", "Director", "accountability-focused", ["decide"], "final", "concise")
