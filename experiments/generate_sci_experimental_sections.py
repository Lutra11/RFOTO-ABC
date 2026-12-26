#!/usr/bin/env python3
"""Generate SCI-style experimental-result DOCX sections and supplement."""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Iterable, Sequence

import pandas as pd
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
THESIS = ROOT / "thesis"
TABLES = ROOT / "process" / "tables"
RESULTS = ROOT / "process" / "results"
FIGURES = ROOT / "process" / "figures" / "png"

MAIN_DOCX = THESIS / "RFOTO-AB_Experimental_Results_4.1-4.4_Telecommunication_Systems.docx"
SUPP_DOCX = THESIS / "RFOTO-AB_Supplementary_Material_Telecommunication_Systems.docx"

BLUE = "2E74B5"
DARK_BLUE = "1F4D78"
INK = "1F2937"
MUTED = "4B5563"
LIGHT_FILL = "F4F6F9"
BORDER = "D9DEE7"


def set_font(run, size: float = 11, bold: bool | None = None, italic: bool | None = None,
             color: str | None = None) -> None:
    run.font.name = "Calibri"
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if color:
        run.font.color.rgb = RGBColor.from_string(color)
    r_pr = run._element.get_or_add_rPr()
    r_fonts = r_pr.rFonts
    if r_fonts is None:
        r_fonts = OxmlElement("w:rFonts")
        r_pr.insert(0, r_fonts)
    r_fonts.set(qn("w:ascii"), "Calibri")
    r_fonts.set(qn("w:hAnsi"), "Calibri")


def configure_doc(doc: Document, title: str) -> None:
    section = doc.sections[0]
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    section.orientation = WD_ORIENT.PORTRAIT
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    section.header_distance = Inches(0.492)
    section.footer_distance = Inches(0.492)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    normal.font.color.rgb = RGBColor.from_string("000000")
    normal.paragraph_format.space_after = Pt(8)
    normal.paragraph_format.line_spacing = 1.333
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    for name, size, color, before, after in [
        ("Heading 1", 16, BLUE, 18, 10),
        ("Heading 2", 13, BLUE, 12, 6),
        ("Heading 3", 12, DARK_BLUE, 8, 4),
    ]:
        style = styles[name]
        style.font.name = "Calibri"
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor.from_string(color)
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.keep_with_next = True

    caption = styles["Caption"]
    caption.font.name = "Calibri"
    caption.font.size = Pt(9)
    caption.font.italic = True
    caption.font.color.rgb = RGBColor.from_string(MUTED)
    caption.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption.paragraph_format.space_before = Pt(4)
    caption.paragraph_format.space_after = Pt(8)

    header = section.header.paragraphs[0]
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r = header.add_run(title)
    set_font(r, 8.5, color=MUTED)

    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = footer.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    r._r.extend([begin, instr, end])
    set_font(r, 9, color=MUTED)


def add_title(doc: Document, title: str, subtitle: str) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(3)
    r = p.add_run(title)
    set_font(r, 18, bold=True, color=INK)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(14)
    r = p.add_run(subtitle)
    set_font(r, 10, italic=True, color=MUTED)


