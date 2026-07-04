from __future__ import annotations

from typing import Any


AGENT_MESSAGE_FIELDS = ["thoughts", "content", "recommendation", "decision_impact"]


def require_agent_message(data: dict[str, Any]) -> None:
    for field in AGENT_MESSAGE_FIELDS:
        if field not in data:
            raise KeyError(f"AGENT_MESSAGE missing field: {field}")
