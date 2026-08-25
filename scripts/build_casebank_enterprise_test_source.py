from __future__ import annotations

import csv
import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
CASEBANK = ROOT / "data" / "casebank_detail_最低相似度为100.xlsx"
ENTERPRISES = ROOT / "data" / "企业信息搜集_v6 2.xlsx"
OUT_DIR = ROOT / "data" / "test_sources" / "casebank_enterprise_matched"

NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
RNS = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"


def col_index(cell_ref: str) -> int:
    letters = "".join(ch for ch in cell_ref if ch.isalpha())
    index = 0
    for ch in letters:
        index = index * 26 + ord(ch.upper()) - 64
    return index - 1


def read_xlsx_first_sheet(path: Path) -> list[list[str]]:
    with zipfile.ZipFile(path) as zf:
        shared: list[str] = []
        if "xl/sharedStrings.xml" in zf.namelist():
            root = ET.fromstring(zf.read("xl/sharedStrings.xml"))
            for item in root.findall(NS + "si"):
                shared.append("".join(t.text or "" for t in item.iter(NS + "t")))

        workbook = ET.fromstring(zf.read("xl/workbook.xml"))
        rels = ET.fromstring(zf.read("xl/_rels/workbook.xml.rels"))
        relmap = {rel.attrib["Id"]: rel.attrib["Target"] for rel in rels}
        sheet = workbook.find(NS + "sheets")[0]
        rel_id = sheet.attrib[RNS + "id"]
        target = relmap[rel_id]
        sheet_path = target.lstrip("/") if target.startswith("/") else "xl/" + target
        worksheet = ET.fromstring(zf.read(sheet_path))

        rows: list[list[str]] = []
        for row in worksheet.findall(".//" + NS + "row"):
            values: list[str] = []
            for cell in row.findall(NS + "c"):
                ref = cell.attrib.get("r", "")
                index = col_index(ref)
                while len(values) <= index:
                    values.append("")
                value = cell.find(NS + "v")
                inline = cell.find(NS + "is")
                cell_type = cell.attrib.get("t")
                if cell_type == "s" and value is not None:
                    values[index] = shared[int(value.text or 0)]
                elif inline is not None:
                    values[index] = "".join(t.text or "" for t in inline.iter(NS + "t"))
                elif value is not None:
                    values[index] = value.text or ""
            rows.append(values)
        return rows


def rows_to_dicts(rows: list[list[str]]) -> list[dict[str, str]]:
    if not rows:
        return []
    headers = [header.strip() for header in rows[0]]
    result = []
    for values in rows[1:]:
        item = {header: values[index].strip() if index < len(values) else "" for index, header in enumerate(headers) if header}
        if any(item.values()):
            result.append(item)
    return result


def norm_name(value: str) -> str:
    value = value.lower()
    value = value.replace("（", "(").replace("）", ")")
    value = re.sub(r"\s+", "", value)
    value = re.sub(r"[·•．.、,，/\\-]", "", value)
    suffixes = [
        "有限公司",
        "股份有限公司",
        "有限责任公司",
        "澳門分公司",
        "澳门分公司",
        "澳門代表處",
        "澳门代表处",
        "分公司",
        "代表處",
        "代表处",
        "公司",
        "co.,ltd",
        "limited",
        "ltd",
    ]
    for suffix in suffixes:
        value = value.replace(suffix.lower(), "")
    return value


def role_to_standard(value: str) -> str:
    if any(token in value for token in ["承建", "施工", "建造"]):
        return "contractor"
    if any(token in value for token in ["设计", "設計"]):
        return "designer"
    if any(token in value for token in ["供应", "供應", "行車系統", "设备"]):
        return "supplier"
    if any(token in value for token in ["監察", "监察", "监理", "驗證", "验证", "質量", "质量", "安全", "環境", "环境", "工料", "项目管理", "項目管理"]):
        return "supervisor"
    return "contractor"


