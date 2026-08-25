from __future__ import annotations

import csv
import itertools
import json
import statistics
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.case_sources import (
    build_candidate_company_pool,
    build_diversified_candidate_assignments,
    companies_from_candidate_assignments,
)


SOURCE_DIR = PROJECT_ROOT / "data" / "test_sources" / "casebank_enterprise_matched"
BUNDLE_DIR = PROJECT_ROOT / "validation" / "benchmark_ge3_compact"
DATA_DIR = BUNDLE_DIR / "data"

COMPACT_POOL_CONFIG = {
    "max_companies": 20,
    "role_targets": {
        "designer": 3,
        "supplier": 3,
        "contractor": 4,
        "supervisor": 3,
    },
    "include_benchmark_companies": True,
    "selection_strategy": "diversified_assignments_v1",
    "assignment_file": "candidate_pool_assignments.csv",
    "min_role_keyword_matches": 2,
    "distractor_top_n": 30,
    "max_distractor_case_share": 0.2,
    "distractor_exposure_penalty": 8.0,
    "selection_seed": "codedemo-v2-candidate-pool-v2",
}


def overlap_metrics(
    assignments_by_case: dict[str, list[dict]],
    *,
    source: str = "",
    role: str = "",
) -> dict[str, float | int]:
    pools = {}
    for case_id, rows in assignments_by_case.items():
        pools[case_id] = {
            row["company_id"]
            for row in rows
            if (not source or row["source"] == source) and (not role or row["role"] == role)
        }
    intersections = []
    jaccards = []
    smaller_overlaps = []
    for first, second in itertools.combinations(pools, 2):
        left, right = pools[first], pools[second]
        intersection = len(left & right)
        union = len(left | right)
        intersections.append(intersection)
        jaccards.append(intersection / union if union else 0.0)
        smaller_overlaps.append(intersection / min(len(left), len(right)) if left and right else 0.0)
    return {
        "pair_count": len(jaccards),
        "average_intersection": round(statistics.mean(intersections), 3),
        "average_jaccard": round(statistics.mean(jaccards), 4),
        "median_jaccard": round(statistics.median(jaccards), 4),
        "max_jaccard": round(max(jaccards), 4),
        "average_smaller_pool_overlap": round(statistics.mean(smaller_overlaps), 4),
    }


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def write_csv(path: Path, rows: list[dict[str, str]], fieldnames: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    projects = read_csv(SOURCE_DIR / "simulation_input_projects.csv")
    enterprises = read_csv(SOURCE_DIR / "simulation_input_enterprises.csv")
    benchmark = read_csv(SOURCE_DIR / "hidden_benchmark_project_enterprises.csv")
    match_report = read_csv(SOURCE_DIR / "match_report.csv")

    benchmark_counts = Counter(row["case_id"] for row in benchmark if row.get("case_id"))
    selected_projects = [row for row in projects if benchmark_counts[row.get("case_id", "")] >= 3]
    selected_case_ids = [row["case_id"] for row in selected_projects]
    selected_case_id_set = set(selected_case_ids)
    selected_benchmark = [row for row in benchmark if row.get("case_id") in selected_case_id_set]
    selected_match_report = [row for row in match_report if row.get("case_id") in selected_case_id_set]

    benchmark_by_case: dict[str, list[dict[str, str]]] = defaultdict(list)
    benchmark_case_ids_by_company: dict[str, set[str]] = defaultdict(set)
    benchmark_relation_counts: Counter[str] = Counter()
    for row in selected_benchmark:
        benchmark_by_case[row["case_id"]].append(row)
        company_id = row.get("company_id", "")
        if company_id:
            benchmark_relation_counts[company_id] += 1
            benchmark_case_ids_by_company[company_id].add(row["case_id"])

    assignments_by_case = build_diversified_candidate_assignments(
        selected_projects,
        enterprises,
        selected_benchmark,
        COMPACT_POOL_CONFIG,
    )
    assignment_rows = [row for case_id in selected_case_ids for row in assignments_by_case[case_id]]

    selected_enterprise_ids: set[str] = set()
    candidate_sizes: dict[str, int] = {}
    candidate_role_counts: dict[str, dict[str, int]] = {}
    candidate_case_ids_by_company: dict[str, set[str]] = defaultdict(set)
    candidate_roles_by_company: dict[str, set[str]] = defaultdict(set)
    for project in selected_projects:
        case_id = project["case_id"]
        companies = companies_from_candidate_assignments(
            project, enterprises, assignments_by_case[case_id]
        )
        candidate_sizes[case_id] = len(companies)
        role_counts = Counter(company.company_role for company in companies)
        candidate_role_counts[case_id] = dict(role_counts)
        selected_enterprise_ids.update(
            company.company_id for company in companies if company.company_role != "owner"
        )
        for company in companies:
            if company.company_role == "owner":
                continue
            candidate_case_ids_by_company[company.company_id].add(case_id)
            candidate_roles_by_company[company.company_id].add(company.company_role)

    selected_enterprises = [
        row for row in enterprises if row.get("company_id") in selected_enterprise_ids
    ]

    write_csv(
        DATA_DIR / "simulation_input_projects.csv",
        selected_projects,
        list(projects[0].keys()),
    )
    write_csv(
        DATA_DIR / "simulation_input_enterprises.csv",
        selected_enterprises,
        list(enterprises[0].keys()),
    )
    write_csv(
        DATA_DIR / "hidden_benchmark_project_enterprises.csv",
        selected_benchmark,
        list(benchmark[0].keys()),
    )
    write_csv(
        DATA_DIR / "match_report.csv",
        selected_match_report,
        list(match_report[0].keys()),
    )
    write_csv(
        DATA_DIR / "candidate_pool_assignments.csv",
        assignment_rows,
        ["case_id", "company_id", "company_name", "role", "source", "score", "selection_rank"],
    )

    coverage_rows = []
    for enterprise in selected_enterprises:
        company_id = enterprise.get("company_id", "")
        candidate_case_count = len(candidate_case_ids_by_company.get(company_id, set()))
        coverage_rows.append(
            {
                "company_id": company_id,
                "company_name": enterprise.get("company_name", ""),
                "enterprise_type": enterprise.get("enterprise_type", ""),
                "office_location": enterprise.get("office_location", ""),
                "benchmark_relation_count": benchmark_relation_counts.get(company_id, 0),
                "benchmark_case_count": len(
                    benchmark_case_ids_by_company.get(company_id, set())
                ),
                "candidate_case_count": candidate_case_count,
                "candidate_roles": ",".join(
                    sorted(candidate_roles_by_company.get(company_id, set()))
                ),
                "selected_at_least_once": "yes" if candidate_case_count else "no",
            }
        )
    write_csv(
        BUNDLE_DIR / "enterprise_coverage.csv",
        coverage_rows,
        [
            "company_id",
            "company_name",
            "enterprise_type",
            "office_location",
            "benchmark_relation_count",
            "benchmark_case_count",
            "candidate_case_count",
            "candidate_roles",
            "selected_at_least_once",
        ],
    )

    config = {
        "test_source_dir": "validation/benchmark_ge3_compact/data",
        "run": {
            "scope": "all",
            "single_case_id": "CASE-0005",
            "max_cases": 0,
        },
        "default_case_id": "CASE-0005",
        "batch_case_ids": selected_case_ids,
        "candidate_pool": COMPACT_POOL_CONFIG,
    }
    (BUNDLE_DIR / "config.json").write_text(
        json.dumps(config, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (BUNDLE_DIR / "selected_case_ids.txt").write_text(
        "\n".join(selected_case_ids) + "\n",
        encoding="utf-8",
    )

    original_config = {
        "max_companies": 30,
        "role_targets": {
            "designer": 6,
            "supplier": 5,
            "contractor": 9,
            "supervisor": 8,
        },
        "include_benchmark_companies": True,
    }
    original_sizes = [
        len(
            build_candidate_company_pool(
                project,
                enterprises,
                benchmark_by_case[project["case_id"]],
                original_config,
            )
        )
        for project in selected_projects
    ]
    compact_sizes = list(candidate_sizes.values())
    benchmark_company_ids = set(benchmark_case_ids_by_company)
    selected_company_ids = set(candidate_case_ids_by_company)
    distractor_rows = [row for row in assignment_rows if row["source"] == "diversified_distractor"]
    distractor_exposure = Counter(row["company_id"] for row in distractor_rows)
    exposure_cap = max(
        1,
        int(len(selected_case_ids) * COMPACT_POOL_CONFIG["max_distractor_case_share"]),
    )
    overlap_report = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "case_count": len(selected_case_ids),
        "thresholds": {
            "max_median_distractor_jaccard": 0.25,
            "max_distractor_case_exposure": exposure_cap,
        },
        "all_candidates_excluding_owner": overlap_metrics(assignments_by_case),
        "benchmark_candidates": overlap_metrics(assignments_by_case, source="benchmark_included"),
        "distractor_candidates": overlap_metrics(assignments_by_case, source="diversified_distractor"),
        "distractor_by_role": {
            role: overlap_metrics(assignments_by_case, source="diversified_distractor", role=role)
            for role in ["designer", "supplier", "contractor", "supervisor"]
        },
        "distractor_exposure": {
            "placement_count": len(distractor_rows),
            "unique_company_count": len(distractor_exposure),
            "max_case_count": max(distractor_exposure.values()),
            "configured_cap": exposure_cap,
            "most_reused": [
                {
                    "company_id": company_id,
                    "case_count": count,
                }
                for company_id, count in distractor_exposure.most_common(20)
            ],
        },
    }
    overlap_report["acceptance"] = {
        "median_distractor_jaccard_pass": overlap_report["distractor_candidates"]["median_jaccard"] <= 0.25,
        "distractor_exposure_cap_pass": overlap_report["distractor_exposure"]["max_case_count"] <= exposure_cap,
    }
    overlap_report["acceptance"]["passed"] = all(overlap_report["acceptance"].values())
    (BUNDLE_DIR / "candidate_overlap_report.json").write_text(
        json.dumps(overlap_report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    summary = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "selection_rule": "benchmark_count >= 3",
        "case_count": len(selected_projects),
        "benchmark_row_count": len(selected_benchmark),
        "enterprise_row_count": len(selected_enterprises),
        "candidate_pool": COMPACT_POOL_CONFIG,
        "candidate_overlap": overlap_report,
        "candidate_size_includes_owner": True,
        "original_candidate_size": {
            "min": min(original_sizes),
            "average": round(sum(original_sizes) / len(original_sizes), 2),
            "max": max(original_sizes),
            "total_company_runs": sum(original_sizes),
        },
        "compact_candidate_size": {
            "min": min(compact_sizes),
            "average": round(sum(compact_sizes) / len(compact_sizes), 2),
            "max": max(compact_sizes),
            "total_company_runs": sum(compact_sizes),
        },
        "estimated_company_run_reduction_percent": round(
            (1 - sum(compact_sizes) / sum(original_sizes)) * 100,
            1,
        ),
        "enterprise_coverage": {
            "source_unique_enterprises": len(
                {row.get("company_id", "") for row in enterprises if row.get("company_id")}
            ),
            "bundle_unique_enterprises": len(selected_enterprises),
            "selected_unique_enterprises": len(selected_company_ids),
            "benchmark_unique_enterprises": len(benchmark_company_ids),
            "selected_benchmark_unique_enterprises": len(
                benchmark_company_ids & selected_company_ids
            ),
            "selected_nonbenchmark_unique_enterprises": len(
                selected_company_ids - benchmark_company_ids
            ),
            "repeated_benchmark_relationships": len(selected_benchmark)
            - len(benchmark_company_ids),
            "candidate_placements_excluding_owner": sum(compact_sizes)
            - len(selected_projects),
            "owner_placements": len(selected_projects),
            "total_company_runs": sum(compact_sizes),
        },
        "case_candidate_sizes": candidate_sizes,
        "case_candidate_role_counts": candidate_role_counts,
    }
    (BUNDLE_DIR / "bundle_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print(f"bundle={BUNDLE_DIR}")
    print(f"cases={len(selected_projects)}")
    print(f"benchmark_rows={len(selected_benchmark)}")
    print(f"enterprise_rows={len(selected_enterprises)}")
    print(
        "candidate_size="
        f"min:{min(compact_sizes)} avg:{sum(compact_sizes) / len(compact_sizes):.1f} "
        f"max:{max(compact_sizes)}"
    )
    print(f"company_run_reduction={summary['estimated_company_run_reduction_percent']}%")
    print(
        "enterprise_coverage="
        f"benchmark:{len(benchmark_company_ids)} nonbenchmark:{len(selected_company_ids - benchmark_company_ids)}"
    )
    print(
        "distractor_overlap="
        f"median_jaccard:{overlap_report['distractor_candidates']['median_jaccard']} "
        f"max_exposure:{overlap_report['distractor_exposure']['max_case_count']}/{exposure_cap}"
    )


if __name__ == "__main__":
    main()
