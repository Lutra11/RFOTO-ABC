#!/usr/bin/env python3
"""Make newly appended captions/notes in the Chinese 4.1--4.4 DOCX fully Chinese."""

from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from docx.shared import Pt


PATH = Path(r"C:\RFOTO-ABC\thesis\RFOTO-AB_实验结果分析4.1-4.4_Telecommunication_Systems_中文版.docx")


def set_run_font(run, size: float | None = None) -> None:
    run.font.name = "Times New Roman"
    run._element.rPr.rFonts.set(qn("w:ascii"), "Times New Roman")
    run._element.rPr.rFonts.set(qn("w:hAnsi"), "Times New Roman")
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    if size is not None:
        run.font.size = Pt(size)


def replace_para_text(paragraph, text: str) -> None:
    for run in paragraph.runs:
        run.text = ""
    run = paragraph.add_run(text)
    set_run_font(run, size=9.0)


def main() -> None:
    doc = Document(str(PATH))
    replacements = {
        "图4-5  Boundary-case diagnosis for S2 and S4": "图4-5  S2/S4边界场景诊断（图中文字为英文）",
        "图4-6  Ablation anomaly diagnosis": "图4-6  消融异常诊断（图中文字为英文）",
        "可放入正文的建议表述：These results do not support a monotonic contribution claim for every module. Instead, they identify the conditions under which the expressive resource decoder should be regularized or simplified.": (
            "可放入正文的建议表述：这些结果不支持“每个模块都具有单调正贡献”的表述。更稳妥的写法是：补充诊断识别了表达能力更强的资源解码器需要正则化或简化的条件。"
        ),
    }
    changed = 0
    for p in doc.paragraphs:
        text = p.text.strip()
        if text in replacements:
            replace_para_text(p, replacements[text])
            changed += 1
    doc.save(str(PATH))
    print(f"updated {changed} paragraphs in {PATH}", flush=True)


if __name__ == "__main__":
    main()
