from __future__ import annotations

from langgraph.graph.state import CompiledStateGraph

from src.mock_llm import MockLLMClient
from src.workflow import TenderSimulationWorkflow


def test_workflow_uses_langgraph_state_graph() -> None:
    workflow = TenderSimulationWorkflow(MockLLMClient(), profile="smoke")

    assert isinstance(workflow.graph, CompiledStateGraph)