def write_csv(path: Path, rows: list[dict[str, str]], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def project_id(index: int, name: str) -> str:
    slug = re.sub(r"[^A-Za-z0-9]+", "_", norm_name(name)).strip("_")
    return f"CASE-{index:04d}" if not slug else f"CASE-{index:04d}"


def company_id(index: int) -> str:
    return f"COMP-{index:04d}"


def main() -> None:
    case_rows = rows_to_dicts(read_xlsx_first_sheet(CASEBANK))
    enterprise_rows = rows_to_dicts(read_xlsx_first_sheet(ENTERPRISES))

    projects: list[dict[str, str]] = []
    enterprises: list[dict[str, str]] = []
    benchmark: list[dict[str, str]] = []
    match_report: list[dict[str, str]] = []

    current_project: dict[str, str] = {}
    project_index = 0
    project_ids: dict[str, str] = {}
    enterprise_by_norm: dict[str, dict[str, str]] = {}
    enterprise_ids_by_norm: dict[str, str] = {}

    for index, row in enumerate(enterprise_rows, 1):
        name = row.get("企业名称", "")
        if not name:
            continue
        cid = company_id(index)
        key = norm_name(name)
        enterprise_by_norm.setdefault(key, row)
        enterprise_ids_by_norm.setdefault(key, cid)
        enterprises.append(
            {
                "company_id": cid,
                "company_name": name,
                "established_time": row.get("成立时间", ""),
                "registered_capital": row.get("注册资本", ""),
                "paid_in_capital": row.get("实缴资本", ""),
                "enterprise_type": row.get("企业类型", ""),
                "office_location": row.get("办公地点", ""),
                "office_location_detail": row.get("办公地点(详细)", ""),
                "business_scope": row.get("经营范围", ""),
                "staff_scale": row.get("员工规模", ""),
                "talent_structure": row.get("人才结构", ""),
                "culture_values": row.get("企业文化与价值观", ""),
                "certifications": row.get("是否具备ISO/质量/安全/环保认证", ""),
                "compliance": row.get("历史合规情况（是否有违法违规、处罚记录）", ""),
                "revenue": row.get("营收情况", ""),
                "profit": row.get("利润情况", ""),
                "partners_or_clients": row.get("主要客户与合作伙伴", ""),
                "past_project_experience": row.get("代表项目", ""),
                "innovation": row.get("创新能力（专利、研发投入、科研合作）", ""),
                "risk_signals": row.get("法律诉讼、仲裁、债务风险", ""),
                "media_reputation": row.get("合作方或媒体评价", ""),
                "esg": row.get("环境/社会责任表现（ESG）", ""),
                "legal_representative": row.get("法定代表人", ""),
                "unified_social_credit_code": row.get("统一社会信用代码", ""),
                "industry": row.get("所属行业", ""),
                "website": row.get("企业网址", ""),
                "insured_staff_count": row.get("参保人数", ""),
                "visibility": "agent_input;constraint_context",
                "usage_stage": "participation;consortium;bidding;evaluation",
                "data_status": "from_enterprise_table",
                "notes": "本表只包含企业画像信息；项目-企业真实对应关系另存为hidden_benchmark。",
            }
        )

    project_fields_from_casebank = [
        "编号",
        "项目名称",
        "项目类型",
        "是否MiC",
        "项目属地",
        "合作方向",
        "交付模式",
        "业主单位",
        "规模",
        "投资总额",
        "业主性质",
        "业主企业属地",
        "业主主体注册/登记属地",
        "业主主体穿透背景属地",
        "业主主体性质属性",
        "建筑面积/长度/体量",
        "招标方式",
        "评标标准",
        "底价",
    ]

    for row in case_rows:
        if row.get("项目名称"):
            current_project = {field: row.get(field, "") for field in project_fields_from_casebank}
        elif not current_project:
            continue

        project_name = current_project.get("项目名称", "")
        source_row_id = current_project.get("编号", "")
        project_key = f"{source_row_id}|{project_name}" if source_row_id else project_name
        if project_key not in project_ids:
            project_index += 1
            pid = project_id(project_index, project_name)
            project_ids[project_key] = pid
            projects.append(
                {
                    "case_id": pid,
                    "source_row_id": source_row_id,
                    "project_name": project_name,
                    "project_type": current_project.get("项目类型", ""),
                    "is_mic": current_project.get("是否MiC", ""),
                    "location": current_project.get("项目属地", ""),
                    "cooperation_direction": current_project.get("合作方向", ""),
                    "delivery_mode": current_project.get("交付模式", ""),
                    "owner_name": current_project.get("业主单位", ""),
                    "owner_type": current_project.get("业主性质", ""),
                    "owner_region": current_project.get("业主企业属地", ""),
                    "owner_registered_region": current_project.get("业主主体注册/登记属地", ""),
                    "owner_background_region": current_project.get("业主主体穿透背景属地", ""),
                    "owner_nature_attribute": current_project.get("业主主体性质属性", ""),
                    "scale": current_project.get("规模", "") or current_project.get("建筑面积/长度/体量", ""),
                    "investment_amount": current_project.get("投资总额", ""),
                    "procurement_method_hint": current_project.get("招标方式", ""),
                    "evaluation_criteria_hint": current_project.get("评标标准", ""),
                    "reserve_price_hint": current_project.get("底价", ""),
                    "visibility": "agent_input;constraint_context",
                    "usage_stage": "project_setup;owner_requirements;participation;bidding;evaluation",
                    "data_status": "from_casebank_detail",
                    "notes": "本表不包含合作企业、中标企业、合同金额等结果性质字段；这些字段另存为hidden_benchmark。",
                }
            )
        pid = project_ids.get(project_key, "")
        partner_name = row.get("合作企业", "")
        if not partner_name:
            continue

        matched_name_hint = row.get("匹配企业名", "")
        clean_partner_name = row.get("合作企业_清洗", "")
        candidate_names = [matched_name_hint, partner_name, clean_partner_name]
        matched = None
        for candidate_name in candidate_names:
            key = norm_name(candidate_name)
            if key and enterprise_by_norm.get(key):
                matched = enterprise_by_norm[key]
                break
        if not matched:
            for candidate_name in candidate_names:
                key = norm_name(candidate_name)
                for norm_key, enterprise in enterprise_by_norm.items():
                    if key and (key in norm_key or norm_key in key):
                        matched = enterprise
                        break
                if matched:
                    break

        source = matched or {}
        matched_enterprise_name = source.get("企业名称", "")
        enterprise_key = norm_name(matched_enterprise_name)
        matched_company_id = enterprise_ids_by_norm.get(enterprise_key, "")

        benchmark.append(
            {
                "case_id": pid,
                "project_name": project_name,
                "company_id": matched_company_id,
                "company_name": matched_enterprise_name or matched_name_hint or partner_name,
                "casebank_company_name": partner_name,
                "matched_enterprise_name": matched_enterprise_name,
                "company_role_original": row.get("合作企业类型", ""),
                "company_region": row.get("合作企业属地", ""),
                "contract_or_tender_name": row.get("对应合同（招标）", ""),
                "contract_amount": row.get("合同金额", ""),
                "contract_duration": row.get("合同工期", ""),
                "actual_duration": row.get("实际工期", ""),
                "actual_start": row.get("实际开工年月份", ""),
                "actual_finish": row.get("实际竣工年月份", ""),
                "procurement_method": row.get("招标方式", ""),
                "evaluation_criteria": row.get("评标标准", ""),
                "reserve_price": row.get("底价", ""),
                "visibility": "benchmark",
                "usage_stage": "validation;reporting",
                "data_status": "from_casebank_detail_result_fields",
                "notes": "此表为隐藏benchmark，不应进入仿真输入。",
            }
        )
        match_report.append(
            {
                "case_id": pid,
                "project_name": project_name,
                "casebank_company_name": partner_name,
                "casebank_clean_name": clean_partner_name,
                "casebank_matched_name": matched_name_hint,
                "enterprise_table_match": matched.get("企业名称", "") if matched else "",
                "match_status": "matched" if matched else "not_matched",
                "similarity": row.get("相似度", ""),
                "role": row.get("合作企业类型", ""),
            }
        )

    project_fields = [
        "case_id",
        "source_row_id",
        "project_name",
        "project_type",
        "is_mic",
        "location",
        "cooperation_direction",
        "delivery_mode",
        "owner_name",
        "owner_type",
        "owner_region",
        "owner_registered_region",
        "owner_background_region",
        "owner_nature_attribute",
        "scale",
        "investment_amount",
        "procurement_method_hint",
        "evaluation_criteria_hint",
        "reserve_price_hint",
        "visibility",
        "usage_stage",
        "data_status",
        "notes",
    ]
    enterprise_fields = [
        "company_id",
        "company_name",
        "established_time",
        "registered_capital",
        "paid_in_capital",
        "enterprise_type",
        "office_location",
        "office_location_detail",
        "business_scope",
        "staff_scale",
        "talent_structure",
        "culture_values",
        "certifications",
        "compliance",
        "revenue",
        "profit",
        "partners_or_clients",
        "past_project_experience",
        "innovation",
        "risk_signals",
        "media_reputation",
        "esg",
        "legal_representative",
        "unified_social_credit_code",
        "industry",
        "website",
        "insured_staff_count",
        "visibility",
        "usage_stage",
        "data_status",
        "notes",
    ]
    benchmark_fields = [
        "case_id",
        "project_name",
        "company_id",
        "company_name",
        "casebank_company_name",
        "matched_enterprise_name",
        "company_role_original",
        "company_region",
        "contract_or_tender_name",
        "contract_amount",
        "contract_duration",
        "actual_duration",
        "actual_start",
        "actual_finish",
        "procurement_method",
        "evaluation_criteria",
        "reserve_price",
        "visibility",
        "usage_stage",
        "data_status",
        "notes",
    ]
    report_fields = [
        "case_id",
        "project_name",
        "casebank_company_name",
        "casebank_clean_name",
        "casebank_matched_name",
        "enterprise_table_match",
        "match_status",
        "similarity",
        "role",
    ]

    write_csv(OUT_DIR / "simulation_input_projects.csv", projects, project_fields)
    write_csv(OUT_DIR / "simulation_input_enterprises.csv", enterprises, enterprise_fields)
    write_csv(OUT_DIR / "hidden_benchmark_project_enterprises.csv", benchmark, benchmark_fields)
    write_csv(OUT_DIR / "match_report.csv", match_report, report_fields)

    matched_count = sum(1 for row in match_report if row["match_status"] == "matched")
    print(f"Wrote test source to {OUT_DIR}")
    print("Documentation: docs/使用说明/完整案例与企业数据源说明.md")
    print(f"projects={len(projects)} enterprises={len(enterprises)} benchmark_links={len(benchmark)} matched={matched_count} unmatched={len(match_report)-matched_count}")


if __name__ == "__main__":
    main()
