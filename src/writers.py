from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from src.models import SimulationState, dump
from src.report_sections import render_package_details


REQUIRED_OUTPUTS = [
    "companies.json",
    "company_agent_rosters.json",
    "tender_process_log.json",
    "agent_discussion_history.json",
    "agent_discussion_history.md",
    "consortiums.json",
    "bid_documents.json",
    "opening_record.json",
    "evaluation_report.json",
    "simulated_award_result.json",
    "project_execution_log.json",
    "final_report.md",
]


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(dump(data), ensure_ascii=False, indent=2), encoding="utf-8")


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def write_outputs(state: SimulationState, run_dir: Path) -> dict[str, str]:
    files = {
        "companies": run_dir / "companies.json",
        "company_agent_rosters": run_dir / "company_agent_rosters.json",
        "tender_process_log": run_dir / "tender_process_log.json",
        "agent_discussion_history": run_dir / "agent_discussion_history.json",
        "agent_discussion_history_md": run_dir / "agent_discussion_history.md",
        "consortiums": run_dir / "consortiums.json",
        "bid_documents": run_dir / "bid_documents.json",
        "opening_record": run_dir / "opening_record.json",
        "evaluation_report": run_dir / "evaluation_report.json",
        "simulated_award_result": run_dir / "simulated_award_result.json",
        "project_execution_log": run_dir / "project_execution_log.json",
        "final_report": run_dir / "final_report.md",
    }
    write_json(files["companies"], state.companies)
    write_json(files["company_agent_rosters"], state.company_agent_rosters)
    write_json(files["tender_process_log"], state.tender_process_log)
    write_json(files["agent_discussion_history"], state.agent_discussion_history)
    write_text(files["agent_discussion_history_md"], render_discussion_history(state))
    write_json(files["consortiums"], state.consortiums)
    write_json(files["bid_documents"], state.bid_documents)
    write_json(files["opening_record"], state.opening_record)
    write_json(files["evaluation_report"], state.evaluation_report)
    write_json(files["simulated_award_result"], state.simulated_award_result)
    write_json(files["project_execution_log"], state.project_execution_log)
    write_text(files["final_report"], render_final_report(state))
    return {key: str(path) for key, path in files.items()}


def render_discussion_history(state: SimulationState) -> str:
    lines = ["# Agent Discussion History", ""]
    current_key = None
    for message in state.agent_discussion_history:
        key = (message.stage, message.package_id, message.company_id)
        if key != current_key:
            lines.extend(
                [
                    "",
                    f"## {message.stage} / {message.package_id or 'project'} / {message.company_id}",
                    "",
                ]
            )
            current_key = key
        lines.extend(
            [
                f"### {message.message_id} - Round {message.round}: {message.round_type}",
                "",
                f"- Agent: {message.agent_name} ({message.department}, {message.position})",
                f"- Message type: {message.message_type}",
                f"- Recommendation: {message.recommendation}",
                f"- Decision impact: {message.decision_impact}",
                f"- Final decision: {message.final_decision}",
                "",
                "**Thoughts**",
                "",
                _text(message.thoughts) or "(not recorded for this message type)",
                "",
                "**Message**",
                "",
                _text(message.content),
                "",
            ]
        )
    return "\n".join(lines).strip() + "\n"


def _text(value) -> str:
    if isinstance(value, str):
        return value
    return json.dumps(value, ensure_ascii=False)


def render_final_report(state: SimulationState) -> str:
    lines = [
        "# codedemo_v2 Final Report",
        "",
        "## Project Idea",
        "",
        f"- Project: {state.project_idea.project_name}",
        f"- Type: {state.project_idea.project_type}",
        f"- Location: {state.project_idea.location}",
        f"- Owner intent: {state.project_idea.owner_intent}",
        "",
        "## Workflow Summary",
        "",
        f"- Companies: {len(state.companies)}",
        f"- Tender packages: {len(state.tender_packages)}",
        f"- Discussion messages: {len(state.agent_discussion_history)}",
        f"- Consortiums: {len(state.consortiums)}",
        f"- Bid documents: {len(state.bid_documents)}",
        f"- Opening records: {len(state.opening_record)}",
        f"- Evaluation reports: {len(state.evaluation_report)}",
        f"- Execution handoff packages: {len(state.project_execution_log.get('package_handoffs', []))}",
        "",
        "## Package Awards",
        "",
    ]
    for award in state.simulated_award_result.get("package_awards", []):
        lines.extend(
            [
                f"### {award['package_id']}",
                "",
                f"- Selected bidder: {award['selected_bidder_name']}",
                f"- Bidder type: {award['bidder_type']}",
                f"- Reason: {award['decision_reason']}",
                "",
            ]
        )
    lines.extend(render_package_details(state))
    lines.extend(
        [
            "## MVP Boundary",
            "",
            "Project execution simulation is not implemented in this MVP. The handoff is recorded in `project_execution_log.json`.",
            "",
        ]
    )
    return "\n".join(lines)


def missing_required_outputs(run_dir: Path) -> list[str]:
    return [name for name in REQUIRED_OUTPUTS if not (run_dir / name).exists()]
