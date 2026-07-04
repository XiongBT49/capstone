from __future__ import annotations

from src.agent_runtime import AgentRuntime
from src.models import BidDocument, Company, DiscussionMessage, EvaluationReport, SimulationState, TenderPackage
from src.stages.award import _award_prompt
from src.stages.bid_documents import _bid_prompt
from src.stages.evaluation import _evaluation_prompt
from src.stages.participation import _management_prompt


def test_stage_prompts_do_not_expose_private_thoughts() -> None:
    state = SimulationState()
    company = _company()
    package = _package()
    state.companies = [company]
    state.tender_packages = [package]
    state.agent_discussion_history = [
        _message(company, package, "bid_participation_decision"),
        _message(company, package, "evaluation"),
    ]
    state.bid_documents = [_bid(package)]
    state.evaluation_report = [_report(package)]

    prompts = [
        _management_prompt(state, company, package),
        _bid_prompt(state, company.company_id, company.company_name, "company", package.package_id),
        _evaluation_prompt(state, package, state.bid_documents),
        _award_prompt(state.evaluation_report[0], state.bid_documents, state.agent_discussion_history),
    ]

    for prompt in prompts:
        assert "private cost fear" not in prompt
        assert "thoughts:" not in prompt.lower()
        assert "We can proceed if the owner accepts our risk boundary" in prompt


def test_evaluation_prompt_includes_current_local_discussion() -> None:
    state = SimulationState()
    company = _company()
    package = _package()
    local_message = _message(company, package, "evaluation")
    state.bid_documents = [_bid(package)]

    prompt = _evaluation_prompt(state, package, state.bid_documents, [local_message])

    assert "We can proceed if the owner accepts our risk boundary" in prompt
    assert "private cost fear" not in prompt


def test_bid_prompt_includes_current_local_bid_discussion() -> None:
    state = SimulationState()
    company = _company()
    package = _package()
    state.companies = [company]
    state.tender_packages = [package]
    state.participation_decisions = []
    local_message = _message(company, package, "bid_document_generation")

    prompt = _bid_prompt(state, company.company_id, company.company_name, "company", package.package_id, [local_message])

    assert "We can proceed if the owner accepts our risk boundary" in prompt
    assert "private cost fear" not in prompt


def test_bid_prompt_includes_competing_profiles_but_excludes_discussion() -> None:
    state = SimulationState()
    own = _company()
    competitor = Company(
        "contractor_002",
        "Competing Builders Ltd.",
        "contractor",
        "Competitor.",
        [],
        [],
        [],
        [],
        "medium",
        [],
        ["contractor_package"],
    )
    package = _package()
    state.companies = [own, competitor]
    state.tender_packages = [package]
    state.agent_discussion_history = [
        _message(own, package, "bid_participation_decision"),
        _message_with_content(competitor, package, "bid_participation_decision", "Competitor will price a lean MOP 28.5M bid."),
    ]
    state.participation_decisions = [
        _decision(own.company_id, package.package_id, "bid"),
        _decision(competitor.company_id, package.package_id, "bid"),
    ]

    prompt = _bid_prompt(state, own.company_id, own.company_name, "company", package.package_id)

    assert "We can proceed if the owner accepts our risk boundary" in prompt
    assert "Competing Builders Ltd." in prompt
    assert "single-company bidder" in prompt
    assert "Competitor will price a lean" not in prompt


def _company() -> Company:
    return Company(
        "contractor_001",
        "Macau Builders Ltd.",
        "contractor",
        "Urban contractor.",
        ["site control"],
        ["MEP depth"],
        ["construction"],
        ["interchange works"],
        "medium",
        ["interface risk"],
        ["contractor_package"],
    )


def _package() -> TenderPackage:
    return TenderPackage(
        "contractor_package",
        "contractor",
        "Main works",
        "Build compact interchange.",
        "contractor",
        ["site management"],
        ["method", "price", "risk"],
        "MOP lump sum",
        ["fit", "risk", "price"],
        "Owner qualitative decision.",
    )


def _message(company: Company, package: TenderPackage, stage: str) -> DiscussionMessage:
    return _message_with_content(company, package, stage, "We can proceed if the owner accepts our risk boundary.")


def _message_with_content(company: Company, package: TenderPackage, stage: str, content: str) -> DiscussionMessage:
    runtime = AgentRuntime(None)
    return runtime.add_message(
        SimulationState(),
        stage,
        1,
        "initial_opinion",
        company,
        package.package_id,
        _agent(company),
        "opinion",
        "private cost fear should stay internal",
        content,
        ["company_profile"],
        [],
        "bid with caution",
        "mixed",
        "",
    )


def _decision(company_id: str, package_id: str, decision: str):
    from src.models import ParticipationDecision

    return ParticipationDecision(company_id, package_id, decision, "visible participation reason")


def _agent(company: Company):
    from src.models import MemberAgent

    return MemberAgent("agent_001", "Alex", company.company_id, company.company_role, "Delivery", "Manager", "delivery-focused", ["advise"], "final", "direct")


def _bid(package: TenderPackage) -> BidDocument:
    return BidDocument(
        "bid_001",
        package.package_id,
        "company",
        "contractor_001",
        "Macau Builders Ltd.",
        "Strong method.",
        "Phased works.",
        125000000.0,
        "18 months",
        "Owner review gates accepted.",
        "Risk register.",
        "Complete bid.",
    )


def _report(package: TenderPackage) -> EvaluationReport:
    return EvaluationReport(package.package_id, ["owner_agent"], [], "Comparison summary.", "contractor_001", "Review notes.")
