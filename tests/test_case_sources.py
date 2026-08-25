from __future__ import annotations

import json

from src.case_sources import list_case_ids, load_case_config, load_case_inputs
from src.models import SimulationState, dump
from src.writers import render_final_report


def test_case_inputs_include_hidden_benchmark_companies_without_labels() -> None:
    config = load_case_config()
    project, companies, context = load_case_inputs(config, "CASE-0005")

    benchmark_company_ids = {row["company_id"] for row in context["benchmark"] if row.get("company_id")}
    candidate_company_ids = {company.company_id for company in companies}
    public_company_payload = json.dumps(dump(companies), ensure_ascii=False).lower()

    assert project.project_id == "CASE-0005"
    assert benchmark_company_ids
    assert benchmark_company_ids <= candidate_company_ids
    assert "benchmark" not in public_company_payload


def test_list_case_ids_reads_all_project_cases() -> None:
    config = load_case_config()
    case_ids = list_case_ids(config)

    assert "CASE-0005" in case_ids
    assert len(case_ids) > len(config["batch_case_ids"])


def test_case_validation_context_renders_benchmark_comparison() -> None:
    config = load_case_config()
    project, companies, context = load_case_inputs(config, "CASE-0005")
    design_benchmark = next(row for row in context["benchmark"] if "設計" in row["company_role_original"] or "设计" in row["company_role_original"])
    state = SimulationState(project_idea=project)
    state.companies = companies
    state.validation_context = context
    state.simulated_award_result = {
        "package_awards": [
            {
                "package_id": "design_package",
                "selected_bidder_id": design_benchmark["company_id"],
                "selected_bidder_name": design_benchmark["matched_enterprise_name"],
                "bidder_type": "company",
                "decision_reason": "validation fixture",
            }
        ]
    }

    text = render_final_report(state)

    assert "## 与真实 benchmark 对照" in text
    assert "### 项目基础字段判断过程" in text
    assert "去除首尾空格后完全相同" in text
    assert design_benchmark["matched_enterprise_name"] in text
    assert "企业命中" in text
