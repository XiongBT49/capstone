from __future__ import annotations

from src.models import SimulationState
from src.state_ops import log_event


def test_log_event_keeps_payload_snapshot() -> None:
    state = SimulationState()
    payload = {"decision": "bid_with_consortium", "reason": "needs partner"}
    log_event(state, "bid_participation_decided", payload)

    payload["decision"] = "bid"
    payload["reason"] = "changed later"

    saved = state.tender_process_log[0]["payload"]
    assert saved["decision"] == "bid_with_consortium"
    assert saved["reason"] == "needs partner"
