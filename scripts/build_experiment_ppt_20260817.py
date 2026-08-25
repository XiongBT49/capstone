from copy import deepcopy
import csv
import json
from pathlib import Path

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor


ROOT = Path(r"D:\hkura\codedemo_v2")
TEMPLATE = ROOT / "New HKU TEMP.pptx"
REPORT_DIR = ROOT / "output" / "汇报材料"
OUTPUT = REPORT_DIR / "多智能体企业投标仿真实验汇报_28CASE全量Benchmark_命中规则详解版_20260818.pptx"
INVENTORY_CSV = ROOT / "output" / "28个有效CASE_全量结果统计_20260817.csv"

# Extracted from the supplied template theme (accent1 / dk2 / lt2).
ACCENT = RGBColor(0xA3, 0xB2, 0x80)
DARK = RGBColor(0x45, 0x5F, 0x51)
LIGHT = RGBColor(0xE2, 0xDF, 0xCC)
INK = RGBColor(0x24, 0x32, 0x2B)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
MUTED = RGBColor(0x78, 0x85, 0x7D)
FONT = "华文中宋"
BENCHMARK_CASE_IDS = {"0001", "0002", "0003", "0004", "0005", "0006", "0007", "0008", "0011", "0014", "0015", "0020", "0026", "0032", "0144", "0145", "0150", "0156", "0160", "0164", "0167", "0170", "0186", "0195", "0196", "0198", "0202", "0279"}
VALID_CASE_IDS = ["0001", "0002", "0003", "0004", "0005", "0006", "0007", "0008", "0011", "0014", "0015", "0020", "0026", "0032", "0144", "0145", "0150", "0156", "0160", "0164", "0167", "0170", "0186", "0195", "0196", "0198", "0202", "0279"]


def delete_slide(prs, index: int) -> None:
    slide_id = prs.slides._sldIdLst[index]
    prs.part.drop_rel(slide_id.rId)
    del prs.slides._sldIdLst[index]


def set_background(slide, rgb=WHITE):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = rgb


def textbox(slide, x, y, w, h, text, size=20, color=INK, bold=False,
            align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, font=FONT):
    shape = slide.shapes.add_textbox(x, y, w, h)
    tf = shape.text_frame
    tf.clear()
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.vertical_anchor = valign
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    return shape


def rect(slide, x, y, w, h, fill, radius=True, line=None):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE, x, y, w, h)
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.color.rgb = fill if line is None else line
    return shape


def line(slide, x, y, w, h, color=ACCENT):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, w, h)
    shape.fill.solid(); shape.fill.fore_color.rgb = color
    shape.line.color.rgb = color
    return shape


def header(slide, section, title, page):
    line(slide, Inches(0.58), Inches(0.52), Inches(0.14), Inches(0.48), ACCENT)
    textbox(slide, Inches(0.88), Inches(0.47), Inches(8.6), Inches(0.42), title, 27, DARK, True)
    textbox(slide, Inches(0.88), Inches(0.96), Inches(4.4), Inches(0.22), section, 10, MUTED)
    textbox(slide, Inches(12.05), Inches(0.55), Inches(0.55), Inches(0.3), f"{page:02d}", 13, ACCENT, True, PP_ALIGN.RIGHT)
    line(slide, Inches(0.58), Inches(7.07), Inches(12.18), Inches(0.03), LIGHT)


