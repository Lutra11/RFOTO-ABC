# Result data dictionary

This file maps the curated manuscript tables, raw experiment outputs, and figure
inputs used by the RFOTO-ABC study.

## Curated manuscript workbooks

| Workbook | Source table | Experiment |
|---|---|---|
| `4-1.xlsx` | `raw_tables/表4-1_小规模最佳已观测值对比.csv` | Small-scale reference validation. |
| `4-2.xlsx` | `raw_tables/表4-2_统一预算主对比.csv` | Unified-budget main comparison. |
| `4-3.xlsx` | `raw_tables/表4-3_收敛预算检查点.csv` | Convergence checkpoint analysis. |
| `4-4.xlsx` | `raw_tables/表4-4_可靠性压力.csv` | Reliability stress test. |
| `4-5.xlsx` | `raw_tables/表4-5_公平性效率权衡.csv` | Fairness--efficiency trade-off. |
| `4-6.xlsx` | `raw_tables/表4-6_资源稀缺性.csv` | Bandwidth/CPU scarcity. |
| `4-7.xlsx` | `raw_tables/表4-7_规模扩展.csv` | Scalability. |
| `4-8.xlsx` | `raw_tables/表4-8_消融实验.csv` | Ablation study. |
| `4-9.xlsx` | `raw_tables/表4-9_参数敏感性.csv` | Parameter sensitivity. |
| `4-10.xlsx` | `raw_tables/表4-10_动态场景.csv` | Dynamic warm-start. |
| `4-11.xlsx` | `raw_tables/表4-11_分布外鲁棒性.csv` | Out-of-distribution robustness. |
| `4-12.xlsx` | `raw_tables/表4-12_Friedman平均秩.csv` | Friedman average ranks. |
| `4-13.xlsx` | `raw_tables/表4-13_Wilcoxon_Holm_A12.csv` | Wilcoxon, Holm correction, and A12. |
| `4-14.xlsx` | `raw_tables/表4-14_S2S4失败场景诊断.csv` | S2/S4 boundary diagnosis. |
| `4-15.xlsx` | `raw_tables/表4-15_消融异常解释.csv` | RFOTO-ABC-D ablation anomaly diagnosis. |
| `4-16.xlsx` | `raw_tables/表4-16_动态热启动预算诊断.csv` | Dynamic warm-start budget diagnosis. |
| `4-17.xlsx` | `raw_tables/表4-17_Alibaba负载映射验证.csv` | Alibaba workload mapping validation. |
| `4-18.xlsx` | `raw_tables/表4-18_高级启发式算法对比.csv` | Advanced algorithm comparison. |

All workbooks contain a single worksheet named `Sheet1` and are intended for
direct insertion or verification against the manuscript tables.

## Raw result files

