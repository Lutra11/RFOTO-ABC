#!/usr/bin/env python3
"""Append enhanced diagnostic experiment write-ups to RFOTO-ABC Word documents."""

from __future__ import annotations

import shutil
import sys
import time
from pathlib import Path

import pandas as pd
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt


ROOT = Path(__file__).resolve().parents[1]
THESIS = ROOT / "thesis"
RESULTS = ROOT / "process" / "results"
TABLES = ROOT / "process" / "tables"
FIGS = ROOT / "process" / "figures" / "png"


DOCS = {
    "chapter3": THESIS / "第3章_方法论_RFOTO-ABC.docx",
    "chapter4": THESIS / "第4章_实验结果与分析.docx",
    "main44": THESIS / "RFOTO-AB_实验结果分析4.1-4.4_Telecommunication_Systems_中文版.docx",
    "supp": THESIS / "RFOTO-AB_补充材料_Telecommunication_Systems_中文版.docx",
}


def set_run_font(run, size: float = 10.5, bold: bool | None = None, italic: bool | None = None) -> None:
    run.font.name = "Times New Roman"
    run._element.rPr.rFonts.set(qn("w:ascii"), "Times New Roman")
    run._element.rPr.rFonts.set(qn("w:hAnsi"), "Times New Roman")
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic


def set_cell_text(cell, text: str, size: float = 8.0, bold: bool = False) -> None:
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if bold else WD_ALIGN_PARAGRAPH.LEFT
    r = p.add_run(str(text))
    set_run_font(r, size=size, bold=bold)


def shade_cell(cell, fill: str = "D9EAF7") -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_margins(cell, top=60, start=60, bottom=60, end=60):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for m, v in [("top", top), ("start", start), ("bottom", bottom), ("end", end)]:
        node = tc_mar.find(qn(f"w:{m}"))
        if node is None:
            node = OxmlElement(f"w:{m}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(v))
        node.set(qn("w:type"), "dxa")


def add_heading(doc: Document, text: str, level: int = 1):
    p = doc.add_heading(level=level)
    r = p.add_run(text)
    set_run_font(r, size=14 if level == 1 else 12, bold=True)
    return p


def add_body(doc: Document, text: str, size: float = 10.5, first_line: bool = True):
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0.74) if first_line else None
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.space_after = Pt(3)
    r = p.add_run(text)
    set_run_font(r, size=size)
    return p


def add_note(doc: Document, text: str):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.3)
    p.paragraph_format.right_indent = Cm(0.3)
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(3)
    r = p.add_run(text)
    set_run_font(r, size=9.0, italic=True)
    return p


def add_caption(doc: Document, text: str):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.style = "Caption" if "Caption" in [s.name for s in doc.styles] else doc.styles["Normal"]
    r = p.add_run(text)
    set_run_font(r, size=9.0)
    return p


def add_picture(doc: Document, figure_name: str, caption: str, width_inches: float = 5.85):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(FIGS / figure_name), width=Inches(width_inches))
    add_caption(doc, caption)


def read_table(name: str) -> pd.DataFrame:
    return pd.read_csv(TABLES / name, encoding="utf-8-sig")


def add_table_df(doc: Document, df: pd.DataFrame, caption: str, font_size: float = 7.2, max_rows: int | None = None):
    if max_rows is not None:
        df = df.head(max_rows)
    add_caption(doc, caption)
    table = doc.add_table(rows=1, cols=len(df.columns))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    table.autofit = True
    header = table.rows[0].cells
    for i, col in enumerate(df.columns):
        set_cell_text(header[i], col, size=font_size, bold=True)
        shade_cell(header[i])
        set_cell_margins(header[i])
    for _, row in df.iterrows():
        cells = table.add_row().cells
        for i, col in enumerate(df.columns):
            set_cell_text(cells[i], row[col], size=font_size, bold=False)
            set_cell_margins(cells[i])
    doc.add_paragraph()
    return table


