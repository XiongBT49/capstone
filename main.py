from __future__ import annotations

import argparse
import datetime as dt
from pathlib import Path

from src.async_policy import install_asyncio_policy
from src.llm_client import OpenAICompatibleClient
from src.mock_llm import MockLLMClient
from src.workflow import TenderSimulationWorkflow
from src.writers import missing_required_outputs, write_outputs


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run codedemo_v2 tender simulation.")
    parser.add_argument(
        "--project-idea",
        default="",
        help="Optional rough owner intent. If omitted, a simple generator agent creates the initial project idea.",
    )
    parser.add_argument(
        "--mode",
        choices=["mock", "llm"],
        default="mock",
        help="mock runs a deterministic local prototype; llm calls the configured LLM and exposes failures directly.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("result"),
        help="Base output directory. Each run writes result/run_<timestamp>/.",
    )
    parser.add_argument(
        "--profile",
        choices=["full", "smoke"],
        default="full",
        help="full runs all MVP agents; smoke runs a smaller workflow for real LLM prompt testing.",
    )
    return parser.parse_args()


def main() -> None:
    install_asyncio_policy()
    args = parse_args()
    llm = MockLLMClient() if args.mode == "mock" else OpenAICompatibleClient.from_env()
    workflow = TenderSimulationWorkflow(llm, profile=args.profile)
    state = workflow.run(project_prompt=args.project_idea or None)
    timestamp = dt.datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    run_dir = args.output_dir / f"run_{timestamp}"
    output_files = write_outputs(state, run_dir)
    missing = missing_required_outputs(run_dir)
    if missing:
        raise RuntimeError(f"Missing required output files: {missing}")
    print("codedemo_v2 simulation completed")
    print(f"Mode: {args.mode}")
    print(f"Profile: {args.profile}")
    if args.mode == "llm":
        print(f"LLM concurrency: {workflow.runtime.throttle.limit}")
        print(f"LLM min interval: {workflow.runtime.throttle.min_interval}")
    print(f"Run directory: {run_dir}")
    print(f"Discussion messages: {len(state.agent_discussion_history)}")
    print(f"Bid documents: {len(state.bid_documents)}")
    print(f"Award packages: {len(state.simulated_award_result.get('package_awards', []))}")
    print(f"Final report: {output_files['final_report']}")


if __name__ == "__main__":
    main()
