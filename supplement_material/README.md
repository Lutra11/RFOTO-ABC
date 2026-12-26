# RFOTO-ABC 补充材料（Supplementary Material）

论文全部实验的过程数据与补充数据，共 **49 个文件**（SP-1 … SP-49），编号即建议的投稿附件编号。
所有文件均为**冻结实验输出的原样拷贝或冻结表格数字的忠实转录**，未重跑任何实验、未合成任何数字。

## 数据来源与三条铁律

1. `datas/raw_results/exp*.csv` = 各战役的冻结逐 run 原始输出（拷贝时仅去 BOM，内容零改动）。
2. `revised_latex/tables/*.tex` = 论文冻结表格。**新实例 320/1000 FE 战役的逐 run CSV 从未落盘**（全盘 CSV/xlsx 六轮核查确认），因此 SP-11/12/21/22 为冻结表格数字转录，文件内已注明；这些战役的配对区间**不可能**由各方法独立 mean±SD 反推（配对误差≠独立误差）。
3. 实验代码：`git-content/experiments/`（如 `revision_experiments.py`、`run_experiments.py`）；数据字典：`git-content/datas/DATA_DICTIONARY.md`。

## 文件清单（按主题分组）

### A. 主基准与收敛（SP-1 … SP-5）

| 文件 | 内容 | 行数 |
|---|---|---|
| SP-1.csv | S0 小规模参考实例验证（原稿表4-1），多算法逐 run | 60 |
| SP-2.csv | **主对比实验**（表5/原稿表4-2）：S1–S6 六场景统一预算，11 算法 × 20 run 逐 run 全指标（objective/delay/energy/success/violation/fairness/runtime 等 27 列） | 1980 |
| SP-3.csv | **收敛轨迹**（原稿表4-3/Fig3）：全部 run 的 best-so-far 目标值逐 fe 检查点 | 12200 |
| SP-4.csv | 主对比成对统计检验（原稿表4-13）：Wilcoxon + Holm + A12 | 5 |
| SP-5.csv | 主对比 Friedman 平均秩（原稿表4-12） | 6 |

### B. 高级元启发式对比（SP-6 … SP-10）

| 文件 | 内容 | 行数 |
|---|---|---|
| SP-6.csv | 高级对比（表6/原稿表4-18）：RFOTO/Standard-ABC/GA/PSO/DE/Gbest-ABC/MeABC/JADE/LSHADE-lite/CMAES-lite/GWO，S1–S6 × 8 run × 320FE 逐 run | 528 |
| SP-7.csv | 高级对比收敛轨迹（Fig4）：逐 fe best-so-far | 6075 |
| SP-8.csv | 高级对比汇总统计（表6：mean / mean-rank / exclusive best） | 11 |
| SP-9.csv | 高级对比 Friedman 平均秩 | 11 |
| SP-10.csv | 高级对比成对统计（Wilcoxon + Holm + A12） | 10 |

### C. 匹配初始化与受控干预 —— 新实例战役（SP-11 / SP-12，冻结表格数字转录）

| 文件 | 内容 | 行数 |
|---|---|---|
| SP-11.csv | 匹配初始化（表7）：S2/S4/S6 × 320/1000FE × Mixed/Random 初始化，RFOTO/Plain-ABC/DE-RK/LSHADE-lite 四方法 20 配对新实例均值 | 48 |
| SP-12.csv | 受控组件干预（表9）：Full / No-risk-sampling / No-fair-selection / Random-scout / Equal-shares+repair / 全关 六干预 × 六列（S2/S4/S6 × 320/1000FE）均值 | 36 |

> ⚠️ 本组战役逐 run CSV 不在盘。表中数字为论文冻结值，若期刊要求逐 run 原始数据须重跑该战役（约数小时），无法从均值反推。

### D. 消融与组件阶梯（SP-13 … SP-16）

| 文件 | 内容 | 行数 |
|---|---|---|
| SP-13.csv | 消融实验（表8/原稿表4-8）：S4 20run 400FE，Full / −R / −RF / −F / Uniform 等变体逐 run 全指标 | 160 |
| SP-14.csv | **加性组件阶梯**（表8b）：Standard-ABC → +init → +decoder → +fallback → +guidance 五步 × 六场景 × 20 配对 run 逐 run | 720 |
| SP-15.csv | **预算匹配强基线**（表6b 数据源）：Gbest-ABC / MeABC / JADE / LSHADE-lite / CMAES-lite / GWO 与 RFOTO 同预算同初始化，120 配对 run | 1200 |
| SP-16.csv | SRA-E-ABCO 基线（R1C1）：service-prior init / Tent scout / tournament onlooker / uniform sharing 适配 ABC，六场景 × 20 run | 120 |

### E. 敏感性分析（SP-17 … SP-20）

