from __future__ import annotations

from src.models import Company, TenderPackage
from src.stages.participation import _participation_context


def test_participation_context_includes_company_and_package_detail() -> None:
    company = Company(
        "contractor_001",
        "Contractor Co.",
        "contractor",
        "profile",
        ["strength"],
        ["weakness"],
        ["capability"],
        ["experience"],
        "medium",
        ["risk"],
        ["contractor_package"],
    )
    package = TenderPackage(
        "contractor_package",
        "construction",
        "Main Works",
        "Build a compact interchange with MEP-heavy coordination.",
        "contractor",
        ["urban construction logistics", "MEP coordination"],
        ["method statement", "risk response"],
        "fixed lump sum with milestone payments",
        ["delivery confidence"],
        "owner decides by package-level value judgment",
    )
    text = _participation_context(company, package)
    assert "Strengths: strength" in text
    assert "Weaknesses: weakness" in text
    assert "Capability needs: urban construction logistics; MEP coordination" in text
    assert "shared bidder responsibility" in text
