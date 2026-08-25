from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

from src.llm_client import LLMConfig, OpenAICompatibleClient, extract_json_object
from src.llm_throttle import LLMThrottle
from src.member_context import build_member_context
from src.models import Company, MemberAgent
from src.prompt_loader import member_prompt


REQUIRED_OUTPUTS = {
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
    "case_status.json",
    "llm_calls.jsonl",
    "recovery_events.jsonl",
    "workflow_checkpoint.json",
    "workflow_checkpoint_events.jsonl",
    "progress.log",
}

PROMPT_LEAK_MARKERS = [
    "return json",
    "valid json",
    "do not omit",
    "all listed fields are mandatory",
    "system prompt",
    "json schema",
    "as an ai",
]


def _test_env() -> dict[str, str]:
    env = os.environ.copy()
    env["CODEDEMO_USE_LOCAL_TEST_CLIENT"] = "1"
    return env


def test_ai_run_outputs(tmp_path: Path) -> None:
    result = subprocess.run(
        [
            sys.executable,
            "main.py",
            "--mode",
            "ai",
            "--output-dir",
            str(tmp_path),
        ],
        cwd=Path(__file__).resolve().parents[1],
        env=_test_env(),
        check=True,
        text=True,
        capture_output=True,
    )
    run_line = next(line for line in result.stdout.splitlines() if line.startswith("Run directory:"))
    run_dir = Path(run_line.split(":", 1)[1].strip())
    if not run_dir.is_absolute():
        run_dir = Path(__file__).resolve().parents[1] / run_dir

    assert {path.name for path in run_dir.iterdir() if path.is_file()} == REQUIRED_OUTPUTS
    discussion = json.loads((run_dir / "agent_discussion_history.json").read_text(encoding="utf-8"))
    awards = json.loads((run_dir / "simulated_award_result.json").read_text(encoding="utf-8"))
    bids = json.loads((run_dir / "bid_documents.json").read_text(encoding="utf-8"))
    consortiums = json.loads((run_dir / "consortiums.json").read_text(encoding="utf-8"))
    execution = json.loads((run_dir / "project_execution_log.json").read_text(encoding="utf-8"))

    assert len(discussion) > 0
    assert all(item.get("thoughts") for item in discussion)
    assert any(item.get("stage") == "bid_opening" for item in discussion)
    assert len(bids) > 0
    assert len(consortiums) > 0
    assert len(awards["package_awards"]) == 4
    assert execution["status"] == "not_implemented_in_mvp"
    assert len(execution["package_handoffs"]) == 4
    assert any(row["bidder_type"] == "consortium" for row in bids)
    status = json.loads((run_dir / "case_status.json").read_text(encoding="utf-8"))
    audit_events = [json.loads(line) for line in (run_dir / "llm_calls.jsonl").read_text(encoding="utf-8").splitlines()]
    assert status["status"] == "succeeded"
    assert any(event["event_type"] == "request_started" for event in audit_events)
    assert any(event["event_type"] == "request_succeeded" for event in audit_events)
    discussion_text = (run_dir / "agent_discussion_history.json").read_text(encoding="utf-8")
    assert not any(marker in discussion_text.lower() for marker in PROMPT_LEAK_MARKERS)


def test_ai_smoke_profile_outputs(tmp_path: Path) -> None:
    result = subprocess.run(
        [
            sys.executable,
            "main.py",
            "--mode",
            "ai",
            "--profile",
            "smoke",
            "--output-dir",
            str(tmp_path),
        ],
        cwd=Path(__file__).resolve().parents[1],
        env=_test_env(),
        check=True,
        text=True,
        capture_output=True,
    )
    run_line = next(line for line in result.stdout.splitlines() if line.startswith("Run directory:"))
    run_dir = Path(run_line.split(":", 1)[1].strip())
    if not run_dir.is_absolute():
        run_dir = Path(__file__).resolve().parents[1] / run_dir
    awards = json.loads((run_dir / "simulated_award_result.json").read_text(encoding="utf-8"))
    discussion = json.loads((run_dir / "agent_discussion_history.json").read_text(encoding="utf-8"))
    assert len(awards["package_awards"]) == 4
    assert len(discussion) > 0
    assert all(item.get("thoughts") for item in discussion)
    assert any(item.get("stage") == "bid_opening" for item in discussion)
    assert json.loads((run_dir / "case_status.json").read_text(encoding="utf-8"))["status"] == "succeeded"


def test_markdown_inside_json_string_is_preserved() -> None:
    data = extract_json_object(
        '{"thoughts":"I weighed the tradeoffs.",'
        '"content":"**View**\\n\\n- Support bidding\\n- Explain delivery risk",'
        '"recommendation":"support","decision_impact":"positive"}'
    )
    assert data["content"].startswith("**View**")
    assert "- Explain delivery risk" in data["content"]


def test_member_prompts_are_role_isolated() -> None:
    role_headers = {
        "owner": "You are an owner-side company member agent.",
        "designer": "You are a designer company member agent.",
        "supplier": "You are a supplier company member agent.",
        "contractor": "You are a contractor company member agent.",
        "supervisor": "You are a third-party supervision service company member agent.",
    }
    for role, own_header in role_headers.items():
        text = member_prompt(role)
        assert own_header in text
        for other_role, other_header in role_headers.items():
            if other_role != role:
                assert other_header not in text


def test_discussion_prompt_includes_member_profile_fields() -> None:
    company = Company(
        "contractor_001",
        "Urban Link Builders Ltd.",
        "contractor",
        "Main contractor",
        ["site logistics"],
        ["MEP depth"],
        ["urban construction"],
        ["transport hub"],
        "medium",
        ["schedule pressure"],
        ["contractor_package"],
    )
    agent = MemberAgent(
        "agent_001",
        "Alex Rivera",
        "contractor_001",
        "contractor",
        "Commercial",
        "Commercial Manager",
        "margin-sensitive and quick to challenge optimistic assumptions",
        ["judge margin risk"],
        "advisory",
        "cautious, direct, numbers-first",
    )
    text = build_member_context("stage", "round", company, "contractor_package", agent, "context", [])
    assert "Personal profile: margin-sensitive" in text
    assert "Decision authority: advisory" in text
    assert "Communication style: cautious, direct, numbers-first" in text
    assert "Relevant earlier company memory:" in text


def test_default_llm_concurrency_is_three(monkeypatch) -> None:
    monkeypatch.delenv("CODEDEMO_LLM_CONCURRENCY", raising=False)
    throttle = LLMThrottle()
    assert throttle.limit == 3


def test_deepseek_langchain_kwargs_disable_thinking() -> None:
    client = OpenAICompatibleClient(LLMConfig("deepseek", "deepseek-v4-flash", "https://api.deepseek.com/v1", "key"))
    kwargs = client._invoke_kwargs(0.2)
    assert kwargs["response_format"] == {"type": "json_object"}
    assert kwargs["extra_body"] == {"thinking": {"type": "disabled"}}
