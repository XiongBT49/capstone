from __future__ import annotations

from src.prompt_loader import member_prompt


def test_shared_member_prompt_requests_one_response_per_turn() -> None:
    prompt = member_prompt("supplier")
    assert "at most one concrete response from one colleague or function" in prompt
    assert "leave the rest for later discussion" in prompt


def test_designer_member_prompt_requires_fuller_outward_explanation() -> None:
    prompt = member_prompt("designer")
    assert "content between 45 and 80 words" in prompt
    assert "do not reduce the outward message to partner outreach or next action" in prompt
    assert "why that issue affects whether the consortium is credible" in prompt
