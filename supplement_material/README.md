# Supplementary Material — RFOTO-ABC

Process and supplementary data for all experiments in the paper, **49 files** (SP-1 ... SP-49).
The SP numbering is the suggested attachment numbering for submission.

## File list (by topic)

### A. Main benchmark and convergence (SP-1 ... SP-5)

| File | Description | Rows |
|---|---|---|
| SP-1.csv | Small-scale reference instance validation (Table 1): multi-algorithm, per-run results | 60 |
| SP-2.csv | Main comparison (Table 5 / Fig. 3): six scenarios S1-S6 under a unified budget, 11 optimizers x 20 paired runs, per-run full metrics (objective / delay / energy / success / violation / fairness / runtime, 27 columns) | 1980 |
| SP-3.csv | Convergence trajectories (Fig. 3): best-so-far objective at every evaluation checkpoint, all runs | 12200 |
| SP-4.csv | Main-comparison paired significance tests (Wilcoxon + Holm + A12) | 5 |
| SP-5.csv | Main-comparison Friedman average ranks | 6 |

### B. Advanced metaheuristics (SP-6 ... SP-10)

| File | Description | Rows |
|---|---|---|
| SP-6.csv | Advanced comparison (Table 6 / Fig. 4): RFOTO-ABC, Standard-ABC, GA, PSO, DE, Gbest-ABC, MeABC, JADE, LSHADE-lite, CMAES-lite, GWO over S1-S6 x 8 runs x 320 FE, per-run | 528 |
| SP-7.csv | Advanced-comparison convergence trajectories, per-evaluation best-so-far | 6075 |
| SP-8.csv | Advanced-comparison summary (Table 6): mean / mean rank / exclusive best count | 11 |
| SP-9.csv | Advanced-comparison Friedman average ranks | 11 |
| SP-10.csv | Advanced-comparison paired significance (Wilcoxon + Holm + A12) | 10 |

### C. Matched initialization and controlled interventions — new-instance campaigns (SP-11 / SP-12, scenario-level aggregates)

| File | Description | Rows |
|---|---|---|
| SP-11.csv | Matched initialization (Table 7): S2 / S4 / S6 x 320 / 1000 FE x Mixed / Random initialization, RFOTO-ABC / Plain-ABC / DE-RK / LSHADE-lite, 20 paired new instances, scenario means | 48 |
| SP-12.csv | Controlled component interventions (Table 9): Full / No-risk-sampling / No-fair-selection / Random-scout / Equal-shares+repair / All-off, six outcome columns (S2 / S4 / S6 x 320 / 1000 FE), scenario means | 36 |

### D. Ablation and component ladder (SP-13 ... SP-16)

| File | Description | Rows |
|---|---|---|
| SP-13.csv | Component ablation (Table 8): S4, 20 runs, 400 FE; Full / -R / -RF / -F / Uniform variants, per-run full metrics | 160 |
| SP-14.csv | Additive component ladder (Table 8b): Standard-ABC -> +init -> +decoder -> +fallback -> +guidance, five steps x six scenarios x 20 paired runs, per-run | 720 |
| SP-15.csv | Budget-matched strong baselines (Table 6b): Gbest-ABC / MeABC / JADE / LSHADE-lite / CMAES-lite / GWO at the same budget and initialization as RFOTO-ABC, 120 paired runs | 1200 |
| SP-16.csv | SRA-E-ABCO baseline (R1C1): service-prior init / tent scout / tournament onlooker / uniform sharing adapted to ABC, six scenarios x 20 runs | 120 |

### E. Sensitivity analyses (SP-17 ... SP-20)

| File | Description | Rows |
|---|---|---|
| SP-17.csv | Parameter sensitivity, original protocol (Table 10): 8 parameters x multiple levels x 6 runs | 174 |
| SP-18.csv | **Complete parameter-sensitivity data** (Table 10 / Fig. 9, 20-run edition): 8 parameters x value grid x S1-S6 x 20 runs, per-run | 580 |
| SP-19.csv | Objective-weight sensitivity (Table 10b): 18 weight settings x six scenarios x 20 runs x 4 optimizers, per-run (lambda order: failure .35 / violation .30 / occupancy .15 / utility .20, plus perturbations) | 9120 |
| SP-20.csv | Extended temperature sweep (Table 11b): theta in {0.4, 0.8, 1.2, 1.6, 2.0, 2.4, 3.2} x six scenarios x 20 paired runs; includes the theta=1.6 shared-decoder method comparison (LSHADE / PSO / DE / JADE) | 1800 |