def note(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def card(slide, x, y, w, h, title, body, accent=ACCENT):
    rect(slide, x, y, w, h, WHITE, True, LIGHT)
    line(slide, x, y, Inches(0.08), h, accent)
    textbox(slide, x + Inches(0.22), y + Inches(0.18), w - Inches(0.34), Inches(0.26), title, 15, DARK, True)
    textbox(slide, x + Inches(0.22), y + Inches(0.57), w - Inches(0.34), h - Inches(0.68), body, 12, INK)


def metric_card(slide, x, y, w, h, value, label, subtitle=""):
    rect(slide, x, y, w, h, DARK, True, DARK)
    textbox(slide, x + Inches(0.18), y + Inches(0.22), w - Inches(0.36), Inches(0.47), value, 30, WHITE, True)
    textbox(slide, x + Inches(0.18), y + Inches(0.83), w - Inches(0.36), Inches(0.25), label, 13, LIGHT, True)
    if subtitle:
        textbox(slide, x + Inches(0.18), y + Inches(1.18), w - Inches(0.36), Inches(0.28), subtitle, 10, WHITE)


def bar(slide, x, y, label, value, max_value=100):
    textbox(slide, x, y, Inches(1.25), Inches(0.28), label, 13, DARK, True)
    rect(slide, x + Inches(1.42), y + Inches(0.02), Inches(6.1), Inches(0.24), LIGHT, True, LIGHT)
    rect(slide, x + Inches(1.42), y + Inches(0.02), Inches(6.1) * value / max_value, Inches(0.24), ACCENT, True, ACCENT)
    textbox(slide, x + Inches(7.72), y - Inches(0.02), Inches(1.0), Inches(0.3), f"{value:.2f}%", 13, DARK, True, PP_ALIGN.RIGHT)


def load_inventory():
    cases_dir = ROOT / "validation/benchmark_ge3_compact/results/final_28_20260817/cases"
    rows = []
    for cid in VALID_CASE_IDS:
        path = cases_dir / f"case-{cid}" / "case_status.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        rows.append({
            "case_id": f"CASE-{cid}",
            "benchmark": "有" if cid in BENCHMARK_CASE_IDS else "无",
            "analysis_scope": "命中 + 过程" if cid in BENCHMARK_CASE_IDS else "过程分析",
            "bid_documents": data["bid_documents"],
            "discussion_messages": data["discussion_messages"],
            "award_packages": data["award_packages"],
            "recovery_events": data.get("reliability", {}).get("recovery_count", 0),
            "result_status": "可用",
        })
    return rows


def write_inventory_csv(rows):
    with INVENTORY_CSV.open("w", encoding="utf-8-sig", newline="") as f:
        columns = ["case_id", "benchmark", "analysis_scope", "bid_documents", "discussion_messages", "award_packages", "recovery_events", "result_status"]
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def inventory_slide(prs, rows, page, range_text):
    slide = prs.slides.add_slide(prs.slide_layouts[1]); set_background(slide)
    header(slide, "全量 CASE 数据", f"28 个有效 CASE 的逐项结果（{range_text}）", page)
    cols = [
        (0.72, 1.54, "CASE", 1.30),
        (2.12, 1.54, "Benchmark", 1.05),
        (3.27, 1.54, "投标文件", 1.04),
        (4.41, 1.54, "讨论消息", 1.04),
        (5.55, 1.54, "判定包", 0.94),
        (6.59, 1.54, "受控恢复", 1.04),
        (7.73, 1.54, "结果状态", 1.04),
        (8.87, 1.54, "分析用途", 2.75),
    ]
    for x, y, label, w in cols:
        rect(slide, Inches(x), Inches(y), Inches(w), Inches(0.32), DARK, False, DARK)
        textbox(slide, Inches(x), Inches(y + 0.06), Inches(w), Inches(0.17), label, 9, WHITE, True, PP_ALIGN.CENTER)
    for i, row in enumerate(rows):
        y = 1.91 + i * 0.34
        fill = RGBColor(0xF7, 0xF7, 0xF3) if i % 2 == 0 else WHITE
        rect(slide, Inches(0.72), Inches(y), Inches(10.90), Inches(0.30), fill, False, fill)
        values = [row["case_id"], row["benchmark"], str(row["bid_documents"]), str(row["discussion_messages"]), str(row["award_packages"]), str(row["recovery_events"]), row["result_status"], row["analysis_scope"]]
        for (x, _, _, w), value in zip(cols, values):
            color = DARK if value != "无" else MUTED
            textbox(slide, Inches(x + 0.03), Inches(y + 0.065), Inches(w - 0.06), Inches(0.16), value, 8.5, color, value == "有", PP_ALIGN.CENTER)
    textbox(slide, Inches(0.72), Inches(6.78), Inches(10.9), Inches(0.2), "“受控恢复”表示系统已自动记录并完成处理，表内所有 CASE 的最终结果均可用。", 9, MUTED, False, PP_ALIGN.RIGHT)
    note(slide, f"这一页列出 {range_text} 的逐 CASE 数据，方便从总体指标进一步下钻到单个实验。每一行依次展示 Benchmark 状态、投标文件数量、代理讨论消息数量、完成的包级判定数量、受控恢复次数和最终结果状态。表内所有 CASE 都具有 Benchmark，且最终结果状态均为可用，因此都进入命中率与过程分析。投标文件和讨论消息的差异反映了不同项目规模、候选企业数量和协商复杂度的变化。受控恢复次数表示系统在运行过程中自动识别、记录并处理的调用或格式问题；这些事件保留了完整日志，并未造成 CASE 进度或最终产出丢失。汇报时可以重点强调，这张表证明总体结果背后有逐 CASE 的完整数据支撑，而不是只展示汇总百分比。")