| 文件 | 内容 | 行数 |
|---|---|---|
| SP-17.csv | 参数敏感性原版（原稿表4-9）：8 参数 × 多水平 × 6 run | 174 |
| SP-18.csv | **参数敏感性分析完整数据**（表10/Fig9，20-run 版）：8 参数 × 值域 × S1–S6 × 20 run 逐 run —— 即论文正文敏感性图的全部底层逐 run 数据 | 580 |
| SP-19.csv | 目标权重敏感性（表10b）：18 权重设定 × 六场景 × 20 run × 4 算法逐 run（λ 序：失败 .35/违约 .30/占用 .15/效用 .20 及扰动） | 9120 |
| SP-20.csv | 扩展温度扫描（表11b）：θ ∈ {0.4, 0.8, 1.2, 1.6, 2.0, 2.4, 3.2} × 六场景 × 20 配对 run；含 θ=1.6 共享解码器方法对比（LSHADE/PSO/DE/JADE） | 1800 |

### F. 新实例温度 / 预指定配置 —— 新实例战役（SP-21 / SP-22，冻结表格数字转录）

| 文件 | 内容 | 行数 |
|---|---|---|
| SP-21.csv | 新实例温度对比（表11）：θ=0.8 vs θ=1.6 六场景——两温度目标值、配对下降% + 95%CI + Holm p + 违约率（S1 0.1531→0.1382，降 8.86% 等） | 6 |
| SP-22.csv | 新实例预指定配置对比（表13）：五配置（RFOTO θ0.8/θ1.6、Plain-ABC、LSHADE-lite、Two-stage rule）× 六场景 mean±SD | 30 |

> ⚠️ 同 C 组：逐 run CSV 不在盘。Fig12(b) 的配对相对增益点估计与误差线（配对区间，不可由 mean±SD 恢复）见 `latex/TS_第一次返修/绘图数据/Fig12-data.csv`（从图矢量几何提取，已与正文 4.59/5.85/5.62 逐位核验）。

### G. 压力与鲁棒性（SP-23 … SP-29）

| 文件 | 内容 | 行数 |
|---|---|---|
| SP-23.csv | 可靠性压力测试（原稿表4-4）：附加阻塞概率梯度 × run × 算法逐 run | 300 |
| SP-24.csv | 公平性-效率权衡（原稿表4-5）：公平性权重梯度 × run × 算法逐 run | 90 |
| SP-25.csv | 资源稀缺性原版（原稿表4-6）：带宽 × CPU 5×5 梯度 × 8 run 逐 run | 200 |
| SP-26.csv | **资源稀缺性完整数据**（Fig10，20-run 版）：25 单元格 × 20 配对 run 逐 run | 500 |
| SP-27.csv | 规模扩展（表14/原稿表4-7）：用户数 × 服务器梯度 × run，objective 与 runtime 逐 run | 150 |
| SP-28.csv | 分布外鲁棒性原版（原稿表4-11）：4 OOD 案例 × 15 run 逐 run | 180 |
| SP-29.csv | **分布外鲁棒性完整数据**（表12/Fig11，20-run 版）：4 案例 × 20 run 逐 run | 240 |

### H. 异构性与干扰耦合（SP-30 / SP-31）

| 文件 | 内容 | 行数 |
|---|---|---|
| SP-30.csv | CPU 异构性敏感性（表15b）：h ∈ {0, 0.25, 0.5, 1} × 六场景 × 30 配对 run 逐 run | 2880 |
| SP-31.csv | 队列时延 / 外部干扰耦合敏感性（表16b）：queue_scale 与 interf_scale 各 5 档 × 20 配对 run 逐 run | 540 |

### I. 边界扫描与热启动（SP-32 / SP-33）

| 文件 | 内容 | 行数 |
|---|---|---|
| SP-32.csv | 运行边界扫描（表14b）：deadline-density × FE 预算 × 用户规模三因子 × 10 配对 run 逐 run（S4 新实例） | 600 |
| SP-33.csv | 规则热启动全场景（表18b）：cold / rule-seeded / rule-solution × 六场景 × 20 配对 run 逐 run（Hybrid-RuleWarm-RFOTO） | 480 |

### J. 动态滚动优化（SP-34 … SP-36）

| 文件 | 内容 | 行数 |
|---|---|---|
| SP-34.csv | 动态滚动优化原版（表15/原稿表4-10）：多 episode × 50 slot × 算法逐 slot | 750 |
| SP-35.csv | **动态滚动优化 20-episode 完整数据**（表15/Fig13）：20 episode × 50 slot × 4 算法逐 slot，含 load_state / active_users / assignment_changes | 4000 |
| SP-36.csv | 动态滚动补录：Max-gain 与另一 seed Cold-RFOTO（与 SP-35 同 episode/slot 配对，表15 凑齐五行） | 2000 |

### K. 诊断实验与审计（SP-37 … SP-47）

