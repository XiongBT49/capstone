from __future__ import annotations

import datetime as dt
import asyncio
from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage

from src.agent_message_contracts import require_agent_message
from src.discussion_participants import round_participants
from src.json_contract import with_json_contract
from src.llm_client import extract_json_object
from src.member_context import build_member_context
from src.message_import import import_discussion_messages
from src.models import Company, DiscussionMessage, MemberAgent, SimulationState
from src.prompt_loader import member_prompt
from src.progress import elapsed, log as progress_log, timer
from src.llm_throttle import LLMThrottle
from src.state_ops import final_agent


class AgentRuntime:
    def __init__(self, llm_client: Any, profile: str = "full"):
        self.llm = llm_client
        self.profile = profile
        self.message_counter = 0
        self.throttle = LLMThrottle()

    def ask_json(self, system_prompt: str, marker: str, prompt: str) -> dict[str, Any]:
        return asyncio.run(self.ask_json_async(system_prompt, marker, prompt))

    def isolated_clone(self) -> "AgentRuntime":
        clone = AgentRuntime(self.llm, profile=self.profile)
        clone.throttle = self.throttle
        return clone

    async def ask_json_async(self, system_prompt: str, marker: str, prompt: str) -> dict[str, Any]:
        started = timer()
        progress_log(f"llm {marker}: queued")
        lc_messages = [
            SystemMessage(content=with_json_contract(system_prompt)),
            HumanMessage(content=f"{marker}\n{prompt}"),
        ]
        messages = [{"role": "system" if i == 0 else "user", "content": str(msg.content)} for i, msg in enumerate(lc_messages)]
        async with self.throttle.semaphore:
            await self.throttle.wait_turn()
            request_started = timer()
            progress_log(f"llm {marker}: request")
            if hasattr(self.llm, "achat"):
                content = await self.llm.achat(messages, temperature=0.2)
            else:
                content = await asyncio.to_thread(self.llm.chat, messages, 0.2)
        progress_log(f"llm {marker}: response ({elapsed(request_started)} request, {elapsed(started)} total)")
        data = extract_json_object(content)
        progress_log(f"llm {marker}: parsed ({elapsed(started)} total)")
        return data

    def discuss(
        self,
        state: SimulationState,
        stage: str,
        company: Company,
        package_id: str,
        agents: list[MemberAgent],
        rounds: list[tuple[int, str]],
        context: str,
    ) -> None:
        asyncio.run(self.discuss_async(state, stage, company, package_id, agents, rounds, context))

    async def discuss_async(
        self,
        state: SimulationState,
        stage: str,
        company: Company,
        package_id: str,
        agents: list[MemberAgent],
        rounds: list[tuple[int, str]],
        context: str,
        memory_messages: list[DiscussionMessage] | None = None,
    ) -> None:
        previous: list[DiscussionMessage] = []
        memory_messages = memory_messages or []
        active_rounds = rounds[: min(2, len(rounds))] if self.profile == "smoke" else rounds
        for round_no, round_type in active_rounds:
            is_summary_round = round_no == active_rounds[-1][0]
            participants = round_participants(agents, self.profile, is_summary_round)
            inputs = [(agent, previous[-6:], _agent_memory(memory_messages, agent)) for agent in participants]
            progress_log(
                f"discussion {stage}: round {round_no} {round_type}, "
                f"company={company.company_id}, package={package_id or '-'}, agents={len(inputs)}"
            )
            tasks = [self._ask_member(company, stage, round_type, package_id, context, item) for item in inputs]
            results = await asyncio.gather(*tasks)
            for agent, prior_messages, data in results:
                msg = self.add_message(
                    state,
                    stage,
                    round_no,
                    round_type,
                    company,
                    package_id,
                    agent,
                    "opinion" if round_no < active_rounds[-1][0] else "summary",
                    data.get("thoughts", ""),
                    data["content"],
                    ["project_idea", "owner_requirements", "company_profile"],
                    [message.message_id for message in prior_messages],
                    data["recommendation"],
                    data["decision_impact"],
                    "",
                )
                previous.append(msg)

    async def _ask_member(
        self,
        company: Company,
        stage: str,
        round_type: str,
        package_id: str,
        context: str,
        item: tuple[MemberAgent, list[DiscussionMessage], list[DiscussionMessage]],
    ) -> tuple[MemberAgent, list[DiscussionMessage], dict[str, Any]]:
        agent, prior_messages, memory_messages = item
        progress_log(f"member {stage}: asking {agent.agent_id}, package={package_id or '-'}, previous={len(prior_messages)}")
        try:
            data = await self.ask_json_async(
                member_prompt(company.company_role),
                "AGENT_MESSAGE",
                build_member_context(stage, round_type, company, package_id, agent, context, prior_messages, memory_messages),
            )
        except RuntimeError as exc:
            raise RuntimeError(self._member_error_context(exc, stage, company, package_id, agent)) from exc
        try:
            require_agent_message(data)
        except (KeyError, TypeError, ValueError) as exc:
            raise type(exc)(self._member_error_context(exc, stage, company, package_id, agent, sorted(data))) from exc
        progress_log(f"member {stage}: answered {agent.agent_id}, package={package_id or '-'}")
        return agent, prior_messages, data

    @staticmethod
    def _member_error_context(exc: Exception, stage: str, company: Company, package_id: str, agent: MemberAgent, keys: list[str] | None = None) -> str:
        suffix = f"; keys={keys}" if keys is not None else ""
        return f"{exc}; stage={stage}; company={company.company_id}; package={package_id or '-'}; agent={agent.agent_id}{suffix}"

    def add_message(
        self,
        state: SimulationState,
        stage: str,
        round_no: int,
        round_type: str,
        company: Company,
        package_id: str,
        agent: MemberAgent,
        message_type: str,
        thoughts: str,
        content: str,
        references: list[str],
        response_to: list[str],
        recommendation: str,
        decision_impact: str,
        final_decision: str,
    ) -> DiscussionMessage:
        self.message_counter += 1
        message = DiscussionMessage(
            f"msg_{self.message_counter:06d}",
            stage,
            round_no,
            round_type,
            company.company_id,
            company.company_role,
            package_id,
            agent.agent_id,
            agent.agent_name,
            agent.department,
            agent.position,
            message_type,
            thoughts,
            content,
            references,
            response_to,
            recommendation,
            decision_impact,
            final_decision,
            dt.datetime.now().isoformat(timespec="seconds"),
        )
        state.agent_discussion_history.append(message)
        return message

    def import_messages(self, state: SimulationState, messages: list[DiscussionMessage]) -> None:
        self.message_counter = import_discussion_messages(state, messages, self.message_counter)


def _agent_memory(messages: list[DiscussionMessage], agent: MemberAgent) -> list[DiscussionMessage]:
    direct = [message for message in messages if message.agent_id == agent.agent_id]
    if direct:
        return direct[-5:]
    same_company = [message for message in messages if message.company_id == agent.company_id]
    return same_company[-5:]
