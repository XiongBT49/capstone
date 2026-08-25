from __future__ import annotations

import asyncio

from src.agent_runtime import AgentRuntime
from src.discussion_context import public_discussion_line
from src.models import BidDocument, Company, DiscussionMessage, ParticipationDecision, SimulationState, TenderPackage
from src.progress import log as progress_log
from src.prompt_contracts import require_bid_document_shape
from src.prompt_loader import load_prompt
from src.response_recovery import normalize_bid_document
from src.stages.bid_prompt_context import bid_decisions, bid_document_discussion_context, bidder_context, competition_context
from src.stage_memory import company_package_memory
from src.state_ops import company_by_id, log_event, package_by_id


async def generate_bid_documents(state: SimulationState, runtime: AgentRuntime) -> None:
    candidates = []
    for decision in state.participation_decisions:
        lead_consortium = _lead_consortium(state, decision.company_id, decision.package_id)
        if decision.decision == "no_bid":
            continue
        if not lead_consortium and _is_non_lead_consortium_member(state, decision.company_id, decision.package_id):
            continue
        if decision.decision == "bid_with_consortium" and not lead_consortium:
            log_event(state, "bid_not_submitted_consortium_unformed", {"company_id": decision.company_id, "package_id": decision.package_id})
            continue
        package = package_by_id(state, decision.package_id)
        company = company_by_id(state, decision.company_id)
        candidates.append((decision, package, company))
    progress_log(f"bid_documents: preparing {len(candidates)} bid document tasks")
    raw_results = await asyncio.gather(
        *[_bid_task(state, runtime, decision, package, company) for decision, package, company in candidates],
        return_exceptions=True,
    )
    results = []
    for (decision, package, company), result in zip(candidates, raw_results):
        if isinstance(result, Exception):
            runtime.record_recovery(
                "bid_submission_skipped",
                company_id=company.company_id,
                package_id=package.package_id,
                error=f"{type(result).__name__}: {result}",
            )
            progress_log(f"bid_document {company.company_id}/{package.package_id}: skipped after failure")
            continue
        if isinstance(result, BaseException):
            raise result
        results.append(result)
    counters: dict[str, int] = {}
    for index, (messages, bid) in enumerate(results, start=1):
        runtime.import_messages(state, messages)
        counters[bid.package_id] = counters.get(bid.package_id, 0) + 1
        bid.bid_id = f"bid_{bid.package_id}_{counters[bid.package_id]:03d}"
        state.bid_documents.append(bid)
        log_event(state, "bid_document_submitted", {"package_id": bid.package_id, "bidder_id": bid.bidder_id})
        progress_log(f"bid_documents: recorded {index}/{len(results)} {bid.bidder_id} -> {bid.package_id}")


async def _bid_task(
    state: SimulationState,
    runtime: AgentRuntime,
    decision: ParticipationDecision,
    package: TenderPackage,
    company: Company,
) -> tuple[list, BidDocument]:
    progress_log(f"bid_document {company.company_id}/{package.package_id}: start")
    local_state = SimulationState()
    local_runtime = runtime.isolated_clone()
    consortium = _lead_consortium(state, decision.company_id, decision.package_id)
    bidder_type = "consortium" if consortium else "company"
    bidder_id = consortium.consortium_id if consortium else company.company_id
    bidder_name = consortium.consortium_name if consortium else company.company_name
    await local_runtime.discuss_async(
        local_state,
        "bid_document_generation",
        company,
        package.package_id,
        state.company_agent_rosters[company.company_id],
        [(1, "section_drafting"), (2, "internal_review"), (3, "final_submission")],
        bid_document_discussion_context(package, decision, consortium, bidder_name),
        company_package_memory(
            state,
            company.company_id,
            package.package_id,
            {"bid_participation_decision", "consortium_formation", "consortium_failure_reconsideration"},
        ),
    )
    data = await runtime.ask_json_async(
        load_prompt("company", "bid_document.md"),
        "BID_DOCUMENT",
        _bid_prompt(state, bidder_id, bidder_name, bidder_type, package.package_id, local_state.agent_discussion_history),
        validator=_require_bid_response,
        normalizer=normalize_bid_document,
    )
    try:
        adjustment = _normalize_quotation_breakdown(data)
        if adjustment:
            progress_log(f"bid_document {bidder_id}/{package.package_id}: normalized quotation_breakdown by {adjustment:.2f}")
        require_bid_document_shape(data)
    except (TypeError, ValueError, KeyError) as exc:
        raise type(exc)(f"{exc}; bidder={bidder_id}; package={package.package_id}") from exc
    bid = BidDocument(
        "",
        package.package_id,
        bidder_type,
        bidder_id,
        bidder_name,
        data["technical_proposal"],
        data["implementation_plan"],
        float(data["quotation"]),
        data["schedule_commitment"],
        data["owner_control_response"],
        data["risk_response"],
        data["submission_summary"],
        data["quotation_breakdown"],
    )
    progress_log(f"bid_document {bidder_id}/{package.package_id}: done")
    return local_state.agent_discussion_history, bid


