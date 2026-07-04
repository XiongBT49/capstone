from __future__ import annotations

from src.prompt_contracts import (
    AWARD_FIELDS,
    BID_DOCUMENT_FIELDS,
    CONSORTIUM_FIELDS,
    OWNER_REQUIREMENT_FIELDS,
    PACKAGE_REQUIREMENT_FIELDS,
    require_company_pool_shape,
    require_consortium_shape,
    require_fields,
    require_roster_shape,
)
from src.evaluation_contracts import require_owner_evaluation_shape
from tools.debug_cases.price_language import has_approx_price_ratio, has_exact_price_multiplier, has_percentage_price_gap


PROMPT_LEAK_MARKERS = [
    "```",
    "system prompt",
    "as an ai",
    "json schema",
    "return json",
    "valid json",
    "do not omit",
    "all listed fields are mandatory",
    "system instruction",
]


def require_package_ids(package_plan: list[dict]) -> None:
    allowed = {"design_package", "supplier_package", "contractor_package", "supervision_package"}
    unknown = [item.get("package_id") for item in package_plan if item.get("package_id") not in allowed]
    if unknown:
        raise ValueError(f"Prompt output unknown package ids: {unknown}")
    for item in package_plan:
        require_fields(item, PACKAGE_REQUIREMENT_FIELDS, "OWNER_PACKAGE_BRIEF package")


def require_no_prompt_leakage(data: dict) -> None:
    text = str(data)
    leaked = [marker for marker in PROMPT_LEAK_MARKERS if marker in text.lower()]
    if leaked:
        raise ValueError(f"Prompt/meta wording leaked into output: {sorted(set(leaked))}")


def require_designer_pool_competition(data: dict) -> None:
    designers = [item for item in data["companies"] if item["company_role"] == "designer"]
    capable = [item for item in designers if _single_design_bidder_profile(item)]
    if len(capable) < 2:
        names = [item["company_name"] for item in capable]
        raise ValueError(f"Expected at least two solo-capable designer profiles, got {names}")


def require_supplier_pool_competition(data: dict) -> None:
    suppliers = [item for item in data["companies"] if item["company_role"] == "supplier"]
    capable = [item for item in suppliers if _single_supplier_bidder_profile(item)]
    if len(capable) < 2:
        names = [item["company_name"] for item in capable]
        raise ValueError(f"Expected at least two solo-capable supplier profiles, got {names}")


def require_management_decision(data: dict) -> None:
    require_fields(data, ["thoughts", "decision", "reason", "content"], "MANAGEMENT_DECISION")
    if data["decision"] not in {"bid", "no_bid", "bid_with_consortium"}:
        raise ValueError(f"Unsupported management decision: {data['decision']}")


def require_owner_award_language(data: dict) -> None:
    text = str(data).lower()
    bad_markers = ["post-award recap", "post-award negotiation", "real-world benchmark", "ground truth"]
    if any(marker in text for marker in bad_markers):
        raise ValueError("AWARD output is framed as post-award recap or benchmark, not simulated tender decision")
    if has_percentage_price_gap(text) or has_exact_price_multiplier(text) or has_approx_price_ratio(text):
        raise ValueError("AWARD output uses unsafe numeric price-comparison language")
    fallback_markers = ["if negotiation fails", "if the negotiation fails", "revisit the award", "award to another", "award to shield"]
    if any(marker in text for marker in fallback_markers):
        raise ValueError("AWARD output adds an unrequested fallback award path")
    if any(marker in str(data.get("content", "")) for marker in ["(1)", "(2)", "1.", "2."]):
        raise ValueError("AWARD content should express conditions as prose, not numbered items")
    provisional_markers = ["subject to", "conditional on", "award condition", "award is conditional"]
    if any(marker in text for marker in provisional_markers):
        raise ValueError("AWARD output sounds provisional instead of final")


def require_owner_evaluation_language(data: dict) -> None:
    require_owner_evaluation_shape(data)
    text = str(data).lower()
    if has_percentage_price_gap(text) or has_exact_price_multiplier(text) or has_approx_price_ratio(text):
        raise ValueError("EVALUATION output uses unsafe numeric price-comparison language")


