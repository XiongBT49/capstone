from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter


DEFAULT_SOURCE_DIR = Path("data/test_sources/casebank_enterprise_matched")
DEFAULT_OUTPUT_DIR = Path("data/exports")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Split cases into Excel workbooks by benchmark row count.")
    parser.add_argument("--source-dir", type=Path, default=DEFAULT_SOURCE_DIR)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    return parser.parse_args()


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def unique_join(values: list[str]) -> str:
    seen: set[str] = set()
    result: list[str] = []
    for value in values:
        value = (value or "").strip()
        if value and value not in seen:
            seen.add(value)
            result.append(value)
    return "；".join(result)


def build_case_summary(
    projects: list[dict[str, str]],
    benchmark_by_case: dict[str, list[dict[str, str]]],
    selected_case_ids: set[str],
) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for project in projects:
        case_id = project.get("case_id", "")
        if case_id not in selected_case_ids:
            continue
        benchmark_rows = benchmark_by_case[case_id]
        rows.append(
            {
                "case_id": case_id,
                "benchmark_count": len(benchmark_rows),
                "project_name": project.get("project_name", ""),
                "project_type": project.get("project_type", ""),
                "location": project.get("location", ""),
                "owner_name": project.get("owner_name", ""),
                "delivery_mode": project.get("delivery_mode", ""),
                "investment_amount": project.get("investment_amount", ""),
                "benchmark_role_groups": unique_join(
                    [row.get("company_role_original", "") for row in benchmark_rows]
                ),
                "benchmark_company_names": unique_join(
                    [row.get("matched_enterprise_name", "") for row in benchmark_rows]
                ),
                "data_status": project.get("data_status", ""),
            }
        )
    return rows


def select_project_rows(
    projects: list[dict[str, str]], counts: Counter[str], selected_case_ids: set[str]
) -> list[dict[str, object]]:
    return [
        {"benchmark_count": counts[row.get("case_id", "")], **row}
        for row in projects
        if row.get("case_id", "") in selected_case_ids
    ]


def select_benchmark_rows(
    benchmark: list[dict[str, str]], counts: Counter[str], selected_case_ids: set[str]
) -> list[dict[str, object]]:
    return [
        {"benchmark_count": counts[row.get("case_id", "")], **row}
        for row in benchmark
        if row.get("case_id", "") in selected_case_ids
    ]


def select_enterprise_rows(
    enterprises: list[dict[str, str]],
    benchmark_rows: list[dict[str, object]],
) -> list[dict[str, object]]:
    case_ids_by_company: dict[str, list[str]] = defaultdict(list)
    for row in benchmark_rows:
        company_id = str(row.get("company_id", ""))
        case_id = str(row.get("case_id", ""))
        if company_id and case_id:
            case_ids_by_company[company_id].append(case_id)

    selected: list[dict[str, object]] = []
    for enterprise in enterprises:
        company_id = enterprise.get("company_id", "")
        if company_id not in case_ids_by_company:
            continue
        case_ids = sorted(set(case_ids_by_company[company_id]))
        selected.append(
            {
                "benchmark_case_count": len(case_ids),
                "benchmark_case_ids": "；".join(case_ids),
                **enterprise,
            }
        )
    return selected


def build_full_detail_rows(
    projects: list[dict[str, str]],
    enterprises: list[dict[str, str]],
    benchmark: list[dict[str, str]],
    counts: Counter[str],
    selected_case_ids: set[str],
) -> list[dict[str, object]]:
    projects_by_case = {row.get("case_id", ""): row for row in projects}
    enterprises_by_id = {row.get("company_id", ""): row for row in enterprises}
    rows: list[dict[str, object]] = []
    for benchmark_row in benchmark:
        case_id = benchmark_row.get("case_id", "")
        if case_id not in selected_case_ids:
            continue
        project = projects_by_case.get(case_id, {})
        enterprise = enterprises_by_id.get(benchmark_row.get("company_id", ""), {})
        row: dict[str, object] = {
            "case_id": case_id,
            "benchmark_count": counts[case_id],
            "项目名称": project.get("project_name", ""),
            "项目类型": project.get("project_type", ""),
            "项目地点": project.get("location", ""),
            "业主名称": project.get("owner_name", ""),
            "Benchmark企业ID": benchmark_row.get("company_id", ""),
            "Benchmark企业名称": benchmark_row.get("matched_enterprise_name", ""),
            "Benchmark企业角色": benchmark_row.get("company_role_original", ""),
            "合同或招标名称": benchmark_row.get("contract_or_tender_name", ""),
            "合同金额": benchmark_row.get("contract_amount", ""),
            "合同工期": benchmark_row.get("contract_duration", ""),
        }
        row.update(
            {
                f"项目__{key}": value
                for key, value in project.items()
                if key not in {"case_id", "project_name", "project_type", "location", "owner_name"}
            }
        )
        row.update(
            {
                f"Benchmark__{key}": value
                for key, value in benchmark_row.items()
                if key
                not in {
                    "case_id",
                    "company_id",
                    "matched_enterprise_name",
                    "company_role_original",
                    "contract_or_tender_name",
                    "contract_amount",
                    "contract_duration",
                }
            }
        )
        row.update({f"企业__{key}": value for key, value in enterprise.items()})
        rows.append(row)
    return rows


