from __future__ import annotations

import csv
import itertools
import json
import statistics
from pathlib import Path

from src.case_sources import (
    _is_role_eligible,
    build_diversified_candidate_assignments,
    load_case_config,
    load_case_inputs,
)


BUNDLE_DIR = Path("validation/full_352_cases")


def _csv_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def test_full_validation_bundle_has_complete_fixed_data_scope() -> None:
    config = load_case_config(BUNDLE_DIR / "config.json")
    summary = json.loads((BUNDLE_DIR / "bundle_summary.json").read_text(encoding="utf-8"))
    projects = _csv_rows(BUNDLE_DIR / "data/simulation_input_projects.csv")
    enterprises = _csv_rows(BUNDLE_DIR / "data/simulation_input_enterprises.csv")
    benchmark = _csv_rows(BUNDLE_DIR / "data/hidden_benchmark_project_enterprises.csv")
    coverage = _csv_rows(BUNDLE_DIR / "enterprise_coverage.csv")

    project_case_ids = [row["case_id"] for row in projects]
    assert len(projects) == 352
    assert len(enterprises) == 904
    assert len(benchmark) == 499
    assert len(coverage) == 904
    assert len(set(project_case_ids)) == 352
    assert config["batch_case_ids"] == project_case_ids
    assert summary["case_count"] == 352
    assert summary["enterprise_row_count"] == 904
    assert summary["benchmark_row_count"] == 499
    assert summary["benchmark_count_distribution"]["1"] == 300
    assert summary["benchmark_count_distribution"]["2"] == 22
    assert summary["enterprise_coverage"]["selected_unique_enterprises"] == 185
    assert summary["enterprise_coverage"]["unselected_unique_enterprises"] == 719
    assert sum(row["selected_at_least_once"] == "yes" for row in coverage) == 185
    assert sum(row["selected_at_least_once"] == "no" for row in coverage) == 719


def test_full_validation_bundle_uses_small_closed_candidate_pool() -> None:
    config = load_case_config(BUNDLE_DIR / "config.json")
    summary = json.loads((BUNDLE_DIR / "bundle_summary.json").read_text(encoding="utf-8"))
    _project, companies, context = load_case_inputs(config, "CASE-0001")

    benchmark_company_ids = {
        row["company_id"] for row in context["benchmark"] if row.get("company_id")
    }
    candidate_company_ids = {company.company_id for company in companies}

    assert config["candidate_pool"]["role_targets"] == {
        "designer": 3,
        "supplier": 3,
        "contractor": 4,
        "supervisor": 3,
    }
    assert config["candidate_pool"]["include_benchmark_companies"] is True
    assert 14 <= len(companies) <= 18
    assert benchmark_company_ids <= candidate_company_ids
    assert summary["compact_candidate_size"]["average"] == 14.01
    assert summary["estimated_company_run_reduction_percent"] == 51.7


def test_compact_validation_bundle_explains_enterprise_and_benchmark_counts() -> None:
    bundle_dir = Path("validation/benchmark_ge3_compact")
    summary = json.loads((bundle_dir / "bundle_summary.json").read_text(encoding="utf-8"))
    coverage = _csv_rows(bundle_dir / "enterprise_coverage.csv")

    assert summary["benchmark_row_count"] == 155
    assert len(coverage) == summary["enterprise_coverage"]["bundle_unique_enterprises"]
    assert summary["enterprise_coverage"]["benchmark_unique_enterprises"] == 92
    assert summary["enterprise_coverage"]["selected_nonbenchmark_unique_enterprises"] >= 40
    assert summary["enterprise_coverage"]["repeated_benchmark_relationships"] == 63


def test_compact_candidate_assignments_are_diverse_and_reproducible() -> None:
    bundle_dir = Path("validation/benchmark_ge3_compact")
    config = load_case_config(bundle_dir / "config.json")
    assignments = _csv_rows(bundle_dir / "data/candidate_pool_assignments.csv")
    report = json.loads((bundle_dir / "candidate_overlap_report.json").read_text(encoding="utf-8"))
    case_ids = config["batch_case_ids"]
    distractors = [row for row in assignments if row["source"] == "diversified_distractor"]
    exposure = {}
    pools = {case_id: set() for case_id in case_ids}
    for row in distractors:
        exposure[row["company_id"]] = exposure.get(row["company_id"], 0) + 1
        pools[row["case_id"]].add(row["company_id"])
    jaccards = []
    for first, second in itertools.combinations(case_ids, 2):
        intersection = pools[first] & pools[second]
        union = pools[first] | pools[second]
        jaccards.append(len(intersection) / len(union) if union else 0.0)

    assert config["candidate_pool"]["selection_strategy"] == "diversified_assignments_v1"
    assert config["candidate_pool"]["assignment_file"] == "candidate_pool_assignments.csv"
    assert max(exposure.values()) <= 6
    assert statistics.median(jaccards) <= 0.25
    assert report["acceptance"]["passed"] is True

    source_dir = Path("data/test_sources/casebank_enterprise_matched")
    source_projects = {
        row["case_id"]: row for row in _csv_rows(source_dir / "simulation_input_projects.csv")
    }
    source_enterprises = _csv_rows(source_dir / "simulation_input_enterprises.csv")
    source_benchmark = [
        row
        for row in _csv_rows(source_dir / "hidden_benchmark_project_enterprises.csv")
        if row["case_id"] in set(case_ids)
    ]
    enterprise_by_id = {row["company_id"]: row for row in source_enterprises}
    generated_first = build_diversified_candidate_assignments(
        [source_projects[case_id] for case_id in case_ids],
        source_enterprises,
        source_benchmark,
        config["candidate_pool"],
    )
    generated_second = build_diversified_candidate_assignments(
        [source_projects[case_id] for case_id in case_ids],
        source_enterprises,
        source_benchmark,
        config["candidate_pool"],
    )
    assert generated_first == generated_second
    for row in distractors:
        assert _is_role_eligible(
            enterprise_by_id[row["company_id"]],
            row["role"],
            config["candidate_pool"]["min_role_keyword_matches"],
        )

    for case_id in case_ids:
        _project, companies, context = load_case_inputs(config, case_id)
        benchmark_ids = {row["company_id"] for row in context["benchmark"] if row.get("company_id")}
        assert benchmark_ids <= {company.company_id for company in companies}
        assert 14 <= len(companies) <= 18
