from __future__ import annotations

from tools.inspect_awards import (
    award_fallback_language,
    numbered_award_conditions,
    provisional_award_language,
    quotation_called_premium,
)


def test_inspector_flags_numbered_award_conditions() -> None:
    discussion = [
        {"message_id": "msg_1", "stage": "owner_award_decision", "message_type": "decision", "content": "Award subject to (1) staff and (2) records."},
        {"message_id": "msg_2", "stage": "owner_award_decision", "message_type": "opinion", "content": "Can we check (1) staff and (2) records?"},
    ]
    assert numbered_award_conditions(discussion) == ["msg_1"]


def test_inspector_flags_unrequested_award_fallback_paths() -> None:
    discussion = [
        {
            "message_id": "msg_1",
            "stage": "owner_award_decision",
            "message_type": "decision",
            "content": "Award Apex, but if negotiation fails we will award to Shield.",
            "recommendation": "",
            "decision_impact": "",
        }
    ]
    awards = {"package_awards": [{"package_id": "supervision_package", "decision_reason": "Apex selected."}]}
    assert award_fallback_language(discussion, awards) == ["msg_1"]


def test_inspector_flags_provisional_award_language() -> None:
    discussion = [
        {
            "message_id": "msg_1",
            "stage": "owner_award_decision",
            "message_type": "decision",
            "content": "Award Apex subject to staffing evidence.",
            "recommendation": "",
            "decision_impact": "",
        }
    ]
    awards = {"package_awards": [{"package_id": "supervision_package", "decision_reason": "Award is conditional on records."}]}
    assert provisional_award_language(discussion, awards) == ["msg_1", "award:supervision_package"]


def test_inspector_flags_total_quotation_called_premium() -> None:
    awards = {"package_awards": [{"package_id": "supplier_package", "decision_reason": "Reduce the premium from MOP 2,800,000."}]}
    assert quotation_called_premium(awards) == ["award:supplier_package"]
