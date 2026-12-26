#!/usr/bin/env python3
"""Generate the Chinese Chapter 3 and Chapter 4 thesis DOCX deliverables."""

from __future__ import annotations

import json
from copy import deepcopy
from pathlib import Path

import numpy as np
import pandas as pd
from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from latex2mathml.converter import convert as latex_to_mathml
from lxml import etree


ROOT = Path(__file__).resolve().parents[1]
THESIS = ROOT / "thesis"
RESULTS = ROOT / "process" / "results"
FIGURES = ROOT / "process" / "figures" / "png"
RESEARCH = ROOT / "research_writing_output"
THESIS.mkdir(parents=True, exist_ok=True)
RESEARCH.mkdir(parents=True, exist_ok=True)

MML2OMML = Path(r"C:\Program Files\Microsoft Office\root\Office16\MML2OMML.XSL")
if not MML2OMML.exists():
    raise FileNotFoundError(f"Office MathML transform not found: {MML2OMML}")
MATH_TRANSFORM = etree.XSLT(etree.parse(str(MML2OMML)))

BLUE = "0F4D92"
PALE_BLUE = "EEF4FA"
GRAY = "6B7280"
LIGHT_GRAY = "F3F4F6"


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=75, start=90, bottom=75, end=90):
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


def set_repeat_table_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    node = OxmlElement("w:tblHeader")
    node.set(qn("w:val"), "true")
    tr_pr.append(node)


def set_no_row_split(row):
    tr_pr = row._tr.get_or_add_trPr()
    tr_pr.append(OxmlElement("w:cantSplit"))


def set_run_font(run, east_asia="宋体", latin="Times New Roman", size=10.5, bold=None, color=None):
    run.font.name = latin
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if color:
        run.font.color.rgb = RGBColor.from_string(color)
    r_pr = run._element.get_or_add_rPr()
    r_fonts = r_pr.rFonts
    if r_fonts is None:
        r_fonts = OxmlElement("w:rFonts")
        r_pr.insert(0, r_fonts)
    r_fonts.set(qn("w:ascii"), latin)
    r_fonts.set(qn("w:hAnsi"), latin)
    r_fonts.set(qn("w:eastAsia"), east_asia)


def set_style_font(style, east_asia, latin, size, bold=False, color="000000"):
    style.font.name = latin
    style.font.size = Pt(size)
    style.font.bold = bold
    style.font.color.rgb = RGBColor.from_string(color)
    r_pr = style.element.get_or_add_rPr()
    r_fonts = r_pr.rFonts
    if r_fonts is None:
        r_fonts = OxmlElement("w:rFonts")
        r_pr.insert(0, r_fonts)
    r_fonts.set(qn("w:ascii"), latin)
    r_fonts.set(qn("w:hAnsi"), latin)
    r_fonts.set(qn("w:eastAsia"), east_asia)


def add_page_number(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.extend([begin, instr, end])
    set_run_font(run, size=9)


def configure_document(doc, header_text):
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.4)
    section.bottom_margin = Cm(2.3)
    section.left_margin = Cm(2.6)
    section.right_margin = Cm(2.4)
    section.header_distance = Cm(1.2)
    section.footer_distance = Cm(1.2)

    styles = doc.styles
    set_style_font(styles["Normal"], "宋体", "Times New Roman", 10.5)
    normal = styles["Normal"].paragraph_format
    normal.line_spacing = 1.5
    normal.first_line_indent = Cm(0.74)
    normal.space_after = Pt(0)
    normal.widow_control = True

    set_style_font(styles["Title"], "黑体", "Times New Roman", 18, bold=True, color="1F2937")
    styles["Title"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    styles["Title"].paragraph_format.space_after = Pt(18)
    for name, east, size, color, before, after in [
        ("Heading 1", "黑体", 16, "1F2937", 12, 8),
        ("Heading 2", "黑体", 14, BLUE, 10, 6),
        ("Heading 3", "黑体", 12, "1F2937", 8, 4),
        ("Heading 4", "黑体", 10.5, "374151", 6, 3),
    ]:
        set_style_font(styles[name], east, "Times New Roman", size, bold=True, color=color)
        fmt_ = styles[name].paragraph_format
        fmt_.first_line_indent = Cm(0)
        fmt_.space_before = Pt(before)
        fmt_.space_after = Pt(after)
        fmt_.keep_with_next = True
        fmt_.widow_control = True
    set_style_font(styles["Caption"], "宋体", "Times New Roman", 9, color="374151")
    styles["Caption"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    styles["Caption"].paragraph_format.first_line_indent = Cm(0)
    styles["Caption"].paragraph_format.space_before = Pt(3)
    styles["Caption"].paragraph_format.space_after = Pt(6)

    hp = section.header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = hp.add_run(header_text)
    set_run_font(run, size=9, color=GRAY)
    p_pr = hp._p.get_or_add_pPr()
    p_bdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "4")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), "B8C0CC")
    p_bdr.append(bottom)
    p_pr.append(p_bdr)
    add_page_number(section.footer.paragraphs[0])


def add_heading(doc, text, level):
    p = doc.add_paragraph(text, style=f"Heading {level}")
    p.paragraph_format.keep_with_next = True
    return p


def add_body(doc, text, bold_lead=None):
    p = doc.add_paragraph(style="Normal")
    if bold_lead and text.startswith(bold_lead):
        r1 = p.add_run(bold_lead)
        set_run_font(r1, east_asia="黑体", size=10.5, bold=True)
        r2 = p.add_run(text[len(bold_lead):])
        set_run_font(r2, size=10.5)
    else:
        r = p.add_run(text)
        set_run_font(r, size=10.5)
    return p


def add_bullets(doc, items):
    for item in items:
        p = doc.add_paragraph(style="Normal")
        p.paragraph_format.left_indent = Cm(0.74)
        p.paragraph_format.first_line_indent = Cm(-0.45)
        r = p.add_run("•  " + item)
        set_run_font(r, size=10.5)


def math_omml(latex):
    mathml = latex_to_mathml(latex)
    math_root = etree.fromstring(mathml.encode("utf-8"))
    return deepcopy(MATH_TRANSFORM(math_root).getroot())


def remove_table_borders(table):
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
        node.set(qn("w:val"), "nil")


def add_equation(doc, latex, number):
    table = doc.add_table(rows=1, cols=3)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    # Keep enough room for two-digit equation identifiers such as ``(3-33)``.
    # Word otherwise wraps the identifier inside a narrow table cell.
    for cell, width in zip(table.rows[0].cells, [Cm(0.5), Cm(13.5), Cm(2.0)]):
        cell.width = width
        set_cell_margins(cell, top=20, bottom=20, start=20, end=20)
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    remove_table_borders(table)
    p = table.cell(0, 1).paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p._p.append(math_omml(latex))
    np_ = table.cell(0, 2).paragraphs[0]
    np_.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r = np_.add_run(f"({number})")
    set_run_font(r, size=10.5)
    return table


def add_note(doc, text):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    cell = table.cell(0, 0)
    cell.width = Cm(15.7)
    set_cell_shading(cell, PALE_BLUE)
    set_cell_margins(cell, top=100, bottom=100, start=140, end=140)
    p = cell.paragraphs[0]
    p.paragraph_format.first_line_indent = Cm(0)
    r1 = p.add_run("说明：")
    set_run_font(r1, east_asia="黑体", size=9.5, bold=True, color=BLUE)
    r2 = p.add_run(text)
    set_run_font(r2, size=9.5, color="374151")
    doc.add_paragraph()


def add_table_caption(doc, text):
    p = doc.add_paragraph(style="Caption")
    r = p.add_run(text)
    set_run_font(r, size=9, bold=True, color="374151")
    p.paragraph_format.keep_with_next = True
    return p


def add_data_table(doc, headers, rows, widths=None, font_size=8.5, alignments=None):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    if widths is None:
        widths = [15.7 / len(headers)] * len(headers)
    hdr = table.rows[0]
    set_repeat_table_header(hdr)
    set_no_row_split(hdr)
    for cell, text, width in zip(hdr.cells, headers, widths):
        cell.width = Cm(width)
        set_cell_shading(cell, BLUE)
        set_cell_margins(cell)
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        r = p.add_run(str(text))
        set_run_font(r, east_asia="黑体", size=font_size, bold=True, color="FFFFFF")
    for i, values in enumerate(rows):
        row = table.add_row()
        set_no_row_split(row)
        if i % 2:
            for c in row.cells:
                set_cell_shading(c, LIGHT_GRAY)
        for j, (cell, value, width) in enumerate(zip(row.cells, values, widths)):
            cell.width = Cm(width)
            set_cell_margins(cell)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            p = cell.paragraphs[0]
            p.paragraph_format.first_line_indent = Cm(0)
            p.alignment = alignments[j] if alignments else (WD_ALIGN_PARAGRAPH.LEFT if j == 0 else WD_ALIGN_PARAGRAPH.CENTER)
            r = p.add_run(str(value))
            set_run_font(r, size=font_size)
    return table


