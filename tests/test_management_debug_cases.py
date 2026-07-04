from __future__ import annotations

from tools.debug_cases.management_cases import (
    designer_consortium_management_case,
    designer_subconsultant_management_case,
)


def test_designer_subconsultant_case_preserves_solo_bid_boundary() -> None:
    text = designer_subconsultant_management_case().lower()
    assert "single accountable design lead" in text
    assert "subconsultants work under our review gates" in text
    assert "normal proposal risk rather than a reason to form a consortium" in text


def test_designer_consortium_case_preserves_accountability_gap() -> None:
    text = designer_consortium_management_case().lower()
    assert "cannot carry full engineering accountability alone" in text
    assert "partner shares package responsibility and technical authority" in text
    assert "shared-accountability engineering partner" in text
