from __future__ import annotations

import argparse
import asyncio
import datetime as dt
import os
from pathlib import Path

from src.agent_message_contracts import require_agent_message
from src.agent_runtime import AgentRuntime
from src.llm_client import OpenAICompatibleClient
from src.mock_llm import MockLLMClient
from src.prompt_contracts import CONSORTIUM_FIELDS, require_consortium_shape, require_fields
from src.response_recovery import normalize_agent_message, normalize_consortium
from src.run_audit import LLMCallAuditLogger, atomic_write_json, write_case_error, write_case_status


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run two low-cost LLM JSON-contract probes; recovery retries may add calls.")
    parser.add_argument("--output-dir", type=Path, default=Path("result/micro_smoke"))
    parser.add_argument("--local-test-client", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    stamp = dt.datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    run_dir = args.output_dir / f"micro_{stamp}"
    run_dir.mkdir(parents=True, exist_ok=False)
    llm = MockLLMClient() if args.local_test_client or os.getenv("CODEDEMO_USE_LOCAL_TEST_CLIENT") == "1" else OpenAICompatibleClient.from_env()
    logger = LLMCallAuditLogger(run_dir, "MICRO-SMOKE", llm)
    runtime = AgentRuntime(llm, profile="smoke", audit_logger=logger)
    write_case_status(run_dir, status="running", mode="micro_smoke", attempt=1)
    try:
        results = asyncio.run(_run(runtime))
        reliability = runtime.reliability_summary()
        atomic_write_json(run_dir / "micro_results.json", results)
        write_case_status(
            run_dir,
            status=reliability["status"],
            completed_at=dt.datetime.now(dt.timezone.utc).isoformat(timespec="milliseconds"),
            calls=logger.request_count,
            reliability=reliability,
            error=None,
        )
    except BaseException as exc:
        write_case_error(run_dir, exc)
        write_case_status(
            run_dir,
            status="failed",
            completed_at=dt.datetime.now(dt.timezone.utc).isoformat(timespec="milliseconds"),
            reliability=runtime.reliability_summary(),
            error=f"{type(exc).__name__}: {exc}",
        )
        raise
    print(f"Micro smoke status: {runtime.reliability_summary()['status']}")
    print(f"Run directory: {run_dir.resolve()}")
    return 0


async def _run(runtime: AgentRuntime) -> dict:
    agent = await runtime.ask_json_async(
        "Return an agent message JSON object with thoughts, content, recommendation, and decision_impact.",
        "AGENT_MESSAGE_MICRO",
        "Give a short preflight response. Do not use project or company data.",
        validator=require_agent_message,
        normalizer=normalize_agent_message,
    )
    consortium = await runtime.ask_json_async(
        (
            "Return exactly one consortium JSON object. Allowed status values are formed and not_formed. "
            "For this probe use status formed, member_company_ids [contractor_001, contractor_002], and a role_split object "
            "whose keys are those exact company ids and whose values describe their roles. Example role_split: "
            '{"contractor_001":"lead contractor","contractor_002":"partner contractor"}. '
            "Also include consortium_name, formation_reason, and agreement_summary."
        ),
        "CONSORTIUM_MICRO",
        "Use contractor_001 as lead and contractor_002 as partner. This is only an API contract preflight.",
        validator=_require_consortium,
        normalizer=normalize_consortium,
    )
    return {"agent_message": agent, "consortium": consortium}


def _require_consortium(data: dict) -> None:
    require_fields(data, CONSORTIUM_FIELDS, "CONSORTIUM_MICRO")
    require_consortium_shape(data)


if __name__ == "__main__":
    raise SystemExit(main())
