from __future__ import annotations

import csv
import json
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.case_sources import build_candidate_company_pool


SOURCE_DIR = PROJECT_ROOT / "data" / "test_sources" / "casebank_enterprise_matched"
BUNDLE_DIR = PROJECT_ROOT / "validation" / "full_352_cases"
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
}

ORIGINAL_POOL_CONFIG = {
    "max_companies": 30,
    "role_targets": {
        "designer": 6,
        "supplier": 5,
        "contractor": 9,
        "supervisor": 8,
    },
    "include_benchmark_companies": True,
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


def size_summary(values: list[int]) -> dict[str, int | float]:
    return {
        "min": min(values),
        "average": round(sum(values) / len(values), 2),
        "max": max(values),
        "total_company_runs": sum(values),
    }


def main() -> None:
    projects = read_csv(SOURCE_DIR / "simulation_input_projects.csv")
    enterprises = read_csv(SOURCE_DIR / "simulation_input_enterprises.csv")
    benchmark = read_csv(SOURCE_DIR / "hidden_benchmark_project_enterprises.csv")
    match_report = read_csv(SOURCE_DIR / "match_report.csv")

    case_ids = [row["case_id"] for row in projects if row.get("case_id")]
    benchmark_by_case: dict[str, list[dict[str, str]]] = defaultdict(list)
    benchmark_case_ids_by_company: dict[str, set[str]] = defaultdict(set)
    benchmark_relation_counts: Counter[str] = Counter()
    for row in benchmark:
        if row.get("case_id"):
            benchmark_by_case[row["case_id"]].append(row)
        company_id = row.get("company_id", "")
        if company_id:
            benchmark_relation_counts[company_id] += 1
            if row.get("case_id"):
                benchmark_case_ids_by_company[company_id].add(row["case_id"])

    missing_benchmark = [case_id for case_id in case_ids if not benchmark_by_case[case_id]]
    if missing_benchmark:
        raise ValueError(f"Cases without hidden benchmark rows: {missing_benchmark}")

    compact_sizes: dict[str, int] = {}
    original_sizes: dict[str, int] = {}
    candidate_role_counts: dict[str, dict[str, int]] = {}
    candidate_case_ids_by_company: dict[str, set[str]] = defaultdict(set)
    candidate_roles_by_company: dict[str, set[str]] = defaultdict(set)
    for project in projects:
        case_id = project["case_id"]
        compact_companies = build_candidate_company_pool(
            project,
            enterprises,
            benchmark_by_case[case_id],
            COMPACT_POOL_CONFIG,
        )
        original_companies = build_candidate_company_pool(
            project,
            enterprises,
            benchmark_by_case[case_id],
            ORIGINAL_POOL_CONFIG,
        )
        compact_sizes[case_id] = len(compact_companies)
        original_sizes[case_id] = len(original_companies)
        candidate_role_counts[case_id] = dict(
            Counter(company.company_role for company in compact_companies)
        )
        for company in compact_companies:
            if company.company_role == "owner":
                continue
            candidate_case_ids_by_company[company.company_id].add(case_id)
            candidate_roles_by_company[company.company_id].add(company.company_role)

    write_csv(DATA_DIR / "simulation_input_projects.csv", projects, list(projects[0]))
    write_csv(DATA_DIR / "simulation_input_enterprises.csv", enterprises, list(enterprises[0]))
    write_csv(
        DATA_DIR / "hidden_benchmark_project_enterprises.csv",
        benchmark,
        list(benchmark[0]),
    )
    write_csv(DATA_DIR / "match_report.csv", match_report, list(match_report[0]))

    coverage_rows = []
    for enterprise in enterprises:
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
        "test_source_dir": "validation/full_352_cases/data",
        "run": {
            "scope": "all",
            "single_case_id": "CASE-0005",
            "max_cases": 0,
        },
        "default_case_id": "CASE-0005",
        "batch_case_ids": case_ids,
        "candidate_pool": COMPACT_POOL_CONFIG,
    }
    BUNDLE_DIR.mkdir(parents=True, exist_ok=True)
    (BUNDLE_DIR / "config.json").write_text(
        json.dumps(config, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (BUNDLE_DIR / "selected_case_ids.txt").write_text(
        "\n".join(case_ids) + "\n",
        encoding="utf-8",
    )

    compact_values = list(compact_sizes.values())
    original_values = list(original_sizes.values())
    benchmark_distribution = Counter(len(benchmark_by_case[case_id]) for case_id in case_ids)
    enterprise_ids = {row.get("company_id", "") for row in enterprises if row.get("company_id")}
    benchmark_company_ids = set(benchmark_case_ids_by_company)
    selected_company_ids = set(candidate_case_ids_by_company)
    company_name_by_id = {
        row.get("company_id", ""): row.get("company_name", "") for row in enterprises
    }
    most_reused_enterprises = sorted(
        selected_company_ids,
        key=lambda company_id: (
            -len(candidate_case_ids_by_company[company_id]),
            company_id,
        ),
    )[:10]
    summary = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "selection_rule": "all cases with at least one benchmark row",
        "case_count": len(projects),
        "benchmark_row_count": len(benchmark),
        "enterprise_row_count": len(enterprises),
        "match_report_row_count": len(match_report),
        "benchmark_count_distribution": {
            str(count): cases for count, cases in sorted(benchmark_distribution.items())
        },
        "candidate_pool": COMPACT_POOL_CONFIG,
        "candidate_size_includes_owner": True,
        "original_candidate_size": size_summary(original_values),
        "compact_candidate_size": size_summary(compact_values),
        "estimated_company_run_reduction_percent": round(
            (1 - sum(compact_values) / sum(original_values)) * 100,
            1,
        ),
        "enterprise_coverage": {
            "available_unique_enterprises": len(enterprise_ids),
            "selected_unique_enterprises": len(selected_company_ids),
            "unselected_unique_enterprises": len(enterprise_ids - selected_company_ids),
            "benchmark_unique_enterprises": len(benchmark_company_ids),
            "selected_benchmark_unique_enterprises": len(
                benchmark_company_ids & selected_company_ids
            ),
            "unselected_benchmark_unique_enterprises": len(
                benchmark_company_ids - selected_company_ids
            ),
            "selected_nonbenchmark_unique_enterprises": len(
                selected_company_ids - benchmark_company_ids
            ),
            "candidate_placements_excluding_owner": sum(compact_values) - len(projects),
            "owner_placements": len(projects),
            "total_company_runs": sum(compact_values),
        },
        "most_reused_enterprises": [
            {
                "company_id": company_id,
                "company_name": company_name_by_id.get(company_id, ""),
                "candidate_case_count": len(candidate_case_ids_by_company[company_id]),
            }
            for company_id in most_reused_enterprises
        ],
        "case_candidate_sizes": compact_sizes,
        "case_candidate_role_counts": candidate_role_counts,
    }
    (BUNDLE_DIR / "bundle_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print(f"bundle={BUNDLE_DIR}")
    print(f"cases={len(projects)}")
    print(f"benchmark_rows={len(benchmark)}")
    print(f"enterprise_rows={len(enterprises)}")
    print(
        "candidate_size="
        f"min:{min(compact_values)} avg:{sum(compact_values) / len(compact_values):.2f} "
        f"max:{max(compact_values)}"
    )
    print(f"company_run_reduction={summary['estimated_company_run_reduction_percent']}%")
    print(
        "enterprise_coverage="
        f"selected:{len(selected_company_ids)} unselected:{len(enterprise_ids - selected_company_ids)}"
    )


if __name__ == "__main__":
    main()
