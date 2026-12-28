# Experiment index

Manuscript item to experiment-file map. Numbered `E1.py`-style files at the
`experiments/` root are the runnable entry points; `common/` holds shared
helpers and `config/` the frozen seeds/scenarios. The frozen raw outputs of
every item live in `datas/raw_results/` (September chain `exp4xx`, December
revision chain `exp5xx`).

## Main experiments (September chain)

| Manuscript item | File | Primary outputs |
|---|---|---|
| 4.7 small-scale reference | `E1_main_suite.py` | `exp47_small_reference.csv` |
| 4.8 unified-budget main comparison | `E1_main_suite.py` | `exp48_main_comparison.csv` |
| 4.9 convergence behavior | `E1_main_suite.py` | `exp49_convergence.csv` |
| 4.10 reliability stress | `E1_main_suite.py` | `exp410_reliability_stress.csv` |
| 4.11 fairness-efficiency trade-off | `E1_main_suite.py` | `exp411_fairness_tradeoff.csv` |
| 4.12 resource scarcity | `E1_main_suite.py` + `E8_replication20.py` (20-run) | `exp412b_resource_scarcity20.csv` |
| 4.13 scalability | `E1_main_suite.py` | `exp413_scalability.csv` |
| 4.14 ablation | `E1_main_suite.py` + `E8_replication20.py` (20-run) | `exp414_ablation.csv` |
| 4.15 parameter sensitivity | `E1_main_suite.py` + `E8_replication20.py` (20-run) | `exp415b_sensitivity20.csv` |
| 4.16 dynamic warm-start | `E1_main_suite.py` | `exp416_dynamic.csv` |
| 4.17 OOD robustness | `E1_main_suite.py` + `E8_replication20.py` (20-run) | `exp417b_ood20.csv` |
| 4.18 statistical tests | `E1_main_suite.py` | `exp418_pairwise.csv`, `exp418_ranks.csv`, `exp418_statistics.json` |
| S2/S4 + ablation-anomaly + mapping diagnostics | `E2_enhanced_diagnostics.py` | `exp419`-`exp422` |
| Table 4-18 / Fig. 4-17 advanced comparison | `E3_advanced_comparison.py` | `exp423_*.csv` |
| Tables & figures from raw CSVs | `E4_tables_figures.py` | `process/tables/`, `process/figures/` |

## Revision campaigns (December chain)

| Revision item | File | Primary outputs |
|---|---|---|
| R1C1 component ladder / budget-matched / SRA-E-ABCO | `E5_revision_campaigns.py` (`r1c1-ladder`, `r1c1-matched`, `r1c1-sra`) | `exp501/502/509_*.csv` |
| R1C3 weight sensitivity | `E5_revision_campaigns.py` (`r1c3-weights`) | `exp503_*.csv` |
| R3C4 theta sweep | `E5_revision_campaigns.py` (`r3c4-theta`) | `exp504_*.csv` |
| R2C5 CPU heterogeneity | `E5_revision_campaigns.py` (`r2c5-hetero`) | `exp505_*.csv` |
| R1C2 boundary scan | `E5_revision_campaigns.py` (`r1c2-scan`) | `exp506_*.csv` |
| R2C4 rolling 20-episode | `E5_revision_campaigns.py` (`r2c4-rolling`) | `exp507_*.csv` |
| Rolling supplement (Max-gain, alt-seed) | `E6_rolling_supplement.py` | `exp507b_*.csv` |
| R2C3 queue/interference scaling | `E7_queue_interference.py` | `exp511_*.csv` |
| R1C4 paired statistics | `E10_revision_statistics.py` | `exp510_*.csv` |
| R1C2 warm-start all scenes | `E9_warm_all_scenes.py` | `exp513_*.csv` |
| Revision LaTeX tables | `E11_revision_tables.py` | `process/revision_tables/ (gitignored)` |

## Figure redraw scripts (frozen CSVs in, PDFs out)

| Figure | File | Input |
|---|---|---|
| Fig. 2 main comparison | `E12_fig02_main.py` | `exp48_main_comparison.csv` |
| Fig. 3 advanced comparison | `E13_fig03_advanced.py` | `exp423_*.csv` |
| Fig. 7 parameter sensitivity | `E14_fig07_sens.py` | `exp415b_sensitivity20.csv` |
| Fig. 9 / Fig. 10 | `E15_fig09_fig10.py` | `tab11` / `exp412b` |
| Fig. 13 dynamic warm start | `E16_fig13_rolling.py` | `exp507_r2c4_rolling20.csv` |
| Fig. 13(c) load split | `E17_fig13c_load_split.py` | `exp507_r2c4_rolling20.csv` |
| Fig. 1-14 plotting CSVs | `E18_export_figure_data.py` | frozen tables + raw CSVs |

## Data preprocessing

| Dataset | File |
|---|---|
| Alibaba workload profiles | `data/preprocess_alibaba.py` |
| Wireless channel dataset | `data/generate_wireless_dataset.py` |