| 文件 | 内容 | 行数 |
|---|---|---|
| SP-37.csv | S2/S4 边界失败场景诊断（原稿表4-14） | 2 |
| SP-38.csv | 消融异常解释（原稿表4-15）：RFOTO-ABC-D 与 −RF 变体资源偏斜诊断汇总 | 8 |
| SP-39.csv | 消融资源偏斜原始逐 run 数据（表4-15 底层） | 40 |
| SP-40.csv | 动态热启动预算诊断（原稿表4-16）：budget × perturbation_regime × run 逐 run | 336 |
| SP-41.csv | Alibaba 负载映射验证（原稿表4-17/Fig2）：源分布 vs 生成场景分布证据项逐条 | 5 |
| SP-42.csv | 返修统计检验汇总（表6b，R1C4）：每比较 120 配对——Cliff's δ / rank-biserial / Wilcoxon p + Holm / bootstrap 95%CI / MDE | 15 |
| SP-43.json | 主对比统计检验元数据（Friedman 检验细节） | — |
| SP-44.json | 高级对比实验元数据：运行环境、11 算法清单、320FE 预算、453s 运行时长 | — |
| SP-45.json | 返修战役元数据：r1c3-weights，20 run × 400FE，2026-12-23，耗时 1972s | — |
| SP-46.json | 原始主战役元数据：2026-08-20 环境（Python 3.12.13 / numpy 2.5.2 / pandas 3.0.1） | — |
| SP-47.json | 结果审计记录（result audit） | — |

### L. 运行日志（SP-48 / SP-49）

| 文件 | 内容 |
|---|---|
| SP-48.txt | 返修战役序列日志（revision sequence，逐战役完成时间戳） |
| SP-49.txt | 返修补跑日志（catch-up：r1c3-weights 与 r2c4-rolling 全规模补跑记录） |

另附 **MANIFEST.json**：每文件的 SP 编号 ↔ 源文件路径 ↔ 中文说明的机器可读映射。

## 字段说明

所有逐 run CSV 共享统一字段（节选，完整版见 `datas/DATA_DICTIONARY.md`）：

| 字段 | 含义 |
|---|---|
| objective | 加权最小化目标（越小越好），权重 (0.35, 0.30, 0.15, 0.20) |
| delay_mean_s / delay_p95_s | 任务平均 / 95 分位完成时延（秒） |
| violation_rate | 截止时间违约任务占比 |
| success_rate / reliability_mean | 任务成功率 / 有限重传成功概率 |
| jain / utility_p05 / utility_cv | Jain 公平指数 / 5% 分位效用 / 效用变异系数 |
| offload_rate | 卸载到边缘服务器的任务占比 |
| runtime_s / evaluations | 墙钟运行时间（秒）/ 消耗的目标评估次数（FE） |
| t_hat / e_hat / r_hat / v_hat / fairness_loss | 目标五分量估计 |

各战役专属列：`ladder_step`（SP-14 组件阶梯步）、`weight_setting/weights`（SP-19）、`theta/variant`（SP-20）、`cpu_heterogeneity`（SP-30）、`level`（SP-31，queue/interf 因子水平）、`scan/deadline_mult/budget`（SP-32）、`warm_start`（SP-33）、`episode/slot/load_state/active_users/assignment_changes`（SP-34/35/36）、`bandwidth_scale/cpu_scale`（SP-25/26）、`ood_case`（SP-28/29）、`n_users/n_servers`（SP-27）、`parameter/value`（SP-17/18）、`w_fairness`（SP-24）、`additional_blockage_probability`（SP-23）。

## 与论文图表的对应关系（摘要）

| 论文编号 | 主要数据文件 |
|---|---|
| 表5 主对比 / Fig3 | SP-2 / SP-3 |
| 表6 高级对比 / Fig4 | SP-6 + SP-8 / SP-7 |
| 表6b 效应量 | SP-15 + SP-42 |
| 表7 匹配初始化 / 表9 受控干预 | SP-11 / SP-12 |
| 表8 消融 / 表8b 组件阶梯 | SP-13 / SP-14 |
| 表10 参数敏感性 / Fig9 | **SP-18（完整 20-run）** |
| 表10b 权重敏感性 | SP-19 |
| 表11 温度 / 表11b 扩展温度 | SP-21 / SP-20 |
| 表12 OOD / Fig11 | SP-29 |
| 表13 新实例配置 / Fig12 | SP-22 /（绘图数据 Fig12-data.csv） |
| 表14 规模 / 表14b 边界 | SP-27 / SP-32 |
| 表15 动态滚动 / Fig13 | SP-35 + SP-36 |
| 表15b 异构 / 表16b 队列干扰 | SP-30 / SP-31 |
| 表18b 热启动 | SP-33 |
| Fig2 负载映射 / Fig10 资源稀缺 | SP-41 / SP-26 |

绘图汇总数据（每图聚合级）另存于 `latex/TS_第一次返修/绘图数据/`（Fig1–Fig14-data.csv + README）。
