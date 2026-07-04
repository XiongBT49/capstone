from __future__ import annotations

import asyncio

from src.agent_runtime import AgentRuntime
from src.models import BidDocument, Company, MemberAgent, ProjectIdea, SimulationState, TenderPackage
from src.stages.opening import _opening_context, open_bids


class OpeningLLM:
    async def achat(self, messages: list[dict[str, str]], temperature: float = 0.2) -> str:
        return (
            '{"thoughts":"I am checking opened submissions before evaluation.",'
            '"content":"The opened bid is complete enough to hand to evaluation, but the evaluators should compare the quotation, staffing basis, and stated risk response before any award discussion.",'
            '"recommendation":"handoff to evaluation with clarification focus",'
            '"decision_impact":"keeps opening separate from award and frames the next owner review"}'
        )


def test_opening_stage_records_owner_discussion() -> None:
    state = _state()
    runtime = AgentRuntime(OpeningLLM(), profile="smoke")
    asyncio.run(open_bids(state, runtime))

    messages = [msg for msg in state.agent_discussion_history if msg.stage == "bid_opening"]
    assert state.opening_record[0].opened_bids[0]["bidder_id"] == "contractor_001"
    assert [msg.round for msg in messages] == [1, 1, 2, 2]
    assert messages[-1].response_to == ["msg_000001", "msg_000002"]
    assert "evaluation" in messages[-1].content.lower()


def test_opening_context_discourages_ratio_price_comparisons() -> None:
    state = _state()
    asyncio.run(open_bids(state, AgentRuntime(OpeningLLM(), profile="smoke")))

    text = _opening_context(state.opening_record[0]).lower()

    assert "do not compare bid prices with percentages" in text
    assert "about half" in text
    assert "twice" in text
    assert "times the lower bid" in text


def _state() -> SimulationState:
    state = SimulationState(project_idea=ProjectIdea("project_001", "Test", "construction", "Macau", "Build", "", "", "", [], "user"))
    owner = Company("owner_001", "Owner Co.", "owner", "owner", [], [], [], [], "medium", [], [])
    state.companies = [owner]
    state.company_agent_rosters = {
        "owner_001": [
            MemberAgent("owner_001_01", "Alex", "owner_001", "owner", "Procurement", "Manager", "process-focused", ["open bids"], "advisory", "direct"),
            MemberAgent("owner_001_02", "Maria", "owner_001", "owner", "Executive", "Director", "accountability-focused", ["decide"], "final", "concise"),
        ]
    }
    state.tender_packages = [
        TenderPackage("contractor_package", "contractor", "Contractor Package", "Build", "contractor", [], [], "lump sum", [], "owner decides")
    ]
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
    return state
