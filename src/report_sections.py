from __future__ import annotations

from src.models import BidDocument, ParticipationDecision, SimulationState


def render_package_details(state: SimulationState) -> list[str]:
    lines = ["## Package Details", ""]
    awards = {item["package_id"]: item for item in state.simulated_award_result.get("package_awards", [])}
    for package in state.tender_packages:
        bids = [bid for bid in state.bid_documents if bid.package_id == package.package_id]
        discussions = [msg for msg in state.agent_discussion_history if msg.package_id == package.package_id]
        report = next((item for item in state.evaluation_report if item.package_id == package.package_id), None)
        award = awards.get(package.package_id, {})
        lines.extend(
            [
                f"### {package.package_id}",
                "",
                f"- Package name: {package.package_name}",
                f"- Required role: {package.required_company_role}",
                f"- Scope: {package.scope}",
                f"- Submitted bids: {len(bids)}",
                f"- Discussion messages: {len(discussions)}",
                f"- Evaluation recommendation: {report.recommended_winner if report else 'not available'}",
                f"- Simulated award: {award.get('selected_bidder_name', 'not awarded')}",
                "",
                "Participation decisions:",
                "",
            ]
        )
        lines.extend(_participation_lines(state, package.package_id, bids))
        lines.extend(
            [
                "",
                "Bidders:",
                "",
            ]
        )
        lines.extend(_bidder_lines(bids))
        if report:
            lines.extend(["", f"Evaluation summary: {report.comparison_summary}", ""])
    return lines


def _bidder_lines(bids) -> list[str]:
    if not bids:
        return ["- No bids submitted."]
    return [
        f"- {bid.bidder_id}: {bid.bidder_name} ({bid.bidder_type}), quotation={_money(bid.quotation)}, summary={bid.submission_summary}"
        for bid in bids
    ]


def _participation_lines(state: SimulationState, package_id: str, bids: list[BidDocument]) -> list[str]:
    decisions = [item for item in state.participation_decisions if item.package_id == package_id]
    if not decisions:
        return ["- No participation decisions recorded."]
    submitted_ids = {bid.bidder_id for bid in bids}
    company_bid_ids = {bid.bidder_id for bid in bids if bid.bidder_type == "company"}
    lines = []
    for decision in decisions:
        submitted = decision.company_id in company_bid_ids or _joined_submitted_consortium(state, decision, submitted_ids)
        status = "submitted bid" if submitted else "did not submit bid"
        lines.append(f"- {decision.company_id}: {decision.decision}, {status}. Reason: {decision.reason}")
    return lines


def _joined_submitted_consortium(state: SimulationState, decision: ParticipationDecision, submitted_ids: set[str]) -> bool:
    return any(
        item.package_id == decision.package_id
        and item.consortium_id in submitted_ids
        and decision.company_id in item.member_company_ids
        for item in state.consortiums
    )


def _money(value: float) -> str:
    return f"MOP {value:,.0f}"
