from __future__ import annotations

import asyncio
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from src.agent_runtime import AgentRuntime
from src.run_audit import BatchRunTracker, LLMCallAuditLogger


def _events(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


class MetadataLLM:
    async def achat_with_metadata(self, messages, temperature=0.2):
        return SimpleNamespace(
            content='{"value":"ok"}',
            metadata={"id": "request-123", "usage_metadata": {"input_tokens": 11, "output_tokens": 4}},
        )


class FailingLLM:
    def __init__(self):
        self.calls = 0

    async def achat(self, messages, temperature=0.2):
        self.calls += 1
        raise RuntimeError("provider unavailable")


class InvalidThenValidLLM:
    def __init__(self):
        self.calls: list[tuple[list[dict[str, str]], float]] = []

    async def achat_with_metadata(self, messages, temperature=0.2):
        self.calls.append((messages, temperature))
        if len(self.calls) == 1:
            return SimpleNamespace(content='{"value": not-quoted}', metadata={"attempt": 1})
        return SimpleNamespace(content='{"value":"recovered"}', metadata={"attempt": 2})


class MissingThenCompleteLLM:
    def __init__(self):
        self.calls: list[tuple[list[dict[str, str]], float]] = []

    async def achat_with_metadata(self, messages, temperature=0.2):
        self.calls.append((messages, temperature))
        content = '{"value":"ok"}' if len(self.calls) == 1 else '{"value":"ok","required":"present"}'
        return SimpleNamespace(content=content, metadata={"attempt": len(self.calls)})


def test_llm_audit_persists_request_response_and_metadata(tmp_path: Path) -> None:
    logger = LLMCallAuditLogger(tmp_path, "CASE-0001", MetadataLLM())
    runtime = AgentRuntime(MetadataLLM(), profile="smoke", audit_logger=logger)

    result = asyncio.run(runtime.ask_json_async("system", "TEST", "prompt"))

    assert result == {"value": "ok"}
    events = _events(tmp_path / "llm_calls.jsonl")
    assert [event["event_type"] for event in events] == [
        "request_started",
        "request_succeeded",
        "response_parsed",
    ]
    assert events[0]["request"]["messages"][1]["content"].endswith("prompt")
    assert events[1]["response"]["content"] == '{"value":"ok"}'
    assert events[1]["response"]["metadata"]["id"] == "request-123"
    assert events[0]["call_id"] == events[1]["call_id"] == events[2]["call_id"]


def test_llm_audit_persists_failed_request_before_raising(tmp_path: Path) -> None:
    llm = FailingLLM()
    logger = LLMCallAuditLogger(tmp_path, "CASE-0002", llm)
    runtime = AgentRuntime(llm, profile="smoke", audit_logger=logger)

    with pytest.raises(RuntimeError, match="provider unavailable"):
        asyncio.run(runtime.ask_json_async("system", "TEST", "prompt"))

    events = _events(tmp_path / "llm_calls.jsonl")
    assert [event["event_type"] for event in events] == ["request_started", "request_failed"]
    assert events[1]["error"]["type"] == "RuntimeError"
    assert llm.calls == 1


def test_invalid_json_is_retried_once_with_separate_audit_call(tmp_path: Path) -> None:
    llm = InvalidThenValidLLM()
    logger = LLMCallAuditLogger(tmp_path, "CASE-0003", llm)
    runtime = AgentRuntime(llm, profile="smoke", audit_logger=logger)

    result = asyncio.run(runtime.ask_json_async("system", "TEST", "prompt"))

    assert result == {"value": "recovered"}
    assert len(llm.calls) == 2
    assert llm.calls[0][1] == 0.2
    assert llm.calls[1][1] == 0.0
    assert llm.calls[1][0][-1]["content"].startswith("JSON_REPAIR_REQUIRED")
    events = _events(tmp_path / "llm_calls.jsonl")
    assert [event["event_type"] for event in events] == [
        "request_started",
        "request_succeeded",
        "response_parse_failed",
        "request_started",
        "request_succeeded",
        "response_parsed",
    ]
    assert events[0]["call_id"] != events[3]["call_id"]
    assert events[0]["marker"] == "TEST"
    assert events[3]["marker"] == "TEST_JSON_RETRY"


def test_response_contract_is_retried_once_and_audited(tmp_path: Path) -> None:
    llm = MissingThenCompleteLLM()
    logger = LLMCallAuditLogger(tmp_path, "CASE-0004", llm)
    runtime = AgentRuntime(llm, profile="smoke", audit_logger=logger)

    def require_required(data):
        if "required" not in data:
            raise KeyError("TEST missing fields: ['required']")

    result = asyncio.run(runtime.ask_json_async("system", "TEST", "prompt", validator=require_required))

    assert result["required"] == "present"
    assert len(llm.calls) == 2
    assert llm.calls[1][1] == 0.0
    assert llm.calls[1][0][-1]["content"].startswith("SCHEMA_REPAIR_REQUIRED")
    events = _events(tmp_path / "llm_calls.jsonl")
    assert [event["event_type"] for event in events] == [
        "request_started",
        "request_succeeded",
        "response_parsed",
        "response_contract_failed",
        "request_started",
        "request_succeeded",
        "response_parsed",
        "response_contract_validated",
    ]
    assert events[0]["call_id"] != events[4]["call_id"]
    assert events[4]["marker"] == "TEST_SCHEMA_RETRY"


def test_batch_tracker_resumes_only_incomplete_cases(tmp_path: Path) -> None:
    config = tmp_path / "config.json"
    config.write_text("{}", encoding="utf-8")
    tracker = BatchRunTracker.create(
        tmp_path,
        ["CASE-0001", "CASE-0002", "CASE-0003"],
        mode="case",
        profile="full",
        config_path=config,
    )
    tracker.start_case("CASE-0001")
    tracker.succeed_case("CASE-0001")
    tracker.start_case("CASE-0002")
    tracker.fail_case("CASE-0002", RuntimeError("bad response"))
    tracker.start_case("CASE-0003")

    resumed = BatchRunTracker.resume(tracker.batch_dir)

    assert resumed.remaining_case_ids() == ["CASE-0002", "CASE-0003"]
    assert resumed.manifest["cases"]["CASE-0001"]["status"] == "succeeded"
    assert resumed.manifest["cases"]["CASE-0002"]["status"] == "failed"
    assert resumed.manifest["cases"]["CASE-0003"]["status"] == "interrupted"
    assert resumed.manifest["cases"]["CASE-0001"]["attempts"] == 1
