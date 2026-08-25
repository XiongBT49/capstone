from __future__ import annotations

import argparse
import asyncio
import csv
import datetime as dt
import json
import os
import time
from pathlib import Path
from typing import Any

from src.agent_runtime import AgentRuntime
from src.llm_client import OpenAICompatibleClient
from src.progress import log as progress_log
from src.progress import set_log_path
from src.run_audit import LLMCallAuditLogger, atomic_write_json, exception_details, utc_now


SCHEMA_VERSION = 1
PACKAGE_ROLES = {
    "design_package": "designer",
    "supplier_package": "supplier",
    "contractor_package": "contractor",
    "supervision_package": "supervisor",
}
DEFAULT_CASE_IDS = [
    "CASE-0001",
    "CASE-0002",
    "CASE-0003",
    "CASE-0004",
    "CASE-0005",
    "CASE-0006",
    "CASE-0007",
    "CASE-0008",
    "CASE-0011",
    "CASE-0014",
    "CASE-0015",
    "CASE-0020",
    "CASE-0160",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Add auditable post-hoc bidder rankings to completed simulation cases."
    )
    parser.add_argument("--batch-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--candidate-assignments", type=Path)
    parser.add_argument("--case-ids", nargs="+", default=DEFAULT_CASE_IDS)
    parser.add_argument("--max-api-attempts", type=int, default=3)
    parser.add_argument("--max-consecutive-failures", type=int, default=3)
    parser.add_argument("--wait-for-batch", action="store_true")
    parser.add_argument("--poll-seconds", type=float, default=20.0)
    parser.add_argument("--validate-only", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    args.batch_dir = args.batch_dir.resolve()
    args.output_dir = (args.output_dir or args.batch_dir / "analysis" / "ranking_13").resolve()
    args.candidate_assignments = (
        args.candidate_assignments
        or Path("validation/benchmark_ge3_compact/data/candidate_pool_assignments.csv")
    ).resolve()
    args.case_ids = [value.upper() for value in args.case_ids]
    args.output_dir.mkdir(parents=True, exist_ok=True)
    set_log_path(args.output_dir / "progress.log")
    os.environ.setdefault("CODEDEMO_LLM_CONCURRENCY", "1")
    os.environ.setdefault("CODEDEMO_LLM_MIN_INTERVAL", "1")

    if args.max_api_attempts < 1:
        raise ValueError("--max-api-attempts must be at least 1")
    if args.max_consecutive_failures < 1:
        raise ValueError("--max-consecutive-failures must be at least 1")
    if args.wait_for_batch and not args.validate_only:
        _wait_for_batch(args.batch_dir, args.poll_seconds)

    benchmark_by_case_role = _load_benchmark_assignments(args.candidate_assignments, set(args.case_ids))
    _validate_inputs(args.batch_dir, args.case_ids)
    if args.validate_only:
        print(
            "Validated "
            f"{len(args.case_ids)} cases, {len(benchmark_by_case_role)} benchmark case-role groups, "
            f"{sum(len(items) for items in benchmark_by_case_role.values())} benchmark companies."
        )
        return 0
    llm = OpenAICompatibleClient.from_env()
    _initialize_manifest(args, llm)
    asyncio.run(_rank_all(args, llm, benchmark_by_case_role))
    result = _compile_results(args, benchmark_by_case_role)
    atomic_write_json(args.output_dir / "ranking_results.json", result)
    manifest = _read_json(args.output_dir / "ranking_manifest.json")
    manifest["status"] = "completed" if result["coverage"]["failed_packages"] == 0 else "completed_with_failures"
    manifest["completed_at"] = utc_now()
    manifest["coverage"] = result["coverage"]
    manifest["metrics"] = result["metrics"]
    atomic_write_json(args.output_dir / "ranking_manifest.json", manifest)
    progress_log(
        "ranking finished: "
        f"{result['coverage']['ranked_packages']}/{result['coverage']['requested_packages']} packages ranked"
    )
    print(f"Ranking output: {args.output_dir}")
    return 0 if result["coverage"]["failed_packages"] == 0 else 2


def _wait_for_batch(batch_dir: Path, poll_seconds: float) -> None:
    manifest_path = batch_dir / "batch_manifest.json"
    last_summary = ""
    while True:
        manifest = _read_json(manifest_path)
        counts = manifest.get("counts", {})
        summary = f"status={manifest.get('status')}, counts={counts}"
        if summary != last_summary:
            progress_log(f"waiting for source batch: {summary}")
            last_summary = summary
        running_cases = [
            case_id
            for case_id, case in manifest.get("cases", {}).items()
            if case.get("status") == "running"
        ]
        if manifest.get("status") != "running" and not running_cases:
            progress_log("source batch is idle; starting post-hoc ranking")
            return
        time.sleep(max(5.0, poll_seconds))


def _initialize_manifest(args: argparse.Namespace, llm: Any) -> None:
    path = args.output_dir / "ranking_manifest.json"
    previous = _read_json(path) if path.exists() else {}
    units = previous.get("units", {})
    for case_id in args.case_ids:
        for package_id in PACKAGE_ROLES:
            key = _unit_key(case_id, package_id)
            unit = units.setdefault(
                key,
                {
                    "case_id": case_id,
                    "package_id": package_id,
                    "status": "pending",
                    "attempts": 0,
                    "last_error": None,
                },
            )
            if unit.get("status") == "running":
                unit["status"] = "interrupted"
                unit["last_error"] = "Previous ranking process stopped while this unit was running."
    config = getattr(llm, "config", None)
    manifest = {
        "schema_version": SCHEMA_VERSION,
        "status": "running",
        "created_at": previous.get("created_at", utc_now()),
        "updated_at": utc_now(),
        "completed_at": None,
        "source_batch_dir": str(args.batch_dir),
        "candidate_assignments": str(args.candidate_assignments),
        "case_ids": args.case_ids,
        "provider": getattr(config, "provider", type(llm).__name__),
        "model": getattr(config, "model", None),
        "max_api_attempts": args.max_api_attempts,
        "methodology": {
            "unit": "package",
            "rank_1": "Historical simulated awardee is fixed at rank 1.",
            "remaining_ranks": (
                "LLM post-hoc ordering from saved bid documents and evaluation evidence, using "
                "technical fit 35%, owner control and delivery 25%, cost credibility 20%, risk 20%."
            ),
            "benchmark_isolation": (
                "Benchmark labels are never included in ranking prompts and are joined only after ranking."
            ),
            "consortium_match": "A consortium matches every benchmark company present in its member_company_ids.",
        },
        "units": units,
    }
    atomic_write_json(path, manifest)


async def _rank_all(
    args: argparse.Namespace,
    llm: Any,
    benchmark_by_case_role: dict[tuple[str, str], list[dict[str, str]]],
) -> None:
    consecutive_failures = 0
    for case_id in args.case_ids:
        source_dir = args.batch_dir / "cases" / case_id.lower()
        evaluations = {item["package_id"]: item for item in _read_json(source_dir / "evaluation_report.json")}
        bids = _read_json(source_dir / "bid_documents.json")
        bids_by_package = {
            package_id: [item for item in bids if item.get("package_id") == package_id]
            for package_id in PACKAGE_ROLES
        }
        awards = {
            item["package_id"]: item
            for item in _read_json(source_dir / "simulated_award_result.json").get("package_awards", [])
        }
        consortiums = {
            item["consortium_id"]: item for item in _read_json(source_dir / "consortiums.json")
        }
        for package_id, role in PACKAGE_ROLES.items():
            unit_dir = args.output_dir / "cases" / case_id.lower() / package_id
            ranking_path = unit_dir / "ranking.json"
            manifest = _read_json(args.output_dir / "ranking_manifest.json")
            unit = manifest["units"][_unit_key(case_id, package_id)]
            if unit.get("status") == "succeeded" and ranking_path.exists():
                progress_log(f"ranking {case_id}/{package_id}: already complete, skipping")
                continue
            unit_dir.mkdir(parents=True, exist_ok=True)
            unit["attempts"] = int(unit.get("attempts", 0)) + 1
            unit["status"] = "running"
            unit["started_at"] = utc_now()
            unit["completed_at"] = None
            unit["last_error"] = None
            manifest["updated_at"] = utc_now()
            atomic_write_json(args.output_dir / "ranking_manifest.json", manifest)
            logger = LLMCallAuditLogger(unit_dir, f"{case_id}:{package_id}", llm, attempt=unit["attempts"])
            runtime = AgentRuntime(llm, profile="full", audit_logger=logger)
            try:
                package_bids = bids_by_package[package_id]
                award = awards[package_id]
                evaluation = evaluations[package_id]
                response = await _rank_package_with_retries(
                    runtime,
                    case_id,
                    package_id,
                    package_bids,
                    evaluation,
                    award,
                    args.max_api_attempts,
                )
                ranking = _enrich_ranking(
                    case_id,
                    package_id,
                    role,
                    response,
                    package_bids,
                    award,
                    consortiums,
                    benchmark_by_case_role.get((case_id, role), []),
                )
                atomic_write_json(ranking_path, ranking)
                unit["status"] = "succeeded"
                unit["completed_at"] = utc_now()
                unit["last_error"] = None
                unit["api_calls_this_attempt"] = logger.request_count
                unit["best_benchmark_rank"] = ranking["benchmark_result"]["best_rank"]
                progress_log(
                    f"ranking {case_id}/{package_id}: complete, "
                    f"benchmark_rank={ranking['benchmark_result']['best_rank']}"
                )
                consecutive_failures = 0
            except Exception as exc:
                unit["status"] = "failed"
                unit["completed_at"] = utc_now()
                unit["last_error"] = f"{type(exc).__name__}: {exc}"
                unit["error"] = exception_details(exc)
                unit["api_calls_this_attempt"] = logger.request_count
                atomic_write_json(unit_dir / "error.json", unit["error"])
                progress_log(f"ranking {case_id}/{package_id}: failed: {type(exc).__name__}: {exc}")
                consecutive_failures += 1
            manifest = _read_json(args.output_dir / "ranking_manifest.json")
            manifest["units"][_unit_key(case_id, package_id)] = unit
            manifest["updated_at"] = utc_now()
            atomic_write_json(args.output_dir / "ranking_manifest.json", manifest)
            if consecutive_failures >= args.max_consecutive_failures:
                raise RuntimeError(
                    f"Stopped after {consecutive_failures} consecutive package failures; rerun will resume pending units."
                )


async def _rank_package_with_retries(
    runtime: AgentRuntime,
    case_id: str,
    package_id: str,
    bids: list[dict[str, Any]],
    evaluation: dict[str, Any],
    award: dict[str, Any],
    max_attempts: int,
) -> dict[str, Any]:
    if not bids:
        raise ValueError(f"No bids available for {case_id}/{package_id}")
    selected = award.get("selected_bidder_id")
    if not selected:
        raise ValueError(f"No historical awardee for {case_id}/{package_id}")
    bidder_ids = [item["bidder_id"] for item in bids]
    if selected not in bidder_ids:
        raise ValueError(f"Historical awardee {selected} is not in bids for {case_id}/{package_id}")
    if len(bidder_ids) == 1:
        return {
            "package_id": package_id,
            "ranking": [
                {
                    "bidder_id": selected,
                    "score": 100,
                    "reason": "Only submitted bidder and recorded historical simulation awardee.",
                }
            ],
        }
    prompt = _ranking_prompt(case_id, package_id, bids, evaluation, award)
    last_error: BaseException | None = None
    for api_attempt in range(1, max_attempts + 1):
        try:
            return await runtime.ask_json_async(
                _ranking_system_prompt(),
                "POSTHOC_BID_RANKING",
                prompt,
                validator=lambda data: _validate_ranking_response(
                    data, package_id, bidder_ids, selected
                ),
            )
        except Exception as exc:
            last_error = exc
            if api_attempt >= max_attempts:
                break
            delay = min(30.0, 5.0 * (2 ** (api_attempt - 1)))
            runtime.record_recovery(
                "posthoc_ranking_retry",
                case_id=case_id,
                package_id=package_id,
                retry=api_attempt,
                delay_seconds=delay,
                error=f"{type(exc).__name__}: {exc}",
            )
            progress_log(
                f"ranking {case_id}/{package_id}: attempt {api_attempt} failed; retrying in {delay:.0f}s"
            )
            await asyncio.sleep(delay)
    assert last_error is not None
    raise last_error


def _ranking_system_prompt() -> str:
    return (
        "You are a retrospective procurement ranking analyst. Rank only the supplied historical simulation bidders. "
        "The historical simulated awardee must remain first so the reconstructed ranking is consistent with the "
        "recorded award. Order all other bidders using this fixed rubric: technical fit and compliance 35%, owner "
        "control and delivery confidence 25%, cost credibility and value 20%, risk resilience 20%. Do not invent "
        "bidders or use outside knowledge. Scores must be numbers from 0 to 100, ordered from highest to lowest, "
        "with the historical awardee first and every bidder included exactly once. Return fields package_id and "
        "ranking. Each ranking item must contain exactly bidder_id, score, and reason."
    )


def _ranking_prompt(
    case_id: str,
    package_id: str,
    bids: list[dict[str, Any]],
    evaluation: dict[str, Any],
    award: dict[str, Any],
) -> str:
    compact_bids = [
        {
            "bidder_id": item.get("bidder_id"),
            "bidder_name": item.get("bidder_name"),
            "bidder_type": item.get("bidder_type"),
            "quotation": item.get("quotation"),
            "schedule_commitment": _clip(item.get("schedule_commitment", ""), 1000),
            "technical_proposal": _clip(item.get("technical_proposal", ""), 2400),
            "risk_response": _clip(item.get("risk_response", ""), 1400),
            "submission_summary": _clip(item.get("submission_summary", ""), 1800),
        }
        for item in bids
    ]
    evidence = {
        "case_id": case_id,
        "package_id": package_id,
        "historical_award": {
            "selected_bidder_id": award.get("selected_bidder_id"),
            "decision_reason": award.get("decision_reason"),
        },
        "evaluation": evaluation,
        "bids": compact_bids,
    }
    return "Rank this package using only the following saved evidence:\n" + json.dumps(
        evidence, ensure_ascii=False, separators=(",", ":")
    )


def _validate_ranking_response(
    data: dict[str, Any],
    package_id: str,
    bidder_ids: list[str],
    selected_bidder_id: str,
) -> None:
    if not isinstance(data, dict):
        raise TypeError("ranking response must be an object")
    if set(data) != {"package_id", "ranking"}:
        raise ValueError("ranking response must contain exactly package_id and ranking")
    if data["package_id"] != package_id:
        raise ValueError(f"ranking package_id must be {package_id}")
    ranking = data["ranking"]
    if not isinstance(ranking, list):
        raise TypeError("ranking must be a list")
    if len(ranking) != len(bidder_ids):
        raise ValueError(f"ranking must contain exactly {len(bidder_ids)} bidders")
    seen: list[str] = []
    scores: list[float] = []
    for item in ranking:
        if not isinstance(item, dict) or set(item) != {"bidder_id", "score", "reason"}:
            raise ValueError("each ranking item must contain exactly bidder_id, score, and reason")
        bidder_id = item["bidder_id"]
        if not isinstance(bidder_id, str) or bidder_id not in bidder_ids:
            raise ValueError(f"unknown bidder_id in ranking: {bidder_id}")
        if bidder_id in seen:
            raise ValueError(f"duplicate bidder_id in ranking: {bidder_id}")
        score = item["score"]
        if isinstance(score, bool) or not isinstance(score, (int, float)) or not 0 <= score <= 100:
            raise TypeError(f"score for {bidder_id} must be a number from 0 to 100")
        if not isinstance(item["reason"], str) or not item["reason"].strip():
            raise TypeError(f"reason for {bidder_id} must be a non-empty string")
        seen.append(bidder_id)
        scores.append(float(score))
    if set(seen) != set(bidder_ids):
        raise ValueError("ranking bidder ids do not match the supplied bids")
    if seen[0] != selected_bidder_id:
        raise ValueError(f"historical awardee {selected_bidder_id} must be ranked first")
    if any(left < right for left, right in zip(scores, scores[1:])):
        raise ValueError("ranking scores must be ordered from highest to lowest")


def _enrich_ranking(
    case_id: str,
    package_id: str,
    role: str,
    response: dict[str, Any],
    bids: list[dict[str, Any]],
    award: dict[str, Any],
    consortiums: dict[str, dict[str, Any]],
    benchmark_rows: list[dict[str, str]],
) -> dict[str, Any]:
    bid_by_id = {item["bidder_id"]: item for item in bids}
    benchmark_ids = {item["company_id"] for item in benchmark_rows}
    ranking = []
    for rank, item in enumerate(response["ranking"], start=1):
        bid = bid_by_id[item["bidder_id"]]
        consortium = consortiums.get(item["bidder_id"])
        entity_company_ids = (
            list(consortium.get("member_company_ids", [])) if consortium else [item["bidder_id"]]
        )
        matches = sorted(benchmark_ids.intersection(entity_company_ids))
        ranking.append(
            {
                "rank": rank,
                "bidder_id": item["bidder_id"],
                "bidder_name": bid.get("bidder_name"),
                "bidder_type": bid.get("bidder_type"),
                "score": item["score"],
                "reason": item["reason"],
                "entity_company_ids": entity_company_ids,
                "benchmark_company_matches": matches,
            }
        )
    matching_ranks = [item["rank"] for item in ranking if item["benchmark_company_matches"]]
    best_rank = min(matching_ranks) if matching_ranks else None
    return {
        "schema_version": SCHEMA_VERSION,
        "created_at": utc_now(),
        "case_id": case_id,
        "package_id": package_id,
        "role": role,
        "historical_awardee": award.get("selected_bidder_id"),
        "ranking": ranking,
        "benchmark_result": {
            "eligible": bool(benchmark_rows),
            "benchmark_companies": benchmark_rows,
            "best_rank": best_rank,
            "hit_at_1": best_rank is not None and best_rank <= 1,
            "hit_at_3": best_rank is not None and best_rank <= 3,
            "hit_at_5": best_rank is not None and best_rank <= 5,
        },
    }


def _compile_results(
    args: argparse.Namespace,
    benchmark_by_case_role: dict[tuple[str, str], list[dict[str, str]]],
) -> dict[str, Any]:
    cases: list[dict[str, Any]] = []
    successful_packages: list[dict[str, Any]] = []
    failed_units: list[dict[str, Any]] = []
    manifest = _read_json(args.output_dir / "ranking_manifest.json")
    for case_id in args.case_ids:
        package_results = []
        for package_id in PACKAGE_ROLES:
            unit = manifest["units"][_unit_key(case_id, package_id)]
            path = args.output_dir / "cases" / case_id.lower() / package_id / "ranking.json"
            if unit.get("status") == "succeeded" and path.exists():
                result = _read_json(path)
                package_results.append(result)
                successful_packages.append(result)
            else:
                failed_units.append(unit)
        cases.append({"case_id": case_id, "packages": package_results})
    eligible = [item for item in successful_packages if item["benchmark_result"]["eligible"]]
    package_metrics = {
        "denominator": len(eligible),
        "hit_at_1": _rate(eligible, "hit_at_1"),
        "hit_at_3": _rate(eligible, "hit_at_3"),
        "hit_at_5": _rate(eligible, "hit_at_5"),
    }
    case_metrics = _case_metrics(args.case_ids, successful_packages, benchmark_by_case_role)
    return {
        "schema_version": SCHEMA_VERSION,
        "created_at": utc_now(),
        "source_batch_dir": str(args.batch_dir),
        "case_ids": args.case_ids,
        "coverage": {
            "requested_cases": len(args.case_ids),
            "requested_packages": len(args.case_ids) * len(PACKAGE_ROLES),
            "ranked_packages": len(successful_packages),
            "failed_packages": len(failed_units),
            "failed_units": failed_units,
        },
        "metrics": {
            "primary_unit": "package_with_benchmark_role",
            "package_hit_rates": package_metrics,
            "case_any_hit_rates": case_metrics,
        },
        "cases": cases,
    }


def _case_metrics(
    case_ids: list[str],
    package_results: list[dict[str, Any]],
    benchmark_by_case_role: dict[tuple[str, str], list[dict[str, str]]],
) -> dict[str, Any]:
    results_by_case: dict[str, list[dict[str, Any]]] = {}
    for result in package_results:
        results_by_case.setdefault(result["case_id"], []).append(result)
    eligible_cases = [
        case_id
        for case_id in case_ids
        if any(benchmark_by_case_role.get((case_id, role), []) for role in PACKAGE_ROLES.values())
    ]
    values: dict[str, int | float] = {"denominator": len(eligible_cases)}
    for key in ("hit_at_1", "hit_at_3", "hit_at_5"):
        hits = sum(
            1
            for case_id in eligible_cases
            if any(item["benchmark_result"][key] for item in results_by_case.get(case_id, []))
        )
        values[key] = {"hits": hits, "rate": hits / len(eligible_cases) if eligible_cases else None}
    return values


def _rate(items: list[dict[str, Any]], key: str) -> dict[str, Any]:
    hits = sum(1 for item in items if item["benchmark_result"][key])
    return {"hits": hits, "rate": hits / len(items) if items else None}


def _load_benchmark_assignments(
    path: Path, case_ids: set[str]
) -> dict[tuple[str, str], list[dict[str, str]]]:
    grouped: dict[tuple[str, str], list[dict[str, str]]] = {}
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            case_id = row.get("case_id", "").upper()
            if case_id not in case_ids or row.get("source") != "benchmark_included":
                continue
            role = row.get("role", "")
            grouped.setdefault((case_id, role), []).append(
                {
                    "company_id": row.get("company_id", ""),
                    "company_name": row.get("company_name", ""),
                    "role": role,
                }
            )
    return grouped


def _validate_inputs(batch_dir: Path, case_ids: list[str]) -> None:
    for case_id in case_ids:
        case_dir = batch_dir / "cases" / case_id.lower()
        status = _read_json(case_dir / "case_status.json")
        missing = [
            name
            for name in (
                "bid_documents.json",
                "evaluation_report.json",
                "simulated_award_result.json",
                "consortiums.json",
            )
            if not (case_dir / name).exists()
        ]
        if missing:
            raise FileNotFoundError(f"{case_id} is missing ranking inputs: {missing}")
        if status.get("bid_documents", 0) <= 0 or status.get("award_packages", 0) != 4:
            raise ValueError(f"{case_id} is not usable for ranking: {status}")
        awards = _read_json(case_dir / "simulated_award_result.json").get("package_awards", [])
        if len(awards) != 4 or any(not item.get("selected_bidder_id") for item in awards):
            raise ValueError(f"{case_id} does not have four real package awards")


def _clip(value: Any, limit: int) -> str:
    text = str(value or "")
    return text if len(text) <= limit else text[:limit] + "…"


def _read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _unit_key(case_id: str, package_id: str) -> str:
    return f"{case_id}:{package_id}"


if __name__ == "__main__":
    raise SystemExit(main())