| File | Rows represent | Main grouping variables |
|---|---|---|
| `exp47_small_reference.csv` | Algorithm runs on the S0 small instance. | `scenario`, `run`, `algorithm`. |
| `exp48_main_comparison.csv` | Algorithm runs for S1--S6 under the unified budget. | `scenario`, `run`, `algorithm`. |
| `exp49_convergence.csv` | Best-so-far objective traces. | `scenario`, `run`, `algorithm`, `fe`. |
| `exp410_reliability_stress.csv` | Runs under extra blockage/channel-loss pressure. | `additional_blockage_probability`, `run`, `algorithm`. |
| `exp411_fairness_tradeoff.csv` | Runs under different fairness weights. | `w_fairness`, `run`, `algorithm`. |
| `exp412_resource_scarcity.csv` | Runs under bandwidth/CPU scaling. | `bandwidth_scale`, `cpu_scale`, `run`. |
| `exp413_scalability.csv` | Runs under different task/server scales. | `n_users`, `n_servers`, `run`, `algorithm`. |
| `exp414_ablation.csv` | RFOTO module-removal variants. | `algorithm`, `run`. |
| `exp415_sensitivity.csv` | One-factor RFOTO parameter perturbations. | `parameter`, `value`, `run`. |
| `exp416_dynamic.csv` | Rolling dynamic-task slots. | `episode`, `slot`, `algorithm`. |
| `exp417_ood.csv` | Distribution-shift cases. | `ood_case`, `run`, `algorithm`. |
| `exp418_statistics.json` | Friedman and pairwise statistical-test metadata. | `algorithm`, `comparison`. |
| `exp418_pairwise.csv` | Pairwise Wilcoxon/Holm/A12 tests. | `comparison`. |
| `exp418_ranks.csv` | Mean ranks from the statistical test. | `algorithm`. |
| `exp419_s2s4_failure_diagnosis.csv` | Boundary-case decomposition for S2/S4. | `scenario`, `best_competitor`. |
| `exp420_ablation_anomaly_diagnosis.csv` | Component-level ablation summary. | `algorithm`. |
| `exp420_ablation_resource_skew_raw.csv` | Raw skew diagnostics for ablation variants. | `scenario`, `run`, `algorithm`. |
| `exp421_dynamic_budget_diagnosis.csv` | Warm-start/cold-start comparison over budgets and perturbations. | `budget`, `perturbation_regime`, `run`, `algorithm`. |
| `exp422_workload_mapping_validation.csv` | Alibaba-source to generated-scenario distribution checks. | `evidence_item`. |
| `exp423_advanced_algorithm_comparison.csv` | Advanced multi-algorithm runs. | `scenario`, `run`, `algorithm`. |
| `exp423_advanced_algorithm_summary.csv` | Advanced comparison summary statistics. | `algorithm`. |
| `exp423_advanced_algorithm_ranks.csv` | Advanced comparison mean ranks. | `algorithm`. |
| `exp423_advanced_algorithm_pairwise.csv` | Advanced comparison pairwise tests. | `comparison`. |
| `exp423_advanced_algorithm_scenario_objectives.csv` | Scenario-level mean objective table. | `scenario`. |
| `exp423_advanced_algorithm_trace.csv` | Advanced comparison convergence traces. | `scenario`, `run`, `algorithm`, `fe`. |

## Common numeric fields

| Field | Unit | Interpretation |
|---|---:|---|
| `objective` | normalized | Weighted minimization objective; smaller is better. |
| `delay_mean_s` | s | Mean task completion delay. |
| `delay_p95_s` | s | 95th percentile task completion delay. |
| `energy_mean_j` | J | Mean terminal energy consumption. |
| `success_rate` | ratio | Fraction of successful task-service outcomes. |
| `violation_rate` | ratio | Fraction of deadline/SLA-violating tasks. |
| `violation_mean` | normalized | Mean violation magnitude. |
| `reliability_mean` | probability | Mean finite-retransmission success probability. |
| `link_failure_rate` | ratio | Fraction of selected wireless links that violate reliability requirements. |
| `attempts_mean` | count | Mean retransmission attempts. |
| `jain` | index | Jain fairness index; closer to 1 means more balanced utility. |
| `utility_p05` | normalized | 5th percentile utility. |
| `utility_min` | normalized | Minimum utility. |
| `utility_cv` | ratio | Coefficient of variation of utility. |
| `offload_rate` | ratio | Fraction of tasks offloaded to edge servers. |
| `runtime_s` | s | Wall-clock runtime. |
| `evaluations` | count | Consumed objective evaluations. |

## Statistical fields

| Field | Interpretation |
|---|---|
| `mean_rank` | Mean rank over scenario-run blocks; lower is better. |
| `p_raw` | Raw p-value from the paired test. |
| `p_holm` | Holm-adjusted p-value. |
| `reject_0_05` | 1 if the null hypothesis is rejected at 0.05 after correction. |
| `a12_rfoto_smaller` | Vargha--Delaney A12 effect size; values above 0.5 favor RFOTO-ABC because the objective is minimized. |
| `a12_ci_low`, `a12_ci_high` | Bootstrap confidence interval for A12. |
