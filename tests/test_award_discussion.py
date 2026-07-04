from __future__ import annotations

import asyncio

from src.agent_runtime import AgentRuntime
from src.models import BidDocument, Company, EvaluationReport, MemberAgent, ProjectIdea, SimulationState
from src.stages.award import make_award_decisions


class AwardLLM:
    async def achat(self, messages: list[dict[str, str]], temperature: float = 0.2) -> str:
        user = messages[-1]["content"]
        if user.startswith("AWARD"):
            return (
                '{"thoughts":"I accept the evaluation and owner discussion.",'
                '"selected_bidder_id":"contractor_001",'
                '"decision_reason":"Urban Link has the best simulated delivery accountability.",'
                '"content":"Owner awards contractor_package to Urban Link for delivery accountability."}'
            )
        return (
            '{"thoughts":"I am weighing award risk from my owner role.",'
            '"content":"Urban Link looks accountable, but colleagues should confirm staffing risk before award.",'
            '"recommendation":"support Urban Link with clarification",'
            '"decision_impact":"supports accountable award"}'
        )


def test_award_stage_has_owner_discussion_before_final_decision() -> None:
    state = _state()
    runtime = AgentRuntime(AwardLLM(), profile="smoke")
    asyncio.run(make_award_decisions(state, runtime))

    messages = [msg for msg in state.agent_discussion_history if msg.stage == "owner_award_decision"]
    assert [msg.round for msg in messages] == [1, 1, 2, 2, 3]
    assert messages[-1].message_type == "decision"
    assert messages[-1].response_to == [msg.message_id for msg in messages[-5:-1]]
    assert state.simulated_award_result["package_awards"][0]["selected_bidder_id"] == "contractor_001"


def _state() -> SimulationState:
    state = SimulationState(project_idea=ProjectIdea("project_001", "Test", "construction", "Macau", "Build", "", "", "", [], "user"))
    owner = Company("owner_001", "Owner Co.", "owner", "owner", [], [], [], [], "medium", [], [])
    state.companies = [owner]
    state.company_agent_rosters = {
        "owner_001": [
            MemberAgent("owner_001_01", "Alex", "owner_001", "owner", "Procurement", "Manager", "process-focused", ["review"], "advisory", "direct"),
            MemberAgent("owner_001_02", "Maria", "owner_001", "owner", "Executive", "Director", "accountability-focused", ["decide"], "final", "concise"),
        ]
    }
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
    return state