def add_figure(doc, filename, caption, width_cm=15.7):
    path = FIGURES / filename
    if not path.exists():
        raise FileNotFoundError(path)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(path), width=Cm(width_cm))
    cp = doc.add_paragraph(style="Caption")
    cr = cp.add_run(caption)
    set_run_font(cr, size=9, color="374151")


def add_code_block(doc, text):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    cell = table.cell(0, 0)
    cell.width = Cm(15.7)
    set_cell_shading(cell, "F7F8FA")
    set_cell_margins(cell, top=120, bottom=120, start=160, end=160)
    p = cell.paragraphs[0]
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.line_spacing = 1.0
    for idx, line in enumerate(text.splitlines()):
        if idx:
            p.add_run().add_break()
        r = p.add_run(line)
        set_run_font(r, east_asia="等线", latin="Consolas", size=8.3)


def fmt(value, digits=3):
    return f"{float(value):.{digits}f}"


def mean_sd(series, digits=3):
    return f"{series.mean():.{digits}f}±{series.std(ddof=1):.{digits}f}"


def read(name):
    return pd.read_csv(RESULTS / name)


def build_chapter3():
    doc = Document()
    configure_document(doc, "RFOTO-ABC 方法论")
    doc.add_paragraph("3 方法论", style="Title")
    add_body(doc, "本章面向异构移动边缘计算系统，构建同时包含离散卸载决策、无线带宽分配、边缘计算资源分配、有限重传可靠性与用户服务公平性的联合优化模型。在此基础上给出 RFOTO-ABC 的可复现实装版本。为保证论文与实验代码一致，下文凡涉及候选服务器截断、资源解码、邻域选择和侦察重构，均以本项目实际运行的实现为准，不把尚未实现的候选边际成本 Softmax 或连续罚函数写入算法。")

    add_heading(doc, "3.1 问题建模", 1)
    add_heading(doc, "3.1.1 网络场景、时隙与基本假设", 2)
    add_body(doc, "考虑由 N 个终端和 M 个异构边缘服务器组成的系统。终端集合、服务器集合和离散时隙集合分别记为 U、M 和 T。每个时隙开始时，控制器获得任务参数、估计信道增益、干扰、服务器可用带宽、可用计算能力与背景排队状态，并在时隙内联合决定任务执行位置与资源份额。")
    add_equation(doc, r"\mathcal{U}=\{1,2,\ldots,N\},\quad \mathcal{M}=\{1,2,\ldots,M\},\quad \mathcal{T}=\{1,2,\ldots,T\}", "3-1")
    add_bullets(doc, [
        "每个终端在一个时隙内提交一个聚合任务；任务不可拆分，只能本地执行或整体卸载到一个服务器。",
        "同一服务器内部采用正交带宽分配，跨接入点干扰统一计入等效干扰功率。",
        "时隙内信道近似静态，时隙间允许因移动、遮挡和衰落发生变化。",
        "控制器使用估计状态而非未来真实状态；误差通过链路成功概率和分布外实验体现。",
        "主模型计入终端侧本地计算能耗和上行传输能耗，不在缺乏功率模型时虚构边缘服务器能耗。",
    ])

    add_heading(doc, "3.1.2 任务与卸载决策", 2)
    add_body(doc, "终端 i 的任务由输入数据量 D_i、计算周期 C_i、截止时间 τ_i、最低完成可靠性 ρ_i^min 和优先级 ω_i 描述。二元变量 x_im 表示任务是否选择执行位置 m，其中 m=0 代表本地执行，m≥1 代表卸载到服务器 m。")
    add_equation(doc, r"\mathcal{J}_i=(D_i,C_i,\tau_i,\rho_i^{\min},\omega_i)", "3-2")
    add_equation(doc, r"x_{im}\in\{0,1\},\qquad \sum_{m=0}^{M}x_{im}=1,\quad \forall i\in\mathcal{U}", "3-3")
    add_body(doc, "式（3-3）给出不可拆分约束。实验中优先级取 1、2、4 三档，并据此配置 0.90、0.95 和 0.99 的基础可靠性门限；另有 12% 任务被设置为 0.999 的严格可靠性需求。")

    add_heading(doc, "3.1.3 无线通信模型", 2)
    add_body(doc, "终端 i 到服务器 m 的等效增益由距离相关大尺度损耗、小尺度衰落、阴影和遮挡共同决定。实际数据集中 LOS 链路采用 Rician 衰落，NLOS 链路采用 Rayleigh 衰落；3.5 GHz UMi Street Canyon 参数用于生成路径损耗和 LOS 状态。")
    add_equation(doc, r"h_{im}=G_0d_{im}^{-\nu}g_{im}", "3-4")
    add_equation(doc, r"\operatorname{SINR}_{im}=\frac{p_i h_{im}}{N_0b_{im}+I_{im}},\qquad R_{im}=b_{im}\log_2\left(1+\operatorname{SINR}_{im}\right)", "3-5")
    add_equation(doc, r"\sum_{i=1}^{N}x_{im}b_{im}\le B_m,\qquad b_{im}\ge0,\quad \forall m\in\mathcal{M}", "3-6")
    add_body(doc, "其中 p_i 为发射功率，N_0 为包含 7 dB 噪声系数后的噪声谱密度，I_im 为等效干扰，B_m 为服务器 m 的总带宽。成功概率不是由瞬时 SINR 单点硬判决获得，而是从预生成的“带宽×SINR 门限”概率网格进行对数带宽双线性插值。")

    add_heading(doc, "3.1.4 有限重传与链路可靠性", 2)
    add_body(doc, "令 q_im 表示一次传输达到业务 SINR 门限 γ_i 的概率。任务最多允许 K_i 次传输，则有限重传后的数据到达可靠性和截断几何分布下的期望传输次数分别为：")
    add_equation(doc, r"q_{im}=\Pr\left(\operatorname{SINR}_{im}\ge\gamma_i\right)", "3-7")
    add_equation(doc, r"\rho_{im}=1-(1-q_{im})^{K_i},\qquad \bar K_{im}=\frac{1-(1-q_{im})^{K_i}}{q_{im}}", "3-8")
    add_equation(doc, r"T_{im}^{\mathrm{tx}}=\bar K_{im}\frac{D_i}{R_{im}},\qquad E_{im}^{\mathrm{tx}}=p_iT_{im}^{\mathrm{tx}}", "3-9")
    add_body(doc, "本地执行定义为 ρ_i0=1。卸载任务必须满足 ρ_im≥ρ_i^min；若根据实际分配带宽重新计算后不满足该门限，解码器将任务转回本地执行。这一处理将最低链路可靠性作为硬约束，同时把平均失败概率继续保留在目标函数中。")

    add_heading(doc, "3.1.5 本地与边缘计算模型", 2)
    add_body(doc, "本地 CPU 频率为 f_i^loc，终端芯片有效开关电容系数为 κ_i。本地时延和能耗采用动态电压频率模型：")
    add_equation(doc, r"T_i^{\mathrm{loc}}=\frac{C_i}{f_i^{\mathrm{loc}}},\qquad E_i^{\mathrm{loc}}=\kappa_iC_i\left(f_i^{\mathrm{loc}}\right)^2", "3-10")
    add_body(doc, "服务器 m 的可分配计算能力为 F_m，分配给任务 i 的计算频率为 f_im，背景排队时延记为 T_m^q。实验中 T_m^q 根据 Alibaba 机器 CPU 利用率样本映射得到。")
    add_equation(doc, r"\sum_{i=1}^{N}x_{im}f_{im}\le F_m,\qquad f_{im}\ge0", "3-11")
    add_equation(doc, r"T_{im}^{\mathrm{off}}=T_{im}^{\mathrm{tx}}+T_m^q+\frac{C_i}{f_{im}}", "3-12")

    add_heading(doc, "3.1.6 完成时延、能耗、可靠性与违约", 2)
    add_body(doc, "利用唯一执行位置约束，可以统一写出任务 i 的时延、终端能耗和完成可靠性。")
    add_equation(doc, r"T_i=x_{i0}T_i^{\mathrm{loc}}+\sum_{m=1}^{M}x_{im}T_{im}^{\mathrm{off}}", "3-13")
    add_equation(doc, r"E_i=x_{i0}E_i^{\mathrm{loc}}+\sum_{m=1}^{M}x_{im}E_{im}^{\mathrm{tx}},\qquad \rho_i=x_{i0}+\sum_{m=1}^{M}x_{im}\rho_{im}", "3-14")
    add_equation(doc, r"\xi_i=\frac{[T_i-\tau_i]^+}{\tau_i},\qquad [z]^+=\max(0,z)", "3-15")
    add_body(doc, "截止时间采用软约束：违约率反映是否超时，ξ_i 进一步反映超时程度。本文结果表中的 feasible 仅表示唯一分配、容量和最低可靠性等硬约束被满足，不等价于所有任务均按时完成。")

    add_heading(doc, "3.1.7 用户服务公平性", 2)
    add_body(doc, "为避免优化器长期牺牲弱信道用户，定义可靠性折减后的时限满足效用 u_i。按时且可靠完成时 u_i 接近 1，严重超时或可靠性下降时 u_i 减小。")
    add_equation(doc, r"u_i=\rho_i\min\left(1,\frac{\tau_i}{T_i}\right)", "3-16")
    add_equation(doc, r"J=\frac{\left(\sum_{i=1}^{N}u_i\right)^2}{N\sum_{i=1}^{N}u_i^2+\varepsilon}", "3-17")
    add_body(doc, "J 为 Jain 公平性指数，越接近 1 表示用户效用越均衡。这里不把优先级直接乘入 u_i，因而 J 衡量的是服务结果公平性；优先级仅进入加权时延和违约项。")

    add_heading(doc, "3.1.8 归一化综合目标", 2)
    add_body(doc, "为消除量纲影响，先将优先级归一化为 ω̄_i，再构造归一化时延、能耗、可靠性损失和违约程度。能耗参照取同一任务的本地执行能耗，并对所有算法保持不变。")
    add_equation(doc, r"\widehat T=\sum_i\bar\omega_i\frac{T_i}{\tau_i},\quad \widehat E=\frac1N\sum_i\frac{E_i}{E_i^{\mathrm{loc}}},\quad \widehat R=\frac1N\sum_i(1-\rho_i),\quad \widehat V=\sum_i\bar\omega_i\xi_i", "3-18")
    add_equation(doc, r"F=w_T\widehat T+w_E\widehat E+w_R\widehat R+w_V\widehat V+w_F(1-J)", "3-19")
    add_equation(doc, r"w_T+w_E+w_R+w_V+w_F=1,\qquad w_\bullet\ge0", "3-20")
    add_body(doc, "主实验权重依次为（0.25，0.15，0.20，0.25，0.15）。这一标量化目标用于统一排序，但第 4 章同时报告时延、能耗、可靠性、截止时间违约与公平性，避免只凭综合值掩盖代价。")

    add_heading(doc, "3.1.9 联合优化问题与复杂性", 2)
    add_body(doc, "联合优化问题是在式（3-3）、式（3-6）、式（3-11）和最低可靠性约束下最小化 F。它同时包含离散服务器编号、连续带宽与计算份额，以及由速率、重传和 Jain 指数引入的非线性。即使固定连续资源，剩余的带容量不可分任务指派仍包含广义指派问题，因此原问题为 NP-hard 的混合整数非线性规划。")
    add_equation(doc, r"\mathcal{P}:\quad \min_{\mathbf{x},\mathbf{b},\mathbf{f}}F\quad \mathrm{s.t.}\;\sum_mx_{im}=1,\;\sum_ix_{im}b_{im}\le B_m,\;\sum_ix_{im}f_{im}\le F_m,\;x_{im}\rho_{im}\ge x_{im}\rho_i^{\min}", "3-21")
    add_heading(doc, "3.1.10 模型输入、输出与边界", 2)
    add_body(doc, "模型输入为任务矩阵、信道概率网格与瞬时增益、服务器带宽/计算/队列状态、终端功率和本地频率、重传上限及目标权重；输出为执行位置向量、带宽矩阵和计算资源矩阵，以及由此导出的各业务指标。该模型不声称预测未来信道，也不把 Alibaba 数据中心轨迹解释为无线观测：轨迹只提供计算负载与机器异构性，无线部分由独立的 3GPP 启发式仿真生成。")

    add_heading(doc, "3.2 RFOTO-ABC 算法设计", 1)
    add_heading(doc, "3.2.1 设计动机与实现框架", 2)
    add_body(doc, "标准 ABC 面向连续向量，直接处理本问题会产生三类浪费：服务器编号与资源键缺乏统一表示；随机邻域忽略链路风险和截止时间；直接连续资源变量需要大量罚项才能满足容量约束。RFOTO-ABC 通过混合编码和确定性解码把每个食源映射为完整可评价的调度方案，再利用风险、可靠候选和公平性信息引导搜索。")
    add_figure(doc, "Fig3-1_RFOTO-ABC_Framework.png", "图3-1  RFOTO-ABC 总体框架（图内标注统一使用英文）")

    add_heading(doc, "3.2.2 混合食源编码", 2)
    add_body(doc, "第 s 个食源由整数执行位置向量 x_s、带宽随机键 v_s 和计算随机键 y_s 组成。随机键不直接代表物理资源，仅决定同一服务器内部的相对份额。")
    add_equation(doc, r"\mathbf{z}_s=[\mathbf{x}_s,\mathbf{v}_s,\mathbf{y}_s],\qquad x_{s,i}\in\{0,1,\ldots,M\}", "3-22")
    add_body(doc, "这种表示将离散迁移和连续份额扰动置于同一候选中，避免把卸载决策和资源分配割裂为两个阶段。带宽键与计算键在搜索中裁剪到 [−5,5]，Softmax 指数进一步裁剪到 [−30,30]，以保证数值稳定。")

    add_heading(doc, "3.2.3 约束保持资源解码", 2)
    add_body(doc, "对服务器 m 上的任务集合 U_m，解码器先为每个任务预留 b^min=0.10 MHz 与 f^min=0.20 GHz，再将剩余资源按温度化 Softmax 分配。")
    add_equation(doc, r"b_{im}=b^{\min}+\left(B_m-|\mathcal{U}_m|b^{\min}\right)\frac{\exp(v_i/\theta_b)}{\sum_{j\in\mathcal{U}_m}\exp(v_j/\theta_b)}", "3-23")
    add_equation(doc, r"f_{im}=f^{\min}+\left(F_m-|\mathcal{U}_m|f^{\min}\right)\frac{\exp(y_i/\theta_f)}{\sum_{j\in\mathcal{U}_m}\exp(y_j/\theta_f)}", "3-24")
    add_body(doc, "若最低资源使服务器可容纳任务数不足，则按 ω_i/τ_i 的紧迫度保留高优先、短截止时间任务，其余任务转为本地执行。随后使用实际带宽插值 q_im 并重新检查最低可靠性；不合格卸载同样转回本地。资源解码因此保证带宽、计算容量和最低可靠性硬约束。")

    add_heading(doc, "3.2.4 可靠候选服务器与候选截断", 2)
    add_body(doc, "搜索前以预计均分带宽计算可靠候选集合。邻域迁移只保留满足门限的服务器，并按瞬时信道增益排序截取 K_c−1 个边缘候选，再加入本地选项。主实验 K_c=4。")
    add_equation(doc, r"\mathcal{M}_i^R=\{m\in\mathcal{M}\mid 1-(1-q_{im})^{K_i}\ge\rho_i^{\min}\}", "3-25")
    add_body(doc, "候选预筛选只用于缩小搜索空间，最终可靠性仍以实际解码带宽复核。当前实现从截断后的可靠候选与本地选项中随机选择迁移位置；论文不把这一操作误写为未实现的边际成本 Softmax。")

    add_heading(doc, "3.2.5 混合种群初始化", 2)
    add_body(doc, "种群规模 SN 默认取 14。首先按紧迫度从高到低处理任务，估计本地与远端时延，并在可靠候选中构造负载感知贪心种子。种群中约 r_g=0.35 的食源在该种子周围扰动，其余食源随机生成，以兼顾起点质量与多样性。")
    add_equation(doc, r"\pi_i=\omega_i\frac{C_i+D_i}{\tau_i}", "3-26")
    add_body(doc, "第 4.9 节的收敛曲线显示，完整算法在首次 14 次评价后已经取得较低目标值，后续改进幅度有限，因此本实现的主要收益来自结构化初始化与可行解码，而非长时间随机游走。")

    add_heading(doc, "3.2.6 风险引导任务选择与邻域", 2)
    add_body(doc, "每次邻域评价先从当前食源选择一个待修改任务。完整算法根据可靠性损失、相对截止时间违约、节点负载代理和效用不足构造风险分数。")
    add_equation(doc, r"\zeta_i=\lambda_1(1-\rho_i)+\lambda_2\xi_i+\lambda_3\widetilde L_{x_i}+\lambda_4(1-u_i)", "3-27")
    add_equation(doc, r"P_i^{\mathrm{risk}}=\frac{\zeta_i+\epsilon}{\sum_j(\zeta_j+\epsilon)}", "3-28")
    add_body(doc, "默认 λ=(0.35,0.30,0.15,0.20)。选中任务后，以 0.55 的概率修改执行位置，否则对其带宽键和计算键加入标准差为 0.7 的高斯扰动。新候选完成解码后，仅在目标值严格下降时替换原食源。因为硬约束由解码器处理，比较阶段无需极大罚系数。")
    add_equation(doc, r"v_i'=\operatorname{clip}(v_i+\epsilon_v,-5,5),\quad y_i'=\operatorname{clip}(y_i+\epsilon_f,-5,5),\quad \epsilon_v,\epsilon_f\sim\mathcal{N}(0,0.7^2)", "3-29")

    add_heading(doc, "3.2.7 公平性感知食源选择", 2)
    add_body(doc, "实现采用交替更新：偶数评价按食源索引轮转，可视为雇佣蜂式覆盖；奇数评价根据目标秩和 Jain 指数选择食源，可视为观察蜂式强化。令 r_s 为从 0 开始的目标秩，则概率为：")
    add_equation(doc, r"P_s^{\mathrm{obs}}=\frac{\exp\left(-2r_s/(SN-1)+\eta_JJ_s\right)}{\sum_k\exp\left(-2r_k/(SN-1)+\eta_JJ_k\right)}", "3-30")
    add_body(doc, "公平性还通过目标中的 w_F(1−J) 进入全局比较。需要强调的是，完整实现并未额外设计一个独立的“弱用户强制迁移”阶段；其公平性影响来自目标函数与观察蜂食源选择。这样的表述与代码一致，也解释了第 4.11 节中公平权重变化效果较小的结果。")

    add_heading(doc, "3.2.8 定向侦察蜂与外部精英", 2)
    add_body(doc, "若食源连续 L=35 次没有改进，则触发侦察。完整算法根据（1−u_i）+ξ_i 定义风险，保留低于 70% 分位的任务，仅重新初始化高风险任务的服务器编号和资源键；标准 ABC 则完全随机重建。")
    add_equation(doc, r"\mathcal{H}_s=\{i\mid (1-u_i)+\xi_i\ge Q_{0.70}\}", "3-31")
    add_body(doc, "全局最优食源保存在种群外部的精英档案中，即使当前种群暂时退化也不会丢失最终最优解。消融结果中 RFOTO-ABC-S 与完整算法相同，说明在当前预算和停滞阈值下侦察触发较少，尚不能把定向侦察作为主要性能来源。")

    add_heading(doc, "3.2.9 时隙热启动", 2)
    add_body(doc, "动态场景中，仍活跃的终端继承上一时隙最优食源的执行位置和资源键；新到达任务随机初始化，失效服务器编号裁剪到当前合法范围。热启动只是初始种群中的一个候选，不改变函数评价预算。")
    add_equation(doc, r"\mathbf{z}^{t,0}=\mathcal{W}(\mathbf{z}_{\mathrm{best}}^{t-1},\mathcal{U}_t,\mathbf{H}_t,\mathbf{Q}_t)", "3-32")
    add_body(doc, "实验结果没有观察到热启动优于冷启动，因此本章只把它定义为可检验机制，不预设其有效。")

    add_heading(doc, "3.2.10 算法伪代码", 2)
    add_code_block(doc, """Algorithm 1  RFOTO-ABC (implemented version)
Input: tasks, channel probability grids, server states, SN, L, FEmax
1  Build reliable candidate sets and a load-aware greedy seed
2  Initialize SN sources using mixed greedy perturbations and random sources
3  Decode all sources with minimum-resource reservation and Softmax allocation
4  Archive the best source; FE <- SN
5  while FE < FEmax:
6      Select a source by round-robin or rank-fairness probability
7      Select a task using reliability/deadline/load/utility risk
8      Mutate its server assignment or its two resource keys
9      Decode, repair, evaluate, and greedily retain the better source
10     If trial >= L, reconstruct only the high-risk tasks
11     Update the external best archive and FE
12 return the decoded external-best schedule""")

    add_heading(doc, "3.2.11 终止条件、公平预算与复杂度", 2)
    add_body(doc, "主实验以函数评价次数 FE_max 而不是迭代数为终止条件。S1–S3 使用 500 次评价，S4–S6 使用 375 次评价；专题实验按场景计算量使用 110–400 次评价。所有随机元启发式在同一场景中使用相同预算，规则型基线只执行一次确定性构造并单独报告墙钟时间。")
    add_equation(doc, r"\mathcal{O}\left(NM+FE_{\max}NK_c\right),\qquad \mathcal{S}=\mathcal{O}(SN\cdot N+NM)", "3-33")
    add_body(doc, "其中 K_c≪M 时，单次邻域只需修改一个任务，但完整解码仍遍历 N 个任务和 M 个服务器。复杂度式给出当前向量化实现的主导量级；实际运行时间还受概率网格插值、Python/NumPy 开销和服务器规模影响。")

    add_heading(doc, "3.2.12 实现—论文章节一致性", 2)
    add_table_caption(doc, "表3-1  RFOTO-ABC 关键机制与实际实现对应关系")
    add_data_table(doc, ["机制", "论文定义", "实际实现", "实验验证"], [
        ["混合编码", "服务器整数编号+两类资源键", "assignment/bandwidth_key/cpu_key", "4.8、4.9"],
        ["资源解码", "最低资源预留+Softmax", "decode_candidate", "4.12、4.14-D"],
        ["可靠性引导", "风险选任务+可靠候选", "mutate_candidate", "4.10、4.14-R"],
        ["公平性机制", "目标公平项+秩/公平选源", "source score", "4.11、4.14-F"],
        ["贪心初始化", "负载感知种子+扰动", "greedy_candidate", "4.9、4.14-G"],
        ["定向侦察", "重构高风险 30% 任务", "trial>=L branch", "4.14-S"],
        ["时隙热启动", "继承存续终端编码", "map_warm", "4.16"],
    ], widths=[2.3, 4.0, 4.7, 4.7], font_size=8.3)
    add_note(doc, "本文统一使用 RFOTO-ABC 作为算法名称，并以实际运行代码所对应的实现为准。")

    path = THESIS / "第3章_方法论_RFOTO-ABC.docx"
    doc.save(path)
    return path


