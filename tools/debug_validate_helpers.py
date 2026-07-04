from __future__ import annotations


def bid_text(data: dict) -> str:
    fields = [
        "technical_proposal",
        "implementation_plan",
        "schedule_commitment",
        "owner_control_response",
        "risk_response",
        "submission_summary",
    ]
    return " ".join(str(data.get(field, "")) for field in fields).lower()
