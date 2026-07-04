from __future__ import annotations

import argparse
import asyncio
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.agent_runtime import AgentRuntime
from src.async_policy import install_asyncio_policy
from src.llm_client import OpenAICompatibleClient
from src.prompt_loader import load_prompt, member_prompt
from tools.debug_case_registry import CASES
from tools.debug_validate import validate


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Call one LLM prompt for manual tuning.")
    parser.add_argument("case", choices=sorted(CASES), help="Prompt case to run.")
    return parser.parse_args()


async def main() -> None:
    runtime = AgentRuntime(OpenAICompatibleClient.from_env(), profile="smoke")
    case = parse_args().case
    prompt_group, prompt_file, marker, case_fn = CASES[case]
    system_prompt = _system_prompt(prompt_group, prompt_file)
    data = await runtime.ask_json_async(system_prompt, marker, case_fn())
    print(json.dumps(data, ensure_ascii=False, indent=2))
    validate(case, data)

def _system_prompt(prompt_group: str, prompt_file: str) -> str:
    if prompt_file == "member.md":
        return member_prompt(prompt_group)
    return load_prompt(prompt_group, prompt_file)


if __name__ == "__main__":
    install_asyncio_policy()
    asyncio.run(main())
