from __future__ import annotations

from src.models import ProjectIdea, SimulationState
from src.stages.owner_requirements import _owner_discussion_context


def test_owner_discussion_context_includes_rough_project_idea() -> None:
    state = SimulationState(
        project_idea=ProjectIdea(
            "project_001",
            "Compact Interchange",
            "transport facility",
            "Macau",
            "Renovate passenger circulation and public-service interfaces.",
            "compact urban site",
            "controlled public budget",
            "phased works around active operations",
            ["active passenger circulation", "BIM owner gates"],
            "user",
        )
    )
    text = _owner_discussion_context(state)
    assert "Owner intent: Renovate passenger circulation" in text
    assert "Scale hint: compact urban site" in text
    assert "not as a complete tender brief" in text
    assert "which owner review controls matter" in text