def compact_failure_table() -> pd.DataFrame:
    df = pd.read_csv(RESULTS / "exp419_s2s4_failure_diagnosis.csv")
    rows = []
    for _, r in df.iterrows():
        rows.append(
            {
                "场景": r["scenario"],
                "最佳竞争算法": r["best_competitor"],
                "RFOTO目标值": f"{r['rfoto_objective']:.4f}",
                "竞争算法目标值": f"{r['best_competitor_objective']:.4f}",
                "目标差异": f"{r['objective_gap_pct_positive_means_rfoto_worse']:+.2f}%",
                "时延差异": f"{r['delay_gap_pct']:+.2f}%",
                "能耗差异": f"{r['energy_gap_pct']:+.2f}%",
                "违约率差异": f"{r['violation_gap_percentage_points']:+.2f} pp",
            }
        )
    return pd.DataFrame(rows)


def compact_ablation_table() -> pd.DataFrame:
    df = pd.read_csv(RESULTS / "exp420_ablation_anomaly_diagnosis.csv")
    full = df[df["algorithm"] == "RFOTO-ABC"].iloc[0]
    d = df[df["algorithm"] == "RFOTO-ABC-D"].iloc[0]
    return pd.DataFrame(
        [
            {
                "指标": "综合目标",
                "完整算法": f"{full['objective_mean']:.4f}",
                "RFOTO-ABC-D": f"{d['objective_mean']:.4f}",
                "差异": f"{d['objective_gap_pct_vs_full_positive_means_worse']:+.2f}%",
                "解释": "uniform decoder 降低资源键自由度，当前S4权重下反而压低目标值",
            },
            {
                "指标": "SLA违约率",
                "完整算法": f"{100*full['violation_rate']:.2f}%",
                "RFOTO-ABC-D": f"{100*d['violation_rate']:.2f}%",
                "差异": f"{100*(d['violation_rate']-full['violation_rate']):+.2f} pp",
                "解释": "均分资源减少部分任务资源极化，但并不表示完整解码器无效",
            },
            {
                "指标": "Jain公平性",
                "完整算法": f"{full['jain']:.4f}",
                "RFOTO-ABC-D": f"{d['jain']:.4f}",
                "差异": f"{d['jain']-full['jain']:+.4f}",
                "解释": "模块贡献具有场景依赖性，不宜写成单调正贡献",
            },
        ]
    )


def compact_dynamic_table() -> pd.DataFrame:
    df = pd.read_csv(RESULTS / "exp421_dynamic_budget_diagnosis.csv")
    summary = (
        df.groupby(["perturbation", "budget", "algorithm"], as_index=False)
        .agg(objective=("objective", "mean"), violation=("violation_rate", "mean"), runtime=("runtime_s", "mean"))
    )
    pivot = summary.pivot_table(index=["perturbation", "budget"], columns="algorithm", values="objective")
    rows = []
    for (pert, budget), r in pivot.iterrows():
        cold = r["Cold-RFOTO"]
        warm = r["Warm-RFOTO"]
        rows.append(
            {
                "扰动": "温和" if pert == "mild" else "突发",
                "预算": int(budget),
                "Cold目标值": f"{cold:.4f}",
                "Warm目标值": f"{warm:.4f}",
                "Warm相对Cold": f"{100*(warm-cold)/cold:+.2f}%",
                "建议写法": "可写轻微收益" if warm < cold else "作为局限表述",
            }
        )
    return pd.DataFrame(rows)


def compact_mapping_table() -> pd.DataFrame:
    df = pd.read_csv(RESULTS / "exp422_workload_mapping_validation.csv")
    rows = []
    for _, r in df.iterrows():
        source = "—" if pd.isna(r["source_p50"]) else f"{r['source_p10']:.2f}/{r['source_p50']:.2f}/{r['source_p90']:.2f}"
        generated = f"{r['generated_p10']:.2f}/{r['generated_p50']:.2f}/{r['generated_p90']:.2f}"
        rows.append(
            {
                "对象": r["evidence_item"],
                "映射状态": r["mapping_status"],
                "源P10/P50/P90": source,
                "生成P10/P50/P90": generated,
                "单位": r["unit"],
            }
        )
    return pd.DataFrame(rows)