def add_para(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    r = p.add_run(text)
    set_font(r, 11)


def add_note(doc: Document, label: str, text: str) -> None:
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_width(table, [9360])
    cell = table.cell(0, 0)
    shade_cell(cell, "EEF4FA")
    set_cell_margins(cell, top=110, bottom=110, start=160, end=160)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(label + " ")
    set_font(r, 10, bold=True, color=DARK_BLUE)
    r = p.add_run(text)
    set_font(r, 10, color=INK)


def shade_cell(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=80, start=120, bottom=80, end=120) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for margin, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{margin}"))
        if node is None:
            node = OxmlElement(f"w:{margin}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_borders(table) -> None:
    tbl_pr = table._tbl.tblPr
    borders = tbl_pr.first_child_found_in("w:tblBorders")
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tbl_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        node = borders.find(qn(f"w:{edge}"))
        if node is None:
            node = OxmlElement(f"w:{edge}")
            borders.append(node)
        node.set(qn("w:val"), "single")
        node.set(qn("w:sz"), "4")
        node.set(qn("w:space"), "0")
        node.set(qn("w:color"), BORDER)


def set_table_width(table, widths_dxa: Sequence[int]) -> None:
    tbl = table._tbl
    tbl_pr = tbl.tblPr
    tbl_w = tbl_pr.first_child_found_in("w:tblW")
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.append(tbl_w)
    tbl_w.set(qn("w:w"), str(sum(widths_dxa)))
    tbl_w.set(qn("w:type"), "dxa")
    tbl_ind = tbl_pr.first_child_found_in("w:tblInd")
    if tbl_ind is None:
        tbl_ind = OxmlElement("w:tblInd")
        tbl_pr.append(tbl_ind)
    tbl_ind.set(qn("w:w"), "120")
    tbl_ind.set(qn("w:type"), "dxa")

    grid = tbl.tblGrid
    if grid is None:
        grid = OxmlElement("w:tblGrid")
        tbl.insert(0, grid)
    for child in list(grid):
        grid.remove(child)
    for width in widths_dxa:
        col = OxmlElement("w:gridCol")
        col.set(qn("w:w"), str(width))
        grid.append(col)

    for row in table.rows:
        for cell, width in zip(row.cells, widths_dxa):
            tc_pr = cell._tc.get_or_add_tcPr()
            tc_w = tc_pr.first_child_found_in("w:tcW")
            if tc_w is None:
                tc_w = OxmlElement("w:tcW")
                tc_pr.append(tc_w)
            tc_w.set(qn("w:w"), str(width))
            tc_w.set(qn("w:type"), "dxa")


def add_table(doc: Document, caption: str, columns: Sequence[str], rows: Iterable[Sequence[str]],
              widths: Sequence[int] | None = None, font_size: float = 8.6) -> None:
    cap = doc.add_paragraph(caption, style="Caption")
    cap.paragraph_format.keep_with_next = True
    data = list(rows)
    table = doc.add_table(rows=1, cols=len(columns))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    if widths is None:
        widths = [int(9360 / len(columns))] * len(columns)
    set_borders(table)
    hdr = table.rows[0]
    tr_pr = hdr._tr.get_or_add_trPr()
    tr_pr.append(OxmlElement("w:tblHeader"))
    for cell, text in zip(hdr.cells, columns):
        shade_cell(cell, LIGHT_FILL)
        set_cell_margins(cell)
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(str(text))
        set_font(r, font_size, bold=True, color=INK)
    for row_data in data:
        row = table.add_row()
        for idx, (cell, text) in enumerate(zip(row.cells, row_data)):
            set_cell_margins(cell)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if idx == 0 else WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(str(text))
            set_font(r, font_size, color="111827")
    set_table_width(table, widths)
    doc.add_paragraph()


def add_figure(doc: Document, caption: str, filename: str, width: float = 6.25) -> None:
    path = FIGURES / filename
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    shape = run.add_picture(str(path), width=Inches(width))
    shape._inline.docPr.set("descr", caption)
    cap = doc.add_paragraph(caption, style="Caption")
    cap.paragraph_format.keep_with_next = False


def fmt(value: float, digits: int = 3) -> str:
    if pd.isna(value):
        return ""
    return f"{float(value):.{digits}f}"


def mean_std(mean: float, std: float, digits: int = 3) -> str:
    return f"{fmt(mean, digits)} +/- {fmt(std, digits)}"


def pct(value: float, digits: int = 1, signed: bool = False) -> str:
    sign = "+" if signed and value > 0 else ""
    return f"{sign}{value:.{digits}f}%"


def gain(smaller: float, baseline: float) -> float:
    return (baseline - smaller) / baseline * 100.0


def sci(value: float) -> str:
    if value == 0:
        return "0"
    exponent = math.floor(math.log10(abs(value)))
    mantissa = value / (10 ** exponent)
    return f"{mantissa:.3g}e{exponent}"


def main_performance_rows() -> list[list[str]]:
    df = pd.read_csv(TABLES / "表4-2_统一预算主对比.csv")
    out: list[list[str]] = []
    for scenario, g in df.groupby("scenario", sort=True):
        rf = g[g["algorithm"] == "RFOTO-ABC"].iloc[0]
        st = g[g["algorithm"] == "Standard-ABC"].iloc[0]
        dg = g[g["algorithm"] == "Delay-Greedy"].iloc[0]
        competitors = g[g["algorithm"] != "RFOTO-ABC"].sort_values("objective_mean")
        best = competitors.iloc[0]
        out.append([
            scenario,
            mean_std(rf.objective_mean, rf.objective_std),
            pct(gain(rf.objective_mean, st.objective_mean), 1),
            pct(gain(rf.objective_mean, dg.objective_mean), 1),
            f"{best.algorithm} ({fmt(best.objective_mean, 3)})",
            pct(gain(rf.objective_mean, best.objective_mean), 1, signed=True),
            fmt(rf.runtime_s_mean, 3),
        ])
    return out


def ranks_rows() -> list[list[str]]:
    ranks = pd.read_csv(TABLES / "表4-12_Friedman平均秩.csv")
    return [[r.algorithm, fmt(r.mean_rank, 3)] for r in ranks.itertuples()]


def pairwise_rows() -> list[list[str]]:
    pw = pd.read_csv(TABLES / "表4-13_Wilcoxon_Holm_A12.csv")
    rows = []
    for r in pw.itertuples():
        rows.append([
            r.comparison.replace("RFOTO-ABC vs ", "vs "),
            sci(float(r.p_holm)),
            fmt(r.a12_rfoto_smaller, 3),
            f"[{fmt(r.a12_ci_low, 3)}, {fmt(r.a12_ci_high, 3)}]",
            "Yes" if int(r.reject_0_05) else "No",
        ])
    return rows


def small_reference_rows() -> list[list[str]]:
    df = pd.read_csv(TABLES / "表4-1_小规模最佳已观测值对比.csv")
    keep = ["RFOTO-ABC", "Standard-ABC", "GA", "PSO", "DE", "Delay-Greedy"]
    df = df[df["algorithm"].isin(keep)].copy()
    order = {name: i for i, name in enumerate(keep)}
    df["ord"] = df["algorithm"].map(order)
    rows = []
    for r in df.sort_values("ord").itertuples():
        rows.append([
            r.algorithm,
            mean_std(r.objective_mean, r.objective_std),
            pct(r.reference_gap_percent_median, 2),
            pct(r.reference_gap_percent_mean, 2),
            fmt(r.runtime_s_mean, 3),
        ])
    return rows


def convergence_rows() -> list[list[str]]:
    df = pd.read_csv(TABLES / "表4-3_收敛预算检查点.csv")
    avg = df.groupby(["algorithm", "budget_fraction"], as_index=False)["median"].mean()
    keep = ["RFOTO-ABC", "Standard-ABC", "GA", "PSO", "DE"]
    rows = []
    for alg in keep:
        vals = avg[avg["algorithm"] == alg].set_index("budget_fraction")["median"].to_dict()
        change = gain(vals.get(1.0, float("nan")), vals.get(0.2, float("nan")))
        rows.append([
            alg,
            fmt(vals.get(0.2), 3),
            fmt(vals.get(0.5), 3),
            fmt(vals.get(1.0), 3),
            pct(change, 1),
        ])
    return rows


def scalability_rows() -> list[list[str]]:
    df = pd.read_csv(TABLES / "表4-7_规模扩展.csv")
    rows = []
    for n, g in df.groupby("n_users", sort=True):
        rf = g[g["algorithm"] == "RFOTO-ABC"].iloc[0]
        st = g[g["algorithm"] == "Standard-ABC"].iloc[0]
        dg = g[g["algorithm"] == "Delay-Greedy"].iloc[0]
        rows.append([
            str(int(n)),
            str(int(rf.n_servers)),
            mean_std(rf.objective_mean, rf.objective_std),
            fmt(rf.runtime_s_mean, 3),
            pct(gain(rf.objective_mean, st.objective_mean), 1),
            pct(gain(rf.objective_mean, dg.objective_mean), 1),
            fmt(rf.violation_rate_mean, 3),
        ])
    return rows


def ood_rows() -> list[list[str]]:
    df = pd.read_csv(TABLES / "表4-11_分布外鲁棒性.csv")
    in_dist_rf = df[(df["ood_case"] == "in_distribution") & (df["algorithm"] == "RFOTO-ABC")].iloc[0].objective_mean
    order = ["in_distribution", "bursty_heavy_load", "strong_server_heterogeneity", "channel_estimation_shift"]
    rows = []
    for case in order:
        g = df[df["ood_case"] == case]
        rf = g[g["algorithm"] == "RFOTO-ABC"].iloc[0]
        st = g[g["algorithm"] == "Standard-ABC"].iloc[0]
        dg = g[g["algorithm"] == "Delay-Greedy"].iloc[0]
        rows.append([
            case.replace("_", " "),
            mean_std(rf.objective_mean, rf.objective_std),
            pct(gain(rf.objective_mean, st.objective_mean), 1),
            pct(gain(rf.objective_mean, dg.objective_mean), 1),
            pct(gain(in_dist_rf, rf.objective_mean), 1, signed=True),
            fmt(rf.violation_rate_mean, 3),
            fmt(rf.jain_mean, 3),
        ])
    return rows


def resource_rows() -> list[list[str]]:
    df = pd.read_csv(TABLES / "表4-6_资源稀缺性.csv")
    key = [(0.5, 0.5), (0.5, 1.5), (1.0, 1.0), (1.5, 0.5), (1.5, 1.5)]
    rows = []
    for bw, cpu in key:
        r = df[(df["bandwidth_scale"] == bw) & (df["cpu_scale"] == cpu)].iloc[0]
        rows.append([
            f"{bw:.2g}",
            f"{cpu:.2g}",
            mean_std(r.objective_mean, r.objective_std),
            mean_std(r.delay_mean_s_mean, r.delay_mean_s_std),
            fmt(r.violation_rate_mean, 3),
            fmt(r.offload_rate_mean, 3),
        ])
    return rows


def reliability_rows() -> list[list[str]]:
    df = pd.read_csv(TABLES / "表4-4_可靠性压力.csv")
    df = df[df["additional_blockage_probability"].isin([0.0, 0.2, 0.4])]
    keep = ["RFOTO-ABC", "RFOTO-ABC-R", "Max-SINR", "Standard-ABC"]
    rows = []
    for p_block, g in df.groupby("additional_blockage_probability", sort=True):
        for alg in keep:
            r = g[g["algorithm"] == alg].iloc[0]
            rows.append([
                fmt(p_block, 1),
                alg,
                mean_std(r.objective_mean, r.objective_std),
                fmt(r.violation_rate_mean, 3),
                fmt(r.reliability_mean_mean, 4),
                fmt(r.attempts_mean_mean, 3),
            ])
    return rows


def fairness_rows() -> list[list[str]]:
    df = pd.read_csv(TABLES / "表4-5_公平性效率权衡.csv")
    rows = []
    for r in df.itertuples():
        rows.append([
            fmt(r.w_fairness, 2),
            mean_std(r.objective_mean, r.objective_std),
            fmt(r.delay_mean_s_mean, 3),
            fmt(r.energy_mean_j_mean, 4),
            fmt(r.jain_mean, 4),
            fmt(r.utility_p05_mean, 3),
        ])
    return rows


def ablation_rows() -> list[list[str]]:
    df = pd.read_csv(TABLES / "表4-8_消融实验.csv")
    base = df[df["algorithm"] == "RFOTO-ABC"].iloc[0].objective_mean
    rows = []
    order = ["RFOTO-ABC", "RFOTO-ABC-D", "RFOTO-ABC-G", "RFOTO-ABC-DG",
             "RFOTO-ABC-F", "RFOTO-ABC-RF", "RFOTO-ABC-R", "RFOTO-ABC-S"]
    for alg in order:
        r = df[df["algorithm"] == alg].iloc[0]
        delta = (r.objective_mean - base) / base * 100.0
        rows.append([
            alg,
            mean_std(r.objective_mean, r.objective_std),
            pct(delta, 1, signed=True),
            fmt(r.violation_rate_mean, 3),
            fmt(r.jain_mean, 3),
            fmt(r.runtime_s_mean, 3),
        ])
    return rows


def sensitivity_rows() -> list[list[str]]:
    df = pd.read_csv(TABLES / "表4-9_参数敏感性.csv")
    rows = []
    for param, g in df.groupby("parameter", sort=True):
        best = g.sort_values("objective_mean").iloc[0]
        worst = g.sort_values("objective_mean").iloc[-1]
        rel_range = (worst.objective_mean - best.objective_mean) / best.objective_mean * 100.0
        rows.append([
            param.replace("_", " "),
            fmt(best.value, 3),
            fmt(best.objective_mean, 3),
            fmt(worst.objective_mean, 3),
            pct(rel_range, 1),
            fmt(best.runtime_s_mean, 3),
        ])
    return rows


def dynamic_rows() -> list[list[str]]:
    df = pd.read_csv(TABLES / "表4-10_动态场景.csv")
    order = ["Max-SINR", "Cold-RFOTO", "Warm-RFOTO", "Standard-ABC", "Delay-Greedy"]
    rows = []
    for alg in order:
        r = df[df["algorithm"] == alg].iloc[0]
        rows.append([
            alg,
            mean_std(r.objective_mean, r.objective_std),
            fmt(r.delay_mean_s_mean, 3),
            fmt(r.violation_rate_mean, 3),
            fmt(r.runtime_s_mean, 3),
            fmt(r.assignment_changes_mean, 1),
        ])
    return rows


def build_main_doc() -> None:
    stats = json.loads((RESULTS / "exp418_statistics.json").read_text(encoding="utf-8"))
    doc = Document()
    configure_doc(doc, "RFOTO-AB experimental results")
    add_title(
        doc,
        "Experimental Results and Analysis",
        "SCI-style Section 4.1-4.4 draft for Telecommunication Systems",
    )
    add_note(
        doc,
        "Positioning.",
        "The section is organized as a system-level evaluation: comparative performance, statistical evidence, solution-quality diagnostics, scalability, and operating-condition robustness. This order foregrounds telecommunication-system performance and reliability evidence rather than optimizer description alone.",
    )

    doc.add_heading("4.1 Overall Performance and Statistical Significance", level=1)
    add_para(
        doc,
        "This experiment tests whether the proposed RFOTO-AB optimizer reduces the composite scheduling objective under matched evaluation conditions. Table 1 summarizes the mean objective reduction in six representative scenarios. RFOTO-AB consistently outperforms Standard-ABC, with reductions from 43.6% to 62.4%, and also improves over Delay-Greedy by 9.1% to 19.8%. The advantage is not universal against every deterministic rule: Offload-then-Allocate remains slightly better in S2 and S4. The main conclusion is therefore an overall system-level advantage rather than unconditional dominance in every scenario.",
    )
    add_table(
        doc,
        "Table 1. Main performance comparison across six scenarios.",
        ["Scenario", "RFOTO objective", "Gain vs Standard", "Gain vs Delay", "Best competing baseline", "Gain vs best", "Runtime (s)"],
        main_performance_rows(),
        widths=[850, 1450, 1250, 1200, 2200, 1100, 950],
        font_size=8.2,
    )
    add_figure(doc, "Fig. 1. Main comparison of objective values and system metrics across scenarios.", "Fig4-2_Main_Comparison.png", 6.25)
    add_para(
        doc,
        f"The ranking-based statistical analysis strengthens this interpretation. Across {stats['blocks']} paired evaluation blocks and six algorithms, the Friedman test gives a statistic of {stats['friedman_statistic']:.3f} with p = {sci(stats['friedman_p'])}. RFOTO-AB obtains the best mean rank (1.044), followed by Delay-Greedy (2.050). Holm-corrected Wilcoxon comparisons reject equality between RFOTO-AB and every reported comparator. The Vargha-Delaney A12 effect size is large against Standard-ABC (0.907) and moderate against Delay-Greedy (0.641), indicating that the strongest rule baseline remains competitive even though RFOTO-AB is statistically favored.",
    )
    add_table(
        doc,
        "Table 2. Friedman average ranks.",
        ["Algorithm", "Mean rank"],
        ranks_rows(),
        widths=[5200, 1900],
        font_size=9,
    )
    add_table(
        doc,
        "Table 3. Holm-corrected pairwise tests and Vargha-Delaney A12 effect sizes.",
        ["Comparison", "Holm p", "A12", "95% CI", "Reject 0.05"],
        pairwise_rows(),
        widths=[3300, 1500, 1050, 1700, 1200],
        font_size=8.4,
    )
    add_figure(doc, "Fig. 2. Statistical ranks and RFOTO-AB effect sizes against competing algorithms.", "Fig4-12_Statistical_Ranks_Effect_Sizes.png", 6.15)

    doc.add_heading("4.2 Solution Quality and Convergence Behavior", level=1)
    add_para(
        doc,
        "The small-scale reference test asks whether the optimizer is merely better than weak baselines or whether it approaches the best values observed under a higher-budget search. RFOTO-AB reaches a mean objective of 0.0751 and a median reference gap of 3.41%. Standard-ABC has a median gap of 9.19%, while GA has a slightly smaller median gap but a much larger mean gap, indicating less stable behavior across cases. Because the reference is the best observed value rather than a certified lower bound, the result supports near-best-observed quality, not global optimality.",
    )
    add_table(
        doc,
        "Table 4. Small-scale comparison against the best observed reference.",
        ["Algorithm", "Objective", "Median gap", "Mean gap", "Runtime (s)"],
        small_reference_rows(),
        widths=[2100, 2100, 1500, 1500, 1200],
        font_size=8.7,
    )
    add_figure(doc, "Fig. 3. Small-scale best-observed reference comparison.", "Fig4-1_Small_Scale_Reference.png", 6.15)
    add_para(
        doc,
        "The convergence checkpoints clarify the source of this behavior. RFOTO-AB is already close to its final median objective at 20% of the budget, whereas GA, PSO, and DE continue improving but remain substantially above RFOTO-AB at the full budget. This pattern is consistent with the proposed structured initialization and feasibility-preserving decoding, but it also means that the experiment supports the value of the initial solution structure more strongly than it supports a large late-stage search gain.",
    )
    add_table(
        doc,
        "Table 5. Average median objective at convergence checkpoints over S2, S4, and S6.",
        ["Algorithm", "20% budget", "50% budget", "100% budget", "20%-100% drop"],
        convergence_rows(),
        widths=[2200, 1500, 1500, 1500, 1500],
        font_size=8.7,
    )
    add_figure(doc, "Fig. 4. Convergence trajectories under matched optimization budgets.", "Fig4-3_Convergence.png", 6.25)

    doc.add_heading("4.3 Scalability Analysis", level=1)
    add_para(
        doc,
        "The scalability test evaluates whether the method remains operational as the number of users increases. When the number of users grows from 20 to 200, RFOTO-AB runtime increases from 0.336 s to 1.191 s, a 3.54x increase for a tenfold increase in user count. The rule-based baselines are still orders of magnitude faster, but RFOTO-AB remains in a second-level scheduling range while maintaining a lower objective than Standard-ABC and Delay-Greedy across all tested scales.",
    )
    add_table(
        doc,
        "Table 6. Scalability of RFOTO-AB against Standard-ABC and Delay-Greedy.",
        ["Users", "Servers", "RFOTO objective", "Runtime (s)", "Gain vs Standard", "Gain vs Delay", "Violation"],
        scalability_rows(),
        widths=[850, 850, 1800, 1200, 1350, 1300, 1050],
        font_size=8.4,
    )
    add_figure(doc, "Fig. 5. Scalability of objective value and runtime with increasing user population.", "Fig4-7_Scalability.png", 6.15)

    doc.add_heading("4.4 Robustness and Resource-Condition Analysis", level=1)
    add_para(
        doc,
        "The robustness analysis separates relative ranking from absolute degradation. Under bursty heavy load, strong server heterogeneity, and channel-estimation shift, RFOTO-AB remains better than Standard-ABC and Delay-Greedy in objective value. However, the absolute objective increases substantially relative to the in-distribution case, especially under channel-estimation shift. The supported claim is therefore relative robustness under tested distribution shifts, not invariance to distribution shift.",
    )
    add_table(
        doc,
        "Table 7. Out-of-distribution robustness summary.",
        ["Condition", "RFOTO objective", "Gain vs Standard", "Gain vs Delay", "Degradation vs ID", "Violation", "Jain"],
        ood_rows(),
        widths=[2100, 1750, 1250, 1200, 1300, 950, 850],
        font_size=8.2,
    )
    add_figure(doc, "Fig. 6. Out-of-distribution robustness under load, heterogeneity, and channel-shift conditions.", "Fig4-11_OOD_Robustness.png", 6.15)
    add_para(
        doc,
        "The resource-condition experiment verifies that the model responds to communication and computation bottlenecks in a physically interpretable way. Scarce bandwidth and CPU resources increase delay and violation rate and reduce the offloading rate. When both resources are abundant, the objective and violation rate decrease while the offloading rate rises. This experiment mainly establishes operating boundaries and model validity; it should not be interpreted as an additional algorithm-superiority test because no external baseline is varied in the same table.",
    )
    add_table(
        doc,
        "Table 8. RFOTO-AB behavior under selected bandwidth and CPU resource scales.",
        ["Bandwidth scale", "CPU scale", "Objective", "Delay (s)", "Violation", "Offload rate"],
        resource_rows(),
        widths=[1350, 1200, 2000, 2000, 1100, 1250],
        font_size=8.5,
    )
    add_figure(doc, "Fig. 7. Resource scarcity effects on objective value, delay, violation, and offloading rate.", "Fig4-6_Resource_Scarcity.png", 6.15)
    add_note(
        doc,
        "Bounded synthesis.",
        "Taken together, the evidence supports RFOTO-AB as a competitive second-level optimizer for joint communication-computation scheduling under the tested simulation protocol. The evidence does not establish certified optimality, millisecond closed-loop control, or dominance over every deterministic rule in every operating condition.",
    )
    doc.core_properties.title = "RFOTO-AB Experimental Results 4.1-4.4"
    doc.core_properties.author = "RFOTO-AB project"
    doc.save(MAIN_DOCX)


def build_supp_doc() -> None:
    doc = Document()
    configure_doc(doc, "RFOTO-AB supplementary experiments")
    add_title(
        doc,
        "Supplementary Material",
        "Online Resource 1: Additional RFOTO-AB experimental analyses",
    )
    add_note(
        doc,
        "Scope.",
        "These supplementary experiments document boundary conditions, mixed findings, and negative results that are relevant for assessing the method but are not central to the main Section 4 narrative.",
    )

    doc.add_heading("S1 Reliability Stress Test", level=1)
    add_para(
        doc,
        "This test increases the additional blockage probability to examine whether RFOTO-AB remains stable under impaired wireless reliability. Objective value, violation rate, and repeated-transmission attempts all increase as blockage becomes stronger. The comparison between RFOTO-AB and RFOTO-AB-R is nearly identical, so the current evidence does not support a strong independent contribution from the reliability-risk guidance module.",
    )
    add_table(
        doc,
        "Table S1. Reliability stress summary at selected blockage probabilities.",
        ["Blockage", "Algorithm", "Objective", "Violation", "Reliability", "Attempts"],
        reliability_rows(),
        widths=[1100, 1700, 2100, 1150, 1250, 1150],
        font_size=8.3,
    )
    add_figure(doc, "Fig. S1. Reliability stress behavior under increasing blockage probability.", "Fig4-4_Reliability_Stress.png", 6.15)

    doc.add_heading("S2 Fairness-Efficiency Trade-off", level=1)
    add_para(
        doc,
        "The fairness-weight sweep shows that Jain's index remains high and nearly flat across tested weights. The fifth-percentile utility changes only modestly. This indicates that the default setting is already balanced, so this experiment should be read as a stability check rather than strong evidence that the fairness term creates a large new performance frontier.",
    )
    add_table(
        doc,
        "Table S2. Fairness-weight sensitivity.",
        ["Fairness weight", "Objective", "Delay (s)", "Energy (J)", "Jain", "P05 utility"],
        fairness_rows(),
        widths=[1300, 2000, 1300, 1300, 1000, 1300],
        font_size=8.3,
    )
    add_figure(doc, "Fig. S2. Fairness-efficiency behavior under increasing fairness weight.", "Fig4-5_Fairness_Efficiency.png", 6.15)

    doc.add_heading("S3 Ablation Study", level=1)
    add_para(
        doc,
        "The ablation study is informative but mixed. Removing greedy initialization causes the largest degradation, supporting it as the central empirical driver of RFOTO-AB. Removing fairness-related elements also worsens the result. In contrast, the equal-allocation variant RFOTO-AB-D improves the objective relative to the full method, which means the current Softmax resource-key decoder is not independently validated and should be treated as a component requiring redesign.",
    )
    add_table(
        doc,
        "Table S3. Ablation results relative to the full RFOTO-AB model.",
        ["Variant", "Objective", "Change vs full", "Violation", "Jain", "Runtime (s)"],
        ablation_rows(),
        widths=[1800, 2100, 1300, 1100, 1000, 1200],
        font_size=8.2,
    )
    add_figure(doc, "Fig. S3. Ablation effects on RFOTO-AB objective and constraint-related metrics.", "Fig4-8_Ablation.png", 6.15)

    doc.add_heading("S4 Parameter Sensitivity", level=1)
    add_para(
        doc,
        "Most search parameters produce small objective ranges, indicating that the reported performance is not overly dependent on narrow tuning. The resource-temperature parameter is the main exception: larger temperature values reduce the objective, which is consistent with the ablation evidence that overly sharp resource allocation can concentrate resources too strongly.",
    )
    add_table(
        doc,
        "Table S4. Parameter sensitivity summarized by best value and relative range.",
        ["Parameter", "Best value", "Best obj.", "Worst obj.", "Relative range", "Runtime (s)"],
        sensitivity_rows(),
        widths=[2200, 1200, 1200, 1200, 1400, 1200],
        font_size=8.2,
    )
    add_figure(doc, "Fig. S4. Parameter sensitivity across RFOTO-AB control parameters.", "Fig4-9_Sensitivity.png", 6.2)

    doc.add_heading("S5 Dynamic Tasks and Warm Start", level=1)
    add_para(
        doc,
        "The dynamic-task experiment is a negative boundary result. Warm-RFOTO is almost identical to Cold-RFOTO in objective and runtime, while Max-SINR achieves the best objective and the lowest runtime in the tested dynamic setting. The current warm-start implementation should therefore not be presented as a validated advantage; it defines a condition under which a simpler channel-driven rule remains highly competitive.",
    )
    add_table(
        doc,
        "Table S5. Dynamic-task and warm-start evaluation.",
        ["Algorithm", "Objective", "Delay (s)", "Violation", "Runtime (s)", "Assignment changes"],
        dynamic_rows(),
        widths=[1800, 2200, 1300, 1100, 1200, 1500],
        font_size=8.3,
    )
    add_figure(doc, "Fig. S5. Dynamic-task performance and warm-start behavior.", "Fig4-10_Dynamic_Warm_Start.png", 6.15)
    add_note(
        doc,
        "Supplementary conclusion.",
        "The supplementary results preserve relevant counterevidence: reliability-risk guidance, fairness weighting, Softmax allocation, and warm-start reuse are not all independently validated under the current protocol. These findings narrow the paper's claims and identify concrete redesign targets.",
    )
    doc.core_properties.title = "RFOTO-AB Supplementary Material"
    doc.core_properties.author = "RFOTO-AB project"
    doc.save(SUPP_DOCX)


def main() -> None:
    THESIS.mkdir(parents=True, exist_ok=True)
    build_main_doc()
    build_supp_doc()
    print(MAIN_DOCX)
    print(SUPP_DOCX)


if __name__ == "__main__":
    main()