### F. New-instance temperature / prespecified configurations — new-instance campaigns (SP-21 / SP-22, scenario-level aggregates)

| File | Description | Rows |
|---|---|---|
| SP-21.csv | New-instance temperature comparison (Table 11): theta = 0.8 vs 1.6 over six scenarios — both objectives, paired reduction % with 95% CI, Holm p, violation rates | 6 |
| SP-22.csv | New-instance prespecified configurations (Table 13): five configurations (RFOTO theta 0.8 / 1.6, Plain-ABC, LSHADE-lite, Two-stage rule) x six scenarios, mean +- SD | 30 |

### G. Stress and robustness (SP-23 ... SP-29)

| File | Description | Rows |
|---|---|---|
| SP-23.csv | Reliability stress test (Table 4): additional-blockage probability gradient x runs x algorithms, per-run | 300 |
| SP-24.csv | Fairness-efficiency trade-off (Table 5): fairness-weight gradient x runs x algorithms, per-run | 90 |
| SP-25.csv | Resource scarcity, original protocol (Table 6): bandwidth x CPU 5x5 grid x 8 runs, per-run | 200 |
| SP-26.csv | **Complete resource-scarcity data** (Fig. 10, 20-run edition): 25 grid cells x 20 paired runs, per-run | 500 |
| SP-27.csv | Scalability (Table 14): user count x server grid x runs, objective and runtime per-run | 150 |
| SP-28.csv | Out-of-distribution robustness, original protocol (Table 11): 4 OOD cases x 15 runs, per-run | 180 |
| SP-29.csv | **Complete OOD robustness data** (Table 12 / Fig. 11, 20-run edition): 4 cases x 20 runs, per-run | 240 |

### H. Heterogeneity and interference coupling (SP-30 / SP-31)

| File | Description | Rows |
|---|---|---|
| SP-30.csv | CPU-heterogeneity sensitivity (Table 15b): h in {0, 0.25, 0.5, 1} x six scenarios x 30 paired runs, per-run | 2880 |
| SP-31.csv | Queueing-delay / external-interference coupling sensitivity (Table 16b): queue_scale and interf_scale, 5 levels each x 20 paired runs, per-run | 540 |

### I. Boundary scan and warm start (SP-32 / SP-33)

| File | Description | Rows |
|---|---|---|
| SP-32.csv | Operating-boundary scan (Table 14b): deadline-density x FE budget x user scale, three factors x 10 paired runs (S4 new instances), per-run | 600 |
| SP-33.csv | Rule warm start across all scenarios (Table 18b): cold / rule-seeded / rule-solution x six scenarios x 20 paired runs (Hybrid-RuleWarm-RFOTO), per-run | 480 |

### J. Dynamic rolling optimization (SP-34 ... SP-36)

| File | Description | Rows |
|---|---|---|
| SP-34.csv | Dynamic rolling optimization, original protocol (Table 15): multiple episodes x 50 slots x algorithms, per-slot | 750 |
| SP-35.csv | **Complete 20-episode dynamic rolling data** (Table 15 / Fig. 13): 20 episodes x 50 slots x 4 algorithms, per-slot, including load_state / active_users / assignment_changes | 4000 |
| SP-36.csv | Dynamic rolling supplement: Max-gain and a second-seed Cold-RFOTO, paired to the same episodes/slots as SP-35 (completes the five rows of Table 15) | 2000 |

### K. Diagnostic experiments and audits (SP-37 ... SP-47)

