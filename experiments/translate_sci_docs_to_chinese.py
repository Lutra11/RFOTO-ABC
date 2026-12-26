#!/usr/bin/env python3
"""Create Chinese DOCX versions of the SCI experimental-result documents."""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
THESIS = ROOT / "thesis"

MAIN_SRC = THESIS / "RFOTO-AB_Experimental_Results_4.1-4.4_Telecommunication_Systems.docx"
SUPP_SRC = THESIS / "RFOTO-AB_Supplementary_Material_Telecommunication_Systems.docx"

MAIN_OUT = THESIS / "RFOTO-AB_实验结果分析4.1-4.4_Telecommunication_Systems_中文版.docx"
SUPP_OUT = THESIS / "RFOTO-AB_补充材料_Telecommunication_Systems_中文版.docx"


TEXT_MAP = {
    # Main document title block and section headings.
    "Experimental Results and Analysis": "实验结果与分析",
    "SCI-style Section 4.1-4.4 draft for Telecommunication Systems": "面向 Telecommunication Systems 的 SCI 风格第 4.1-4.4 节中文稿",
    "4.1 Overall Performance and Statistical Significance": "4.1 综合性能对比与统计显著性分析",
    "4.2 Solution Quality and Convergence Behavior": "4.2 解质量与收敛行为分析",
    "4.3 Scalability Analysis": "4.3 可扩展性分析",
    "4.4 Robustness and Resource-Condition Analysis": "4.4 鲁棒性与资源条件分析",
    "RFOTO-AB experimental results": "RFOTO-AB 实验结果",

    # Main prose.
    "This experiment tests whether the proposed RFOTO-AB optimizer reduces the composite scheduling objective under matched evaluation conditions. Table 1 summarizes the mean objective reduction in six representative scenarios. RFOTO-AB consistently outperforms Standard-ABC, with reductions from 43.6% to 62.4%, and also improves over Delay-Greedy by 9.1% to 19.8%. The advantage is not universal against every deterministic rule: Offload-then-Allocate remains slightly better in S2 and S4. The main conclusion is therefore an overall system-level advantage rather than unconditional dominance in every scenario.": "该实验检验 RFOTO-AB 是否能够在匹配的评价条件下降低综合调度目标。表 1 汇总了六个代表性场景中的平均目标值改进。RFOTO-AB 相比 Standard-ABC 始终取得更低目标值，降幅为 43.6%-62.4%；相比 Delay-Greedy 也有 9.1%-19.8% 的改进。该优势并非对所有确定性规则都无条件成立：Offload-then-Allocate 在 S2 和 S4 中仍略优。因此，本节支持的是系统层面的整体优势，而不是所有场景下的绝对支配。",
    "The ranking-based statistical analysis strengthens this interpretation. Across 180 paired evaluation blocks and six algorithms, the Friedman test gives a statistic of 881.517 with p = 2.66e-188. RFOTO-AB obtains the best mean rank (1.044), followed by Delay-Greedy (2.050). Holm-corrected Wilcoxon comparisons reject equality between RFOTO-AB and every reported comparator. The Vargha-Delaney A12 effect size is large against Standard-ABC (0.907) and moderate against Delay-Greedy (0.641), indicating that the strongest rule baseline remains competitive even though RFOTO-AB is statistically favored.": "基于秩的统计分析进一步支持上述判断。在 180 个配对评价块和 6 种算法上，Friedman 检验统计量为 881.517，p = 2.66e-188。RFOTO-AB 获得最优平均秩 1.044，其次为 Delay-Greedy 的 2.050。经 Holm 校正的 Wilcoxon 配对比较均拒绝 RFOTO-AB 与各比较算法性能相同的原假设。Vargha-Delaney A12 效应量显示，RFOTO-AB 相对 Standard-ABC 的优势较大（0.907），相对 Delay-Greedy 的优势为中等水平（0.641），说明最强规则基线仍具有竞争力，但 RFOTO-AB 在统计意义上占优。",
    "The small-scale reference test asks whether the optimizer is merely better than weak baselines or whether it approaches the best values observed under a higher-budget search. RFOTO-AB reaches a mean objective of 0.0751 and a median reference gap of 3.41%. Standard-ABC has a median gap of 9.19%, while GA has a slightly smaller median gap but a much larger mean gap, indicating less stable behavior across cases. Because the reference is the best observed value rather than a certified lower bound, the result supports near-best-observed quality, not global optimality.": "小规模参考实验用于判断算法只是优于较弱基线，还是能够接近高预算搜索下观测到的最优目标值。RFOTO-AB 的平均目标值为 0.0751，中位参考差距为 3.41%。Standard-ABC 的中位差距为 9.19%；GA 的中位差距略小，但平均差距明显更大，说明其跨实例稳定性较弱。由于该参考值是最佳观测值，而不是经过证明的下界或全局最优值，因此该结果支持“接近最佳观测解”的结论，而不支持“达到全局最优”的结论。",
    "The convergence checkpoints clarify the source of this behavior. RFOTO-AB is already close to its final median objective at 20% of the budget, whereas GA, PSO, and DE continue improving but remain substantially above RFOTO-AB at the full budget. This pattern is consistent with the proposed structured initialization and feasibility-preserving decoding, but it also means that the experiment supports the value of the initial solution structure more strongly than it supports a large late-stage search gain.": "收敛检查点进一步解释了这一现象。RFOTO-AB 在 20% 优化预算处已经接近最终中位目标值，而 GA、PSO 和 DE 虽然后续仍持续下降，但在完整预算下仍明显高于 RFOTO-AB。该模式与结构化初始化和可行性保持解码的设计预期一致；同时也意味着，当前实验更强地支持初始解结构的价值，而不是证明后期搜索带来了大幅额外增益。",
    "The scalability test evaluates whether the method remains operational as the number of users increases. When the number of users grows from 20 to 200, RFOTO-AB runtime increases from 0.336 s to 1.191 s, a 3.54x increase for a tenfold increase in user count. The rule-based baselines are still orders of magnitude faster, but RFOTO-AB remains in a second-level scheduling range while maintaining a lower objective than Standard-ABC and Delay-Greedy across all tested scales.": "可扩展性实验评估用户规模增大时算法是否仍具备可运行性。当用户数从 20 增加到 200 时，RFOTO-AB 的运行时间从 0.336 s 增加到 1.191 s，用户数增加 10 倍时运行时间约增加 3.54 倍。规则基线仍然快若干数量级，但 RFOTO-AB 在所有测试规模下均保持低于 Standard-ABC 和 Delay-Greedy 的目标值，并处于秒级调度范围。",
    "The robustness analysis separates relative ranking from absolute degradation. Under bursty heavy load, strong server heterogeneity, and channel-estimation shift, RFOTO-AB remains better than Standard-ABC and Delay-Greedy in objective value. However, the absolute objective increases substantially relative to the in-distribution case, especially under channel-estimation shift. The supported claim is therefore relative robustness under tested distribution shifts, not invariance to distribution shift.": "鲁棒性分析区分了相对排序和绝对退化。在突发重载、强服务器异构和信道估计偏移条件下，RFOTO-AB 的目标值仍优于 Standard-ABC 和 Delay-Greedy。然而，相比同分布场景，其绝对目标值明显升高，尤其在信道估计偏移下退化更为突出。因此，当前证据支持的是在测试分布偏移条件下的相对鲁棒性，而不是对分布偏移不敏感。",
    "The resource-condition experiment verifies that the model responds to communication and computation bottlenecks in a physically interpretable way. Scarce bandwidth and CPU resources increase delay and violation rate and reduce the offloading rate. When both resources are abundant, the objective and violation rate decrease while the offloading rate rises. This experiment mainly establishes operating boundaries and model validity; it should not be interpreted as an additional algorithm-superiority test because no external baseline is varied in the same table.": "资源条件实验验证模型是否能对通信与计算瓶颈产生符合物理直觉的响应。带宽和 CPU 资源稀缺会增加时延和违约率，并降低卸载率；当两类资源均较充足时，目标值和违约率下降，卸载率上升。该实验主要用于刻画运行边界和验证模型合理性，不应被解释为额外的算法优越性实验，因为该表中没有同时改变外部基线。",

    # Main captions.
    "Table 1. Main performance comparison across six scenarios.": "表 1. 六个场景下的主性能对比。",
    "Fig. 1. Main comparison of objective values and system metrics across scenarios.": "图 1. 不同场景下目标值与系统指标的主对比。",
    "Table 2. Friedman average ranks.": "表 2. Friedman 平均秩。",
    "Table 3. Holm-corrected pairwise tests and Vargha-Delaney A12 effect sizes.": "表 3. Holm 校正配对检验与 Vargha-Delaney A12 效应量。",
    "Fig. 2. Statistical ranks and RFOTO-AB effect sizes against competing algorithms.": "图 2. 统计秩及 RFOTO-AB 相对竞争算法的效应量。",
    "Table 4. Small-scale comparison against the best observed reference.": "表 4. 小规模问题中相对最佳观测参考值的比较。",
    "Fig. 3. Small-scale best-observed reference comparison.": "图 3. 小规模最佳观测参考值比较。",
    "Table 5. Average median objective at convergence checkpoints over S2, S4, and S6.": "表 5. S2、S4 和 S6 中收敛检查点处的平均中位目标值。",
    "Fig. 4. Convergence trajectories under matched optimization budgets.": "图 4. 匹配优化预算下的收敛轨迹。",
    "Table 6. Scalability of RFOTO-AB against Standard-ABC and Delay-Greedy.": "表 6. RFOTO-AB 相对 Standard-ABC 和 Delay-Greedy 的可扩展性。",
    "Fig. 5. Scalability of objective value and runtime with increasing user population.": "图 5. 用户规模增大时目标值与运行时间的可扩展性。",
    "Table 7. Out-of-distribution robustness summary.": "表 7. 分布外鲁棒性汇总。",
    "Fig. 6. Out-of-distribution robustness under load, heterogeneity, and channel-shift conditions.": "图 6. 负载、异构性和信道偏移条件下的分布外鲁棒性。",
    "Table 8. RFOTO-AB behavior under selected bandwidth and CPU resource scales.": "表 8. 不同带宽和 CPU 资源缩放条件下的 RFOTO-AB 行为。",
    "Fig. 7. Resource scarcity effects on objective value, delay, violation, and offloading rate.": "图 7. 资源稀缺性对目标值、时延、违约率和卸载率的影响。",

    # Supplement title block and headings.
    "Supplementary Material": "补充材料",
    "Online Resource 1: Additional RFOTO-AB experimental analyses": "在线资源 1：RFOTO-AB 补充实验分析",
    "S1 Reliability Stress Test": "S1 可靠性压力测试",
    "S2 Fairness-Efficiency Trade-off": "S2 公平性-效率权衡",
    "S3 Ablation Study": "S3 消融实验",
    "S4 Parameter Sensitivity": "S4 参数敏感性分析",
    "S5 Dynamic Tasks and Warm Start": "S5 动态任务与热启动",
    "RFOTO-AB supplementary experiments": "RFOTO-AB 补充实验",

    # Supplement prose.
    "This test increases the additional blockage probability to examine whether RFOTO-AB remains stable under impaired wireless reliability. Objective value, violation rate, and repeated-transmission attempts all increase as blockage becomes stronger. The comparison between RFOTO-AB and RFOTO-AB-R is nearly identical, so the current evidence does not support a strong independent contribution from the reliability-risk guidance module.": "该测试通过提高额外阻塞概率来检验 RFOTO-AB 在无线可靠性受损时是否保持稳定。随着阻塞增强，目标值、违约率和重复传输尝试次数均上升。RFOTO-AB 与 RFOTO-AB-R 的结果几乎相同，因此当前证据不支持可靠性风险引导模块具有强独立贡献。",
    "The fairness-weight sweep shows that Jain's index remains high and nearly flat across tested weights. The fifth-percentile utility changes only modestly. This indicates that the default setting is already balanced, so this experiment should be read as a stability check rather than strong evidence that the fairness term creates a large new performance frontier.": "公平性权重扫描表明，Jain 指数在测试权重范围内始终较高且变化很小，第 5 百分位效用也仅有有限变化。这说明默认设置下系统已经较为均衡，因此该实验更适合作为稳定性检查，而不是证明公平性项形成了显著的新性能前沿。",
    "The ablation study is informative but mixed. Removing greedy initialization causes the largest degradation, supporting it as the central empirical driver of RFOTO-AB. Removing fairness-related elements also worsens the result. In contrast, the equal-allocation variant RFOTO-AB-D improves the objective relative to the full method, which means the current Softmax resource-key decoder is not independently validated and should be treated as a component requiring redesign.": "消融实验提供了较多信息，但结果并不完全单向。去除贪心初始化造成最大幅度退化，说明其是 RFOTO-AB 的主要经验驱动因素；去除公平性相关元素也会使结果变差。相反，等分资源变体 RFOTO-AB-D 相比完整方法反而降低了目标值，这意味着当前 Softmax 资源键解码器尚未得到独立验证，应被视为需要重新设计的组件。",
    "Most search parameters produce small objective ranges, indicating that the reported performance is not overly dependent on narrow tuning. The resource-temperature parameter is the main exception: larger temperature values reduce the objective, which is consistent with the ablation evidence that overly sharp resource allocation can concentrate resources too strongly.": "大多数搜索参数只带来较小的目标值变化，说明报告性能并不过度依赖狭窄的参数调节。资源温度参数是主要例外：较大的温度值会降低目标值，这与消融结果一致，即过于尖锐的资源分配可能导致资源过度集中。",
    "The dynamic-task experiment is a negative boundary result. Warm-RFOTO is almost identical to Cold-RFOTO in objective and runtime, while Max-SINR achieves the best objective and the lowest runtime in the tested dynamic setting. The current warm-start implementation should therefore not be presented as a validated advantage; it defines a condition under which a simpler channel-driven rule remains highly competitive.": "动态任务实验是一个负面边界结果。Warm-RFOTO 在目标值和运行时间上几乎与 Cold-RFOTO 相同，而 Max-SINR 在测试动态场景中取得最低目标值和最低运行时间。因此，当前热启动实现不应被表述为已经验证的优势；它反而界定了一个简单信道驱动规则仍高度竞争的条件。",

    # Supplement captions.
    "Table S1. Reliability stress summary at selected blockage probabilities.": "表 S1. 选定阻塞概率下的可靠性压力结果汇总。",
    "Fig. S1. Reliability stress behavior under increasing blockage probability.": "图 S1. 阻塞概率增加时的可靠性压力行为。",
    "Table S2. Fairness-weight sensitivity.": "表 S2. 公平性权重敏感性。",
    "Fig. S2. Fairness-efficiency behavior under increasing fairness weight.": "图 S2. 公平性权重增加时的公平性-效率行为。",
    "Table S3. Ablation results relative to the full RFOTO-AB model.": "表 S3. 相对完整 RFOTO-AB 模型的消融结果。",
    "Fig. S3. Ablation effects on RFOTO-AB objective and constraint-related metrics.": "图 S3. 消融变体对 RFOTO-AB 目标值及约束相关指标的影响。",
    "Table S4. Parameter sensitivity summarized by best value and relative range.": "表 S4. 以最优取值和相对范围汇总的参数敏感性。",
    "Fig. S4. Parameter sensitivity across RFOTO-AB control parameters.": "图 S4. RFOTO-AB 控制参数的敏感性。",
    "Table S5. Dynamic-task and warm-start evaluation.": "表 S5. 动态任务与热启动评价。",
    "Fig. S5. Dynamic-task performance and warm-start behavior.": "图 S5. 动态任务性能与热启动行为。",

    # Callouts.
    "Positioning. The section is organized as a system-level evaluation: comparative performance, statistical evidence, solution-quality diagnostics, scalability, and operating-condition robustness. This order foregrounds telecommunication-system performance and reliability evidence rather than optimizer description alone.": "定位。该部分按照系统级评价逻辑组织：性能对比、统计证据、解质量诊断、可扩展性以及运行条件鲁棒性。这样的顺序突出电信系统层面的性能与可靠性证据，而不是只描述优化器本身。",
    "Bounded synthesis. Taken together, the evidence supports RFOTO-AB as a competitive second-level optimizer for joint communication-computation scheduling under the tested simulation protocol. The evidence does not establish certified optimality, millisecond closed-loop control, or dominance over every deterministic rule in every operating condition.": "有界综合。综合来看，在当前测试仿真协议下，证据支持 RFOTO-AB 是一种具有竞争力的秒级联合通信-计算调度优化器。现有证据并不支持经过证明的最优性、毫秒级闭环控制，或在所有运行条件下对所有确定性规则的支配。",
    "Scope. These supplementary experiments document boundary conditions, mixed findings, and negative results that are relevant for assessing the method but are not central to the main Section 4 narrative.": "范围。这些补充实验记录了评估方法时相关但并非正文第 4 节主线核心的边界条件、混合结果和负面结果。",
    "Supplementary conclusion. The supplementary results preserve relevant counterevidence: reliability-risk guidance, fairness weighting, Softmax allocation, and warm-start reuse are not all independently validated under the current protocol. These findings narrow the paper's claims and identify concrete redesign targets.": "补充结论。补充结果保留了相关反证：在当前协议下，可靠性风险引导、公平性权重、Softmax 分配和热启动复用并未全部得到独立验证。这些发现收窄了论文主张，并指出了具体的后续重设计目标。",

    # Shared table headers and short labels.
    "Scenario": "场景",
    "RFOTO objective": "RFOTO 目标值",
    "Gain vs Standard": "相对 Standard 提升",
    "Gain vs Delay": "相对 Delay 提升",
    "Best competing baseline": "最优竞争基线",
    "Gain vs best": "相对最优基线提升",
    "Runtime (s)": "运行时间 (s)",
    "Algorithm": "算法",
    "Mean rank": "平均秩",
    "Comparison": "比较对象",
    "95% CI": "95% 置信区间",
    "Reject 0.05": "拒绝 0.05 原假设",
    "Yes": "是",
    "vs Standard-ABC": "相对 Standard-ABC",
    "vs GA": "相对 GA",
    "vs PSO": "相对 PSO",
    "vs DE": "相对 DE",
    "vs Delay-Greedy": "相对 Delay-Greedy",
    "Objective": "目标值",
    "Median gap": "中位差距",
    "Mean gap": "平均差距",
    "20% budget": "20% 预算",
    "50% budget": "50% 预算",
    "100% budget": "100% 预算",
    "20%-100% drop": "20%-100% 降幅",
    "Users": "用户数",
    "Servers": "服务器数",
    "Violation": "违约率",
    "Condition": "条件",
    "Degradation vs ID": "相对同分布退化",
    "Jain": "Jain 指数",
    "Bandwidth scale": "带宽缩放",
    "CPU scale": "CPU 缩放",
    "Delay (s)": "时延 (s)",
    "Offload rate": "卸载率",
    "Blockage": "额外阻塞概率",
    "Reliability": "可靠性",
    "Attempts": "平均尝试次数",
    "Fairness weight": "公平性权重",
    "Energy (J)": "能耗 (J)",
    "P05 utility": "第 5 百分位效用",
    "Variant": "变体",
    "Change vs full": "相对完整模型变化",
    "Parameter": "参数",
    "Best value": "最优取值",
    "Best obj.": "最优目标值",
    "Worst obj.": "最差目标值",
    "Relative range": "相对范围",
    "Assignment changes": "分配变更次数",
    "in distribution": "同分布",
    "bursty heavy load": "突发重载",
    "strong server heterogeneity": "强服务器异构",
    "channel estimation shift": "信道估计偏移",
    "abandonment limit": "放弃阈值",
    "candidate limit": "候选数量上限",
    "fairness strength": "公平性强度",
    "greedy ratio": "贪心初始化比例",
    "objective reliability weight": "目标函数可靠性权重",
    "population": "种群规模",
    "reliability risk weight": "可靠性风险权重",
    "resource temperature": "资源温度",
}


