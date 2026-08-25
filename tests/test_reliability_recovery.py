from __future__ import annotations

import asyncio
import json
from pathlib import Path

import pytest

from src.mock_llm import MockLLMClient
from src.prompt_contracts import require_consortium_shape
from src.run_audit import LLMCallAuditLogger
from src.response_recovery import normalize_consortium
from src.workflow import TenderSimulationWorkflow
from src.workflow_checkpoint import WorkflowCheckpointStore


class FaultInjectingLLM:
    def __init__(self):
        self.base = MockLLMClient()
        self.agent_failed = False
        self.consortium_schema_failed = False

    async def achat(self, messages, temperature=0.2):
        prompt = messages[-1]["content"]
        if "AGENT_MESSAGE" in prompt and not self.agent_failed:
            self.agent_failed = True
            raise RuntimeError("injected single-agent provider failure")
        content = self.base.chat(messages, temperature)
        if "CONSORTIUM" in prompt and not self.consortium_schema_failed:
            self.consortium_schema_failed = True
            data = json.loads(content)
            data.pop("status", None)
            return json.dumps(data, ensure_ascii=False)
        return content


class SimulatedInterruption(BaseException):
    pass


class InterruptingLLM:
    def __init__(self):
        self.base = MockLLMClient()
        self.interrupted = False

    async def achat(self, messages, temperature=0.2):
        prompt = messages[-1]["content"]
        if "MANAGEMENT_DECISION" in prompt and not self.interrupted:
            self.interrupted = True
            raise SimulatedInterruption("injected process interruption")
        return self.base.chat(messages, temperature)


class RecordingLLM:
    def __init__(self):
        self.base = MockLLMClient()
        self.markers: list[str] = []

    async def achat(self, messages, temperature=0.2):
        prompt = messages[-1]["content"]
        self.markers.append(prompt.splitlines()[0])
        return self.base.chat(messages, temperature)


def test_consortium_normalizer_derives_missing_narrative_summary() -> None:
    payload = {"formation_reason": "The members cover complementary delivery roles."}

    changes = normalize_consortium(payload)

    assert payload["agreement_summary"] == payload["formation_reason"]
    assert changes == ["agreement_summary:derived_from_formation_reason"]


def test_consortium_normalizer_inverts_role_label_mapping() -> None:
    payload = {
        "member_company_ids": ["contractor_001", "contractor_002"],
        "role_split": {"lead": "contractor_001", "partner": "contractor_002"},
        "agreement_summary": "Joint delivery agreement.",
        "formation_reason": "Complementary capacity.",
    }

    changes = normalize_consortium(payload)

    assert payload["role_split"] == {
        "contractor_001": "lead",
        "contractor_002": "partner",
    }
    assert changes == ["role_split:inverted_label_to_company_mapping"]
    require_consortium_shape({"status": "formed", "consortium_name": "Joint Bid", **payload})


def test_consortium_contract_rejects_unsupported_status() -> None:
    with pytest.raises(ValueError, match="unsupported status"):
        require_consortium_shape(
            {
                "status": "preflight",
                "consortium_name": "Joint Bid",
                "member_company_ids": ["contractor_001", "contractor_002"],
                "role_split": {
                    "contractor_001": "lead",
                    "contractor_002": "partner",
                },
            }
        )


def test_end_to_end_faults_complete_as_degraded(tmp_path: Path) -> None:
    llm = FaultInjectingLLM()
    logger = LLMCallAuditLogger(tmp_path, "FAULT-CASE", llm)
    store = WorkflowCheckpointStore(tmp_path, "FAULT-CASE", "smoke")
    workflow = TenderSimulationWorkflow(llm, profile="smoke", audit_logger=logger, checkpoint_store=store)

    state = workflow.run()

    summary = workflow.runtime.reliability_summary()
    assert summary["status"] == "degraded"
    assert summary["recovery_counts"]["agent_call_isolated"] >= 1
    assert summary["recovery_counts"]["response_contract_retry"] >= 1
    assert state.project_execution_log["status"] == "not_implemented_in_mvp"
    assert store.summary()["next_stage"] == "__end__"


def test_checkpoint_resume_skips_completed_stages(tmp_path: Path) -> None:
    first_llm = InterruptingLLM()
    first_logger = LLMCallAuditLogger(tmp_path, "RESUME-CASE", first_llm, attempt=1)
    store = WorkflowCheckpointStore(tmp_path, "RESUME-CASE", "smoke")
    first = TenderSimulationWorkflow(first_llm, profile="smoke", audit_logger=first_logger, checkpoint_store=store)

    with pytest.raises(SimulatedInterruption, match="injected process interruption"):
        first.run()

    assert store.summary()["completed_stage"] == "owner_requirements"
    assert store.summary()["next_stage"] == "participation"

    second_llm = RecordingLLM()
    second_logger = LLMCallAuditLogger(tmp_path, "RESUME-CASE", second_llm, attempt=2)
    second = TenderSimulationWorkflow(second_llm, profile="smoke", audit_logger=second_logger, checkpoint_store=store)
    state = second.run()

    assert state.project_execution_log["status"] == "not_implemented_in_mvp"
    assert store.summary()["next_stage"] == "__end__"
    assert not any(marker.startswith("PROJECT_IDEA") for marker in second_llm.markers)
    assert not any(marker.startswith("COMPANIES") for marker in second_llm.markers)
    assert not any(marker.startswith("ROSTER") for marker in second_llm.markers)
    assert not any(marker.startswith("OWNER_PACKAGE_BRIEF") for marker in second_llm.markers)