def build_chapter4():
    main = read("exp48_main_comparison.csv")
    d47 = read("exp47_small_reference.csv")
    d410 = read("exp410_reliability_stress.csv")
    d411 = read("exp411_fairness_tradeoff.csv")
    d412 = read("exp412_resource_scarcity.csv")
    d413 = read("exp413_scalability.csv")
    d414 = read("exp414_ablation.csv")
    d416 = read("exp416_dynamic.csv")
    d417 = read("exp417_ood.csv")
    pairs = read("exp418_pairwise.csv")
    stats_json = json.loads((RESULTS / "exp418_statistics.json").read_text(encoding="utf-8"))

    doc = Document()
    configure_document(doc, "RFOTO-ABC 实验结果与分析")
    doc.add_paragraph("4 实验结果与分析", style="Title")
    add_body(doc, "本章依据 RFOTO-ABC_方法论与实验设计.md 的 4.7–4.18 节组织实验。所有数值均来自本地实际运行生成的 CSV/JSON 文件，不补造未运行结果。主对比使用 30 个配对场景实例，专题实验按计算量使用 6–20 次重复；完整实验总运行时间为 1,935.8 s。科研图内文字统一为英文，中文解释与图题保留在正文和图注中。")

    add_heading(doc, "4.1 研究问题与判别标准", 1)
    add_data_table(doc, ["研究问题", "核心判别证据", "对应实验"], [
        ["RQ1：解的绝对质量是否可信？", "小规模最佳已观测值差距；不得误称全局最优", "4.7"],
        ["RQ2：统一预算下是否优于通用元启发式？", "综合目标、业务分量、方差和墙钟时间", "4.8–4.9"],
        ["RQ3：可靠性、公平性与联合资源机制是否有效？", "压力、权衡、资源网格和消融", "4.10–4.15"],
        ["RQ4：动态与分布外场景能否保持优势？", "冷/热启动、规则基线、分布偏移退化", "4.16–4.17"],
        ["RQ5：差异是否具有统计显著性与实际效应？", "Friedman、Wilcoxon-Holm、A12 和置信区间", "4.18"],
    ], widths=[4.4, 7.2, 4.1], font_size=8.5)

    add_heading(doc, "4.2 实验环境与复现设置", 1)
    add_body(doc, "实验在 Windows 11、Python 3.12.13、NumPy 2.5.2、Pandas 3.0.1 环境中运行。随机种子基值为 731000；数据预处理和无线生成的全局种子均固定为 20260820。所有对比算法共享同一场景实例和同一任务/信道输入，避免为不同算法重新采样。")
    add_bullets(doc, [
        "Alibaba Cluster Trace v2018：扫描 batch_task.tar.gz 中 14,295,731 条任务记录，其中 13,289,030 条有效；保存 100,000 条任务蓄水池样本。",
        "机器信息：machine_meta.tar.gz 含 17,592 行和 4,034 台唯一机器；machine_usage.tar.gz 扫描 2,000,000 条有效利用率记录并保存 100,000 条样本。",
        "计算量映射：对 log1p(plan_cpu/100×duration) 做 1%–99% Winsorization，再映射到 0.2–5.0 Gcycle。",
        "无线数据：3.5 GHz、3GPP TR 38.901 启发的 UMi Street Canyon；Rayleigh/Rician/遮挡混合；静态链路 145,200 条，动态链路 300,000 条。",
        "成功概率网格：7 个带宽点（0.1–10 MHz）×5 个 SINR 门限（−3、0、3、6、10 dB）；LOS Rician 链路每个点使用 256 次蒙特卡洛样本。",
    ])
    add_note(doc, "Alibaba 轨迹仅用于计算任务量、机器能力和背景利用率异构性。输入数据量、截止时间、优先级和最低可靠性由场景构造器条件生成，因此实验属于“真实计算轨迹辅助的通信—计算联合仿真”，不是端到端真实 MEC 测量。")

    add_heading(doc, "4.3 场景层级与默认参数", 1)
    add_table_caption(doc, "表4-1  静态无线场景配置")
    add_data_table(doc, ["场景", "N", "M", "区域边长/m", "遮挡概率", "用途"], [
        ["S0", 10, 3, 250, "0.01", "小规模参照"],
        ["S1", 20, 3, 300, "0.02", "低负载稳定信道"],
        ["S2", 50, 5, 400, "0.05", "常规衰落"],
        ["S3", 100, 5, 500, "0.08", "高负载资源竞争"],
        ["S4", 100, 8, 600, "0.25", "强衰落与遮挡"],
        ["S5", 150, 8, 700, "0.12", "大规模异构"],
        ["S6", 200, 10, 800, "0.15", "大规模动态"],
    ], widths=[1.5, 1.3, 1.3, 2.5, 2.2, 6.9], font_size=8.5)
    add_table_caption(doc, "表4-2  RFOTO-ABC 默认算法与模型参数")
    add_data_table(doc, ["参数", "取值", "参数", "取值"], [
        ["种群规模 SN", "14", "放弃阈值 L", "35"],
        ["贪心种子比例 r_g", "0.35", "候选服务器 K_c", "4"],
        ["资源温度 θ_b, θ_f", "0.8, 0.8", "最低带宽/计算", "0.10 MHz / 0.20 GHz"],
        ["风险权重 λ", "0.35,0.30,0.15,0.20", "目标权重 w", "0.25,0.15,0.20,0.25,0.15"],
        ["主实验 FE_max", "500（S1–S3）", "困难场景 FE_max", "375（S4–S6）"],
    ], widths=[3.4, 4.2, 3.4, 4.7], font_size=8.5)

    add_heading(doc, "4.4 对比算法与公平预算", 1)
    add_body(doc, "主实验包含 RFOTO-ABC、Standard-ABC、GA、PSO、DE，以及 Local-only、Random-feasible、Max-SINR、Delay-Greedy、Load-Aware 和 Offload-then-Allocate 六类规则基线。五种元启发式在同一场景内采用相同函数评价上限；规则基线只构造一次方案，其运行时间不能与固定评价预算的群体算法直接等价比较。")
    add_body(doc, "Standard-ABC 删除可靠性/公平性引导、贪心初始化和定向侦察，保留相同的候选表示与解码器，因而反映领域机制而不是编码格式差异。GA、PSO 和 DE 使用相同混合向量解码与同一目标。")

    add_heading(doc, "4.5 评价指标", 1)
    add_body(doc, "除综合目标 F 外，记录平均时延、95% 时延、平均终端能耗、按时完成率、截止时间违约率、平均可靠性、链路失败率、平均传输次数、Jain 指数、低分位用户效用、卸载比例、运行时间与函数评价次数。")
    add_equation(doc, r"\mathrm{ViolationRate}=\frac1N\sum_i\mathbb{I}(T_i>\tau_i),\qquad \mathrm{SuccessRate}=1-\mathrm{ViolationRate}", "4-1")
    add_equation(doc, r"A_{12}=\Pr(F_{\mathrm{RFOTO}}<F_{\mathrm{base}})+\frac12\Pr(F_{\mathrm{RFOTO}}=F_{\mathrm{base}})", "4-2")
    add_body(doc, "式（4-2）采用最小化方向，A12>0.5 表示 RFOTO-ABC 更可能获得更小目标值。所有区间均由实际重复运行计算；图中折线阴影为四分位区间，误差棒为近似 95% 置信区间。")

    add_heading(doc, "4.6 结果审计与完整性", 1)
    add_body(doc, "审计覆盖 13 个 CSV 文件和 1 个统计 JSON。各文件行数与实验设计完全一致：4.7 为 60 行、4.8 为 1,980 行、4.9 为 12,200 个轨迹点、4.10–4.17 合计 2,004 行，4.18 为 5 个两两比较和 6 个平均秩。所有数值列有限，主实验所有解均满足容量、唯一分配和最低可靠性硬约束。")

    add_heading(doc, "4.7 小规模最佳已观测值验证", 1)
    add_body(doc, "S0 使用 N=6、M=2 的受限实例。每个实例用 3,500 次评价的 DE 与 RFOTO-ABC 产生高预算候选，再与 600 次预算下所有比较算法合并，取每个实例的最佳已观测值作为参照。该参照避免负差距，但不是精确求解器给出的全局最优或可验证下界。")
    small_rows = []
    for alg in ["RFOTO-ABC", "Standard-ABC", "GA", "PSO", "DE", "Delay-Greedy"]:
        sd = d47[d47.algorithm == alg]
        small_rows.append([alg, mean_sd(sd.objective, 4), fmt(sd.reference_gap_percent.median(), 2), fmt(sd.reference_gap_percent.mean(), 2), fmt(sd.runtime_s.mean(), 4)])
    add_table_caption(doc, "表4-3  小规模实例相对最佳已观测值的结果")
    add_data_table(doc, ["算法", "目标值", "中位差距/%", "平均差距/%", "时间/s"], small_rows, widths=[3.6, 3.4, 3.0, 3.0, 2.7], font_size=8.5)
    add_figure(doc, "Fig4-1_Small_Scale_Reference.png", "图4-1  小规模实例的最佳已观测值差距与运行时间")
    add_body(doc, "RFOTO-ABC 的平均目标为 0.0751，中位差距 3.41%，优于 Standard-ABC 的 9.19%。GA 的中位差距为 2.75%，但平均差距 26.21% 高于 RFOTO-ABC 的 11.25%，说明其跨实例稳定性较弱。由于未获得可认证下界，该实验支持“接近当前搜索到的最佳值”，不能支持“接近全局最优”。")

    add_heading(doc, "4.8 统一预算主对比", 1)
    agg = main.groupby(["scenario", "algorithm"])
    meta = ["RFOTO-ABC", "Standard-ABC", "GA", "PSO", "DE"]
    rows = [[scene] + [mean_sd(agg.get_group((scene, alg)).objective, 3) for alg in meta] for scene in ["S1", "S2", "S3", "S4", "S5", "S6"]]
    add_table_caption(doc, "表4-4  元启发式算法综合目标（均值±标准差）")
    add_data_table(doc, ["场景"] + meta, rows, widths=[1.4, 2.9, 2.9, 2.5, 2.5, 2.5], font_size=7.8)
    rules = ["RFOTO-ABC", "Delay-Greedy", "Load-Aware", "Max-SINR", "Offload-then-Allocate"]
    rows = [[scene] + [mean_sd(agg.get_group((scene, alg)).objective, 3) for alg in rules] for scene in ["S1", "S2", "S3", "S4", "S5", "S6"]]
    add_table_caption(doc, "表4-5  RFOTO-ABC 与规则型基线综合目标（均值±标准差）")
    add_data_table(doc, ["场景"] + rules, rows, widths=[1.3, 2.7, 3.0, 2.8, 2.7, 3.2], font_size=7.6)
    add_figure(doc, "Fig4-2_Main_Comparison.png", "图4-2  统一函数评价预算下的主对比")

    rf = main[main.algorithm == "RFOTO-ABC"].groupby("scenario").mean(numeric_only=True)
    rf_rows = []
    for scene in ["S1", "S2", "S3", "S4", "S5", "S6"]:
        r = rf.loc[scene]
        rf_rows.append([scene, fmt(r.objective), fmt(r.delay_mean_s), fmt(r.energy_mean_j), fmt(r.violation_rate), fmt(r.reliability_mean, 4), fmt(r.jain, 4), fmt(r.runtime_s)])
    add_table_caption(doc, "表4-6  RFOTO-ABC 业务指标分解")
    add_data_table(doc, ["场景", "F", "时延/s", "能耗/J", "违约率", "可靠性", "Jain", "时间/s"], rf_rows, widths=[1.2, 1.7, 2.0, 2.0, 2.0, 2.2, 2.0, 2.6], font_size=7.8)
    add_body(doc, "相对 Standard-ABC，RFOTO-ABC 在 S1–S6 的综合目标分别降低 43.57%、62.37%、52.20%、59.22%、53.37% 和 52.14%，说明结构化初始化与领域引导对通用 ABC 有稳定增益。相对 Delay-Greedy 的改善为 9.12%–19.82%；相对 Load-Aware 为 1.12%–8.48%，优势明显缩小。")
    add_body(doc, "与 Offload-then-Allocate 比较时，RFOTO-ABC 在 S1、S3、S5、S6 更优，但在 S2 和 S4 分别差 6.86% 和 3.63%。因此不能声称 RFOTO-ABC 在所有场景和所有规则基线上严格占优。规则方法运行时间为毫秒级，而 RFOTO-ABC 从 S1 的 0.530 s 增至 S6 的 1.420 s；算法更适合秒级编排，不适合宣称毫秒级闭环控制。")

    add_heading(doc, "4.9 收敛速度与稳定性", 1)
    add_figure(doc, "Fig4-3_Convergence.png", "图4-3  S2、S4、S6 的函数评价收敛曲线（中位数与四分位区间）")
    add_body(doc, "RFOTO-ABC 在初始化种群完成后已经达到接近最终的目标值，S2、S4 和 S6 的后续曲线几乎水平；GA、PSO 和 DE 则在预算内持续下降但最终仍明显较差。这说明当前版本的性能主要来自负载感知贪心种子、可靠性过滤和可行解码。曲线不能被解读为邻域搜索本身带来大幅持续改进。")
    add_body(doc, "Standard-ABC 在 S2–S6 的下降幅度也较小且终值偏高，表明随机初始化与随机任务修改在有限评价预算下难以迅速发现高卸载率、低时延的结构。RFOTO-ABC 的早期优势有利于动态预算，但也提示后续搜索算子仍有改进空间。")

    add_heading(doc, "4.10 可靠性压力测试", 1)
    rel = d410.groupby(["additional_blockage_probability", "algorithm"]).mean(numeric_only=True)
    rel_rows = []
    for level in [0.0, 0.2, 0.4]:
        for alg in ["RFOTO-ABC", "RFOTO-ABC-R", "Standard-ABC", "Max-SINR"]:
            r = rel.loc[(level, alg)]
            rel_rows.append([fmt(level, 1), alg, fmt(r.objective), fmt(r.violation_rate), fmt(r.reliability_mean, 4), fmt(r.attempts_mean)])
    add_table_caption(doc, "表4-7  代表性遮挡等级下的可靠性压力结果")
    add_data_table(doc, ["附加遮挡", "算法", "F", "违约率", "平均可靠性", "尝试次数"], rel_rows, widths=[2.0, 3.4, 2.0, 2.4, 3.0, 2.9], font_size=8.0)
    add_figure(doc, "Fig4-4_Reliability_Stress.png", "图4-4  可靠性压力下的目标、违约率和传输尝试次数")
    add_body(doc, "随着附加遮挡由 0 增至 0.4，RFOTO-ABC 的目标从 0.2695 增至 0.7525，截止时间违约率显著上升，平均传输尝试次数从约 1.02 增至约 1.58，说明压力变量确实形成有效退化。完整算法与 RFOTO-ABC-R 的曲线几乎重合，在最高压力下目标仅相差约 0.0003；Max-SINR 也接近。因而当前实验没有证明风险引导在极端遮挡下带来显著独立增益。")
    add_body(doc, "Standard-ABC 的平均可靠性反而更高，但其目标和违约率更差，原因是它更多保留本地执行，而本地可靠性被定义为 1。该结果说明仅报告平均可靠性会产生误导，必须与时延、违约率和卸载比例联合解释。")

    add_heading(doc, "4.11 公平性—效率权衡", 1)
    fair = d411.groupby("w_fairness").mean(numeric_only=True)
    fair_rows = []
    for w in [0, 0.05, 0.10, 0.20, 0.30, 0.40]:
        r = fair.loc[w]
        fair_rows.append([fmt(w, 2), fmt(r.jain, 5), fmt(r.delay_mean_s, 4), fmt(r.energy_mean_j, 5), fmt(r.utility_p05, 4)])
    add_table_caption(doc, "表4-8  公平权重变化下的实际业务指标")
    add_data_table(doc, ["w_F", "Jain", "时延/s", "能耗/J", "5%效用"], fair_rows, widths=[2.0, 3.1, 3.1, 3.3, 4.2], font_size=8.5)
    add_figure(doc, "Fig4-5_Fairness_Efficiency.png", "图4-5  Jain 指数与效率/低分位效用关系")
    add_body(doc, "Jain 指数仅在 0.97670–0.97715 之间变化，说明默认解已经高度均衡，改变 w_F 没有形成明显的公平性—效率前沿。w_F 从 0 增至 0.4 时，平均时延变化 −0.39%，能耗变化 +0.62%，5% 分位效用提高 1.24%。这些差异方向合理但幅度很小，不能据此宣称公平机制带来大幅改善。不同 w_F 下的综合目标因权重定义不同，不适合横向直接排序。")

    add_heading(doc, "4.12 无线与计算资源稀缺性", 1)
    resource = d412.groupby(["bandwidth_scale", "cpu_scale"]).mean(numeric_only=True)
    resource_rows = []
    for b, f in [(0.5, 0.5), (1.0, 1.0), (1.5, 1.5), (0.5, 1.5), (1.5, 0.5)]:
        r = resource.loc[(b, f)]
        resource_rows.append([fmt(b, 2), fmt(f, 2), fmt(r.objective), fmt(r.delay_mean_s), fmt(r.violation_rate), fmt(r.offload_rate)])
    add_table_caption(doc, "表4-9  代表性带宽—计算缩放组合")
    add_data_table(doc, ["η_B", "η_F", "F", "时延/s", "违约率", "卸载率"], resource_rows, widths=[1.8, 1.8, 2.3, 3.0, 3.1, 3.7], font_size=8.5)
    add_figure(doc, "Fig4-6_Resource_Scarcity.png", "图4-6  带宽与计算资源缩放热力图")
    add_body(doc, "双重稀缺（η_B=η_F=0.5）时，平均时延 1.147 s、违约率 0.561、卸载率 0.504；默认资源下分别为 0.819 s、0.274 和 0.691；双重充足（1.5,1.5）时改善到 0.660 s、0.149 和 0.768。热力图显示带宽从 0.5 增至 1.5 对三项指标均有持续改善，而计算资源提升也有效但在高带宽区更明显，证明通信与计算侧存在耦合瓶颈。")

    add_heading(doc, "4.13 规模扩展与计算开销", 1)
    scale = d413.groupby(["n_users", "algorithm"]).mean(numeric_only=True)
    scale_rows = []
    for n, m in [(20, 3), (50, 5), (100, 5), (150, 8), (200, 10)]:
        a = scale.loc[(n, "RFOTO-ABC")]
        b = scale.loc[(n, "Standard-ABC")]
        c = scale.loc[(n, "Delay-Greedy")]
        scale_rows.append([n, m, fmt(a.objective), fmt(a.runtime_s), fmt(b.objective), fmt(c.objective), fmt(c.runtime_s, 4)])
    add_table_caption(doc, "表4-10  规模扩展结果")
    add_data_table(doc, ["N", "M", "RFOTO F", "RFOTO/s", "ABC F", "Greedy F", "Greedy/s"], scale_rows, widths=[1.3, 1.3, 2.5, 2.5, 2.5, 2.7, 2.9], font_size=8.0)
    add_figure(doc, "Fig4-7_Scalability.png", "图4-7  终端规模对目标值和运行时间的影响")
    add_body(doc, "RFOTO-ABC 的平均运行时间从 N=20 时的 0.336 s 增至 N=200 时的 1.191 s，约增长 3.54 倍，明显低于用户数的 10 倍增长，反映向量化解码和候选截断的作用。目标由 0.137 增至 0.372，主要是资源竞争和截止时间违约增加，而非仅由计算开销引起。规则贪心始终在 0.001–0.009 s 范围，适合更严格的实时要求。")

    add_heading(doc, "4.14 消融实验", 1)
    abl = d414.groupby("algorithm").mean(numeric_only=True)
    base = abl.loc["RFOTO-ABC", "objective"]
    abl_rows = []
    for alg in ["RFOTO-ABC", "RFOTO-ABC-R", "RFOTO-ABC-F", "RFOTO-ABC-D", "RFOTO-ABC-G", "RFOTO-ABC-S", "RFOTO-ABC-RF", "RFOTO-ABC-DG"]:
        r = abl.loc[alg]
        abl_rows.append([alg, fmt(r.objective), f"{100*(r.objective/base-1):+.2f}", fmt(r.violation_rate), fmt(r.jain, 4), fmt(r.runtime_s)])
    add_table_caption(doc, "表4-11  RFOTO-ABC 消融结果")
    add_data_table(doc, ["版本", "F", "相对变化/%", "违约率", "Jain", "时间/s"], abl_rows, widths=[3.3, 2.1, 2.8, 2.4, 2.5, 2.6], font_size=8.0)
    add_figure(doc, "Fig4-8_Ablation.png", "图4-8  模块消融对目标、违约率和公平性的影响")
    add_body(doc, "取消贪心初始化（G）使目标恶化 117.68%，与去除资源解码和初始化（DG）共同恶化 83.20%，证明结构化初始解是当前实现的核心。去公平项与公平选源（F）使目标恶化 16.37%，R 与 F 同时去除恶化 17.58%；单独去可靠性风险引导（R）只恶化 0.45%。")
    add_body(doc, "RFOTO-ABC-S 与完整算法结果相同，说明侦察机制在当前 L 和 FE_max 下没有可观贡献。更重要的是，RFOTO-ABC-D（用等额带宽/计算分配替换 Softmax 随机键解码）反而降低目标 8.93%，并改善违约率与 Jain 指数。这是明确的反例：当前资源键搜索尚未优于简单均分，论文不能把 Softmax 解码写成已经被消融验证的优势。后续应比较解析资源分配或自适应温度，而不是隐藏这一结果。")

    add_heading(doc, "4.15 参数敏感性", 1)
    add_figure(doc, "Fig4-9_Sensitivity.png", "图4-9  八类参数的一维敏感性（中位数与四分位区间）")
    add_body(doc, "种群规模、放弃阈值、候选服务器数、可靠性风险权重和公平选择强度在测试范围内几乎形成平台，原因是高质量贪心种子主导最终解。贪心比例在 0.55 附近出现较低中位目标，但区间重叠较大。")
    add_body(doc, "资源温度从 0.4 提高到 1.6 时目标明显下降，说明过度尖锐的 Softmax 会造成资源集中；这一结果与 RFOTO-ABC-D 的均分优势相互支持。目标可靠性权重提高时综合目标下降，但不同权重下目标定义发生变化，不能把该趋势解释为同一标尺上的算法改进。默认参数附近不存在极窄尖峰，整体对多数搜索参数不敏感。")

    add_heading(doc, "4.16 动态任务到达与热启动", 1)
    dyn = d416.groupby("algorithm").mean(numeric_only=True)
    dyn_rows = []
    for alg in ["Cold-RFOTO", "Warm-RFOTO", "Standard-ABC", "Delay-Greedy", "Max-SINR"]:
        r = dyn.loc[alg]
        dyn_rows.append([alg, fmt(r.objective, 4), fmt(r.violation_rate, 4), fmt(r.runtime_s, 4), fmt(r.assignment_changes, 2)])
    add_table_caption(doc, "表4-12  动态 150 时隙的平均结果")
    add_data_table(doc, ["算法", "F", "违约率", "单时隙时间/s", "分配变化"], dyn_rows, widths=[3.8, 2.4, 2.8, 3.4, 3.3], font_size=8.3)
    add_figure(doc, "Fig4-10_Dynamic_Warm_Start.png", "图4-10  动态时隙目标、决策时间与热启动分配变化")
    add_body(doc, "Warm-RFOTO 的平均目标 0.2711，略差于 Cold-RFOTO 的 0.2707（约 0.16%）；运行时间 0.3116 s 也略高于 0.3082 s。热启动平均产生 17.6 次存续终端服务器分配变化，未体现更稳定计划。Max-SINR 以 0.2648 的目标和 0.0020 s 的时间成为本动态设置下最佳方法。")
    add_body(doc, "因此本实验拒绝“热启动必然提高质量或速度”的预设。可能原因是相邻时隙的信道/活跃集合变化较大，且上一时隙编码仅作为一个候选，未进行资源键重标定。后续若需主张热启动优势，应增加不同状态相关性、预算和映射策略实验。")

    add_heading(doc, "4.17 分布外鲁棒性", 1)
    ood = d417.groupby(["ood_case", "algorithm"]).mean(numeric_only=True)
    case_names = [
        ("in_distribution", "分布内"),
        ("bursty_heavy_load", "突发重载"),
        ("strong_server_heterogeneity", "强服务器异构"),
        ("channel_estimation_shift", "信道估计偏移"),
    ]
    ood_rows = []
    for key, label in case_names:
        a = ood.loc[(key, "RFOTO-ABC")].objective
        b = ood.loc[(key, "Standard-ABC")].objective
        c = ood.loc[(key, "Delay-Greedy")].objective
        ood_rows.append([label, fmt(a), fmt(b), fmt(c), fmt(100*(b-a)/b, 1), fmt(100*(c-a)/c, 1)])
    add_table_caption(doc, "表4-13  分布外场景综合目标与相对改善")
    add_data_table(doc, ["场景", "RFOTO", "ABC", "Greedy", "对ABC改善/%", "对Greedy改善/%"], ood_rows, widths=[3.4, 2.0, 2.0, 2.0, 3.1, 3.2], font_size=8.2)
    add_figure(doc, "Fig4-11_OOD_Robustness.png", "图4-11  分布内与三类分布偏移下的综合目标")
    add_body(doc, "RFOTO-ABC 在四类测试中均优于 Standard-ABC 和 Delay-Greedy。对 Standard-ABC 的改善约 33.4%–64.0%，对 Delay-Greedy 的改善约 4.1%–15.3%。但其绝对目标相对分布内仍显著退化：突发重载、强异构和信道偏移分别提高约 99%、91% 和 173%。因此更准确的结论是“相对排序具有一定鲁棒性”，而不是“性能对分布偏移不敏感”。")

    add_heading(doc, "4.18 统计检验", 1)
    add_body(doc, f"以场景×重复为配对区组，共 180 个完整区组、6 种算法。Friedman 检验统计量为 {stats_json['friedman_statistic']:.3f}，p={stats_json['friedman_p']:.3e}，拒绝算法总体排名相同的原假设。RFOTO-ABC 平均秩 1.044，Delay-Greedy 2.050，GA 2.906，Standard-ABC 4.000，PSO 5.050，DE 5.950。")
    stat_rows = []
    for _, r in pairs.iterrows():
        stat_rows.append([
            r.comparison.replace("RFOTO-ABC vs ", "vs "),
            f"{r.p_raw:.2e}",
            f"{r.p_holm:.2e}",
            "是" if int(r.reject_0_05) else "否",
            fmt(r.a12_rfoto_smaller, 3),
            f"[{r.a12_ci_low:.3f}, {r.a12_ci_high:.3f}]",
        ])
    add_table_caption(doc, "表4-14  Wilcoxon-Holm 检验与 Vargha–Delaney 效应量")
    add_data_table(doc, ["比较", "p_raw", "p_Holm", "拒绝H0", "A12", "95% CI"], stat_rows, widths=[3.9, 2.5, 2.5, 2.0, 2.0, 2.8], font_size=7.8)
    add_figure(doc, "Fig4-12_Statistical_Ranks_Effect_Sizes.png", "图4-12  Friedman 平均秩与 RFOTO-ABC 的 A12 效应量")
    add_body(doc, "所有 Holm 校正比较均显著。RFOTO-ABC 相对 Standard-ABC、GA、PSO、DE 和 Delay-Greedy 的 A12 分别为 0.907、0.808、0.989、1.000 和 0.641。前四项为大效应；对 Delay-Greedy 的效应较中等，95% CI 为 [0.582,0.698]，与主结果中规则基线更接近的现象一致。统计显著性不改变前述场景级反例：主表中某些规则基线仍可在特定场景超过 RFOTO-ABC。")

    add_heading(doc, "4.19 综合讨论", 1)
    add_heading(doc, "4.19.1 得到支持的结论", 2)
    add_bullets(doc, [
        "在统一评价预算下，RFOTO-ABC 稳定优于 Standard-ABC、GA、PSO 和 DE，且统计检验给出显著、大效应的优势。",
        "贪心初始化、可靠候选约束与可行解码共同提供高质量早期方案，使算法适合秒级资源编排。",
        "在资源稀缺、规模扩展和三类分布偏移下，RFOTO-ABC 的相对排序总体保持。",
        "综合目标优势主要来自更低时延、较低截止时间违约和较高用户效用，而非单纯追求平均可靠性。",
    ])
    add_heading(doc, "4.19.2 未得到支持或存在反例的结论", 2)
    add_bullets(doc, [
        "4.7 没有精确求解器或可认证下界，不能声称接近全局最优。",
        "可靠性风险引导的独立增益较小；完整算法与 RFOTO-ABC-R 在压力测试和消融中非常接近。",
        "Softmax 资源键解码未优于等额分配，RFOTO-ABC-D 反而改善目标 8.93%。",
        "公平权重没有形成明显权衡前沿，Jain 指数变化不足 0.0005。",
        "定向侦察消融无变化，热启动没有改善质量、速度或稳定性。",
        "S2、S4 中 Offload-then-Allocate 超过 RFOTO-ABC；动态实验中 Max-SINR 最优。",
    ])
    add_heading(doc, "4.19.3 有效性威胁", 2)
    add_body(doc, "内部有效性方面，RFOTO-ABC 的贪心种子过强，使多数敏感性曲线和收敛曲线近乎水平，后续搜索贡献难以分离；动态状态生成虽然包含相关高/低负载转换，但不是完整 MMPP 到达模型。构念有效性方面，综合目标依赖给定权重，不同公平或可靠性权重下的 F 不可直接横向比较。外部有效性方面，无线数据为 3GPP 启发仿真而非真实基站测量，Alibaba 轨迹也来自数据中心而非 MEC 端侧。统计结论仅覆盖当前 30 个实例、当前随机种子体系与当前算法参数。")
    add_body(doc, "这些限制不否定统一预算下的相对结果，但限定了可推广范围。下一步优先级应为：引入可认证小规模求解器；以解析或凸近似资源分配替换随机键；重新设计能从热启动受益的局部搜索；在真实无线轨迹或链路测量上复验。")

    path = THESIS / "第4章_实验结果与分析.docx"
    doc.save(path)
    return path