def add_chapter3_update(doc: Document):
    doc.add_page_break()
    add_heading(doc, "3.3 补充诊断实验设计与证据边界", 1)
    add_body(
        doc,
        "为回应主对比、消融实验和动态实验中出现的非单调现象，本文在原有4.7—4.18实验体系之后增加四类诊断性实验。"
        "这些实验不把负结果隐藏为噪声，而是把它们作为限定算法适用条件的证据：当简单确定性卸载策略在S2、S4中优于RFOTO-ABC时，"
        "需要进一步拆分目标函数分量；当RFOTO-ABC-D在消融中取得更低目标值时，需要解释该变体实际代表的是uniform资源分配，而不是完全移除可行性约束；"
        "当Warm-RFOTO没有稳定优于Cold-RFOTO时，需要用评价预算和扰动强度说明热启动的边界；最后，需要明确Alibaba轨迹与无线信道仿真的映射关系。"
    )
    design = pd.DataFrame(
        [
            ["S2/S4边界诊断", "RFOTO-ABC在S2、S4不是第一", "分解目标差异、时延/能耗/违约率、卸载率和场景压力指标", "判定失败是否来自特定边界条件"],
            ["消融异常解释", "RFOTO-ABC-D目标值更低", "比较weighted components与任务级带宽/CPU份额CV", "避免把所有模块写成单调正贡献"],
            ["动态warm-start诊断", "Warm-RFOTO未稳定优于Cold-RFOTO", "设置温和/突发扰动与40/110/220评价预算", "界定热启动只提供轻量初始化收益"],
            ["Alibaba映射验证", "真实负载是否只是随机仿真", "比较Alibaba派生计算需求、机器利用率映射与场景任务规模", "区分真实轨迹驱动项和条件合成项"],
        ],
        columns=["诊断实验", "触发问题", "检验方式", "论文写作作用"],
    )
    add_table_df(doc, design, "表3-2  补充诊断实验的设计逻辑", font_size=7.6)
    add_picture(
        doc,
        "Fig4-16_Alibaba_Workload_Mapping.png",
        "图3-2  Alibaba负载轨迹到合成任务与服务器状态的映射验证（图中文字为英文，便于后续论文排版）",
        width_inches=5.9,
    )
    add_note(
        doc,
        "写作边界：Alibaba Cluster Trace v2018在本文中提供计算需求和机器利用率异构性；输入数据量、截止期、任务优先级、可靠性阈值和无线信道仍由场景构造器条件生成。"
        "因此应表述为“真实计算轨迹辅助的通信—计算联合仿真”，而不是端到端真实MEC测量。"
    )