def set_run_font(run, style_name: str = "", text: str = "") -> None:
    if style_name.startswith("Heading"):
        east_asia = "黑体"
        size = 13 if style_name == "Heading 2" else 16 if style_name == "Heading 1" else 12
    elif style_name == "Caption":
        east_asia = "宋体"
        size = 9
    else:
        east_asia = "宋体"
        size = 10.5
    run.font.name = "Times New Roman"
    run.font.size = Pt(size)
    r_pr = run._element.get_or_add_rPr()
    r_fonts = r_pr.rFonts
    if r_fonts is None:
        r_fonts = OxmlElement("w:rFonts")
        r_pr.insert(0, r_fonts)
    r_fonts.set(qn("w:ascii"), "Times New Roman")
    r_fonts.set(qn("w:hAnsi"), "Times New Roman")
    r_fonts.set(qn("w:eastAsia"), east_asia)
    if style_name.startswith("Heading"):
        run.font.color.rgb = RGBColor.from_string("2E74B5")


def set_para_text(paragraph, text: str) -> None:
    for run in paragraph.runs:
        run.text = ""
    if paragraph.runs:
        run = paragraph.runs[0]
    else:
        run = paragraph.add_run()
    run.text = text
    set_run_font(run, paragraph.style.name, text)


def translate_paragraph(paragraph) -> None:
    text = paragraph.text.strip()
    if not text:
        return
    new_text = TEXT_MAP.get(text, text.replace("+/-", "±"))
    if new_text != text:
        set_para_text(paragraph, new_text)
    else:
        for run in paragraph.runs:
            set_run_font(run, paragraph.style.name, run.text)


