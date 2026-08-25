from __future__ import annotations

import pytest

from scripts.rank_existing_results import _enrich_ranking, _validate_ranking_response


def test_ranking_contract_requires_historical_awardee_first_and_all_bidders() -> None:
    data = {
        "package_id": "design_package",
        "ranking": [
            {"bidder_id": "COMP-2", "score": 91, "reason": "Recorded award and strongest balance."},
            {"bidder_id": "COMP-1", "score": 82, "reason": "Credible alternative."},
        ],
    }
    _validate_ranking_response(data, "design_package", ["COMP-1", "COMP-2"], "COMP-2")

    data["ranking"].reverse()
    with pytest.raises(ValueError, match="must be ranked first"):
        _validate_ranking_response(data, "design_package", ["COMP-1", "COMP-2"], "COMP-2")


def test_ranking_contract_rejects_missing_or_duplicate_bidders() -> None:
    duplicate = {
        "package_id": "contractor_package",
        "ranking": [
            {"bidder_id": "A", "score": 90, "reason": "winner"},
            {"bidder_id": "A", "score": 80, "reason": "duplicate"},
        ],
    }
    with pytest.raises(ValueError, match="duplicate bidder_id"):
        _validate_ranking_response(duplicate, "contractor_package", ["A", "B"], "A")


def test_enriched_ranking_matches_benchmark_through_consortium_members() -> None:
    response = {
        "package_id": "contractor_package",
        "ranking": [
            {"bidder_id": "CONS-1", "score": 95, "reason": "selected consortium"},
            {"bidder_id": "COMP-X", "score": 70, "reason": "alternative"},
        ],
    }
    result = _enrich_ranking(
        "CASE-TEST",
        "contractor_package",
        "contractor",
        response,
        [
            {"bidder_id": "CONS-1", "bidder_name": "联合体", "bidder_type": "consortium"},
            {"bidder_id": "COMP-X", "bidder_name": "其他公司", "bidder_type": "company"},
        ],
        {"selected_bidder_id": "CONS-1"},
        {"CONS-1": {"member_company_ids": ["COMP-A", "COMP-B"]}},
        [{"company_id": "COMP-B", "company_name": "真实企业", "role": "contractor"}],
    )
    assert result["benchmark_result"]["best_rank"] == 1
    assert result["benchmark_result"]["hit_at_1"] is True
    assert result["ranking"][0]["benchmark_company_matches"] == ["COMP-B"]
