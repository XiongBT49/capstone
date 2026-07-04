from __future__ import annotations

import asyncio

from src.agent_runtime import AgentRuntime
from src.group_discussion import run_inter_company_discussion
from src.models import SimulationState
from tests.prompt_test_helpers import ROLE_HEADERS, CapturingLLM, agent, company, no_other_headers


def test_runtime_member_prompt_is_role_isolated() -> None:
    asyncio.run(_run_runtime_member_prompt_isolation())


def test_smoke_discussion_uses_member_and_final_agent() -> None:
    asyncio.run(_run_smoke_discussion_uses_member_and_final_agent())


def test_second_round_prompt_includes_previous_message_content() -> None:
    asyncio.run(_run_second_round_prompt_includes_previous_message_content())


def test_smoke_truncated_final_round_is_summary() -> None:
    asyncio.run(_run_smoke_truncated_final_round_is_summary())


def test_member_prompt_includes_same_company_memory() -> None:
    asyncio.run(_run_member_prompt_includes_same_company_memory())


def test_inter_company_discussion_keeps_role_prompts_isolated() -> None:
    asyncio.run(_run_inter_company_discussion_keeps_role_prompts_isolated())


def test_owner_member_prompt_requires_full_outward_reasoning() -> None:
    from src.prompt_loader import member_prompt

    prompt = member_prompt("owner")
    assert "content between 55 and 90 words" in prompt
    assert "State the concrete fact you noticed" in prompt
    assert "why it changes owner confidence" in prompt
    assert "challenge the concern, revise it, or add a missing risk" in prompt


async def _run_runtime_member_prompt_isolation() -> None:
    llm = CapturingLLM()
    runtime = AgentRuntime(llm, profile="smoke")
    state = SimulationState()

    contractor = company("contractor")
    owner = company("owner")
    await runtime.discuss_async(state, "participation", contractor, "contractor_package", [agent("contractor")], [(1, "view")], "context")
    await runtime.discuss_async(state, "owner_requirements", owner, "design_package", [agent("owner")], [(1, "view")], "context")

    contractor_system = llm.calls[0][0]["content"]
    owner_system = llm.calls[1][0]["content"]

    assert ROLE_HEADERS["contractor"] in contractor_system
    assert ROLE_HEADERS["owner"] in owner_system
    assert no_other_headers(contractor_system, "contractor")
    assert no_other_headers(owner_system, "owner")
    assert ROLE_HEADERS["owner"] not in llm.calls[0][1]["content"]
    assert ROLE_HEADERS["contractor"] not in llm.calls[1][1]["content"]


async def _run_smoke_discussion_uses_member_and_final_agent() -> None:
    runtime = AgentRuntime(CapturingLLM(), profile="smoke")
    state = SimulationState()
    agents = [agent("supplier", "commercial", "Commercial Manager", "advisory"), agent("supplier", "gm", "General Manager", "final")]
    await runtime.discuss_async(state, "participation", company("supplier"), "supplier_package", agents, [(1, "view")], "context")
    assert {message.agent_id for message in state.agent_discussion_history} == {"commercial", "gm"}


async def _run_second_round_prompt_includes_previous_message_content() -> None:
    llm = CapturingLLM()
    runtime = AgentRuntime(llm, profile="smoke")
    state = SimulationState()
    agents = [agent("supplier", "commercial", "Commercial Manager", "advisory"), agent("supplier", "gm", "General Manager", "final")]
    await runtime.discuss_async(
        state,
        "participation",
        company("supplier"),
        "supplier_package",
        agents,
        [(1, "initial_opinion"), (2, "response_and_revision")],
        "context",
    )
    second_round_user_prompt = llm.calls[-1][1]["content"]
    assert "I see a credible path" in second_round_user_prompt
    assert state.agent_discussion_history[-1].response_to == ["msg_000001", "msg_000002"]


async def _run_smoke_truncated_final_round_is_summary() -> None:
    runtime = AgentRuntime(CapturingLLM(), profile="smoke")
    state = SimulationState()
    agents = [agent("supplier", "commercial", "Commercial Manager", "advisory"), agent("supplier", "gm", "General Manager", "final")]
    await runtime.discuss_async(
        state,
        "bid_document_generation",
        company("supplier"),
        "supplier_package",
        agents,
        [(1, "section_drafting"), (2, "internal_review"), (3, "management_summary")],
        "context",
    )
    assert {message.message_type for message in state.agent_discussion_history[-2:]} == {"summary"}


async def _run_member_prompt_includes_same_company_memory() -> None:
    llm = CapturingLLM()
    runtime = AgentRuntime(llm, profile="smoke")
    state = SimulationState()
    test_company = company("supplier")
    test_agent = agent("supplier")
    memory = [
        runtime.add_message(
            state,
            "bid_participation_decision",
            1,
            "initial_opinion",
            test_company,
            "supplier_package",
            test_agent,
            "opinion",
            "I remembered earlier delivery concerns.",
            "We can bid only if warranty and delivery limits are protected.",
            ["company_profile"],
            [],
            "support_with_conditions",
            "mixed",
            "",
        )
    ]
    await runtime.discuss_async(state, "bid_document_generation", test_company, "supplier_package", [test_agent], [(1, "review")], "context", memory)
    prompt = llm.calls[-1][1]["content"]
    assert "Relevant earlier company memory:" in prompt
    assert "warranty and delivery limits" in prompt


async def _run_inter_company_discussion_keeps_role_prompts_isolated() -> None:
    llm = CapturingLLM()
    runtime = AgentRuntime(llm, profile="smoke")
    state = SimulationState()
    contractor = company("contractor")
    designer = company("designer")
    state.company_agent_rosters = {
        contractor.company_id: [agent("contractor")],
        designer.company_id: [agent("designer")],
    }
    await run_inter_company_discussion(
        state,
        runtime,
        "consortium_formation",
        "design_package",
        [contractor, designer],
        [(1, "external_role_negotiation")],
        "context",
    )
    contractor_system = llm.calls[0][0]["content"]
    designer_system = llm.calls[1][0]["content"]
    assert ROLE_HEADERS["contractor"] in contractor_system
    assert ROLE_HEADERS["designer"] in designer_system
    assert "External negotiation requirement:" in contractor_system
    assert "Do not call them colleagues or teammates." in designer_system
    assert no_other_headers(contractor_system, "contractor")
    assert no_other_headers(designer_system, "designer")
    assert len(state.agent_discussion_history) == 2
