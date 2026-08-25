from __future__ import annotations

import csv
import json
from collections import defaultdict
from pathlib import Path


ROOT = Path(r"D:\hkura\codedemo_v2")
CASE_RESULTS_DIR = ROOT / "validation/benchmark_ge3_compact/results/final_28_20260817/cases"
ASSIGNMENTS = ROOT / "validation/benchmark_ge3_compact/data/candidate_pool_assignments.csv"
OUTPUT_JSON = ROOT / "output/direct_hit28_results_20260817.json"
OUTPUT_CSV = ROOT / "output/direct_hit28_package_details_20260817.csv"

CASE_IDS = [
    "0001", "0002", "0003", "0004", "0005", "0006", "0007", "0008",
    "0011", "0014", "0015", "0020", "0026", "0032", "0144", "0145",
    "0150", "0156", "0160", "0164", "0167", "0170", "0186", "0195",
    "0196", "0198", "0202", "0279",
]
PACKAGE_ROLES = {
    "design_package": "designer",
    "supplier_package": "supplier",
    "contractor_package": "contractor",
    "supervision_package": "supervisor",
}


def case_dir(cid: str) -> Path:
    return CASE_RESULTS_DIR / f"case-{cid}"


def load_benchmarks():
    grouped: dict[tuple[str, str], set[str]] = defaultdict(set)
    with ASSIGNMENTS.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if row["source"] != "benchmark_included" or row["case_id"] not in {f"CASE-{x}" for x in CASE_IDS}:
                continue
            grouped[(row["case_id"], row["role"])].add(row["company_id"])
    return grouped


def main() -> None:
    benchmarks = load_benchmarks()
    details = []
    for cid in CASE_IDS:
        case_id = f"CASE-{cid}"
        directory = case_dir(cid)
        awards = json.loads((directory / "simulated_award_result.json").read_text(encoding="utf-8"))["package_awards"]
        consortiums = json.loads((directory / "consortiums.json").read_text(encoding="utf-8"))
        members = {item["consortium_id"]: set(item.get("member_company_ids", [])) for item in consortiums}
        for award in awards:
            package_id = award["package_id"]
            role = PACKAGE_ROLES[package_id]
            benchmark_ids = benchmarks.get((case_id, role), set())
            if not benchmark_ids:
                continue
            selected_id = award.get("selected_bidder_id")
            selected_members = members.get(selected_id, set())
            selected_entities = ({selected_id} if selected_id else set()) | selected_members
            hit = bool(benchmark_ids & selected_entities)
            details.append({
                "case_id": case_id,
                "package_id": package_id,
                "role": role,
                "benchmark_company_ids": ";".join(sorted(benchmark_ids)),
                "selected_bidder_id": selected_id or "NO_AWARD",
                "selected_member_ids": ";".join(sorted(selected_members)),
                "hit_at_1": int(hit),
            })

    by_role = {}
    for role in PACKAGE_ROLES.values():
        subset = [row for row in details if row["role"] == role]
        if subset:
            hits = sum(row["hit_at_1"] for row in subset)
            by_role[role] = {"hits": hits, "total": len(subset), "rate": hits / len(subset)}
    case_any = {}
    for cid in CASE_IDS:
        case_id = f"CASE-{cid}"
        subset = [row for row in details if row["case_id"] == case_id]
        case_any[case_id] = bool(any(row["hit_at_1"] for row in subset))
    total_hits = sum(row["hit_at_1"] for row in details)
    result = {
        "case_count": len(CASE_IDS),
        "benchmark_case_count": len({case_id for case_id, _ in benchmarks}),
        "comparable_packages": len(details),
        "hits": total_hits,
        "direct_hit_at_1": total_hits / len(details),
        "case_any_hit": sum(case_any.values()),
        "case_any_hit_rate": sum(case_any.values()) / len(case_any),
        "by_role": by_role,
        "case_any_hit_details": case_any,
        "details": details,
    }
    OUTPUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    with OUTPUT_CSV.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(details[0]))
        writer.writeheader()
        writer.writerows(details)
    print(json.dumps({key: value for key, value in result.items() if key not in {"details", "case_any_hit_details"}}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