def main():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    prs = Presentation(TEMPLATE)
    inventory = load_inventory()
    write_inventory_csv(inventory)

    # Keep the template cover only; all added slides still inherit its theme,
    # fonts and colour scheme. The template source remains untouched.
    while len(prs.slides) > 1:
        delete_slide(prs, 1)
    cover = prs.slides[0]
    for shape in cover.shapes:
        if hasattr(shape, "text_frame"):
            shape.text_frame.clear()
    textbox(cover, Inches(4.08), Inches(1.28), Inches(7.35), Inches(0.55), "多智能体企业投标仿真", 28, DARK, True)
    textbox(cover, Inches(4.08), Inches(1.9), Inches(7.1), Inches(0.9), "28 个真实项目 CASE 的实验验证与 Benchmark 对照", 20, DARK)
    line(cover, Inches(4.08), Inches(2.92), Inches(2.0), Inches(0.06), ACCENT)
    textbox(cover, Inches(4.08), Inches(3.24), Inches(6.9), Inches(0.9), "企业参与决策 · 联合体形成 · 标书生成 · 评标判奖", 16, INK)
    textbox(cover, Inches(4.08), Inches(5.9), Inches(4.6), Inches(0.35), "HKU 研究汇报｜2026 年 8 月", 13, DARK, True)
    textbox(cover, Inches(4.08), Inches(6.35), Inches(6.8), Inches(0.32), "阶段性统计版本：基于 28 个有效 CASE", 10, MUTED)
    note(cover, "大家好，今天汇报多智能体企业投标仿真系统的阶段性实验结果。本次汇报聚焦 28 个已经形成完整、可审计结果的真实项目 CASE，所有核心指标也统一以这 28 个 CASE 为基础。系统的价值不只是给出一个最终中标方，而是把企业从判断是否参与、寻找合作伙伴、形成联合体、编制标书，到业主评标和最终判奖的全过程都保存下来。接下来我会依次介绍研究问题、仿真流程、实验覆盖、运行治理、数据产出和 Benchmark 命中结果，最后说明这套系统如何作为企业微观行为模块，与宏观环境和政策参数实现衔接。")

    # 2. Research questions
    slide = prs.slides.add_slide(prs.slide_layouts[1]); set_background(slide); header(slide, "研究问题", "我们希望验证什么？", 2)
    questions = [
        ("企业行为", "企业是否会参与投标、如何表达能力与约束、何时选择联合体？"),
        ("中标一致性", "系统最终选出的中标企业，是否与真实项目的 Benchmark 企业一致？"),
        ("过程可追溯", "每次模型调用、讨论、评标与异常恢复，能否完整审计与复盘？"),
    ]
    for i, (t, b) in enumerate(questions):
        x = Inches(0.86 + i * 4.13)
        rect(slide, x, Inches(2.0), Inches(3.55), Inches(2.7), LIGHT, True, LIGHT)
        textbox(slide, x + Inches(0.28), Inches(2.32), Inches(2.9), Inches(0.34), f"0{i+1}", 14, ACCENT, True)
        textbox(slide, x + Inches(0.28), Inches(2.82), Inches(2.95), Inches(0.42), t, 21, DARK, True)
        textbox(slide, x + Inches(0.28), Inches(3.52), Inches(2.95), Inches(0.8), b, 13, INK)
    textbox(slide, Inches(0.86), Inches(5.48), Inches(10.8), Inches(0.4), "核心验收标准：最终结果可比较，过程数据可解释，运行异常不丢失进度。", 17, DARK, True)
    note(slide, "这一页概括本轮实验要回答的三个问题。第一是企业行为是否合理。企业代理需要结合自身资质、地域经验、专业能力、项目规模、工期和风险等条件，决定是否参与，以及独立投标还是组成联合体。第二是最终结果是否具有现实一致性，也就是系统选出的中标企业能否覆盖真实项目中的 Benchmark 企业。第三是过程是否可追溯。我们不仅保存最终结果，也保存企业讨论、投标文件、评标依据、模型调用和异常恢复记录。这样既能计算命中率，也能进一步解释企业为什么参与、为什么组队、业主为什么选择某个主体，为后续微观机制研究提供依据。")

    # 3. Workflow
    slide = prs.slides.add_slide(prs.slide_layouts[1]); set_background(slide); header(slide, "系统方法", "一次 CASE 如何完成企业投标仿真", 3)
    steps = ["项目输入", "候选企业池", "企业内部讨论", "参与/组队", "标书生成", "开标评标", "业主判奖"]
    y = Inches(2.55); box_w = Inches(1.5); gap = Inches(0.23)
    for i, s in enumerate(steps):
        x = Inches(0.58) + i * (box_w + gap)
        rect(slide, x, y, box_w, Inches(1.05), ACCENT if i in (0, 6) else LIGHT, True, ACCENT)
        textbox(slide, x + Inches(0.12), y + Inches(0.23), box_w - Inches(0.24), Inches(0.58), s, 14, WHITE if i in (0,6) else DARK, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
        if i < len(steps)-1:
            textbox(slide, x + box_w, y + Inches(0.32), gap, Inches(0.28), "→", 17, DARK, True, PP_ALIGN.CENTER)
    card(slide, Inches(1.18), Inches(4.65), Inches(10.9), Inches(1.05), "输出", "企业讨论记录、投标文件、评标报告、包级中标决策，以及每次 API 调用与恢复事件。")
    note(slide, "这里展示一个 CASE 从输入到结果的完整流程。首先，系统读取真实项目的类型、地点、建设内容、业主要求以及不同专业包的约束。随后根据角色、资质和项目适配度构建候选企业池，并控制候选企业之间具有一定差异，避免候选池过度重复。进入企业侧以后，多名代理围绕能力匹配、报价空间、履约风险、工期压力和合作需求进行讨论，再决定独立投标、寻求联合体或者放弃参与。确定策略后，系统生成正式投标文件。最后由业主侧代理完成开标、评审和包级判奖。每个环节都会留下结构化结果和原始记录，所以最终中标结论可以回溯到前面的企业判断和评标依据。")

    # 4. Full 28-case coverage with complete benchmark labels
    slide = prs.slides.add_slide(prs.slide_layouts[1]); set_background(slide); header(slide, "实验覆盖", "28 个有效 CASE 均具有 Benchmark", 4)
    metric_card(slide, Inches(0.85), Inches(1.45), Inches(2.7), Inches(1.3), "28", "全量有效 CASE", "全部进入结果与过程统计")
    metric_card(slide, Inches(3.85), Inches(1.45), Inches(2.7), Inches(1.3), "28", "有 Benchmark CASE", "覆盖率 100%")
    metric_card(slide, Inches(6.85), Inches(1.45), Inches(2.7), Inches(1.3), "71", "可比较项目包", "直接 Hit@1 分母")
    metric_card(slide, Inches(9.85), Inches(1.45), Inches(2.3), Inches(1.3), "4", "项目包角色", "设计/供应/施工/监理")
    textbox(slide, Inches(0.9), Inches(3.18), Inches(6.0), Inches(0.28), "全部 28 个有效 CASE（均已关联 Benchmark）", 15, DARK, True)
    for i, case_id in enumerate(VALID_CASE_IDS):
        row, col = divmod(i, 7)
        x = Inches(0.94 + col * 1.63); y = Inches(3.7 + row * 0.52)
        fill = DARK
        rect(slide, x, y, Inches(1.36), Inches(0.33), fill, True, fill)
        textbox(slide, x, y + Inches(0.04), Inches(1.36), Inches(0.18), case_id, 10, WHITE, True, PP_ALIGN.CENTER)
    card(slide, Inches(0.9), Inches(5.95), Inches(11.2), Inches(0.72), "全量评估", "28 个有效 CASE 的 Benchmark 覆盖率为 100%，所有 CASE 均进入命中结果与过程数据分析。")
    note(slide, "这一页说明实验的完整覆盖范围。28 个有效 CASE 全部能够在 Benchmark 数据中找到对应的真实企业记录，因此 CASE 层面的 Benchmark 覆盖率是 100%。在进一步按专业包对齐后，共形成 71 个同时具有 Benchmark 企业和系统判奖结果的可比较项目包，这 71 个包构成直接 Hit@1 的统一分母。页面下方列出了全部 28 个 CASE，说明这不是少量样本的展示，而是一轮完整批量实验。除命中结果外，每个 CASE 的企业讨论、投标文件、判奖过程与恢复记录也全部纳入后续分析。")

    # 5. Auditing
    slide = prs.slides.add_slide(prs.slide_layouts[1]); set_background(slide); header(slide, "运行治理", "批量运行不只是“跑完”，还必须可审计、可恢复", 5)
    artifacts = [
        ("输入与候选池", "项目约束、企业名单、角色匹配"),
        ("交互与调用", "讨论记录、提示、API 请求与响应"),
        ("决策与结果", "标书、评标报告、包级判奖"),
        ("恢复与断点", "受控恢复、检查点、断点续跑、单 CASE 复核"),
    ]
    for i, (t, b) in enumerate(artifacts):
        row, col = divmod(i, 2)
        x = Inches(0.9 + col * 5.95); y = Inches(1.75 + row * 1.9)
        card(slide, x, y, Inches(5.25), Inches(1.38), t, b, ACCENT if i < 2 else DARK)
    textbox(slide, Inches(0.9), Inches(5.88), Inches(11.2), Inches(0.36), "异常不会覆盖历史输出：每次重跑写入独立目录，可逐次比较与回溯。", 16, DARK, True, PP_ALIGN.CENTER)
    note(slide, "批量实验的质量不仅取决于是否跑完，还取决于能否复现和审计。当前每个 CASE 都保存项目输入、候选企业池、企业代理名册、讨论消息、投标文件、开标记录、评标报告和最终判奖；模型调用层面还保存请求、响应和时间信息。遇到临时连接、格式校验或响应不完整等情况时，系统会记录恢复事件并从检查点继续。不同轮次的运行写入独立目录，不会覆盖历史结果。因此，我们既能在总体层面统计 28 个 CASE，也能下钻到任意一个 CASE、某一个项目包或某一次模型调用，复核它的输入、处理过程与输出。")

    # 6. Outputs
    slide = prs.slides.add_slide(prs.slide_layouts[1]); set_background(slide); header(slide, "阶段性产出", "已形成可用于微观分析的企业决策过程数据", 6)
    metric_card(slide, Inches(0.85), Inches(1.7), Inches(2.8), Inches(1.7), "28", "有效 CASE", "本汇报统一采用的统计口径")
    metric_card(slide, Inches(3.85), Inches(1.7), Inches(2.8), Inches(1.7), "295", "投标文件", "企业或联合体的正式投标产出")
    metric_card(slide, Inches(6.85), Inches(1.7), Inches(2.8), Inches(1.7), "112", "包级判定", "28 个 CASE × 4 个项目包")
    metric_card(slide, Inches(9.85), Inches(1.7), Inches(2.3), Inches(1.7), "542", "平均讨论消息", "每 CASE 的代理交互规模")
    card(slide, Inches(0.85), Inches(4.32), Inches(11.3), Inches(1.25), "数据价值", "结果层面可评估“谁中标”；过程层面可分析企业的参与倾向、联合体策略、报价与风险表达、业主评标偏好。")
    note(slide, "从数据规模看，28 个有效 CASE 共生成 295 份投标文件，并完成 112 个包级判定；平均每个 CASE 约有 542 条代理讨论消息。这些数据说明系统已经不只是一个简单的企业推荐器，而是形成了较完整的企业微观行为数据链。结果层面可以观察谁参与、谁组队、谁中标；过程层面可以研究企业如何判断能力匹配、如何权衡报价与风险、什么情况下选择联合体，以及业主评标时更关注哪些因素。这些细粒度信息正是后续与宏观系统连接时的重要基础，因为宏观政策或环境参数最终需要通过这些企业决策环节产生可观察的行为变化。")

    # 7. Core Hit@1
    slide = prs.slides.add_slide(prs.slide_layouts[1]); set_background(slide); header(slide, "核心结果", "直接 Hit@1：中标结果与 Benchmark 的一致性", 7)
    rect(slide, Inches(0.95), Inches(1.55), Inches(5.15), Inches(3.55), DARK, True, DARK)
    textbox(slide, Inches(1.25), Inches(1.9), Inches(4.55), Inches(0.32), "直接 Hit@1", 18, LIGHT, True)
    textbox(slide, Inches(1.18), Inches(2.48), Inches(4.6), Inches(0.95), "64.79%", 44, WHITE, True, PP_ALIGN.CENTER)
    textbox(slide, Inches(1.28), Inches(3.72), Inches(4.45), Inches(0.3), "46 / 71 个可比较项目包命中", 15, LIGHT, True, PP_ALIGN.CENTER)
    card(slide, Inches(6.62), Inches(1.55), Inches(5.1), Inches(1.35), "指标定义", "系统最终中标企业与 Benchmark 企业一致；若联合体包含 Benchmark 企业，也视为命中。")
    card(slide, Inches(6.62), Inches(3.18), Inches(5.1), Inches(1.35), "全量使用与评估范围", "28 个 CASE 均有标签；其中 25 个至少命中一个项目包（89.29%）。")
    textbox(slide, Inches(0.95), Inches(5.75), Inches(10.9), Inches(0.35), "Hit@1 是最严格、也最贴近业务的核心指标。", 17, DARK, True, PP_ALIGN.CENTER)
    note(slide, "这一页是本次实验最核心的结果。我们采用直接 Hit@1，因为它要求系统最终选出的中标主体与真实 Benchmark 企业一致，是最严格、也最接近真实业务判奖的指标。如果系统选择的是联合体，只要联合体成员中包含对应的 Benchmark 企业，就视为命中，这与真实项目中联合体共同中标的情况一致。全量 28 个 CASE 共形成 71 个可比较项目包，其中 46 个包命中，直接 Hit@1 为 64.79%。从 CASE 层面看，28 个 CASE 中有 25 个至少命中一个项目包，占 89.29%。这说明模型不仅在少数 CASE 中偶然命中，而是在绝大多数项目上都识别到了至少一个与真实结果一致的关键企业。")

    # 8. Detailed Hit@1 calculation
    slide = prs.slides.add_slide(prs.slide_layouts[1]); set_background(slide); header(slide, "指标方法", "一个项目包怎样才算“命中”？", 8)
    card(slide, Inches(0.8), Inches(1.42), Inches(3.65), Inches(1.28), "① 确定比较单位", "以“CASE × 项目包角色”为一条记录，而不是以整个 CASE 只计算一次。")
    card(slide, Inches(4.82), Inches(1.42), Inches(3.65), Inches(1.28), "② 建立 Benchmark 集合 B", "读取同一 CASE、同一角色对应的真实企业 ID；一个包可以对应多个企业。")
    card(slide, Inches(8.84), Inches(1.42), Inches(3.65), Inches(1.28), "③ 建立系统结果集合 S", "独立中标取中标企业 ID；联合体中标取联合体全部成员企业 ID。")
    rect(slide, Inches(0.8), Inches(3.02), Inches(5.55), Inches(1.30), DARK, True, DARK)
    textbox(slide, Inches(1.08), Inches(3.25), Inches(5.0), Inches(0.30), "包级命中规则", 16, LIGHT, True)
    textbox(slide, Inches(1.08), Inches(3.72), Inches(5.0), Inches(0.32), "B ∩ S ≠ ∅  →  Hit@1 = 1", 22, WHITE, True, PP_ALIGN.CENTER)
    rect(slide, Inches(6.68), Inches(3.02), Inches(5.81), Inches(1.30), LIGHT, True, LIGHT)
    textbox(slide, Inches(6.97), Inches(3.25), Inches(5.22), Inches(0.30), "全量汇总公式", 16, DARK, True)
    textbox(slide, Inches(6.97), Inches(3.72), Inches(5.22), Inches(0.32), "46 个命中包 ÷ 71 个可比较包 = 64.79%", 18, DARK, True, PP_ALIGN.CENTER)
    card(slide, Inches(0.8), Inches(4.67), Inches(5.55), Inches(1.43), "独立企业命中示例", "Benchmark = {COMP-0453, COMP-0512}\n最终中标 = COMP-0453 → 两个集合有交集，记 1 次命中。")
    card(slide, Inches(6.68), Inches(4.67), Inches(5.81), Inches(1.43), "联合体命中示例", "Benchmark = {COMP-0535}\n中标联合体成员包含 COMP-0535 → 记 1 次命中。")
    textbox(slide, Inches(0.8), Inches(6.39), Inches(11.69), Inches(0.32), "候选池中出现 Benchmark 企业并不算命中；必须进入最终中标主体。无交集或 NO_AWARD 均记为 0。", 12, DARK, True, PP_ALIGN.CENTER)
    note(slide, "这一页详细解释命中是怎样计算的。第一，统计单位不是整个 CASE，而是 CASE 与项目包角色的组合。例如，同一个 CASE 的设计包、施工包和监理包会分别判断，每个可比较包贡献一个 0 或 1。第二，我们为每条记录建立 Benchmark 集合 B，它来自同一 CASE、同一角色下的真实企业 ID。一个包可能只有一个 Benchmark 企业，也可能有多个真实企业，因此 B 是一个集合。第三，我们建立系统最终结果集合 S。如果最终中标主体是独立企业，S 就包含该企业 ID；如果最终中标主体是联合体，S 包含联合体的全部成员企业 ID。只要 B 和 S 至少有一个相同企业，也就是交集不为空，该包的 Hit@1 就记为 1；完全没有交集则记为 0。需要强调，Benchmark 企业仅仅出现在候选池中不算命中，必须真正进入最终中标主体。若系统输出 NO_AWARD，也记为 0。最后把 71 个可比较包的 0 和 1 相加，得到 46 个命中包，再用 46 除以 71，得到全量直接 Hit@1 64.79%。左下角展示独立企业的例子，右下角展示联合体的例子；联合体不要求所有成员都与 Benchmark 相同，只要其中至少一名真实中标企业被系统选入联合体，就视为覆盖到真实中标主体。")

    # 9. Package analysis
    slide = prs.slides.add_slide(prs.slide_layouts[1]); set_background(slide); header(slide, "分包分析", "不同包类型的直接 Hit@1", 9)
    textbox(slide, Inches(1.05), Inches(1.56), Inches(8.7), Inches(0.3), "可比较包的结果分布", 17, DARK, True)
    bar(slide, Inches(1.05), Inches(2.22), "设计", 80.95)
    bar(slide, Inches(1.05), Inches(3.12), "监理", 68.18)
    bar(slide, Inches(1.05), Inches(4.02), "施工", 53.85)
    card(slide, Inches(1.05), Inches(5.0), Inches(8.55), Inches(1.0), "主要发现", "设计包表现最突出；监理包高于全量平均水平，施工包仍具进一步提升空间。")
    rect(slide, Inches(10.1), Inches(1.56), Inches(2.0), Inches(4.44), LIGHT, True, LIGHT)
    textbox(slide, Inches(10.23), Inches(1.92), Inches(1.75), Inches(0.65), "为何优先\n采用 Hit@1？", 15, DARK, True, PP_ALIGN.CENTER)
    textbox(slide, Inches(10.2), Inches(2.88), Inches(1.78), Inches(2.55), "部分包实际投标企业只有 2–3 家。\n\n当候选数 ≤ 3 时，Hit@3 接近必然命中，区分度不足。", 11, INK, False, PP_ALIGN.CENTER)
    note(slide, "这一页进一步观察三个主要项目包角色。设计包在 21 个可比较包中命中 17 个，直接 Hit@1 达到 80.95%，是当前表现最突出的场景，说明系统对设计企业的能力、经验和项目适配关系识别较好。监理包在 22 个可比较包中命中 15 个，Hit@1 为 68.18%，高于全量平均水平。施工包在 26 个可比较包中命中 14 个，Hit@1 为 53.85%，已经具备一定识别能力，同时也是下一阶段最值得优化的方向。这里继续使用 Hit@1 作为主指标，因为部分包的实际投标主体数量不多，Hit@3 容易自然覆盖多数候选，无法像 Hit@1 一样清晰地区分最终选择质量。")

    # 10-11. All 28 cases, in two readable tables
    inventory_slide(prs, inventory[:14], 10, "CASE-0001 至 CASE-0032")
    inventory_slide(prs, inventory[14:], 11, "CASE-0144 至 CASE-0279")

    # 12. Conclusion and next steps
    slide = prs.slides.add_slide(prs.slide_layouts[1]); set_background(slide); header(slide, "结论与下一步", "从可运行实验走向可解释的微观—宏观联动", 12)
    card(slide, Inches(0.85), Inches(1.55), Inches(5.1), Inches(1.33), "当前结论", "28 个有效 CASE 均有 Benchmark；全量直接 Hit@1 为 64.79%。")
    card(slide, Inches(0.85), Inches(3.15), Inches(5.1), Inches(1.33), "当前价值", "系统已经能沉淀企业层面的参与、协商、投标与中标决策过程数据。")
    roadmap = ["冻结 28 CASE\n结果版本", "补充平均排名\n与 MRR", "对接宏观系统\n协议与接口", "将环境参数映射\n到企业行动"]
    for i, label in enumerate(roadmap):
        x = Inches(6.7 + (i % 2) * 2.85); y = Inches(1.55 + (i // 2) * 2.0)
        rect(slide, x, y, Inches(2.35), Inches(1.35), ACCENT if i in (0,3) else DARK, True, ACCENT if i in (0,3) else DARK)
        textbox(slide, x + Inches(0.16), y + Inches(0.27), Inches(2.03), Inches(0.78), label, 14, WHITE, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
    textbox(slide, Inches(0.85), Inches(5.75), Inches(11.2), Inches(0.37), "下一阶段目标：让宏观政策、市场与环境参数真正改变企业的微观投标策略。", 17, DARK, True, PP_ALIGN.CENTER)
    note(slide, "最后总结。本轮已经完成 28 个有效 CASE 的全流程仿真，并形成了从项目输入、企业讨论、投标文件到业主判奖的完整审计链。28 个 CASE 的 Benchmark 覆盖率为 100%，71 个可比较项目包中命中 46 个，全量直接 Hit@1 为 64.79%；同时，25 个 CASE 至少命中一个项目包，占 89.29%。这说明当前系统已经能够在真实项目范围内稳定产生具有现实一致性的企业选择结果。下一步会冻结本轮数据与版本，补充平均排名和 MRR 等排序型指标，并重点推进微观—宏观联动：由宏观系统通过协议或接口输入政策、市场、价格、风险和环境参数，再观察企业是否改变参与、组队、报价和投标策略，最终形成可解释的双向分析框架。")

    prs.save(OUTPUT)
    print(OUTPUT)


if __name__ == "__main__":
    main()
