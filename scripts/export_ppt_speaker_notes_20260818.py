from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from pptx import Presentation


ROOT = Path(r"D:\hkura\codedemo_v2")
REPORT_DIR = ROOT / "output" / "汇报材料"
PPT_PATH = REPORT_DIR / "多智能体企业投标仿真实验汇报_28CASE全量Benchmark_命中规则详解版_20260818.pptx"
OUTPUT_PATH = REPORT_DIR / "28CASE实验汇报_逐页详细讲稿_20260818.docx"

SLIDE_TITLES = [
    "多智能体企业投标仿真",
    "我们希望验证什么？",
    "一次 CASE 如何完成企业投标仿真",
    "28 个有效 CASE 均具有 Benchmark",
    "批量运行不只是“跑完”，还必须可审计、可恢复",
    "已形成可用于微观分析的企业决策过程数据",
    "直接 Hit@1：中标结果与 Benchmark 的一致性",
    "一个项目包怎样才算“命中”？",
    "不同包类型的直接 Hit@1",
    "28 个有效 CASE 的逐项结果（CASE-0001 至 CASE-0032）",
    "28 个有效 CASE 的逐项结果（CASE-0144 至 CASE-0279）",
    "从可运行实验走向可解释的微观—宏观联动",
]


def set_east_asia_font(run, name: str) -> None:
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)


def set_cell_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shading = OxmlElement("w:shd")
    shading.set(qn("w:fill"), fill)
    tc_pr.append(shading)


def add_page_number(paragraph) -> None:
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run()
    fld_char_1 = OxmlElement("w:fldChar")
    fld_char_1.set(qn("w:fldCharType"), "begin")
    instr_text = OxmlElement("w:instrText")
    instr_text.set(qn("xml:space"), "preserve")
    instr_text.text = " PAGE "
    fld_char_2 = OxmlElement("w:fldChar")
    fld_char_2.set(qn("w:fldCharType"), "end")
    run._r.append(fld_char_1)
    run._r.append(instr_text)
    run._r.append(fld_char_2)


def configure_styles(doc: Document) -> None:
    normal = doc.styles["Normal"]
    normal.font.name = "华文中宋"
    normal.font.size = Pt(12)
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "华文中宋")
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_after = Pt(8)

    for style_name, size, color in [
        ("Title", 22, "455F51"),
        ("Heading 1", 16, "455F51"),
        ("Heading 2", 13, "455F51"),
    ]:
        style = doc.styles[style_name]
        style.font.name = "华文中宋"
        style.font.size = Pt(size)
        style.font.color.rgb = RGBColor.from_string(color)
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "华文中宋")


def main() -> None:
    prs = Presentation(PPT_PATH)
    if len(prs.slides) != len(SLIDE_TITLES):
        raise ValueError(f"Expected {len(SLIDE_TITLES)} slides, found {len(prs.slides)}")

    doc = Document()
    section = doc.sections[0]
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.3)
    section.right_margin = Cm(2.3)
    add_page_number(section.footer.paragraphs[0])
    configure_styles(doc)

    title = doc.add_paragraph(style="Title")
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("多智能体企业投标仿真实验汇报\n逐页详细讲稿")
    set_east_asia_font(run, "华文中宋")

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = subtitle.add_run("28 个有效 CASE｜全量 Benchmark｜2026 年 8 月 18 日")
    set_east_asia_font(run, "华文中宋")
    run.font.size = Pt(13)
    run.font.color.rgb = RGBColor.from_string("78857D")

    table = doc.add_table(rows=3, cols=2)
    table.style = "Table Grid"
    summary = [
        ("评估范围", "28 个有效 CASE，Benchmark 覆盖率 100%"),
        ("核心结果", "46 / 71 个可比较项目包命中，直接 Hit@1 = 64.79%"),
        ("CASE 层结果", "25 / 28 个 CASE 至少命中一个项目包，占 89.29%"),
    ]
    for row, (label, value) in zip(table.rows, summary):
        row.cells[0].text = label
        row.cells[1].text = value
        set_cell_shading(row.cells[0], "E2DFCC")
        for cell in row.cells:
            for paragraph in cell.paragraphs:
                for cell_run in paragraph.runs:
                    set_east_asia_font(cell_run, "华文中宋")

    guide = doc.add_paragraph()
    guide.add_run("使用说明：").bold = True
    guide.add_run("以下内容按照 PPT 页码排列，每页均给出对应标题和完整讲稿，可直接照读，也可根据汇报时间适当压缩。")

    doc.add_page_break()

    for index, (slide, slide_title) in enumerate(zip(prs.slides, SLIDE_TITLES), start=1):
        heading = doc.add_heading(f"第 {index} 页｜{slide_title}", level=1)
        heading.paragraph_format.space_after = Pt(12)

        label = doc.add_paragraph()
        label_run = label.add_run("讲稿")
        label_run.bold = True
        label_run.font.color.rgb = RGBColor.from_string("A3B280")
        set_east_asia_font(label_run, "华文中宋")

        notes = slide.notes_slide.notes_text_frame.text.strip()
        if not notes:
            notes = "本页暂无讲稿。"
        body = doc.add_paragraph(notes)
        body.paragraph_format.first_line_indent = Cm(0.74)
        body.paragraph_format.line_spacing = 1.5
        body.paragraph_format.space_after = Pt(8)

        if index < len(prs.slides):
            doc.add_page_break()

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUTPUT_PATH)
    print(OUTPUT_PATH)


if __name__ == "__main__":
    main()
