from __future__ import annotations

from pathlib import Path


PROMPT_ROOT = Path(__file__).resolve().parents[1] / "prompts"
SIMULATION_ONLY = PROMPT_ROOT / "shared" / "simulation_only.md"
AGENT_COMMUNICATION = PROMPT_ROOT / "shared" / "agent_communication.md"
EXTERNAL_NEGOTIATION = PROMPT_ROOT / "shared" / "external_negotiation.md"


SIMULATION_PROMPT_GROUPS = {
    "company",
    "contractor",
    "designer",
    "owner",
    "supplier",
    "supervisor",
}


def load_prompt(*parts: str) -> str:
    path = PROMPT_ROOT.joinpath(*parts)
    text = path.read_text(encoding="utf-8").strip()
    if parts and parts[0] in SIMULATION_PROMPT_GROUPS:
        text = f"{text}\n\n{SIMULATION_ONLY.read_text(encoding='utf-8').strip()}"
    return text


def member_prompt(company_role: str, communication: str = "internal") -> str:
    guide = EXTERNAL_NEGOTIATION if communication == "external" else AGENT_COMMUNICATION
    return f"{load_prompt(company_role, 'member.md')}\n\n{guide.read_text(encoding='utf-8').strip()}"