def write_research_artifacts(ch3, ch4):
    (RESEARCH / "source_ledger.md").write_text("""# Source and provenance

| Source | Provenance | Use |
|---|---|---|
| RFOTO-ABC_方法论与实验设计.md | User workspace design document | Structure, model, required experiments |
| Alibaba Cluster Trace v2018 archives | User-selected batch_task, machine_meta, machine_usage | Workload and machine heterogeneity |
| Processed Alibaba profiles | Local deterministic preprocessing | Reproducible task/server profiles |
| Wireless generated_v1 | Local 3GPP-inspired Rayleigh/Rician generator | Static and dynamic channel states |
| process/results files | Actual local experiment execution | Every quantitative Chapter 4 result |
| process/figures files | Matplotlib scientific-figure workflow | English-only figure internals |

# Epistemic status

- Quantitative claims are computed from saved experiment files.
- Section 4.7 uses a best-observed reference, not a certified optimum.
- The wireless dataset is simulated; Alibaba traces are not radio measurements.
- Negative ablations and dynamic results are retained rather than rewritten as successes.
""", encoding="utf-8")

    (RESEARCH / "dialectical_argument_map.md").write_text("""# Object and scope

Joint task offloading and radio/compute allocation under finite retransmission, SLA violation, and service fairness.

# Dominant expectation

Domain-guided ABC should outperform generic metaheuristics under a matched evaluation budget.

# Contradiction or competing explanation

Observed gains may be driven mainly by the greedy seed and feasible decoder; simple allocation or channel rules may be competitive.

# Mechanism

Reliable candidate filtering, mixed initialization, constraint-preserving allocation, risk-guided task selection, and rank/fairness source selection.

# Conditions

The conclusion is bounded to generated S0-S6 scenarios, Alibaba-derived compute profiles, and tested FE budgets.

# Discriminating evidence

Convergence, ablations, reliability/fairness sweeps, dynamic comparison, OOD cases, and paired statistics.

# Bounded synthesis

RFOTO-ABC robustly beats generic metaheuristics, but its resource-key decoder, directed scout, and warm start are not independently validated.
""", encoding="utf-8")

    (RESEARCH / "claim_evidence_matrix.md").write_text("""# Claim-evidence matrix

| Claim | Evidence | Boundary |
|---|---|---|
| RFOTO-ABC beats generic metaheuristics | 4.8 and 4.18 | Current scenarios and FE budgets |
| Greedy initialization is central | 4.9 and 4.14-G | Does not isolate every interaction |
| Resource scarcity is joint | 4.12 heatmaps | Utilization not directly instrumented |
| OOD relative ranking persists | 4.17 | Absolute degradation remains large |
| Warm start is beneficial | Not supported; 4.16 is negative | Requires redesign |
| Softmax resource keys are beneficial | Contradicted by RFOTO-ABC-D | Equal allocation performed better |
""", encoding="utf-8")

    (RESEARCH / "section_blueprints.md").write_text("""# Section blueprints

- Chapter 3 defines the object, derives metrics, states hard/soft constraints, then describes only implemented mechanisms.
- Chapter 4 leads each experiment with its discriminating question, shows the display, then interprets positive and negative evidence.

# Introduction promises

The final chapters promise reproducibility, matched budgets, complete component metrics, and bounded conclusions rather than universal optimality.
""", encoding="utf-8")

    (RESEARCH / "rewrite_matrix.md").write_text("""# Rewrite matrix

| Design-language risk | Final treatment |
|---|---|
| Calling 4.7 an exact optimum test | Renamed to best-observed reference |
| Claiming candidate-cost Softmax moves | Replaced with actual truncated random move |
| Claiming direct-variable penalty ablation | RFOTO-ABC-D is equal allocation |
| Claiming warm-start benefit | Reported as unsupported |
| Claiming all baselines are beaten | Counterexamples retained |
| Chinese text inside figures | All figure internals regenerated in English |
""", encoding="utf-8")

    (RESEARCH / "final_audit.md").write_text(f"""# Scientific integrity

All numerical results in {ch4.name} trace to process/results; no value is invented. Negative findings are explicit.

# Argument closure

Chapter 3 mechanisms are mapped to code and Chapter 4 experiments. Unsupported mechanisms are not elevated to contributions.

# Display-first language

Every major result subsection contains a table or figure before the strongest inference. Figure internals are English-only.

# Unresolved items

- No certified exact optimum/lower bound for 4.7.
- No real wireless measurement dataset.
- No peak-memory or direct resource-utilization instrumentation.
- Resource decoder and warm start require redesign.

Generated deliverables: {ch3.name}, {ch4.name}.
""", encoding="utf-8")


def main():
    ch3 = build_chapter3()
    ch4 = build_chapter4()
    write_research_artifacts(ch3, ch4)
    print(ch3)
    print(ch4)


if __name__ == "__main__":
    main()
