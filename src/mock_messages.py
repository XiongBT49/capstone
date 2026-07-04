from __future__ import annotations


def mock_agent_message(prompt: str) -> dict[str, str]:
    if "External negotiation requirement:" in prompt or "external negotiation meeting" in prompt:
        return {
            "thoughts": "I am protecting my company's role, risk exposure, and bargaining position in this negotiation.",
            "content": (
                "**Negotiation view:** Our company is open to a joint bid only if accountability is clear.\n\n"
                "- We need the other companies to state their delivery responsibilities and commercial limits.\n"
                "- We should not share bidder identity unless the role split improves owner confidence."
            ),
            "recommendation": "negotiate_with_conditions",
            "decision_impact": "mixed",
        }
    return {
        "thoughts": "I am weighing opportunity, workload, delivery risk, and whether my role can support the package credibly.",
        "content": (
            "**My view:** I see a viable opportunity, but my support depends on how we handle delivery risk.\n\n"
            "- The package appears aligned with our capability, yet the compact site and interface work could stretch resources.\n"
            "- I need colleagues to challenge the schedule assumptions and confirm whether partner support is needed."
        ),
        "recommendation": "support_with_conditions",
        "decision_impact": "mixed",
    }
