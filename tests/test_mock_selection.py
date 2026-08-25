from __future__ import annotations

import json

from src.mock_llm import MockLLMClient


def test_mock_evaluation_scores_bids_instead_of_selecting_first() -> None:
    prompt = """EVALUATION
Package id: contractor_package
Bids:

bid_id: bid_001
bidder_id: COMP-A
bidder_name: First Bidder
quotation: 130000000
technical_proposal: 技术适配评分：60。普通方案。
owner_control_response: 业主控制评分：60。普通回应。
risk_response: 风险控制评分：60。普通风险回应。

---

bid_id: bid_002
bidder_id: COMP-B
bidder_name: Better Bidder
quotation: 100000000
technical_proposal: 技术适配评分：90。更优方案。
owner_control_response: 业主控制评分：85。更好回应。
risk_response: 风险控制评分：88。更好风险回应。
"""

    data = json.loads(MockLLMClient().chat([{"role": "user", "content": prompt}]))

    assert data["recommended_bidder_id"] == "COMP-B"


def test_mock_award_follows_evaluation_recommendation_instead_of_first_option() -> None:
    prompt = """AWARD
Package: contractor_package
Award options:
- COMP-A: First Bidder, type=company, quotation=130000000
- COMP-B: Better Bidder, type=company, quotation=100000000
Evaluation recommended winner: COMP-B
"""

    data = json.loads(MockLLMClient().chat([{"role": "user", "content": prompt}]))

    assert data["selected_bidder_id"] == "COMP-B"