def add_chapter4_update(doc: Document):
    doc.add_page_break()
    add_heading(doc, "4.20 补充诊断实验与边界解释", 1)
    add_body(
        doc,
        "前述实验表明RFOTO-ABC在多数主场景中具有竞争力，但S2、S4主对比、RFOTO-ABC-D消融结果以及动态热启动实验中存在需要正面解释的现象。"
        "本节补充四组诊断实验，将这些现象从“反例”转化为算法边界条件和有效性威胁的证据。"
    )

    add_heading(doc, "4.20.1 S2与S4失败场景诊断", 2)
    add_body(
        doc,
        "S2和S4中，RFOTO-ABC分别比Offload-then-Allocate高6.86%和3.63%。进一步拆分后可见，主要差距来自能耗和平均时延："
        "S2中RFOTO-ABC的平均时延和能耗分别高14.95%和15.03%，S4中分别高9.34%和11.71%。"
        "这说明在当前权重下，Offload-then-Allocate通过更高卸载率和uniform资源分配获得了更低的短期代价；而RFOTO-ABC的可靠性/公平性引导在这些边界场景中没有转化为目标优势。"
    )
    add_table_df(doc, compact_failure_table(), "表4-15  S2/S4失败场景诊断摘要", font_size=7.2)
    add_picture(doc, "Fig4-13_S2_S4_Boundary_Diagnosis.png", "图4-15  S2/S4边界场景下的目标值与分量差异", width_inches=5.9)

    doc.add_page_break()
    add_heading(doc, "4.20.2 消融异常解释", 2)
    add_body(
        doc,
        "RFOTO-ABC-D在原消融表中目标值低于完整算法。代码级含义表明，D变体并非完全取消约束，而是将连续资源解码退化为uniform allocation。"
        "补充诊断显示，uniform decoder在S4当前权重下将目标值从0.2771降至0.2523，同时把SLA违约率从11.90%降至9.55%。"
        "因此，本文不应写成“每个模块均单调有效”，而应写成：连续资源键解码提升了表达能力，但在特定权重与负载边界下可能引入资源份额偏斜，需要通过温度参数或公平正则进一步约束。"
    )
    add_table_df(doc, compact_ablation_table(), "表4-16  RFOTO-ABC-D消融异常的诊断解释", font_size=7.1)
    add_picture(doc, "Fig4-14_Ablation_Anomaly_Diagnosis.png", "图4-16  完整算法与uniform decoder的目标分解和资源份额偏斜", width_inches=5.9)

    doc.add_page_break()
    add_heading(doc, "4.20.3 动态warm-start追加诊断", 2)
    add_body(
        doc,
        "在温和扰动下，Warm-RFOTO相对Cold-RFOTO在40、110、220评价预算下的目标差异分别为-0.01%、-0.46%和+0.34%；"
        "在突发扰动下分别为-0.18%、-0.25%和+0.02%。这些差异很小，说明热启动主要是低/中预算下的轻量初始化机制，而不是稳定改变最终解质量的核心机制。"
        "因此动态实验宜作为“可保持相近质量并略降搜索负担”的辅助证据，而不宜作为本文最强主张。"
    )
    add_table_df(doc, compact_dynamic_table(), "表4-17  不同评价预算和扰动强度下的warm-start诊断", font_size=7.3)
    add_picture(doc, "Fig4-15_Dynamic_Budget_Diagnosis.png", "图4-17  Cold-RFOTO与Warm-RFOTO的预算敏感性比较", width_inches=5.9)

    doc.add_page_break()
    add_heading(doc, "4.20.4 Alibaba负载映射验证", 2)
    add_body(
        doc,
        "Alibaba映射验证显示，源计算需求的P10/P50/P90为0.52/1.45/3.61 Gcycles，生成任务为0.52/1.45/3.58 Gcycles，说明CPU需求确实继承自Alibaba派生池。"
        "机器CPU利用率进一步映射为服务器排队时延，用于构造边缘节点背景负载异构性。与此同时，输入数据量和截止时间为条件合成变量，任务数量和动态到达强度为场景控制变量；"
        "这一边界需要在方法论和有效性威胁中明确说明。"
    )
    add_table_df(doc, compact_mapping_table(), "表4-18  Alibaba负载映射验证摘要", font_size=7.0)
    add_picture(doc, "Fig4-16_Alibaba_Workload_Mapping.png", "图4-18  Alibaba计算负载与合成任务映射验证", width_inches=5.9)


def add_main44_update(doc: Document):
    doc.add_page_break()
    add_heading(doc, "4.5 诊断性补充分析：边界条件与负结果解释", 1)
    add_body(
        doc,
        "按照Telecommunication Systems论文写作口径，主文不应只呈现RFOTO-ABC占优的场景，还需要解释算法未取得第一的条件。"
        "补充诊断表明，S2、S4中的劣势主要由能耗和时延分量造成，而不是可靠性彻底失效；RFOTO-ABC-D的异常优势则来自uniform decoder对资源份额偏斜的抑制。"
        "因此，建议正文将RFOTO-ABC定位为面向可靠性、SLA违约和公平性联合权衡的启发式方法，而不是所有负载/信道条件下的绝对最优卸载器。"
    )
    add_table_df(doc, compact_failure_table(), "表4-5  S2/S4边界场景诊断摘要", font_size=7.2)
    add_picture(doc, "Fig4-13_S2_S4_Boundary_Diagnosis.png", "图4-5  S2/S4边界场景诊断（图中文字为英文）", width_inches=5.9)
    add_table_df(doc, compact_ablation_table(), "表4-6  消融异常的解释性诊断", font_size=7.1)
    add_picture(doc, "Fig4-14_Ablation_Anomaly_Diagnosis.png", "图4-6  消融异常诊断（图中文字为英文）", width_inches=5.9)
    add_note(
        doc,
        "可放入正文的建议表述：这些结果不支持“每个模块都具有单调正贡献”的表述。更稳妥的写法是：补充诊断识别了表达能力更强的资源解码器需要正则化或简化的条件。"
    )


