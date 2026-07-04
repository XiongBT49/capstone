from __future__ import annotations


def require_contractor_pool_competition(data: dict) -> None:
    contractors = [item for item in data["companies"] if item["company_role"] == "contractor"]
    capable = [item for item in contractors if _single_contractor_bidder_profile(item)]
    if len(capable) < 2:
        names = [item["company_name"] for item in capable]
        raise ValueError(f"Expected at least two solo-capable contractor profiles, got {names}")


def _single_contractor_bidder_profile(company: dict) -> bool:
    text = _company_text(company)
    capability_text = " ".join(str(item).lower() for item in company.get("capability_areas", []))
    required_capabilities = [
        "construction management capability",
        "construction safety management capability",
        "programme control capability",
        "subcontractor coordination capability",
        "quality records capability",
        "live-traffic interface control capability",
    ]
    negative = [
        "cannot cover the main contractor package",
        "limited bonding",
        "best suited for consortium",
        "best suited for subcontractor",
        "requires consortium",
        "may require consortium",
        "would need to partner",
        "lacks core site management",
        "civil-only",
    ]
    return all(marker in capability_text for marker in required_capabilities) and not any(marker in text for marker in negative)


def _company_text(company: dict) -> str:
    keys = ["profile", "strengths", "weaknesses", "capability_areas", "sim_experience_notes", "capacity", "risk_signals"]
    return " ".join(str(company.get(key, "")) for key in keys).lower()