| File | Description | Rows |
|---|---|---|
| SP-37.csv | S2 / S4 boundary-failure scenario diagnosis (Table 14) | 2 |
| SP-38.csv | Ablation anomaly explanation (Table 15): RFOTO-ABC-D and -RF resource-skew diagnosis, summary | 8 |
| SP-39.csv | Ablation resource-skew raw per-run data (underlying Table 15) | 40 |
| SP-40.csv | Dynamic warm-start budget diagnosis (Table 16): budget x perturbation regime x runs, per-run | 336 |
| SP-41.csv | Alibaba workload-mapping validation (Table 17 / Fig. 2): source-distribution vs generated-scenario evidence items | 5 |
| SP-42.csv | Revision significance-test summary (Table 6b, R1C4): Cliff's delta / rank-biserial / Wilcoxon p + Holm / bootstrap 95% CI / MDE, 120 pairs per comparison | 15 |
| SP-43.json | Main-comparison statistical-test metadata (Friedman test details) | — |
| SP-44.json | Advanced-comparison metadata: environment, 11-algorithm roster, 320 FE budget, 453 s runtime | — |
| SP-45.json | Revision campaign metadata: r1c3-weights, 20 runs x 400 FE, 2026-12-23, 1972 s | — |
| SP-46.json | Original main-campaign metadata: 2026-08-20 environment (Python 3.12.13 / numpy 2.5.2 / pandas 3.0.1) | — |
| SP-47.json | Result audit record | — |

### L. Run logs (SP-48 / SP-49)

| File | Description |
|---|---|
| SP-48.txt | Revision campaign-sequence log (per-campaign completion timestamps) |
| SP-49.txt | Revision catch-up log (r1c3-weights and r2c4-rolling full-scale re-runs) |

## Field dictionary (shared by all per-run CSVs)

| Field | Meaning |
|---|---|
| objective | Weighted minimization objective (lower is better); weights (0.35, 0.30, 0.15, 0.20) |
| delay_mean_s / delay_p95_s | Mean / 95th-percentile task completion delay (s) |
| violation_rate | Fraction of tasks missing the deadline |
| success_rate / reliability_mean | Task success rate / finite-retransmission success probability |
| jain / utility_p05 / utility_cv | Jain fairness index / 5th-percentile utility / utility coefficient of variation |
| offload_rate | Fraction of tasks offloaded to edge servers |
| runtime_s / evaluations | Wall-clock runtime (s) / objective evaluations consumed (FE) |
| t_hat / e_hat / r_hat / v_hat / fairness_loss | Five objective-component estimates |

Campaign-specific columns: `ladder_step` (SP-14), `weight_setting` / `weights` (SP-19), `theta` / `variant` (SP-20), `cpu_heterogeneity` (SP-30), `level` (SP-31, queue/interference factor level), `scan` / `deadline_mult` / `budget` (SP-32), `warm_start` (SP-33), `episode` / `slot` / `load_state` / `active_users` / `assignment_changes` (SP-34/35/36), `bandwidth_scale` / `cpu_scale` (SP-25/26), `ood_case` (SP-28/29), `n_users` / `n_servers` (SP-27), `parameter` / `value` (SP-17/18), `w_fairness` (SP-24), `additional_blockage_probability` (SP-23).

## Paper-table / figure mapping (summary)

| Paper item | Primary data file(s) |
|---|---|
| Table 5 main comparison / Fig. 3 | SP-2 / SP-3 |
| Table 6 advanced comparison / Fig. 4 | SP-6 + SP-8 / SP-7 |
| Table 6b effect sizes | SP-15 + SP-42 |
| Table 7 matched init / Table 9 controlled interventions | SP-11 / SP-12 |
| Table 8 ablation / Table 8b component ladder | SP-13 / SP-14 |
| Table 10 parameter sensitivity / Fig. 9 | **SP-18 (complete 20-run)** |
| Table 10b weight sensitivity | SP-19 |
| Table 11 temperature / Table 11b extended temperature | SP-21 / SP-20 |
| Table 12 OOD / Fig. 11 | SP-29 |
| Table 13 new-instance configurations / Fig. 12 | SP-22 |
| Table 14 scalability / Table 14b boundary | SP-27 / SP-32 |
| Table 15 dynamic rolling / Fig. 13 | SP-35 + SP-36 |
| Table 15b heterogeneity / Table 16b queue-interference | SP-30 / SP-31 |
| Table 18b warm start | SP-33 |
| Fig. 2 workload mapping / Fig. 10 resource scarcity | SP-41 / SP-26 |