def add_supp_update(doc: Document):
    doc.add_page_break()
    add_heading(doc, "S6 增强诊断实验", 1)
    add_body(
        doc,
        "本节给出四组正文之外的诊断性补充材料。其目的不是扩大主结论，而是限定RFOTO-ABC在不同负载、信道和动态扰动条件下的适用边界。"
    )
    add_heading(doc, "S6.1 S2/S4失败场景诊断", 2)
    add_body(
        doc,
        "S2与S4的补充诊断表明，Offload-then-Allocate在这两个场景中以更高卸载率和uniform资源分配降低了短期能耗/时延代价。"
        "RFOTO-ABC仍保持较高可靠性，但综合目标受能耗权重和SLA违约项影响，未能取得第一。"
    )
    add_table_df(doc, read_table("表4-14_S2S4失败场景诊断.csv"), "表S6-1  S2/S4失败场景详细诊断", font_size=6.8)
    add_picture(doc, "Fig4-13_S2_S4_Boundary_Diagnosis.png", "图S6-1  S2/S4边界场景诊断", width_inches=5.9)

    doc.add_page_break()
    add_heading(doc, "S6.2 消融异常解释实验", 2)
    add_body(
        doc,
        "RFOTO-ABC-D的实验含义是将连续资源分配退化为uniform allocation。补充图表说明，该退化变体在S4中降低了资源份额偏斜，并在当前目标权重下减少违约项和能耗项；"
        "这构成了对“所有模块均正贡献”叙述的反证。因此正文中应把完整RFOTO-ABC表述为更具表达能力但需要参数控制的搜索框架。"
    )
    add_table_df(doc, read_table("表4-15_消融异常解释.csv"), "表S6-2  消融异常解释表", font_size=6.9)
    add_picture(doc, "Fig4-14_Ablation_Anomaly_Diagnosis.png", "图S6-2  消融异常的目标分解与资源份额偏斜", width_inches=5.9)

    doc.add_page_break()
    add_heading(doc, "S6.3 动态warm-start预算与扰动诊断", 2)
    add_body(
        doc,
        "追加实验设置温和扰动和突发扰动，并测试40、110和220个函数评价预算。结果显示，Warm-RFOTO相对Cold-RFOTO的目标差异均小于0.5%，"
        "只有在低/中预算条件下呈现轻微收益。该结果支持把warm-start作为滚动优化的初始化技巧，而不是本文主要性能来源。"
    )
    add_table_df(doc, read_table("表4-16_动态热启动预算诊断.csv"), "表S6-3  warm-start预算/扰动诊断", font_size=7.1)
    add_picture(doc, "Fig4-15_Dynamic_Budget_Diagnosis.png", "图S6-3  动态warm-start预算敏感性", width_inches=5.9)

    doc.add_page_break()
    add_heading(doc, "S6.4 Alibaba负载映射验证", 2)
    add_body(
        doc,
        "Alibaba映射验证区分了真实轨迹驱动变量和条件合成变量。计算需求直接来自batch_task派生池；服务器排队时延由machine_usage中的CPU利用率映射；"
        "输入数据量、截止时间和可靠性阈值则由场景构造器条件生成。该补充材料可以回应“是否纯随机仿真”的疑问，同时保留必要的外部有效性边界。"
    )
    add_table_df(doc, read_table("表4-17_Alibaba负载映射验证.csv"), "表S6-4  Alibaba负载映射验证", font_size=6.5)
    doc.add_page_break()
    add_picture(doc, "Fig4-16_Alibaba_Workload_Mapping.png", "图S6-4  Alibaba负载映射验证", width_inches=4.9)


def backup_outputs() -> None:
    backup_root = THESIS / "backups" / time.strftime("%Y%m%d_%H%M%S_diagnostic_update")
    backup_root.mkdir(parents=True, exist_ok=True)
    for path in DOCS.values():
        if path.exists():
            shutil.copy2(path, backup_root / path.name)
    print(f"backed up current docx files to {backup_root}", flush=True)


def update_document(path: Path, updater, key: str) -> None:
    if not path.exists():
        raise FileNotFoundError(path)
    doc = Document(str(path))
    updater(doc)
    doc.save(str(path))
    print(f"updated {key}: {path}", flush=True)


def main() -> None:
    for key, path in DOCS.items():
        if not path.exists():
            raise FileNotFoundError(path)
    backup_outputs()
    update_document(DOCS["chapter3"], add_chapter3_update, "chapter3")
    update_document(DOCS["chapter4"], add_chapter4_update, "chapter4")
    update_document(DOCS["main44"], add_main44_update, "main44")
    update_document(DOCS["supp"], add_supp_update, "supp")
    print("All diagnostic Word updates completed.", flush=True)


if __name__ == "__main__":
    main()