def translate_doc(src: Path, out: Path, title: str) -> None:
    doc = Document(str(src))
    for paragraph in doc.paragraphs:
        translate_paragraph(paragraph)
    for section in doc.sections:
        for paragraph in section.header.paragraphs:
            translate_paragraph(paragraph)
        for paragraph in section.footer.paragraphs:
            if paragraph.text.strip():
                translate_paragraph(paragraph)
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                cell_text = cell.text.strip()
                if cell_text in TEXT_MAP or "+/-" in cell_text:
                    replacement = TEXT_MAP.get(cell_text, cell_text.replace("+/-", "±"))
                    for idx, paragraph in enumerate(cell.paragraphs):
                        if idx == 0:
                            set_para_text(paragraph, replacement)
                        else:
                            set_para_text(paragraph, "")
                else:
                    for paragraph in cell.paragraphs:
                        translate_paragraph(paragraph)
    doc.core_properties.title = title
    doc.core_properties.author = "RFOTO-AB project"
    doc.save(str(out))


def main() -> None:
    translate_doc(MAIN_SRC, MAIN_OUT, "RFOTO-AB 实验结果分析 4.1-4.4 中文版")
    translate_doc(SUPP_SRC, SUPP_OUT, "RFOTO-AB 补充材料 中文版")
    print(MAIN_OUT)
    print(SUPP_OUT)


if __name__ == "__main__":
    main()
