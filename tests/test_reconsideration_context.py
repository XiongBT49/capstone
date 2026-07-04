from __future__ import annotations

from src.models import Company, TenderPackage
from src.prompt_loader import load_prompt
from src.stages.reconsideration import _reconsideration_context


def test_reconsideration_prompt_covers_designer_subconsultants() -> None:
    prompt = load_prompt("company", "reconsider_after_consortium.md").lower()
    assert "for designer companies" in prompt
    assert "specialist subconsultants" in prompt
    assert "accountable design lead" in prompt
    assert "set review gates" in prompt
    assert "liability flow-down" in prompt
    assert "facade over unmanaged specialists" in prompt


def test_reconsideration_prompt_allows_contractor_prime_with_subcontractors() -> None:
    prompt = load_prompt("company", "reconsider_after_consortium.md").lower()
    assert "no separate procurement-confirmation stage" in prompt
    assert "explicit bid assumptions and risk boundaries" in prompt
    assert "for contractor companies" in prompt
    assert "prime-contractor bid with named subcontractor assumptions" in prompt
    assert "withdrawing only because a consortium partner was not secured" in prompt
    assert "mep installation support" in prompt
    assert "bim documentation support" in prompt
    assert "liability flow-down" in prompt


def test_reconsideration_context_explains_solo_with_external_support() -> None:
    text = _reconsideration_context(_company(), _package())
    assert "Reconsider whether to bid alone or withdraw" in text
    assert "single accountable bidder" in text
    assert "ordinary consultants" in text
    assert "true accountability gap" in text


def _company() -> Company:
    return Company(
        "designer_001",
        "Design Co.",
        "designer",
        "profile",
        ["design lead"],
        ["limited MEP"],
        ["BIM coordination"],
        ["compact facility"],
        "medium",
        ["specialist depth"],
        ["design_package"],
    )


def _package() -> TenderPackage:
    return TenderPackage(
        "design_package",
        "design",
        "Integrated Design Package",
        "Design a compact transport interchange with MEP and BIM coordination.",
        "designer",
        ["architecture", "MEP coordination", "BIM"],
        ["design approach", "risk response"],
        "lump sum fee",
        ["technical fit"],
        "owner judgment",
    )