def require_supplier_award_scope(data: dict) -> None:
    text = str(data).lower()
    bad_markers = ["installation supervision", "installer management", "construction responsibility", "site works"]
    if any(marker in text for marker in bad_markers):
        raise ValueError("SUPPLIER AWARD expands supplier scope into construction or installation responsibility")
    if any(currency in text for currency in ["gbp", "usd", "hkd", "$"]):
        raise ValueError("SUPPLIER AWARD introduced a currency not present in the Macau simulation context")


def require_agent_message(data: dict) -> None:
    require_fields(data, ["thoughts", "content", "recommendation", "decision_impact"], "AGENT_MESSAGE")
    fields = [str(data.get(field, "")) for field in ["thoughts", "content", "recommendation", "decision_impact"]]
    content = str(data["content"])
    bad_markers = ["```", "def ", "class ", "import ", *PROMPT_LEAK_MARKERS]
    if any(marker in content.lower() for marker in bad_markers):
        raise ValueError("AGENT_MESSAGE content must be agent communication, not code or prompt-like text")
    if any(marker in content.lower() for marker in ["bidder x", "bidder y"]):
        raise ValueError("AGENT_MESSAGE content uses placeholder bidder labels instead of bidder names")
    if len(content.split()) > 150:
        raise ValueError("AGENT_MESSAGE content is too long for agent-to-agent communication")
    if len(content.split()) < 35:
        raise ValueError("AGENT_MESSAGE content must explain the agent's statement enough for other agents to respond")
    bad_formats = ["colleagues,\n", "regards,", "dear colleagues", "subject:"]
    if any(marker in field.lower() for field in fields for marker in bad_formats):
        raise ValueError("AGENT_MESSAGE content should be colleague speech, not an email or long memo")


def require_consortium_decision(data: dict) -> None:
    require_fields(data, CONSORTIUM_FIELDS, "CONSORTIUM")
    require_consortium_shape(data)
    if data["status"] not in {"formed", "not_formed"}:
        raise ValueError(f"Unsupported consortium status: {data['status']}")


def _single_design_bidder_profile(company: dict) -> bool:
    text = _company_text(company)
    capability_text = " ".join(str(item).lower() for item in company.get("capability_areas", []))
    required_capabilities = [
        "architectural design capability",
        "structural engineering capability",
        "mep coordination capability",
        "bim/model governance capability",
        "owner review submission capability",
        "ordinary subconsultant management capability",
    ]
    negative = [
        "lacks in-house",
        "limited in-house",
        "limited bim team",
        "dependence on subconsultants",
        "depends on subconsultants",
        "best suited for design leadership in a consortium",
        "prefers consortium",
        "requires a partner",
        "share design liability",
        "bim maturity still developing",
        "limited bim experience",
        "less emphasis on advanced bim",
        "less emphasis on cutting-edge bim",
        "smaller in-house structural team",
        "may need to subcontract some analysis",
    ]
    return all(marker in capability_text for marker in required_capabilities) and not any(marker in text for marker in negative)


def _single_supplier_bidder_profile(company: dict) -> bool:
    text = _company_text(company)
    capability_text = " ".join(str(item).lower() for item in company.get("capability_areas", []))
    required_capabilities = [
        "product fit capability",
        "supply coordination capability",
        "delivery logistics capability",
        "quality documentation capability",
        "warranty and spare parts support capability",
        "after-sales support capability",
        "contractor interface information capability",
    ]
    negative = [
        "cannot cover the main supplier package",
        "limited product scope",
        "partial supply",
        "partial bid",
        "best suited for partial",
        "requires consortium",
        "may require consortium",
        "would need to partner",
    ]
    return all(marker in capability_text for marker in required_capabilities) and not any(marker in text for marker in negative)


def _company_text(company: dict) -> str:
    return " ".join(str(company.get(key, "")) for key in [
        "profile",
        "strengths",
        "weaknesses",
        "capability_areas",
        "sim_experience_notes",
        "capacity",
        "risk_signals",
    ]).lower()