def _require_bid_response(data: dict) -> None:
    require_bid_document_shape(data, enforce_quotation_match=False)


def _normalize_quotation_breakdown(data: dict) -> float:
    breakdown = data["quotation_breakdown"]
    quotation = round(float(data["quotation"]), 2)
    total = round(sum(float(item["amount"]) for item in breakdown), 2)
    diff = round(quotation - total, 2)
    if abs(diff) <= 1:
        return 0.0

    if total <= 0:
        breakdown[:] = [
            {
                "item": "Submitted total quotation",
                "amount": quotation,
                "basis": "System normalization to match the submitted total quotation.",
            }
        ]
        return diff

    largest_index = max(range(len(breakdown)), key=lambda index: abs(float(breakdown[index]["amount"])))
    adjusted_amount = round(float(breakdown[largest_index]["amount"]) + diff, 2)
    if adjusted_amount >= 0:
        breakdown[largest_index]["amount"] = adjusted_amount
    else:
        running_total = 0.0
        scale = quotation / total
        for item in breakdown[:-1]:
            amount = round(max(0.0, float(item["amount"]) * scale), 2)
            item["amount"] = amount
            running_total = round(running_total + amount, 2)
        breakdown[-1]["amount"] = round(max(0.0, quotation - running_total), 2)

    residual = round(quotation - sum(float(item["amount"]) for item in breakdown), 2)
    if residual:
        breakdown[-1]["amount"] = round(float(breakdown[-1]["amount"]) + residual, 2)
    return diff


def _is_non_lead_consortium_member(state: SimulationState, company_id: str, package_id: str) -> bool:
    return any(item.package_id == package_id and company_id in item.member_company_ids and company_id != item.lead_company_id for item in state.consortiums)


def _lead_consortium(state: SimulationState, company_id: str, package_id: str):
    return next((item for item in state.consortiums if item.package_id == package_id and item.lead_company_id == company_id), None)


def _bid_prompt(
    state: SimulationState,
    bidder_id: str,
    bidder_name: str,
    bidder_type: str,
    package_id: str,
    bid_messages: list[DiscussionMessage] | None = None,
) -> str:
    package = package_by_id(state, package_id)
    consortium = next((item for item in state.consortiums if item.consortium_id == bidder_id), None)
    companies = [company_by_id(state, item) for item in consortium.member_company_ids] if consortium else [company_by_id(state, bidder_id)]
    own_company_ids = {company.company_id for company in companies}
    own_context = bidder_context(consortium, companies)
    decisions = bid_decisions(state, package_id, own_company_ids, bidder_type)
    competitors = competition_context(state, package_id, bidder_id, own_company_ids)
    discussion_stages = {"bid_participation_decision", "bid_document_generation"} if bidder_type == "company" else {
        "bid_participation_decision",
        "consortium_formation",
        "bid_document_generation",
    }
    discussion_messages = [
        msg
        for msg in state.agent_discussion_history
        if msg.company_id in {company.company_id for company in companies}
        and msg.package_id == package_id
        and msg.stage in discussion_stages
    ]
    seen = {msg.message_id for msg in discussion_messages}
    discussion_messages.extend(msg for msg in bid_messages or [] if msg.message_id not in seen)
    discussions = [public_discussion_line(msg) for msg in discussion_messages]
    return (
        f"Bidder id: {bidder_id}\nBidder name: {bidder_name}\nBidder type: {bidder_type}\n"
        f"Package id: {package.package_id}\nPackage name: {package.package_name}\n"
        f"Scope: {package.scope}\nRequired role: {package.required_company_role}\n"
        f"Package capability needs: {package.qualification_requirements}\n"
        f"Owner bid content asks: {package.proposal_requirements}\n"
        f"Pricing asks: {package.pricing_requirements}\n"
        f"Bidder context:\n{own_context}\n"
        f"Visible competing bidder profiles for commercial positioning:\n{competitors}\n"
        f"Participation decisions:\n" + "\n".join(f"- {item}" for item in decisions) + "\n"
        f"Relevant internal discussion:\n" + "\n".join(f"- {item}" for item in discussions[-8:])
    )