def write_sheet(
    workbook: Workbook,
    title: str,
    rows: list[dict[str, object]],
    freeze_panes: str = "A2",
    tab_color: str | None = None,
) -> None:
    sheet = workbook.create_sheet(title)
    if not rows:
        sheet.append(["无数据"])
        return

    headers = list(rows[0].keys())
    sheet.append(headers)
    for row in rows:
        sheet.append([row.get(header, "") for header in headers])

    header_fill = PatternFill("solid", fgColor="1F4E78")
    header_font = Font(color="FFFFFF", bold=True)
    for cell in sheet[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    sheet.freeze_panes = freeze_panes
    sheet.auto_filter.ref = sheet.dimensions
    sheet.sheet_view.showGridLines = False
    sheet.row_dimensions[1].height = 32
    if tab_color:
        sheet.sheet_properties.tabColor = tab_color

    for column_index, header in enumerate(headers, start=1):
        values = [str(header)] + [str(row.get(header, "") or "") for row in rows[:200]]
        width = min(max(max(len(value) for value in values) + 2, 12), 45)
        sheet.column_dimensions[get_column_letter(column_index)].width = width

    for row in sheet.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(vertical="top", wrap_text=True)


def write_notes_sheet(
    workbook: Workbook,
    label: str,
    source_dir: Path,
    case_count: int,
    benchmark_count: int,
    enterprise_count: int,
) -> None:
    sheet = workbook.create_sheet("使用说明")
    notes = [
        ("分组", label),
        ("分组单位", "按 case_id 统计 hidden_benchmark_project_enterprises.csv 中的记录条数"),
        ("案例数", case_count),
        ("Benchmark 明细数", benchmark_count),
        ("关联企业数", enterprise_count),
        ("源数据目录", str(source_dir.resolve())),
        ("生成时间", datetime.now().isoformat(timespec="seconds")),
        ("推荐使用方式", "打开后直接使用第一个工作表“完整数据”；每一行代表一条项目—Benchmark企业关系，可按 case_id、企业角色、企业名称筛选。"),
        ("工作表说明", "完整数据=项目、Benchmark和企业画像合并后的逐条明细；案例汇总=每个case一行；项目完整字段=原项目表；Benchmark完整字段=原对照表；企业完整字段=相关企业表。"),
        ("重要说明", "一条 benchmark 表示一个项目—企业对照关系，不代表该案例只有一家候选企业。"),
    ]
    for key, value in notes:
        sheet.append([key, value])
    sheet.column_dimensions["A"].width = 22
    sheet.column_dimensions["B"].width = 100
    for cell in sheet["A"]:
        cell.font = Font(bold=True, color="1F4E78")
    for row in sheet.iter_rows():
        for cell in row:
            cell.alignment = Alignment(vertical="top", wrap_text=True)


def build_workbook(
    output_path: Path,
    label: str,
    source_dir: Path,
    projects: list[dict[str, str]],
    enterprises: list[dict[str, str]],
    benchmark: list[dict[str, str]],
    benchmark_by_case: dict[str, list[dict[str, str]]],
    counts: Counter[str],
    selected_case_ids: set[str],
) -> None:
    full_detail_rows = build_full_detail_rows(
        projects, enterprises, benchmark, counts, selected_case_ids
    )
    summary_rows = build_case_summary(projects, benchmark_by_case, selected_case_ids)
    project_rows = select_project_rows(projects, counts, selected_case_ids)
    benchmark_rows = select_benchmark_rows(benchmark, counts, selected_case_ids)
    enterprise_rows = select_enterprise_rows(enterprises, benchmark_rows)

    workbook = Workbook()
    workbook.remove(workbook.active)
    write_sheet(workbook, "完整数据", full_detail_rows, freeze_panes="M2", tab_color="00B050")
    write_sheet(workbook, "案例汇总", summary_rows, tab_color="5B9BD5")
    write_sheet(workbook, "项目完整字段", project_rows, tab_color="A5A5A5")
    write_sheet(workbook, "Benchmark完整字段", benchmark_rows, tab_color="FFC000")
    write_sheet(workbook, "企业完整字段", enterprise_rows, tab_color="7030A0")
    write_notes_sheet(
        workbook,
        label,
        source_dir,
        len(summary_rows),
        len(benchmark_rows),
        len(enterprise_rows),
    )
    workbook.active = 0

    output_path.parent.mkdir(parents=True, exist_ok=True)
    workbook.save(output_path)


def main() -> None:
    args = parse_args()
    projects = read_csv(args.source_dir / "simulation_input_projects.csv")
    enterprises = read_csv(args.source_dir / "simulation_input_enterprises.csv")
    benchmark = read_csv(args.source_dir / "hidden_benchmark_project_enterprises.csv")

    counts = Counter(row.get("case_id", "") for row in benchmark if row.get("case_id"))
    benchmark_by_case: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in benchmark:
        if row.get("case_id"):
            benchmark_by_case[row["case_id"]].append(row)

    all_case_ids = {row.get("case_id", "") for row in projects if row.get("case_id")}
    ge3_case_ids = {case_id for case_id in all_case_ids if counts[case_id] >= 3}
    lt3_case_ids = all_case_ids - ge3_case_ids

    outputs = [
        (
            args.output_dir / "benchmark案例_3条及以上_完整数据版.xlsx",
            "Benchmark 条数大于等于 3",
            ge3_case_ids,
        ),
        (
            args.output_dir / "benchmark案例_少于3条_完整数据版.xlsx",
            "Benchmark 条数少于 3",
            lt3_case_ids,
        ),
    ]
    for output_path, label, selected_case_ids in outputs:
        build_workbook(
            output_path,
            label,
            args.source_dir,
            projects,
            enterprises,
            benchmark,
            benchmark_by_case,
            counts,
            selected_case_ids,
        )
        print(output_path.resolve())


if __name__ == "__main__":
    main()
