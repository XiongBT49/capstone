from __future__ import annotations

import asyncio
from pathlib import Path

from src.agent_runtime import AgentRuntime
from src.group_discussion import run_inter_company_discussion
from src.models import Company, Consortium, MemberAgent, ParticipationDecision, SimulationState
from src.stages.consortiums import form_consortiums
from src.stages.consortiums import _candidate_partners, _company_negotiation_contexts


class CapturingLLM:
    def __init__(self) -> None:
        self.calls: list[list[dict[str, str]]] = []

    async def achat(self, messages: list[dict[str, str]], temperature: float = 0.2) -> str:
        self.calls.append(messages)
        return (
            '{"thoughts":"I protect my company position.",'
            '"content":"We will explain our boundary before agreeing.",'
            '"recommendation":"conditional",'
            '"decision_impact":"keeps prior decision visible"}'
        )


def test_consortium_negotiation_context_preserves_company_stance() -> None:
    state = SimulationState()
    state.participation_decisions = [
        ParticipationDecision("contractor_001", "contractor_package", "bid_with_consortium", "needs MEP partner"),
        ParticipationDecision("contractor_002", "contractor_package", "bid", "can bid alone with subcontractors"),
    ]
    contexts = _company_negotiation_contexts(state, [_company("contractor_001"), _company("contractor_002")], "contractor_package")
    assert "previously chose to seek a consortium" in contexts["contractor_001"]
    assert "previously chose to bid alone" in contexts["contractor_002"]
    assert "commercially better than the solo bid" in contexts["contractor_002"]
    assert "explicitly abandon the solo bid" in contexts["contractor_002"]


def test_inter_company_discussion_uses_per_company_context() -> None:
    asyncio.run(_run_inter_company_context_check())


def test_consortium_prompt_rejects_same_role_competition_collapse() -> None:
    prompt = (Path(__file__).resolve().parents[1] / "prompts/company/consortium.md").read_text(encoding="utf-8")
    assert "same package role" in prompt
    assert "competition collapse" in prompt
    assert "same kind of missing partner" in prompt


def test_consortium_prompt_checks_profiles_not_negotiation_enthusiasm() -> None:
    root = Path(__file__).resolve().parents[1]
    prompt = (root / "prompts/company/consortium.md").read_text(encoding="utf-8")
    external = (root / "prompts/shared/external_negotiation.md").read_text(encoding="utf-8")
    designer = (root / "prompts/designer/member.md").read_text(encoding="utf-8")
    assert "Do not accept negotiation enthusiasm" in prompt
    assert "profile says is weak" in prompt
    assert "do not reject a consortium merely because a partner first chose `bid`" in prompt
    assert "live competitors first" in external
    assert "another design competitor" in designer


def test_each_failed_consortium_lead_is_recorded() -> None:
    asyncio.run(_run_failed_leads_recorded())


def test_candidate_partners_exclude_existing_consortium_members() -> None:
    state = SimulationState()
    state.companies = [_company("designer_001"), _company("designer_002"), _company("designer_003")]
    state.participation_decisions = [
        ParticipationDecision(company.company_id, "design_package", "bid_with_consortium", "needs partner")
        for company in state.companies
    ]
    state.consortiums = [
        Consortium("consortium_001", "A-B", "design_package", "designer_001", ["designer_001", "designer_002"], "fit", {}, "agreement", "formed")
    ]
    partners = _candidate_partners(state, "designer_003", "design_package", "designer")
    assert [company.company_id for company in partners] == []


async def _run_inter_company_context_check() -> None:
    llm = CapturingLLM()
    runtime = AgentRuntime(llm, profile="smoke")
    state = SimulationState()
    companies = [_company("contractor_001"), _company("contractor_002")]
    state.company_agent_rosters = {company.company_id: [_agent(company.company_id)] for company in companies}
    await run_inter_company_discussion(
        state,
        runtime,
        "consortium_formation",
        "contractor_package",
        companies,
        [(1, "external_role_negotiation")],
        "Shared package context.",
        {
            "contractor_001": "Recorded decision: bid_with_consortium.",
            "contractor_002": "Recorded decision: bid. Your company previously chose to bid alone.",
        },
    )
    prompts = [call[1]["content"] for call in llm.calls]
    assert "Recorded decision: bid_with_consortium." in prompts[0]
    assert "previously chose to bid alone" in prompts[1]
    assert "previously chose to bid alone" not in prompts[0]


async def _run_failed_leads_recorded() -> None:
    state = SimulationState()
    state.tender_packages = [_package()]
    state.companies = [_company("designer_001"), _company("designer_002"), _company("designer_003")]
    state.company_agent_rosters = {company.company_id: [_agent(company.company_id)] for company in state.companies}
    state.participation_decisions = [
        ParticipationDecision(company.company_id, "design_package", "bid_with_consortium", "needs partner")
        for company in state.companies
    ]
    await form_consortiums(state, AgentRuntime(NotFormingLLM(), profile="smoke"))
    failed = [event["payload"]["company_id"] for event in state.tender_process_log if event["event_type"] == "consortium_not_formed"]
    assert failed == ["designer_001", "designer_002", "designer_003"]


def _company(company_id: str) -> Company:
    return Company(company_id, f"{company_id} Co.", "designer", "profile", [], [], [], [], "medium", [], ["design_package"])


def _agent(company_id: str) -> MemberAgent:
    return MemberAgent(f"{company_id}_gm", "Alex", company_id, "designer", "Management", "Director", "partnership-aware", ["decide"], "final", "direct")


def _package():
    from src.models import TenderPackage

    return TenderPackage("design_package", "design", "Design", "scope", "designer", ["needs"], ["proposal"], "pricing", ["fit"], "owner")


class NotFormingLLM(CapturingLLM):
    async def achat(self, messages: list[dict[str, str]], temperature: float = 0.2) -> str:
        self.calls.append(messages)
        if messages[1]["content"].startswith("CONSORTIUM"):
            return (
                '{"status":"not_formed","consortium_name":"","member_company_ids":[],'
                '"formation_reason":"No credible partner.","role_split":{},'
                '"agreement_summary":"No consortium formed."}'
            )
        return await super().achat(messages, temperature)
